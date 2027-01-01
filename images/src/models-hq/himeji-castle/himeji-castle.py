# Himeji Castle in the high-quality look (hq.py, parts.py), laid out in metres and seen from the south-west, as from the
# Bizen-maru: the White Heron. The great keep on its fan-curved stone base, five storeys of brilliant white plaster, each
# storey's lattice windows real openings with their plastered bars standing in the dark inside, gun ports cut through
# the lowest; its tiled roof skirts with their upturned corners, coursed flat tiles, rows of round tiles ending in their
# discs at the plastered eaves, the hip ridges with gold onigawara; the stacked triangular chidori-hafu and the curved
# kara-hafu over a projecting lattice bay, each with white gable boards and gold ornaments; the crowning hip-and-gable
# roof with its stacked ridge and the golden shachihoko at its ends. The three smaller keeps (west, Inui, east) on their
# own bases, joined to it and to each other by the two-storey watari-yagura round the inner court. Every stone base and
# wall built of fitted granite blocks in courses, with long-and-short quoins at the corners. In front the Bizen-maru's
# terrace wall with the two-storey yagura gate, its stair and open doors, the white earthen walls with their triangular,
# square and round gun ports; below it the lower bailey's gravel path and the moat with its stone bank; cherry trees in
# blossom in groves and pines round the keeps; visitors.
# The ground is one piece with the base (ground_tile); the moat's water is level with the turf top at the rim.
# Run: blender -b --factory-startup -P himeji-castle.py -- himeji-castle-1024.png 1024 himeji-castle.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils.geometry import tessellate_polygon

setup(base=False)
PL = Plan(0.040)
S = PL.S
K = Kit(PL)
rng = random.Random(1609)
TURN = math.radians(-14.0)                         # the whole scene turned so the keep's south front faces the camera

# ------------------------------------------------------------------ the site, in metres (x east, y north)
YM, YT = -29.0, -21.0                              # the moat's stone bank and the Bizen-maru's terrace wall (their top lines)
ZB, ZT = 2.0, 5.0                                  # the lower bailey and the terrace above the water
R_IN, R_OUT = 31.5, 36.8                           # the hilltop comes down to the turf's top between these radii


def Hm(x, y):
    """The ground's height in metres: the moat's water at 0, the lower bailey, the terrace, all brought down at the rim."""
    z = ZB * sst(YM + 0.3, YM + 0.6, y) + (ZT - ZB) * sst(YT + 0.3, YT + 0.6, y)
    return z * sst(R_OUT, R_IN, math.hypot(x, y))


def P3(x, y, z):
    return PL.p(x, y, z)


# ------------------------------------------------------------------ materials
PLASTER = cavity(material('hjPlaster', '#fcfbf7', 0.5, vary='#f2f1eb', vary_scale=1.0 / (6.0 * S), bump=0.05, bump_scale=1.0 / (0.5 * S)), 0.02, 0.6)
REVEAL = material('hjReveal', '#8e8b84', 0.85)
TILE = cavity(material('hjTile', '#676d74', 0.42, vary='#5c6269', vary_scale=1.0 / (3.0 * S), bump=0.12, bump_scale=1.0 / (0.3 * S), metallic=0.15), 0.012, 0.5)
RIDGE = cavity(material('hjRidge', '#5b6168', 0.42, vary='#51575e', vary_scale=1.0 / (2.0 * S), metallic=0.15), 0.012, 0.5)
DARK = material('hjDark', '#2d2a26', 0.9)
WOOD = material('hjWood', '#3e3129', 0.7, vary='#33271f', vary_scale=1.0 / (0.6 * S), bump=0.1, bump_scale=1.0 / (0.2 * S))
IRON = material('hjIron', '#2e2c2a', 0.45, metallic=0.6)
GOLD = material('hjGold', '#e3b34b', 0.26, vary='#cf9d37', vary_scale=1.0 / (0.5 * S), metallic=1.0)
STONE = [cavity(material(f'hjGranite{k}', c, 0.86, vary=v, vary_scale=1.0 / (0.35 * S), bump=0.4, bump_scale=1.0 / (0.1 * S)), 0.01, 0.6)
         for k, (c, v) in enumerate((('#aba497', '#9f988a'), ('#bab2a3', '#ada595'), ('#9c968a', '#8f897c')))]
JOINT = material('hjJoint', '#5d5951', 0.95)
BARK = material('hjBark', '#3b302b', 0.85, vary='#2f2622', vary_scale=1.0 / (0.5 * S), bump=0.3, bump_scale=1.0 / (0.1 * S))
BLOSSOM = [material(f'hjBlossom{k}', c, 0.78, vary=v, vary_scale=1.0 / (0.9 * S), bump=0.45, bump_scale=1.0 / (0.18 * S))
           for k, (c, v) in enumerate((('#f7d6de', '#f2c8d3'), ('#f3cad5', '#eebdca'), ('#fae4e9', '#f5d6de')))]
PINE = [material(f'hjPine{k}', c, 0.85, vary=v, vary_scale=1.0 / (0.8 * S), bump=0.45, bump_scale=1.0 / (0.15 * S))
        for k, (c, v) in enumerate((('#2f5b35', '#3a6a3e'), ('#386840', '#447548')))]
ROLES = {'plaster': PLASTER, 'reveal': REVEAL, 'tile': TILE, 'ridge': RIDGE, 'dark': DARK, 'wood': WOOD, 'iron': IRON, 'gold': GOLD,
         'stone0': STONE[0], 'stone1': STONE[1], 'stone2': STONE[2], 'joint': JOINT, 'bark': BARK}

GEO = {}


def gbm(role, smooth=False):
    return GEO.setdefault((role, smooth), bmesh.new())


def solid(role, bottom, top, smooth=False):
    """A solid between two outlines of tile points."""
    bm = gbm(role, smooth)
    add_prism(bm, [bm.verts.new(p) for p in bottom], [bm.verts.new(p) for p in top])


def frame(cx, cy, a=0.0):
    """A building's frame: local (x, y) in metres turned by a about (cx, cy), to the plan."""
    c, s_ = math.cos(a), math.sin(a)
    return lambda x, y: (cx + c * x - s_ * y, cy + s_ * x + c * y)


def lbox(role, mp, x0, y0, x1, y1, z0, z1):
    pts = [mp(x0, y0), mp(x1, y0), mp(x1, y1), mp(x0, y1)]
    solid(role, [P3(x, y, z0) for x, y in pts], [P3(x, y, z1) for x, y in pts])


def lprism_x(role, mp, x0, x1, prof):
    """An outline of (y, z) points run along local x."""
    solid(role, [P3(*mp(x0, y), z) for y, z in prof], [P3(*mp(x1, y), z) for y, z in prof])


def sweep(role, pts, prof, smooth=True, scales=None, caps=True):
    """A profile [(side, up)] in metres swept along tile points (ridges, rolls of round tiles, trunks, limbs)."""
    bm = gbm(role, smooth)
    n, rings = len(pts), []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        side = t.cross(Vector((0.0, 0.0, 1.0)))
        if side.length < 1e-6:
            side = t.cross(Vector((0.0, 1.0, 0.0)))
        side.normalize()
        up = side.cross(t).normalized()
        k = (scales[i] if scales else 1.0) * S
        rings.append([bm.verts.new(p + (side * a + up * b) * k) for a, b in prof])
    m = len(prof)
    for a, b in zip(rings, rings[1:]):
        for j in range(m):
            bm.faces.new((a[j], a[(j + 1) % m], b[(j + 1) % m], b[j]))
    if caps:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])


def circ(r, n=6):
    return [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def plate(role, c, t, outline, thick):
    """A flat ornament (an outline of (side, up) metres) at tile point c, facing along t, `thick` metres deep."""
    t = Vector(t).normalized()
    side = t.cross(Vector((0.0, 0.0, 1.0)))
    if side.length < 1e-6:
        side = t.cross(Vector((0.0, 1.0, 0.0)))
    side.normalize()
    up = side.cross(t).normalized()
    bm = gbm(role)
    add_prism(bm, [bm.verts.new(c + (side * a + up * b + t * thick / 2) * S) for a, b in outline],
              [bm.verts.new(c + (side * a + up * b - t * thick / 2) * S) for a, b in outline])


RIDGE_PROF = [(-0.3, -0.18), (0.3, -0.18), (0.3, 0.26), (0.18, 0.42), (-0.18, 0.42), (-0.3, 0.26)]
ONI = [(-0.3, -0.15), (0.3, -0.15), (0.3, 0.3), (0.2, 0.47), (0.07, 0.55), (0.0, 0.66), (-0.07, 0.55), (-0.2, 0.47), (-0.3, 0.3)]
GEGYO = [(-0.36, -0.6), (0.36, -0.6), (0.5, -0.25), (0.3, 0.1), (0.0, 0.22), (-0.3, 0.1), (-0.5, -0.25)]


def onigawara(p0, p1):
    """The gold ridge-end tile where a ridge (tile points p0 -> p1) ends at p0."""
    t = (p0 - p1).normalized()
    plate('gold', p0 + t * 0.06 * S, (t.x, t.y, 0.0), ONI, 0.22)


# ------------------------------------------------------------------ walls with real openings
def hole_loop(u, zb, w, h, shape):
    if shape == 'tri':
        return [(u - w / 2, zb), (u + w / 2, zb), (u, zb + h)]
    if shape == 'round':
        return [(u + w / 2 * math.cos(2 * math.pi * k / 12), zb + h / 2 + h / 2 * math.sin(2 * math.pi * k / 12)) for k in range(12)]
    if shape == 'bell':                                                    # a katōmado, the bell-headed window
        return [(u + w * a, zb + h * b) for a, b in ((-0.5, 0.0), (0.5, 0.0), (0.44, 0.1), (0.42, 0.52), (0.34, 0.76), (0.2, 0.88),
                                                    (0.08, 0.92), (0.0, 1.0), (-0.08, 0.92), (-0.2, 0.88), (-0.34, 0.76), (-0.42, 0.52), (-0.44, 0.1))]
    return [(u - w / 2, zb), (u + w / 2, zb), (u + w / 2, zb + h), (u - w / 2, zb + h)]


def holed(role, ax, ay, bx, by, z0, z1, holes=(), thick=0.5, tunnel=None, off=0.0):
    """A wall slab on the plan line a -> b, its face outward to the right of it (shifted out by `off`), z0 to z1 and
    `thick` metres deep, with openings cut right through it (u along from a, z foot, w, h, shape); their sides in
    `tunnel`. Returns the wall's frame: (u, z, d out from its face) -> tile point."""
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    nx, ny = uy, -ux

    def at(u, z, d):
        return P3(ax + ux * u + nx * (d + off), ay + uy * u + ny * (d + off), z)
    loops = [[(0.0, z0), (L, z0), (L, z1), (0.0, z1)]] + [list(reversed(hole_loop(*h))) for h in holes]
    flat = [p for lp in loops for p in lp]
    tris = tessellate_polygon([[Vector((u, z, 0.0)) for u, z in lp] for lp in loops])
    bm = gbm(role)
    F = [bm.verts.new(at(u, z, 0.0)) for u, z in flat]
    B = [bm.verts.new(at(u, z, -thick)) for u, z in flat]
    for i, j, k in tris:
        (u0, w0), (u1, w1), (u2, w2) = flat[i], flat[j], flat[k]
        if (u1 - u0) * (w2 - w0) - (u2 - u0) * (w1 - w0) < 0:
            j, k = k, j
        bm.faces.new((F[i], F[j], F[k]))
        bm.faces.new((B[k], B[j], B[i]))
    tb = gbm(tunnel or role)
    start = 0
    for li, lp in enumerate(loops):
        n = len(lp)
        if li == 0 or tb is bm:
            vf, vb, tgt = F[start:start + n], B[start:start + n], bm
        else:
            vf = [tb.verts.new(at(u, z, 0.0)) for u, z in lp]
            vb = [tb.verts.new(at(u, z, -thick)) for u, z in lp]
            tgt = tb
        for m_ in range(n):
            q = (m_ + 1) % n
            tgt.faces.new((vf[m_], vb[m_], vb[q], vf[q]))
        start += n
    return at


def abox(role, at, u0, u1, z0, z1, d0, d1):
    q = [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]
    solid(role, [at(u, z, d0) for u, z in q], [at(u, z, d1) for u, z in q])


def lattice(at, u, zb, w, h, thick, shape='rect'):
    """A lattice window in its opening: the plastered bars standing in it, set back from the face, a sill and a
    thin plaster frame standing proud round it."""
    n = max(2, round(w / 0.36))
    for k in range(1, n):
        uu = u - w / 2 + w * k / n
        abox('plaster', at, uu - 0.075, uu + 0.075, zb - 0.06, zb + h + 0.06, -thick * 0.62, -thick * 0.3)
    abox('plaster', at, u - w / 2 - 0.06, u + w / 2 + 0.06, zb + h * 0.5 - 0.05, zb + h * 0.5 + 0.05, -thick * 0.75, -thick * 0.62)
    abox('plaster', at, u - w / 2 - 0.22, u + w / 2 + 0.22, zb - 0.17, zb + 0.02, -0.05, 0.17)
    for a0, a1, b0, b1 in ((u - w / 2 - 0.13, u - w / 2 + 0.02, zb, zb + h + 0.13), (u + w / 2 - 0.02, u + w / 2 + 0.13, zb, zb + h + 0.13),
                           (u - w / 2 - 0.13, u + w / 2 + 0.13, zb + h - 0.02, zb + h + 0.13))[:3 if shape == 'rect' else 0]:
        abox('plaster', at, a0, a1, b0, b1, -0.03, 0.07)


def tier_walls(mp, w, d, z0, z1, zw, wins, ww, wh, ports=None, thick=0.55, skip=(), shapes=('rect',)):
    """A storey's four white walls about a frame mp, z0 to z1, `thick` deep, each face with its row of lattice windows
    (wins: on the faces along x, on those along y) at zw, real openings into the dark inside; gun ports between them at
    the height `ports`. Faces in `skip` are left plain (where a corridor or keep abuts)."""
    c = [mp(-w / 2, -d / 2), mp(w / 2, -d / 2), mp(w / 2, d / 2), mp(-w / 2, d / 2)]
    for e in range(4):
        (ax, ay), (bx, by) = c[e], c[(e + 1) % 4]
        L = w if e % 2 == 0 else d
        trim = 0.0 if e % 2 == 0 else thick
        ux, uy = (bx - ax) / L, (by - ay) / L
        ax, ay, bx, by = ax + ux * trim, ay + uy * trim, bx - ux * trim, by - uy * trim
        holes = []
        n = 0 if e in skip else wins[e % 2]
        for k in range(n):
            holes.append((L * (k + 0.5) / n - trim, zw, ww, wh, shapes[k % len(shapes)]))
        if ports is not None and n > 1:
            for k in range(1, n):
                holes.append((L * k / n - trim, ports, 0.42, 0.42, 'rect'))
        at = holed('plaster', ax, ay, bx, by, z0, z1, holes, thick)
        for u, zb, w_, h_, shape in holes:
            if w_ > 0.6:
                lattice(at, u, zb, w_, h_, thick, shape)
    i = thick + 0.06
    pts = [mp(x, y) for x, y in ((-w / 2 + i, -d / 2 + i), (w / 2 - i, -d / 2 + i), (w / 2 - i, d / 2 - i), (-w / 2 + i, d / 2 - i))]
    solid('dark', [P3(x, y, z0) for x, y in pts], [P3(x, y, z1 - 0.05) for x, y in pts])


# ------------------------------------------------------------------ the tile roofs
class Roof:
    """A tile roof in a building's frame mp (local x along its width W, y its depth D), its eaves at z0: a skirt rising
    to the next storey's walls (top = ('skirt', w1, d1), a little inside them), or a crowning hip-and-gable roof (top =
    ('crown', hr, g): the hips stop at t = g, where upright gables at x = +-hr rise to the ridge). Courses of flat tiles
    step up it, each lower edge standing proud; rows of round tiles run down it, each ending in its disc at the eave;
    the eaves are plastered white beneath, the corners turn up."""

    def __init__(self, mp, z0, W, D, rise, top, wall, kick=0.6, flare=0.45, lip=0.09, course=0.62, verge=0.8):
        self.mp, self.z0, self.W, self.D, self.rise, self.wall = mp, z0, W, D, rise, wall
        self.kind, self.kick, self.flare, self.lip, self.verge = top[0], kick, flare, lip, verge
        if self.kind == 'skirt':
            self.w1, self.d1, self.g = top[1], top[2], 1.0
        else:
            self.hr, self.g = top[1], top[2]
        self.N = max(3, round(math.hypot(D / 2 - self.half(1.0)[1], rise) / course))

    def T(self, x, y, z):
        return P3(*self.mp(x, y), z)

    def half(self, t, inset=0.0):
        if self.kind == 'skirt':
            return self.W / 2 + (self.w1 / 2 - self.W / 2) * t - inset, self.D / 2 + (self.d1 / 2 - self.D / 2) * t - inset
        return self.W / 2 - (self.W / 2 - self.hr) * min(t / self.g, 1.0) - inset, self.D / 2 * (1.0 - t) - inset

    def zt(self, t):
        f = 0.62 * t + 0.38 * t * t if self.kind == 'skirt' else 0.45 * t + 0.55 * t * t
        return self.z0 + self.rise * f

    def pt(self, e, u, t, dz=0.0, inset=0.0):
        hw, hd = self.half(t, inset)
        x, y = ((u * hw, -hd), (hw, u * hd), (-u * hw, hd), (-hw, -u * hd))[e]
        k = abs(u) ** 6 * (1.0 - min(t / self.g, 1.0)) ** 2
        if k:
            x += math.copysign(self.flare * k, x)
            y += math.copysign(self.flare * k, y)
        return x, y, self.zt(t) + self.kick * k + dz

    def courses(self, t0, t1):
        """(t, lift) from t0 to t1: each course's foot standing `lip` proud, falling to nothing at its head."""
        out, N = [], self.N
        for c in range(N):
            a, b = c / N, (c + 1) / N
            lo, hi = max(a, t0), min(b, t1)
            if hi - lo < 1e-6:
                continue
            end = hi - 0.004 if hi < t1 - 1e-9 else hi
            for t in (lo, (lo + end) / 2, end):
                out.append((t, self.lip * (1.0 - (t - a) * N)))
        return out

    def roll_segments(self, e, s):
        """The runs of a row of round tiles at s along face e (local points), from the eave up to the hip or the ridge."""
        segs, cur, steps = [], [], 3 * self.N
        for i in range(steps + 1):
            t = i / steps
            p = None
            if t <= self.g + 1e-9:
                hw, hd = self.half(t)
                u = (s if e < 2 else -s) / (hw if e % 2 == 0 else hd)
                if abs(u) <= 0.95:
                    p = self.pt(e, u, t, self.lip * 0.5 + 0.09)
            elif e % 2 == 0 and abs(s) <= self.hr + self.verge - 0.4 and t < 0.985:
                p = (s, (-1 if e == 0 else 1) * self.half(t)[1], self.zt(t) + self.lip * 0.5 + 0.09)
            if p is None:
                if len(cur) > 1:
                    segs.append(cur)
                cur = []
            else:
                cur.append((t, p))
        if len(cur) > 1:
            segs.append(cur)
        return segs

    def build(self):
        NU = 22
        us = [-1 + 2 * j / NU for j in range(NU)]
        n = 4 * NU

        def ring(bm, fn):
            return [bm.verts.new(fn(e, u)) for e in range(4) for u in us]

        def band(bm, a, b):
            for k in range(n):
                bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
        tile = gbm('tile')
        rows = [ring(tile, lambda e, u, t=t, lp=lp: self.T(*self.pt(e, u, t, lp))) for t, lp in self.courses(0.0, self.g)]
        for a, b in zip(rows, rows[1:]):
            band(tile, a, b)
        edge = ring(tile, lambda e, u: self.T(*self.pt(e, u, 0.0, -0.15)))
        under = ring(tile, lambda e, u: self.T(*self.pt(e, u, 0.0, -0.15, 0.08)))
        band(tile, rows[0], edge)
        band(tile, edge, under)
        pl = gbm('plaster')                                                           # the plastered fascia and soffit
        f0 = ring(pl, lambda e, u: self.T(*self.pt(e, u, 0.0, -0.14, 0.08)))
        f1 = ring(pl, lambda e, u: self.T(*self.pt(e, u, 0.0, -0.62, 0.08)))
        ww, wd = self.wall[0] / 2, self.wall[1] / 2
        f2 = ring(pl, lambda e, u: self.T(*((u * ww, -wd), (ww, u * wd), (-u * ww, wd), (-ww, -u * wd))[e], self.z0 + 0.3))
        band(pl, f0, f1)
        band(pl, f1, f2)
        # the rows of round tiles, each with its disc at the eave
        hw0, hd0 = self.half(0.0)
        for e in range(4):
            span = hw0 if e % 2 == 0 else hd0
            if self.kind == 'crown' and e % 2 == 0:
                span = max(span, self.hr + self.verge)
            m = max(2, int(2 * span / 0.62))
            for j in range(m):
                s = -span + (j + 0.5) * 2 * span / m
                for seg in self.roll_segments(e, s):
                    pts = [self.T(*p) for _, p in seg]
                    sweep('tile', pts, circ(0.15, 6))
                    if seg[0][0] == 0.0:
                        d = (pts[0] - pts[1]).normalized()
                        sweep('tile', [pts[0] - d * 0.02 * S, pts[0] + d * 0.1 * S], circ(0.21, 8), smooth=False)
        # the hip ridges, each ending in its gold onigawara
        for e in range(4):
            pts = [self.T(*self.pt(e, 1.0, self.g * k / 12, self.lip + 0.12)) for k in range(13)]
            sweep('ridge', pts, RIDGE_PROF, smooth=False)
            onigawara(pts[0], pts[1])
        if self.kind == 'skirt':
            self.flashing()
        else:
            self.crown()

    def flashing(self):
        """Where the skirt meets the next storey's walls: a little ridge of tiles along their foot."""
        w1, d1, z = self.w1 / 2 + 0.15, self.d1 / 2 + 0.15, self.zt(1.0)
        for x0, y0, x1, y1 in ((-w1 - 0.42, -d1 - 0.42, w1 + 0.42, -d1 + 0.05), (-w1 - 0.42, d1 - 0.05, w1 + 0.42, d1 + 0.42),
                               (-w1 - 0.42, -d1 + 0.04, -w1 + 0.05, d1 - 0.04), (w1 - 0.05, -d1 + 0.04, w1 + 0.42, d1 - 0.04)):
            lbox('ridge', self.mp, x0, y0, x1, y1, z - 0.35, z + 0.3)

    def crown(self):
        """The upper part of a hip-and-gable roof: its two slopes running out past the gables as verges, the white
        gables with their boards and gold gegyo, the raking ridges, and the stacked main ridge."""
        g, X, mp = self.g, self.hr + self.verge, self.mp
        cs = self.courses(g, 1.0)
        tile, pl = gbm('tile'), gbm('plaster')
        for sg in (-1, 1):
            hd = lambda t: sg * self.half(t)[1]
            tl = [tile.verts.new(self.T(-X, hd(t), self.zt(t) + lp)) for t, lp in cs]
            tr = [tile.verts.new(self.T(X, hd(t), self.zt(t) + lp)) for t, lp in cs]
            for i in range(len(cs) - 1):
                tile.faces.new((tl[i], tr[i], tr[i + 1], tl[i + 1]))
            ul = [pl.verts.new(self.T(-X, hd(t), self.zt(t) - 0.3)) for t, _ in cs]
            ur = [pl.verts.new(self.T(X, hd(t), self.zt(t) - 0.3)) for t, _ in cs]
            for i in range(len(cs) - 1):
                pl.faces.new((ul[i], ur[i], ur[i + 1], ul[i + 1]))
            el = [pl.verts.new(self.T(-X, hd(t), self.zt(t) + lp)) for t, lp in cs]
            er = [pl.verts.new(self.T(X, hd(t), self.zt(t) + lp)) for t, lp in cs]
            pl.faces.new(el + list(reversed([pl.verts.new(v.co) for v in ul])))
            pl.faces.new(er + list(reversed([pl.verts.new(v.co) for v in ur])))
            pl.faces.new((el[0], er[0], pl.verts.new(ur[0].co), pl.verts.new(ul[0].co)))
        ts = [g + (1 - g) * k / 12 for k in range(13)]
        for sx in (-1, 1):
            hr = self.hr
            prof = [(-self.half(t)[1], self.zt(t) - 0.2) for t in ts] + [(self.half(t)[1], self.zt(t) - 0.2) for t in reversed(ts[:-1])]
            prof = [(-self.half(g)[1] - 0.02, self.zt(g) - 0.2)] + prof[1:-1] + [(self.half(g)[1] + 0.02, self.zt(g) - 0.2)]
            lprism_x('plaster', mp, sx * (hr - 0.3), sx * hr, prof)                   # the gable's white face
            for zz in (0.3, 0.55):                                                    # its battens
                tz = g + (1 - g) * zz
                zb, half = self.zt(tz), self.half(tz)[1]
                lbox('plaster', mp, sx * hr - 0.02 if sx > 0 else -hr - 0.12, -half + 0.4, sx * hr + 0.12 if sx > 0 else -hr + 0.02, half - 0.4, zb - 0.09, zb + 0.09)
            tb = [g - 0.05 + (1 - g + 0.05) * k / 14 for k in range(15)]
            outer = [(-self.half(t)[1] - 0.08, self.zt(t) + 0.18) for t in tb] + [(self.half(t)[1] + 0.08, self.zt(t) + 0.18) for t in reversed(tb[:-1])]
            board = outer + [(y, z - 0.8) for y, z in reversed(outer)]
            lprism_x('plaster', mp, sx * (X - 0.32), sx * (X + 0.04), board)          # the gable boards
            plate('gold', self.T(sx * (X + 0.1), 0.0, self.zt(1.0) - 0.85), Vector((*self.mp(sx, 0.0), 0.0)) - Vector((*self.mp(0.0, 0.0), 0.0)), GEGYO, 0.16)
            for sg in (-1, 1):                                                        # the raking ridges
                pts = [self.T(sx * (X - 0.5), sg * self.half(t)[1], self.zt(t) + 0.16) for t in tb[2:-1]]
                sweep('ridge', pts, RIDGE_PROF, smooth=False)
                onigawara(pts[0], pts[1])
        z1 = self.zt(1.0)
        lbox('ridge', mp, -X + 0.05, -0.62, X - 0.05, 0.62, z1 - 0.3, z1 + 0.22)         # the stacked main ridge, white mortar between
        lbox('plaster', mp, -X + 0.12, -0.5, X - 0.12, 0.5, z1 + 0.21, z1 + 0.3)
        lbox('ridge', mp, -X + 0.15, -0.46, X - 0.15, 0.46, z1 + 0.29, z1 + 0.55)
        lbox('plaster', mp, -X + 0.2, -0.38, X - 0.2, 0.38, z1 + 0.54, z1 + 0.62)
        lbox('ridge', mp, -X + 0.22, -0.36, X - 0.22, 0.36, z1 + 0.61, z1 + 0.86)
        sweep('ridge', [self.T(-X + 0.3, 0.0, z1 + 0.95), self.T(X - 0.3, 0.0, z1 + 0.95)], circ(0.25, 10))
        self.ridge_top, self.X = z1 + 1.1, X


def shachihoko(mp, x, z, inward):
    """The golden shachihoko at a ridge end: its head down on the ridge facing inward, the scaled body arching out and
    up, the forked tail fin flung up and back over it, a fin along its back and fins at its sides."""
    i = inward
    path = [(0.5, 0.3), (0.28, 0.78), (0.02, 1.25), (-0.12, 1.72), (-0.06, 2.1), (0.1, 2.36)]
    pts = [P3(*mp(x + i * a, 0.0), z + b) for a, b in path]
    sweep('gold', pts, circ(1.0, 10), scales=[0.36, 0.4, 0.34, 0.25, 0.16, 0.09])
    blob_cloud('shachiHead', GOLD, [(P3(*mp(x + i * 0.62, 0.0), z + 0.32), 0.4 * S, 0.78), (P3(*mp(x + i * 0.88, 0.0), z + 0.22), 0.2 * S, 0.7)],
               subdivisions=2)
    ny = Vector((*mp(0.0, 1.0), 0.0)) - Vector((*mp(0.0, 0.0), 0.0))
    c = P3(*mp(x, 0.0), z)
    tail = [(0.02, 2.22), (0.2, 2.3), (0.62, 2.62), (0.5, 2.86), (0.26, 2.58), (0.08, 2.5), (-0.12, 2.84), (-0.42, 2.98), (-0.3, 2.62), (-0.1, 2.3)]
    back = [(-0.25, 0.9), (-0.52, 1.18), (-0.5, 1.5), (-0.3, 1.66), (-0.16, 1.4), (-0.1, 1.0)]
    for outline, th in ((tail, 0.12), (back, 0.08)):
        plate('gold', c, ny, [(i * a, b) for a, b in outline], th)
    for sd in (-1, 1):
        fin = [(0.3, 0.62), (0.12, 0.92), (-0.05, 0.98), (0.05, 0.7)]
        plate('gold', c + ny * sd * 0.36 * S, ny, [(i * a, b) for a, b in fin], 0.06)


def gable_on(R, kind, e, s0, a, hg, tf):
    """A gable standing on face e of roof R: a triangular chidori-hafu or a curved kara-hafu, a little tiled roof
    running back into the slope behind, its white face and gable boards in front, gold onigawara and gegyo."""
    ut = ((1, 0), (0, 1), (-1, 0), (0, -1))[e]
    nf = ((0, -1), (1, 0), (0, 1), (-1, 0))[e]

    def L(s, q, z):
        return R.T(ut[0] * s + nf[0] * q, ut[1] * s + nf[1] * q, z)

    def prism(role, prof, q0, q1):
        solid(role, [L(s, q0, z) for s, z in prof], [L(s, q1, z) for s, z in prof])
    hw, hd = R.half(tf)
    qf = hd if e % 2 == 0 else hw
    zb = R.zt(tf)
    v = 0.65
    qb = None
    for i in range(1, 61):
        t = tf + (1.0 - tf) * i / 60
        if R.zt(t) > zb + hg + 0.7:
            qb = R.half(t)[e % 2 == 0 and 1 or 0]
            break
    if qb is None:
        qb = R.half(1.0)[1 if e % 2 == 0 else 0] - 0.6
    lip, A = 0.08, a + (0.55 if kind == 'chidori' else 0.6)
    if kind == 'chidori':
        zl = lambda s: zb - 0.15 + (hg + 0.15) * (1.0 - min(abs(s - s0) / A, 1.4))
    else:
        zl = lambda s: zb - 0.1 + hg * (1.0 + math.cos(math.pi * min(abs(s - s0) / A, 1.0))) / 2 + 0.3 * min(abs(s - s0) / A, 1.2) ** 8
    N = max(3, round(math.hypot(A, hg) / 0.6))
    left = []
    for i in range(N):
        sa, sb = s0 - A + A * i / N, s0 - A + A * (i + 1) / N - 0.002
        left += [(sa, zl(sa) + lip), ((sa + sb) / 2, zl((sa + sb) / 2) + lip / 2), (sb, zl(sb))]
    right = [(2 * s0 - s, z) for s, z in reversed(left)]
    us = [s0 + A - 2 * A * k / 16 for k in range(17)]
    underside = [(s, zl(s) - 0.36) for s in us]
    prism('tile', left + right + underside, qf + v, qb)                                # the little roof
    for q in [qf + v - 0.22 - 0.62 * k for k in range(int((qf + v - qb) / 0.62))]:     # its rows of round tiles
        for sd in (-1, 1):
            ss = [s0 + sd * (0.32 + (A - 0.36) * k / 6) for k in range(7)]
            pts = [L(s, q, zl(s) + lip * 0.5 + 0.09) for s in ss]
            sweep('tile', pts, circ(0.14, 6))
            d = (pts[-1] - pts[-2]).normalized()
            sweep('tile', [pts[-1] - d * 0.02 * S, pts[-1] + d * 0.1 * S], circ(0.2, 8), smooth=False)
    face_w = a + 0.25
    fs = [s0 + face_w - 2 * face_w * k / 16 for k in range(17)]
    prism('plaster', [(s0 - face_w, zb - 0.6), (s0 + face_w, zb - 0.6)] + [(s, zl(s) - 0.26) for s in fs], qf - 0.3, qf)
    if kind == 'chidori':                                                              # a batten across the white face
        bz = zb + hg * 0.32
        half = face_w * (1.0 - 0.32 * 0.95)
        prism('plaster', [(s0 - half, bz - 0.09), (s0 + half, bz - 0.09), (s0 + half, bz + 0.09), (s0 - half, bz + 0.09)], qf + 0.1, qf - 0.05)
    bs = [s0 - A - 0.3 + (2 * A + 0.6) * k / 20 for k in range(21)]
    outer = [(s, zl(s) + 0.2) for s in bs]
    prism('plaster', outer + [(s, z - 0.78) for s, z in reversed(outer)], qf + v - 0.3, qf + v + 0.05)
    nvec = Vector((*R.mp(nf[0], nf[1]), 0.0)) - Vector((*R.mp(0.0, 0.0), 0.0))
    if kind == 'chidori':
        lb = [(s0 - 0.28, zb + hg - 0.12), (s0 + 0.28, zb + hg - 0.12), (s0 + 0.28, zb + hg + 0.3), (s0 - 0.28, zb + hg + 0.3)]
        prism('ridge', lb, qf + v - 0.15, qb)
        sweep('ridge', [L(s0, qf + v - 0.15, zb + hg + 0.4), L(s0, qb, zb + hg + 0.4)], circ(0.2, 8))
        plate('gold', L(s0, qf + v + 0.02, zb + hg + 0.3), nvec, ONI, 0.22)
        plate('gold', L(s0, qf + v + 0.12, zb + hg - 0.62), nvec, GEGYO, 0.16)
    else:
        sweep('ridge', [L(s0, qf + v - 0.15, zl(s0) + lip + 0.08), L(s0, qb, zl(s0) + lip + 0.08)], circ(0.24, 8))
        plate('gold', L(s0, qf + v + 0.12, zl(s0) - 0.32), nvec, GEGYO, 0.16)


def bay(mp, e, s0, wq, w, z0, z1, depth=1.0):
    """A projecting lattice bay (degoshi-mado) on face e of a storey whose wall face stands at wq: its front with a long
    lattice window, white sides, a plastered sill and a tiled pent roof over it."""
    ut = ((1, 0), (0, 1), (-1, 0), (0, -1))[e]
    nf = ((0, -1), (1, 0), (0, 1), (-1, 0))[e]
    loc = lambda s, q: mp(ut[0] * s + nf[0] * q, ut[1] * s + nf[1] * q)
    (ax, ay), (bx, by) = loc(s0 - w / 2, wq + depth), loc(s0 + w / 2, wq + depth)
    at = holed('plaster', ax, ay, bx, by, z0, z1, [(w / 2, z0 + 0.4, w - 0.8, z1 - z0 - 0.75, 'rect')], 0.3)
    lattice(at, w / 2, z0 + 0.4, w - 0.8, z1 - z0 - 0.75, 0.3)
    for sd in (-1, 1):
        q = [loc(s0 + sd * (w / 2 - 0.15) - 0.15, wq - 0.2), loc(s0 + sd * (w / 2 - 0.15) + 0.15, wq - 0.2),
             loc(s0 + sd * (w / 2 - 0.15) + 0.15, wq + depth - 0.29), loc(s0 + sd * (w / 2 - 0.15) - 0.15, wq + depth - 0.29)]
        solid('plaster', [P3(x, y, z0) for x, y in q], [P3(x, y, z1) for x, y in q])
    q = [loc(s0 - w / 2 + 0.3, wq - 0.3), loc(s0 + w / 2 - 0.3, wq - 0.3), loc(s0 + w / 2 - 0.3, wq + depth - 0.31), loc(s0 - w / 2 + 0.3, wq + depth - 0.31)]
    solid('dark', [P3(x, y, z0 + 0.02) for x, y in q], [P3(x, y, z1 - 0.02) for x, y in q])
    sill = [loc(s0 - w / 2 - 0.15, wq - 0.2), loc(s0 + w / 2 + 0.15, wq - 0.2), loc(s0 + w / 2 + 0.15, wq + depth + 0.15), loc(s0 - w / 2 - 0.15, wq + depth + 0.15)]
    solid('plaster', [P3(x, y, z0 - 0.35) for x, y in sill], [P3(x, y, z0 + 0.01) for x, y in sill])
    for k in range(-1, 2):                                                           # its plastered brackets
        q = [loc(s0 + k * w * 0.35 - 0.14, wq - 0.2), loc(s0 + k * w * 0.35 + 0.14, wq - 0.2), loc(s0 + k * w * 0.35 + 0.14, wq + depth * 0.8),
             loc(s0 + k * w * 0.35 - 0.14, wq + depth * 0.8)]
        solid('plaster', [P3(x, y, z0 - 0.9) for x, y in q[:2]] + [P3(x, y, z0 - 0.36) for x, y in q[2:]], [P3(x, y, z0 - 0.3) for x, y in q])
    roof = [(wq - 0.25, z1 + 0.85), (wq + depth + 0.4, z1 + 0.18), (wq + depth + 0.4, z1 + 0.02), (wq - 0.25, z1 + 0.62)]
    solid('tile', [P3(*loc(s0 - w / 2 - 0.3, q), z) for q, z in roof], [P3(*loc(s0 + w / 2 + 0.3, q), z) for q, z in roof])
    for k in range(int((w + 0.6) / 0.55)):
        s = s0 - w / 2 - 0.3 + 0.55 * (k + 0.5)
        pts = [P3(*loc(s, wq - 0.1), z1 + 0.86), P3(*loc(s, wq + depth + 0.42), z1 + 0.27)]
        sweep('tile', pts, circ(0.13, 6))


def keep(cx, cy, a, zb, tiers, crown, gables=None, bays=(), skips=None, ports=(0,), shachi=True, shapes=None):
    """A keep or turret of stacked storeys in its frame about (cx, cy) turned by a, standing on zb: each tier
    (w, d, h, over, windows along x, along y, window w, h); a tiled skirt from each storey's eave up to the next one's
    walls; the crowning hip-and-gable roof (crown: over, hr, g, pitch); gables {tier: [(kind, face, s, half, height,
    t)]}; lattice bays [(tier, face, s, w)]."""
    mp = frame(cx, cy, a)
    gables, skips, shapes = gables or {}, skips or {}, shapes or {}
    zv, roofs = zb, []
    for k, (w, d, h, over, nx_, ny_, ww, wh) in enumerate(tiers):
        ze = zv + h
        bottom = zb - 0.3 if k == 0 else zv - 1.4
        zw = zv + (h - wh) * (0.5 if k else 0.55)
        tier_walls(mp, w, d, bottom, ze + 0.6, zw, (nx_, ny_), ww, wh, ports=zv + 0.75 if k in ports else None,
                   skip=skips.get(k, ()), shapes=shapes.get(k, ('rect',)))
        for tk, e, s, bw in bays:
            if tk == k:
                bay(mp, e, s, (d if e % 2 == 0 else w) / 2, bw, ze - 2.95, ze - 0.75)
        if k + 1 < len(tiers):
            w1, d1 = tiers[k + 1][0], tiers[k + 1][1]
            rise = 0.56 * (over + (d - d1) / 2)
            R = Roof(mp, ze, w + 2 * over, d + 2 * over, rise, ('skirt', w1 - 0.3, d1 - 0.3), (w, d))
        else:
            co, hr, g, pitch = crown
            D = d + 2 * co
            rise = pitch * D / 2
            R = Roof(mp, ze, w + 2 * co, D, rise, ('crown', hr, g), (w, d))
        R.build()
        for kind, e, s, half, hg, tf in gables.get(k, ()):
            gable_on(R, kind, e, s, half, hg, tf)
        roofs.append(R)
        zv = ze + rise
    R = roofs[-1]
    if shachi:
        for sx in (-1, 1):
            shachihoko(mp, sx * (R.X - 0.7), R.ridge_top - 0.15, -sx)
    return roofs


# ------------------------------------------------------------------ the stone: fitted granite blocks in courses
def block(p, n, gap, bulge, role, depth=0.24):
    """A granite block on a wall's face: p its four corners on the face (anticlockwise seen from outside), n the face's
    outward normal; set in by `gap` for the joints, its face chamfered and bulging out."""
    A = (p[1] - p[0]).normalized()
    B = (p[3] - p[0]).normalized()
    sg = ((1, 1), (-1, 1), (-1, -1), (1, -1))

    def inset(i, d):
        return p[i] + A * sg[i][0] * d + B * sg[i][1] * d
    bm = gbm(role)
    inner = [bm.verts.new(P3(*(inset(i, gap) - n * depth))) for i in range(4)]
    mid = [bm.verts.new(P3(*(inset(i, gap) + n * 0.05))) for i in range(4)]
    out = [bm.verts.new(P3(*(inset(i, gap + 0.08) + n * (0.05 + bulge)))) for i in range(4)]
    bm.faces.new(list(reversed(inner)))
    for a, b in ((inner, mid), (mid, out)):
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(out)


def ishigaki(cx, cy, w, d, ztop, splay, course=0.62, seed=1, cap='stone1'):
    """A keep's stone base: its four faces curving out towards the foot (the fan slope), from below the ground to
    ztop, of granite blocks in courses with long and short quoins locking its corners, the joints dark behind."""
    r_ = random.Random(seed)
    foot = [(cx + sx * (w / 2 + splay), cy + sy * (d / 2 + splay)) for sx in (-1, -0.5, 0, 0.5, 1) for sy in (-1, -0.5, 0, 0.5, 1)
            if abs(sx) == 1 or abs(sy) == 1]
    zf = min(Hm(x, y) for x, y in foot) - 0.5

    def o(z):
        return splay * (1.0 - min(max((z - zf) / (ztop - zf), 0.0), 1.0)) ** 2

    def half(e, z):
        return (w / 2 if e % 2 == 0 else d / 2) + o(z)

    def surf(e, s, z):
        hw, hd = w / 2 + o(z), d / 2 + o(z)
        x, y = ((cx + s, cy - hd), (cx + hw, cy + s), (cx - s, cy + hd), (cx - hw, cy - s))[e]
        return Vector((x, y, z))

    def normal(e, z):
        k = 2 * splay * (1.0 - min(max((z - zf) / (ztop - zf), 0.0), 1.0)) / (ztop - zf)
        hx, hy = ((0, -1), (1, 0), (0, 1), (-1, 0))[e]
        return Vector((hx, hy, k)).normalized()
    nc = max(2, round((ztop - zf) / course))
    ch = (ztop - zf) / nc
    for k in range(nc):
        za, zb = zf + k * ch, zf + (k + 1) * ch
        for e in range(4):
            n = normal(e, (za + zb) / 2)
            L = half(e, (za + zb) / 2)
            ext_start = (k + e) % 2 == 0
            ext_end = (k + e + 1) % 2 == 1
            edges = [(-1, 0.22 if ext_start else -0.32)]                 # (arris side, metres past it) or a plain s
            s = -L + (0.32 if not ext_start else 0.0) + r_.uniform(1.5, 2.0) * (1 if ext_start else 0.0)
            if not ext_start:
                s = -L + 0.32 + r_.uniform(0.7, 1.3)
            last = L - (0.32 if not ext_end else 0.0)
            stops = []
            while s < last - 0.75:
                stops.append(s)
                s += r_.uniform(0.85, 1.6)
            edges += [(0, x) for x in stops]
            edges.append((1, 0.22 if ext_end else -0.32))

            def at(edge, z):
                kind, val = edge
                if kind == -1:
                    return surf(e, -half(e, z) - val, z)
                if kind == 1:
                    return surf(e, half(e, z) + val, z)
                return surf(e, val, z)
            for a, b in zip(edges, edges[1:]):
                jit = r_.uniform(-0.04, 0.04)
                p = [at(a, za), at(b, za), at(b, zb + jit), at(a, zb + jit)]
                block(p, n, 0.045, r_.uniform(0.06, 0.15), f'stone{r_.randrange(3)}')
    rings = []
    for i in range(13):
        z = zf + (ztop - zf) * i / 12
        rings.append([P3(*surf(e, sv * half(e, z), z)) for e, sv in ((0, -1), (1, -1), (2, -1), (3, -1))])
    bm = gbm('joint')
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    for r0, r1 in zip(vs, vs[1:]):
        for j in range(4):
            bm.faces.new((r0[j], r0[(j + 1) % 4], r1[(j + 1) % 4], r1[j]))
    bm.faces.new(list(reversed(vs[0])))
    top = [(cx - w / 2 - 0.05, cy - d / 2 - 0.05), (cx + w / 2 + 0.05, cy - d / 2 - 0.05), (cx + w / 2 + 0.05, cy + d / 2 + 0.05), (cx - w / 2 - 0.05, cy + d / 2 + 0.05)]
    solid(cap, [P3(x, y, ztop - 0.3) for x, y in top], [P3(x, y, ztop + 0.03) for x, y in top])


def stone_face(x0, y0, x1, y1, zf, zt, splay, top_at, course=0.55, seed=3, skip=None, back=1.3, foot_at=None):
    """A straight retaining wall of granite blocks on the line (x0, y0) -> (x1, y1) (its top's line), its face to the
    right, curving out towards its foot; its top at each point top_at(s) (it falls with the ground near the rim, the
    top course cut to it), the joints dark behind."""
    r_ = random.Random(seed)
    Lw = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / Lw, (y1 - y0) / Lw
    nx, ny = uy, -ux

    def o(z):
        return splay * (1.0 - min(max((z - zf) / (zt - zf), 0.0), 1.0)) ** 2

    def surf(s, z):
        return Vector((x0 + ux * s + nx * o(z), y0 + uy * s + ny * o(z), z))

    def normal(z):
        k = 2 * splay * (1.0 - min(max((z - zf) / (zt - zf), 0.0), 1.0)) / (zt - zf)
        return Vector((nx, ny, k)).normalized()
    nc = max(2, round((zt - zf) / course))
    ch = (zt - zf) / nc
    for k in range(nc):
        za, zb = zf + k * ch, zf + (k + 1) * ch
        s = r_.uniform(-0.6, 0.0)
        while s < Lw:
            s1 = min(Lw, s + r_.uniform(0.85, 1.55))
            if s1 - s > 0.35 and not (skip and skip(s, s1)):
                ta, tb = min(zb, top_at(max(s, 0.0))), min(zb, top_at(s1))
                buried = foot_at is not None and zb < foot_at((s + s1) / 2) - 0.1
                if min(ta, tb) - za > 0.15 and not buried:
                    jit = r_.uniform(-0.03, 0.03)
                    p = [surf(max(s, 0.0), za), surf(s1, za), surf(s1, tb + (jit if tb == zb else 0.0)), surf(max(s, 0.0), ta + (jit if ta == zb else 0.0))]
                    capstone = max(ta, tb) > min(top_at(max(s, 0.0)), top_at(s1)) - 0.6
                    block(p, normal((za + zb) / 2), 0.045, r_.uniform(0.06, 0.14), f'stone{r_.randrange(3)}', 0.8 if capstone else 0.24)
            s = s1
    m = max(2, int(Lw / 0.8))
    for j in range(m):
        sa, sb = Lw * j / m, Lw * (j + 1) / m
        prof = []
        for s in (sa, sb):
            tz = top_at(s) - 0.12
            col = [surf(s, zf + (tz - zf) * i / 6) for i in range(7)]
            col += [Vector((x0 + ux * s - nx * back, y0 + uy * s - ny * back, tz)), Vector((x0 + ux * s - nx * back, y0 + uy * s - ny * back, zf))]
            prof.append([P3(*v) for v in col])
        solid('joint', prof[0], prof[1])


# ------------------------------------------------------------------ the ground: one piece with the base
FOOT = [(-7.6, -17.6, 23.6, 9.6), (-23.4, -9.65, -6.6, 5.65), (-23.4, 7.1, -6.6, 22.9), (2.8, 8.8, 17.2, 22.2), (-9.5, -4.5, 5.5, 19.5),
        (-18.6, -21.4, -7.4, -14.6), (-16.2, -26.0, -9.8, -20.6)]
DOBEI = [(-18.0, -20.0), (-22.4, -20.0), (-22.4, -11.0)]
TREES, PINES = [], []


def near_built(x, y, m):
    if any(x0 - m < x < x1 + m and y0 - m < y < y1 + m for x0, y0, x1, y1 in FOOT):
        return True
    for (ax, ay), (bx, by) in zip(DOBEI, DOBEI[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        if math.hypot(x - ax - t * dx, y - ay - t * dy) < m + 0.6:
            return True
    return False


def place(clusters, spacing, out, seed, rmax=31.6):
    r_ = random.Random(seed)
    for cx, cy, rad, n in clusters:
        got, tries = 0, 0
        while got < n and tries < 400:
            tries += 1
            x, y = cx + r_.uniform(-rad, rad), cy + r_.uniform(-rad, rad)
            if math.hypot(x, y) > rmax or near_built(x, y, 1.6) or abs(y - YT) < 1.5 or y < YM + 1.3:
                continue
            if any(math.hypot(x - px, y - py) < spacing for px, py, *_ in TREES + PINES):
                continue
            out.append((x, y, r_.random()))
            got += 1


place([(-17.8, -24.6, 1.5, 2), (13.0, -25.2, 4.5, 4), (-20.5, -15.5, 2.0, 3), (27.0, 1.0, 2.5, 3), (20.5, 22.0, 3.5, 4), (-26.0, 12.0, 2.5, 3),
       (-3.0, 25.5, 4.0, 4), (-27.5, -3.0, 2.0, 2), (-27.5, -14.0, 2.5, 3), (-29.0, 4.0, 2.0, 2), (-22.0, 23.5, 2.5, 3), (28.0, -9.0, 2.5, 3),
       (29.0, 8.0, 2.0, 2), (26.5, 16.5, 2.0, 2), (-21.5, -22.5, 1.5, 1), (22.0, -21.0, 2.0, 2)], 3.5, TREES, 11)
place([(25.0, -14.0, 1.6, 2), (-27.0, 4.0, 1.8, 2), (11.0, 27.0, 2.5, 2), (-14.0, 26.5, 2.5, 2), (22.5, 12.0, 1.5, 1), (-29.5, -7.0, 1.5, 2),
       (29.5, -2.0, 1.5, 2), (6.0, 29.0, 2.0, 2), (-25.5, 18.0, 1.5, 1)], 3.0, PINES, 12)


def ground_pick(z, nz, x, y):
    xm, ym = x / S, y / S
    if ym < YM + 0.45 and z < 0.25 * S:
        return 3
    if nz < 0.86 or math.hypot(xm, ym) > R_IN + 2.0:
        return 0
    if any(math.hypot(xm - px, ym - py) < 3.4 + 0.6 * math.sin(1.7 * xm + 2.3 * ym) for px, py, *_ in TREES + PINES):
        return 0
    return 2


GRASS = material('hjGrass', '#6c9845', 0.9, vary='#78a44d', vary_scale=1.0 / (3.0 * S), bump=0.15, bump_scale=1.0 / (0.15 * S))
EARTH = material('hjEarth', '#8a7457', 0.95, vary='#7b664b', vary_scale=40.0)
GRAVEL = material('hjGravel', '#d9cfbb', 0.92, vary='#cdc2ac', vary_scale=1.0 / (1.5 * S), bump=0.25, bump_scale=1.0 / (0.06 * S))
MOAT = material('hjMoat', '#3f6d6c', 0.08, vary='#4a7a77', vary_scale=1.0 / (6.0 * S), bump=0.03, bump_scale=1.0 / (1.5 * S), coat=0.6)
land = ground_tile(lambda x, y: Hm(x / S, y / S) * S, [GRASS, EARTH, GRAVEL, MOAT], ground_pick)

# ------------------------------------------------------------------ the stone walls: the moat's bank and the terrace wall
stone_face(-21.5, YM, 21.5, YM, -0.5, ZB + 0.06, 0.7, lambda s: Hm(-21.5 + s, YM + 0.7) + 0.06, seed=4, back=1.0, foot_at=lambda s: 0.0)
stone_face(-29.0, YT, 29.0, YT, -0.4, ZT + 0.06, 1.5, lambda s: Hm(-29.0 + s, YT + 0.7) + 0.06, seed=5,
           skip=lambda s0, s1: -29.0 + s1 > -15.3 and -29.0 + s0 < -10.7, foot_at=lambda s: Hm(-29.0 + s, YT - 1.6))

# ------------------------------------------------------------------ the keeps on their bases, the corridors between them
ishigaki(8.0, -4.0, 24.0, 20.0, ZT + 11.0, 3.6, seed=21)                                  # the great keep (dai-tenshu)
ishigaki(-15.0, -2.0, 12.0, 10.5, ZT + 8.0, 2.4, seed=22)                                 # the west keep
ishigaki(-15.0, 15.0, 12.0, 11.0, ZT + 8.0, 2.4, seed=23)                                 # the Inui keep
ishigaki(10.0, 15.5, 10.0, 9.0, ZT + 8.0, 2.2, seed=24)                                   # the east keep
ishigaki(-6.5, -1.0, 6.0, 6.6, ZT + 8.0, 1.2, seed=25)                                    # under the corridors
ishigaki(-15.0, 6.4, 6.6, 7.0, ZT + 8.0, 1.2, seed=26)
ishigaki(-2.0, 16.0, 14.4, 6.6, ZT + 8.0, 1.2, seed=27)
ishigaki(10.0, 8.5, 6.6, 6.0, ZT + 8.0, 1.2, seed=28)
lbox('joint', frame(0, 0), -9.2, 1.8, 5.2, 13.2, ZT, ZT + 7.6)                           # the inner court's fill

MK = keep(8.0, -4.0, 0.0, ZT + 11.0,
          [(23.0, 19.0, 5.0, 2.4, 7, 6, 1.5, 1.35), (20.4, 16.4, 4.4, 2.3, 6, 5, 1.5, 1.3), (17.4, 13.4, 4.0, 2.2, 5, 4, 1.45, 1.25),
           (14.6, 10.6, 3.8, 2.1, 4, 3, 1.45, 1.25), (12.6, 8.6, 3.6, 0, 3, 2, 1.6, 1.45)],
          (2.0, 5.7, 0.42, 0.88),
          gables={0: [('chidori', 0, 0.0, 5.2, 4.0, 0.3), ('chidori', 2, 0.0, 5.2, 4.0, 0.3), ('chidori', 3, -2.0, 3.6, 3.0, 0.3),
                      ('chidori', 1, 2.0, 3.6, 3.0, 0.3)],
                  1: [('chidori', 0, -4.6, 3.0, 2.7, 0.32), ('chidori', 0, 4.6, 3.0, 2.7, 0.32), ('chidori', 2, -4.6, 3.0, 2.7, 0.32),
                      ('chidori', 2, 4.6, 3.0, 2.7, 0.32), ('chidori', 3, 0.0, 5.0, 3.6, 0.28), ('chidori', 1, 0.0, 5.0, 3.6, 0.28)],
                  2: [('kara', 0, 0.0, 3.4, 1.7, 0.1), ('kara', 2, 0.0, 3.4, 1.7, 0.1), ('chidori', 3, 0.0, 3.0, 2.5, 0.3), ('chidori', 1, 0.0, 3.0, 2.5, 0.3)],
                  3: [('chidori', 0, 0.0, 3.2, 2.6, 0.3), ('chidori', 2, 0.0, 3.2, 2.6, 0.3), ('kara', 3, 0.0, 2.6, 1.4, 0.1), ('kara', 1, 0.0, 2.6, 1.4, 0.1)],
                  4: [('kara', 0, 0.0, 2.8, 1.5, 0.1), ('kara', 2, 0.0, 2.8, 1.5, 0.1)]},
          bays=[(2, 0, 0.0, 5.4), (2, 2, 0.0, 5.4)], ports=(0, 1))
WK = keep(-15.0, -2.0, 0.0, ZT + 8.0,
          [(12.0, 10.5, 4.2, 2.0, 4, 3, 1.4, 1.25), (9.8, 8.3, 3.8, 1.9, 3, 3, 1.4, 1.2), (7.8, 6.3, 3.4, 0, 2, 2, 1.4, 1.2)],
          (1.8, 3.0, 0.42, 0.88),
          gables={0: [('kara', 0, 0.0, 2.8, 1.5, 0.1), ('chidori', 3, 0.0, 3.0, 2.6, 0.3)], 1: [('chidori', 0, 0.0, 2.6, 2.3, 0.3)]},
          skips={0: (1,)})
IK = keep(-15.0, 15.0, math.pi / 2, ZT + 8.0,
          [(11.0, 12.0, 4.3, 2.0, 3, 4, 1.4, 1.25), (8.8, 9.8, 3.8, 1.9, 3, 3, 1.4, 1.2), (6.8, 7.8, 3.4, 0, 2, 2, 1.4, 1.2)],
          (1.8, 2.5, 0.42, 0.9),
          gables={0: [('chidori', 3, 0.0, 3.2, 2.7, 0.3), ('chidori', 2, 0.0, 3.0, 2.6, 0.3)], 1: [('kara', 3, 0.0, 2.4, 1.4, 0.1)]},
          skips={0: (0,)})
EK = keep(10.0, 15.5, 0.0, ZT + 8.0,
          [(10.0, 9.0, 4.0, 1.9, 3, 3, 1.3, 1.2), (8.0, 7.0, 3.6, 1.8, 2, 2, 1.3, 1.15), (6.4, 5.4, 3.2, 0, 2, 2, 1.3, 1.1)],
          (1.7, 2.3, 0.42, 0.9),
          gables={0: [('chidori', 1, 0.0, 2.6, 2.3, 0.3)]}, skips={0: (0, 3)})
for cx, cy, a, L in ((-6.5, -1.0, 0.0, 5.6), (-15.0, 6.4, math.pi / 2, 6.6), (-2.0, 16.0, 0.0, 14.4), (10.0, 8.5, math.pi / 2, 5.6)):
    Lt = L + 0.8
    keep(cx, cy, a, ZT + 8.0, [(Lt, 6.0, 3.6, 1.5, max(1, int(L / 3.2)), 0, 1.35, 1.2), (Lt, 4.8, 3.0, 0, max(1, int(L / 3.2)), 0, 1.3, 1.1)],
         (1.5, Lt / 2 + 0.2, 0.2, 0.62), skips={0: (1, 3), 1: (1, 3)}, shachi=False)

# ------------------------------------------------------------------ the yagura gate on the terrace wall, its stair and its walls
GX, GF, GB = -13.0, -20.8, -15.2
for x0, x1 in ((-18.0, -15.2), (-10.8, -8.0)):
    ishigaki((x0 + x1) / 2, (GF + GB) / 2, x1 - x0, GB - GF, ZT + 0.9, 0.15, course=0.45, seed=int(-x0 * 10))
    tier_walls(frame((x0 + x1) / 2, (GF + GB) / 2), x1 - x0, GB - GF, ZT + 0.8, ZT + 5.2, ZT + 2.4, (1, 1), 0.9, 1.0, ports=None, thick=0.4)
gm = frame(GX, (GF + GB) / 2)
for sx in (-1, 1):                                                                # the posts, lintels and open doors
    for sy in (-1, 1):
        lbox('wood', gm, sx * 2.2 - 0.3, sy * 2.5 - 0.3, sx * 2.2 + 0.3, sy * 2.5 + 0.3, ZT - 0.1, ZT + 4.7)
    lbox('wood', gm, -2.55, sx * 2.5 - 0.32, 2.55, sx * 2.5 + 0.32, ZT + 4.3, ZT + 5.0)
    lbox('wood', gm, sx * 1.98 - 0.09, -2.3, sx * 1.98 + 0.09, -0.05, ZT + 0.02, ZT + 4.25)
    for zz in (0.7, 2.1, 3.5):
        lbox('iron', gm, sx * 1.98 - 0.13, -2.25, sx * 1.98 + 0.13, -0.1, ZT + zz, ZT + zz + 0.12)
lbox('wood', gm, -2.3, -2.8, 2.3, 2.8, ZT + 4.95, ZT + 5.15)
lbox('stone1', gm, -2.2, -3.0, 2.2, 2.8, ZT - 0.2, ZT + 0.04)
keep(GX, -18.0, 0.0, ZT + 5.0, [(11.2, 6.6, 3.4, 0, 4, 2, 1.25, 1.1)], (1.6, 4.6, 0.45, 0.8), shachi=False, ports=(),
     shapes={0: ('rect', 'bell', 'bell', 'rect')})
RISE = (ZT - ZB) / 11
for i in range(1, 12):                                                            # the stone stair up to it
    y0 = YT - (12 - i) * 0.42
    lbox(f'stone{i % 3}', frame(0, 0), -15.2, y0, -10.8, YT + 0.45, ZB - 0.3, ZB + i * RISE + (0.03 if i == 11 else 0.0))
stone_face(-16.0, YT, -16.0, YT - 4.75, ZB - 0.4, ZT + 0.6, 0.0, lambda s: ZT + 0.6 - (ZT - ZB) * s / 4.75, course=0.45, seed=16, back=0.8)
for x0 in (-16.0, -10.8):                                                         # the stair's flanking walls and their coping
    q = [(x0, YT - 4.75), (x0 + 0.8, YT - 4.75), (x0 + 0.8, YT + 0.4), (x0, YT + 0.4)]
    sl = lambda y: ZB + 0.6 + (ZT - ZB) * min(1.0, (y - YT + 4.75) / 4.75)
    if x0 > -12:
        solid('stone1', [P3(x, y, ZB - 0.3) for x, y in q], [P3(x, y, sl(y) - 0.1) for x, y in q])
    c = [(x0 - 0.12, YT - 4.85), (x0 + 0.92, YT - 4.85), (x0 + 0.92, YT + 0.4), (x0 - 0.12, YT + 0.4)]
    solid('stone2', [P3(x, y, sl(y) - 0.14) for x, y in c], [P3(x, y, sl(y) + 0.2) for x, y in c])


def dobei(pts, h=2.4, thick=0.6, seed=7):
    """The white earthen wall: a granite footing, plaster pierced by its triangular, square and round gun ports, and its
    little tiled roof with its ridge."""
    r_ = random.Random(seed)
    shapes = ('tri', 'rect', 'round')
    k = 0
    for j, ((ax, ay), (bx, by)) in enumerate(zip(pts, pts[1:])):
        L = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / L, (by - ay) / L
        ax, ay = ax + ux * (thick / 2 + 0.002 if j else 0.0), ay + uy * (thick / 2 + 0.002 if j else 0.0)
        bx, by = bx + ux * (thick / 2 if j < len(pts) - 2 else 0.0), by + uy * (thick / 2 if j < len(pts) - 2 else 0.0)
        L = math.hypot(bx - ax, by - ay)
        zg = min(Hm(ax, ay), Hm(bx, by))
        nx, ny = uy, -ux
        holes = []
        u = 1.0
        while u < L - 0.8:
            sh = shapes[k % 3]
            holes.append((u, zg + 1.05, 0.5 if sh == 'tri' else 0.42, 0.45 if sh == 'tri' else 0.42, sh))
            u += 1.6
            k += 1
        at = holed('plaster', ax + nx * thick / 2, ay + ny * thick / 2, bx + nx * thick / 2, by + ny * thick / 2, zg + 0.42, zg + h, holes, thick, tunnel='dark')
        for u_, zb_, w_, h_, _ in holes:                                         # the shadowed far side of each port
            abox('dark', at, u_ - w_ / 2 - 0.08, u_ + w_ / 2 + 0.08, zb_ - 0.08, zb_ + h_ + 0.08, -0.09, -0.04)
        s = 0.0
        while s < L:                                                              # the footing
            s1 = min(L, s + r_.uniform(0.8, 1.3))
            a0, a1, hw_ = s + 0.03, s1 - 0.03, thick / 2 + 0.12
            q = [(ax + ux * a0 + nx * hw_, ay + uy * a0 + ny * hw_), (ax + ux * a1 + nx * hw_, ay + uy * a1 + ny * hw_),
                 (ax + ux * a1 - nx * hw_, ay + uy * a1 - ny * hw_), (ax + ux * a0 - nx * hw_, ay + uy * a0 - ny * hw_)]
            solid(f'stone{r_.randrange(3)}', [P3(x, y, zg - 0.3) for x, y in q], [P3(x, y, zg + 0.44) for x, y in q])
            s = s1
        mp = lambda a_, b_: (ax + ux * a_ + nx * b_, ay + uy * a_ + ny * b_)
        dz = 0.01 * j
        e0 = thick / 2 + 0.45
        prof = [(-e0, zg + h - 0.08 + dz), (-e0, zg + h + 0.05 + dz)]
        for i in range(1, 4):
            f = i / 3
            prof += [(-e0 + e0 * f - 0.01, zg + h + 0.05 + 0.5 * f - 0.07 + dz), (-e0 + e0 * f, zg + h + 0.05 + 0.5 * f + dz)]
        prof = prof + [(-y, z) for y, z in reversed(prof[:-1])] + [(e0 - 0.3, zg + h - 0.15 + dz), (-e0 + 0.3, zg + h - 0.15 + dz)]
        solid('tile', [P3(*mp(-0.3, y), z) for y, z in prof], [P3(*mp(L + 0.3, y), z) for y, z in prof])
        lbox('ridge', mp, -0.3, -0.24, L + 0.3, 0.24, zg + h + 0.45 + dz, zg + h + 0.78 + dz)
        sweep('ridge', [P3(*mp(-0.3, 0.0), zg + h + 0.85 + dz), P3(*mp(L + 0.3, 0.0), zg + h + 0.85 + dz)], circ(0.17, 8))
        for a_ in [0.3 + 0.6 * i for i in range(int(L / 0.6))]:
            for sd in (-1, 1):
                sweep('tile', [P3(*mp(a_, sd * 0.25), zg + h + 0.58 + dz), P3(*mp(a_, sd * (e0 - 0.02)), zg + h + 0.06 + dz)], circ(0.11, 6))


dobei(DOBEI)

# ------------------------------------------------------------------ cherry trees in blossom and pines, in groves
blossom_blobs = [[] for _ in BLOSSOM]
pine_blobs = [[] for _ in PINE]
for x, y, rr in TREES:
    z = Hm(x, y)
    lean = (math.cos(rr * 9.0) * 0.6, math.sin(rr * 9.0) * 0.6)
    top = (x + lean[0], y + lean[1], z + 2.3)
    sweep('bark', [P3(x, y, z - 0.3), P3(x + lean[0] * 0.5, y + lean[1] * 0.5, z + 1.2), P3(*top)], circ(1.0, 7), scales=[0.3, 0.26, 0.22])
    crown = []
    for k in range(3):                                                            # its limbs spreading into the crown
        a = 2 * math.pi * (k / 3 + rr)
        tip = (top[0] + 1.5 * math.cos(a), top[1] + 1.5 * math.sin(a), top[2] + 1.4)
        sweep('bark', [P3(*top), P3(*tip)], circ(1.0, 6), scales=[0.17, 0.1])
        crown.append(tip)
    tone = int(rr * 7) % 3
    for k in range(7):
        a = 2 * math.pi * (k / 7 + rr * 1.3)
        o = 1.7 + 0.5 * math.sin(k * 2.1 + rr * 5)
        c = (top[0] + o * math.cos(a), top[1] + o * math.sin(a), top[2] + 1.7 + 0.45 * math.cos(k * 1.7))
        blossom_blobs[(tone + (k % 2)) % 3].append((P3(*c), (1.35 + 0.3 * math.sin(k + rr * 3)) * S, 0.72))
    blossom_blobs[tone].append((P3(top[0], top[1], top[2] + 2.6), 1.8 * S, 0.7))
for x, y, rr in PINES:
    z = Hm(x, y)
    a0 = rr * 6.28
    pts = [(x, y, z - 0.3), (x + 0.5 * math.cos(a0), y + 0.5 * math.sin(a0), z + 2.0), (x + 1.3 * math.cos(a0), y + 1.3 * math.sin(a0), z + 4.0),
           (x + 1.0 * math.cos(a0), y + 1.0 * math.sin(a0), z + 5.6)]
    sweep('bark', [P3(*p) for p in pts], circ(1.0, 7), scales=[0.3, 0.26, 0.2, 0.12])
    for k, (h, off, r) in enumerate(((2.8, 1.6, 1.35), (3.9, 1.3, 1.25), (4.9, 1.1, 1.15), (5.8, 0.4, 1.0))):
        a = a0 + 2.2 * k
        cx, cy = pts[2][0] + off * math.cos(a), pts[2][1] + off * math.sin(a)
        for j in range(3):
            b = a + 2 * math.pi * j / 3
            pine_blobs[(k + j) % 2].append((P3(cx + 0.7 * r * math.cos(b), cy + 0.7 * r * math.sin(b), z + h), r * 0.8 * S, 0.45))
        pine_blobs[k % 2].append((P3(cx, cy, z + h + 0.15), r * S, 0.42))
SHRUB = [material(f'hjShrub{k}', c, 0.85, vary=v, vary_scale=1.0 / (0.5 * S), bump=0.4, bump_scale=1.0 / (0.12 * S))
         for k, (c, v) in enumerate((('#4d7b3b', '#577f40'), ('#5b8a44', '#66934b')))]
shrub_blobs = [[], []]
r_ = random.Random(77)
for _ in range(2600):                                                             # clipped shrubs in drifts on the hill's slopes
    if len(shrub_blobs[0]) + len(shrub_blobs[1]) > 520:
        break
    a = r_.uniform(0.0, 2 * math.pi)
    rr = r_.uniform(29.5, 35.4)
    x, y = rr * math.cos(a), rr * math.sin(a)
    if y < YM + 1.2 or near_built(x, y, 0.8) or abs(y - YT) < 1.2 or math.sin(a * 7.0) + 0.6 * math.sin(a * 17.0 + 1.0) < -0.3:
        continue
    if any(math.hypot(x - px, y - py) < 2.6 for px, py, *_ in TREES + PINES):
        continue
    size = r_.uniform(0.55, 1.05) * (1.0 - 0.35 * max(0.0, rr - 34.0))
    z = Hm(x, y)
    tone = int(2 * (0.5 + 0.5 * math.sin(a * 5.0 + rr)))
    shrub_blobs[min(tone, 1)].append((P3(x, y, z + size * 0.35), size * S, 0.62))
for k, (mat, bl) in enumerate(zip(SHRUB, shrub_blobs)):
    if bl:
        blob_cloud(f'hjShrubs{k}', mat, bl, subdivisions=2)
for k, (mat, bl) in enumerate(zip(BLOSSOM, blossom_blobs)):
    if bl:
        blob_cloud(f'hjSakura{k}', mat, bl, subdivisions=2)
for k, (mat, bl) in enumerate(zip(PINE, pine_blobs)):
    if bl:
        blob_cloud(f'hjPines{k}', mat, bl, subdivisions=2)

# ------------------------------------------------------------------ build, visitors, turn
for (role, smooth), bm in GEO.items():
    finish(f'hj_{role}{"S" if smooth else ""}', bm, ROLES[role], smooth_sides=False, smooth_all=smooth)
SPOTS = [(-6.0, -26.6), (-2.5, -27.3), (1.5, -26.2), (5.5, -27.0), (-12.3, -22.4), (-13.6, -24.4), (-12.8, -19.6), (0.5, -19.4),
         (3.5, -19.8), (12.0, -19.3), (17.5, -19.7), (-20.5, -19.0)]
spots = []
for x, y in SPOTS:
    z = Hm(x, y)
    if -15.2 < x < -10.8 and YT - 4.62 < y < YT:
        z = ZB + (math.floor((y - (YT - 12 * 0.42)) / 0.42)) * RISE
    spots.append((x, y, z + (0.05 if -15.2 < x < -10.8 and YT < y < GB else 0.0)))
K.people(spots, PL.people_scale(1.5), seed=1609)
Rz = Matrix.Rotation(TURN, 4, 'Z')
for ob in bpy.data.objects:
    if ob.type == 'MESH':
        ob.matrix_world = Rz @ ob.matrix_world
render('himeji-castle')
