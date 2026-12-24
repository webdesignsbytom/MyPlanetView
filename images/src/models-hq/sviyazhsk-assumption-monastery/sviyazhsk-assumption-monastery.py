# The Assumption Monastery of Sviyazhsk, Russia, on its island hill in the Volga, in the high-quality look (hq.py,
# parts.py, scenery.py), laid out in metres, every detail built in depth: the white Assumption Cathedral with its
# pilasters, two tiers of windows in deep moulded frames, three zakomary to each side under green sheet caps, the
# seamed four-pitched roof, the apse and the west gallery, the drum with its colonnettes and belt of little arches
# under a stepped cornice, the ribbed silver helmet dome and the gilt Orthodox cross on its ball; the tented belfry of
# St Nicholas, its open octagon of arches with the bells inside, tiers of kokoshniki, the seamed tent with its
# dormers and onion; the Church of St Nicholas with its kokoshniki, drum and ribbed onion; the monks' cells; the white
# wall with pilaster strips and its green coping, the holy gate's moulded arch, kokoshnik and onion; the stair cut into
# the hill down to the beach, with its treads, risers, side walls and railing; the landing stage and a boat with a real
# hull; lime clumps, the sandy shore and people.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P sviyazhsk-assumption-monastery.py -- sviyazhsk-assumption-monastery-1024.png 1024 sviyazhsk-assumption-monastery.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery as sc
import hq
from hq import window_outline

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.04, origin=(0.0, 5.0))                  # the monastery's middle on the tile's middle
S = PL.S
LEVEL = -0.003                                      # the river's surface, tile units above G: level with the turf at the rim
ZW = LEVEL / S                                      # the same in metres
TOP = 9.0                                           # the island hill's top over the shore, metres
WATER_COLOUR = '#4d8aa0'


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def metres(x, y):
    """A tile point (x, y) in the plan's metres."""
    return x / S + PL.ox, y / S + PL.oy


def shore(x):
    """The waterline, its y at x, metres."""
    return -22.0 + 2.0 * math.sin(x / 10.0 + 0.6) + 0.04 * x


def wet(x, y):
    """Whether (x, y) metres lies on the river's side of the waterline."""
    return y - shore(x) < 0.5


def beach_top(x):
    """How far up from the waterline the sand runs, metres."""
    return 3.2 + 0.5 * math.sin(x / 3.0)


def height(x, y):
    """The ground, metres: the island's hill with the monastery on its top, the beach and the river's bed; at the rim
    the land comes down to the turf top and the bed up to just under the water."""
    t = y - shore(x)
    if t > -0.25:
        z = ZW - 0.3 + 1.2 * smooth((t + 0.25) / 1.5) + TOP * smooth((t - 2.0) / 9.0) * smooth((40.0 - math.hypot(x * 0.95, y - 8.0)) / 12.0)
    else:
        z = ZW - 0.3 - 0.5 * smooth((-0.25 - t) / 0.4)
    d = PL.r(x, y)
    if z > 0.0:
        z *= smooth((PL.reach - 1.0 - d) / 8.0)
    if z < ZW - 0.1:
        z = ZW - 0.1 - (ZW - 0.1 - z) * smooth((PL.reach - 0.4 - d) / 3.0)
    return z


# ------------------------------------------------------------------ the layout, metres
CX0, CY0, CX1, CY1 = -10.0, 2.0, 6.0, 18.0          # the cathedral
BX, BY = 9.0, -4.0                                   # the belfry's square
NX0, NY0, NX1, NY1 = BX + 3.0, -8.0, 19.5, 0.0      # the Church of St Nicholas
MX0, MY0, MX1, MY1 = -20.0, 19.5, -5.0, 25.0        # the monks' cells
WX0, WY0, WX1, WY1 = -22.0, -11.0, 21.5, 27.0       # the wall
GX = -2.0                                            # the holy gate in the wall's south side
PX = 13.0                                            # the landing stage
PY0 = shore(PX) + 2.0

# the stair: from the holy gate east along the hill under the wall, down to the beach
S0 = (GX, WY0 - 2.1)
SDX, SDY = 14.0 / math.hypot(14.0, -3.5), -3.5 / math.hypot(14.0, -3.5)
SNX, SNY = -SDY, SDX                                 # its left, uphill
SL = 14.43
RISE = 0.22


def suv(X, Y):
    """(X, Y) metres as (along the stair from its top, to its left)."""
    dx, dy = X - S0[0], Y - S0[1]
    return dx * SDX + dy * SDY, dx * SNX + dy * SNY


def stair_line():
    """The stair's pitch line: the hill's ground along its middle, smoothed and made to fall all the way."""
    us = [SL * k / 60 for k in range(61)]
    zs = [height(S0[0] + SDX * u, S0[1] + SDY * u) for u in us]
    for k in range(1, len(zs)):
        zs[k] = min(zs[k], zs[k - 1])
    sm = [sum(zs[max(0, k - 4):k + 5]) / len(zs[max(0, k - 4):k + 5]) for k in range(len(zs))]
    for k in range(1, len(sm)):
        sm[k] = min(sm[k], sm[k - 1] - 0.005)
    return us, sm


LINE_U, LINE_Z = stair_line()


def line_z(u):
    u = min(SL, max(0.0, u))
    k = min(len(LINE_U) - 2, int(u / SL * (len(LINE_U) - 1)))
    f = (u - LINE_U[k]) / (LINE_U[k + 1] - LINE_U[k])
    return LINE_Z[k] + (LINE_Z[k + 1] - LINE_Z[k]) * f


class River:
    """The Volga before the island: its bed, level water to the base's edge in a flat matte cut, and the sand along
    the waterline as a skin of its own, so its edge is a smooth curve and not the ground's faces."""
    order = 1

    def __init__(self, land_):
        self.land = land_
        self.i_side = land_.mat(material('svWaterSide', sc._shade(WATER_COLOUR, 0.85), 0.75))
        self.i_bed = land_.mat(material('svBed', '#8a8a70', 0.9, vary='#7f7f66', vary_scale=30.0))
        self.sand_mat = material('svBeach', '#d8c9a0', 0.92, vary='#cdbd93', vary_scale=40.0, bump=0.25, bump_scale=420.0)

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        X, Y = metres(x, y)
        if math.hypot(x, y) > sc.RIM_IN:
            return self.i_side if wet(X, Y) else None      # the river's colour down the side only where it meets the rim
        if z < LEVEL + 0.002:
            return self.i_bed
        return None

    def clear(self, x, y, r):
        X, Y = metres(x, y)
        R = r / S
        return min(height(X + i * R, Y + j * R) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))) > ZW + 1.0

    def dress(self):
        self.water()
        self.sand()

    def water(self):
        """The water, level from under the beach to the base's edge, and its section there down to the wood. It runs
        on under the beach, so where it shows its edge is the line where the ground meets it."""
        r_edge, nr, ns = PLINTH_R - 0.005, 200, 640
        bottom = -hq.TURF + 0.002
        mat = material('svWater', WATER_COLOUR, 0.1, vary=sc._shade(WATER_COLOUR, 1.1), vary_scale=7.0, bump=0.04, bump_scale=40.0, coat=0.5)
        cut = sc._water_cut('svWaterCut', WATER_COLOUR, LEVEL, bottom)
        V, F, idx, vid = [], [], [], {}

        def vert(i, j):
            key = (i, j % ns) if i else (0, 0)
            if key not in vid:
                r, a = r_edge * i / nr, 2 * math.pi * key[1] / ns
                vid[key] = len(V)
                V.append((r * math.cos(a), r * math.sin(a), G + LEVEL))
            return vid[key]
        edge = []
        for i in range(nr):
            r = r_edge * (i + 0.5) / nr
            for j in range(ns):
                a = 2 * math.pi * (j + 0.5) / ns
                X, Y = metres(r * math.cos(a), r * math.sin(a))
                t = Y - shore(X)
                if not (t < 0.5 or (t < 2.2 and r < sc.RIM_IN - 0.01)):
                    continue
                F.append((vert(0, 0), vert(1, j), vert(1, j + 1)) if i == 0 else (vert(i, j), vert(i + 1, j), vert(i + 1, j + 1), vert(i, j + 1)))
                idx.append(0)
                if i == nr - 1:
                    edge.append(j)
        for j in edge:
            a0, a1 = 2 * math.pi * j / ns, 2 * math.pi * (j + 1) / ns
            b0 = len(V)
            V += [(r_edge * math.cos(a0), r_edge * math.sin(a0), G + bottom), (r_edge * math.cos(a1), r_edge * math.sin(a1), G + bottom)]
            F.append((vert(nr, j), b0, b0 + 1, vert(nr, j + 1)))
            idx.append(1)
        sc._mesh('svRiver', V, F, [mat, cut], idx, smooth=False)

    def sand(self):
        """The beach: sand laid a hair over the ground from under the water up the bank, clipped to the base's round
        edge."""
        rc = sc.RIM_IN - 0.004
        x0, x1 = PL.ox - PL.reach, PL.ox + PL.reach
        n_x, n_t = int((x1 - x0) / 0.25), 30
        V, F, grid = [], [], {}
        for i in range(n_x + 1):
            X = x0 + (x1 - x0) * i / n_x
            for j in range(n_t + 1):
                tx, ty = PL.xy(X, shore(X) - 0.8 + (beach_top(X) + 0.8) * j / n_t)
                r = math.hypot(tx, ty)
                out = r > rc
                if out:
                    tx, ty = tx * rc / r, ty * rc / r
                grid[i, j] = (len(V), out)
                V.append((tx, ty, G + self.land.z(tx, ty) + 0.002))
        for i in range(n_x):
            for j in range(n_t):
                q = (grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1])
                if sum(o for _, o in q) <= 2:
                    F.append(tuple(v for v, _ in q))
        sc._mesh('svSand', V, F, [self.sand_mat], [0] * len(F), smooth=True)


class StairBed:
    """The stair's bed cut into the hill: level across, falling with the stair's pitch line, blending back to the
    hill's own slope a few metres either side."""
    order = 2

    def shape(self, x, y, z):
        X, Y = metres(x, y)
        u, v = suv(X, Y)
        if u < -4.0 or u > SL + 4.0 or abs(v) > 5.0:
            return z
        zl = line_z(u) * S
        f = max(smooth((abs(v) - 1.7) / 3.0), smooth(-u / 2.5), smooth((u - SL) / 2.5))
        return zl + (z - zl) * f

    def pick(self, z, nzv, x, y):
        return None

    def clear(self, x, y, r):
        X, Y = metres(x, y)
        u, v = suv(X, Y)
        return not (-1.5 < u < SL + 1.5 and abs(v) < 2.6 + r / S)

    def dress(self):
        return None


# ------------------------------------------------------------------ materials
WHITE = cavity(material('svWhite', '#f2efe8', 0.75, vary='#e9e5dc', vary_scale=60, bump=0.08, bump_scale=400), 0.02, 0.5)
TRIM = cavity(material('svTrim', '#e4ddcf', 0.7, vary='#dbd3c4', vary_scale=60), 0.02, 0.5)
ROOF = cavity(material('svRoof', '#3f7a5a', 0.45, vary='#386e51', vary_scale=150), 0.02, 0.5)
SEAM = material('svSeam', '#4f8d6f', 0.4)
SILVER = material('svSilver', '#a7b0b4', 0.35, metallic=0.6)
DARK = material('svDark', '#34373d', 0.9)
PATH = material('svPath', '#cbbf9f', 0.95, vary='#c0b493', vary_scale=40)
STEP = cavity(material('svStep', '#d3cdbf', 0.85, vary='#c4beaf', vary_scale=60), 0.02, 0.6)
TIMBER = cavity(material('svTimber', '#7a5f44', 0.85, vary='#6e5540', vary_scale=60), 0.02, 0.5)
HULL = material('svHull', '#3f5f7a', 0.55)
HULLW = material('svHullW', '#ecebe6', 0.5)
BRONZE = material('svBronze', '#7a5a34', 0.4, metallic=0.7)
IRON = material('svIron', '#3d4044', 0.6, metallic=0.4)

# ------------------------------------------------------------------ the ground: the island hill, the river, the stair's bed
land = Land(base=lambda x, y: height(*metres(x, y)) * S, grass=('#5f9440', '#54873a'), earth='#5c9140', cut='#5a8c3e')      # the steep banks in the grass's own tones
land.add(River(land))
land.add(StairBed())
land.build(rings=420, segs=1260)
K = Kit(PL)
SEAMS = bmesh.new()


def gz(x, y):
    """The ground's height in metres under (x, y) metres."""
    return land.z(*PL.xy(x, y)) / S


def foot(x0, y0, x1, y1):
    """The lowest ground under a building's corners, metres."""
    return min(gz(x, y) for x in (x0, x1) for y in (y0, y1))


def ribbon(name, pts, half, mat, lift=0.05):
    """A path laid on the ground along pts (metres), half metres either side, its edges smooth curves."""
    dense = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 0.3))
        dense += [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n) for k in range(n)]
    dense.append(pts[-1])
    V, F = [], []
    for i, (x, y) in enumerate(dense):
        (ax, ay), (bx, by) = dense[max(0, i - 1)], dense[min(len(dense) - 1, i + 1)]
        L = math.hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / L, (bx - ax) / L
        for s_ in (-1.0, -0.5, 0.0, 0.5, 1.0):
            tx, ty = PL.xy(x + nx * half * s_, y + ny * half * s_)
            V.append((tx, ty, G + land.z(tx, ty) + lift * S))
        if i:
            F += [(5 * (i - 1) + k, 5 * i + k, 5 * i + k + 1, 5 * (i - 1) + k + 1) for k in range(4)]
    sc._mesh(name, V, F, [mat], [0] * len(F), smooth=True)


def seam(p0, p1, w=0.14, h=0.12):
    """A standing seam of the green sheet roofs from p0 to p1 (metres, with z): a small ridge of metal."""
    (x0, y0, z0), (x1, y1, z1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    sx, sy = -(y1 - y0) / L * w / 2, (x1 - x0) / L * w / 2
    a = [SEAMS.verts.new(PL.p(x0 - sx, y0 - sy, z0)), SEAMS.verts.new(PL.p(x0 + sx, y0 + sy, z0)), SEAMS.verts.new(PL.p(x0, y0, z0 + h))]
    b = [SEAMS.verts.new(PL.p(x1 - sx, y1 - sy, z1)), SEAMS.verts.new(PL.p(x1 + sx, y1 + sy, z1)), SEAMS.verts.new(PL.p(x1, y1, z1 + h))]
    add_prism(SEAMS, a, b)


def seamed_hip(x0, y0, x1, y1, z, rise, over=0.45, step=0.75):
    """A hipped sheet roof (parts.py's hip) with its standing seams down every slope, each from the eaves to the
    hip or the ridge."""
    K.hip('roof', x0, y0, x1, y1, z, rise, over=over)
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    cx, cy = (xa + xb) / 2, (ya + yb) / 2
    W, D = xb - xa, yb - ya
    hd = min(W, D) / 2
    r = abs(W - D) / 2
    lift = 0.02
    if W >= D:
        long_axis = [(xa + W * k / int(W / step), 'x') for k in range(1, int(W / step))]
        short_axis = [(ya + D * k / int(D / step), 'y') for k in range(1, int(D / step))]
    else:
        long_axis = [(ya + D * k / int(D / step), 'y') for k in range(1, int(D / step))]
        short_axis = [(xa + W * k / int(W / step), 'x') for k in range(1, int(W / step))]
    for c, ax_ in long_axis:                                  # the long slopes: seams to the ridge, or to the hips at its ends
        e = max(0.0, abs(c - (cx if ax_ == 'x' else cy)) - r)
        reach = hd - e
        if reach <= 0.05:
            continue
        for lo, sgn in (((ya if ax_ == 'x' else xa), 1), ((yb if ax_ == 'x' else xb), -1)):
            p_end = lo + sgn * reach
            if ax_ == 'x':
                seam((c, lo, z + lift), (c, p_end, z + rise * reach / hd + lift))
            else:
                seam((lo, c, z + lift), (p_end, c, z + rise * reach / hd + lift))
    for c, ax_ in short_axis:                                 # the hip ends: seams up to the two hips
        reach = hd - abs(c - (cx if ax_ == 'x' else cy))
        if reach <= 0.05:
            continue
        for lo, sgn in (((ya if ax_ == 'x' else xa), 1), ((yb if ax_ == 'x' else xb), -1)):
            p_end = lo + sgn * reach
            if ax_ == 'x':
                seam((c, lo, z + lift), (c, p_end, z + rise * reach / hd + lift))
            else:
                seam((lo, c, z + lift), (p_end, c, z + rise * reach / hd + lift))


def tent_seams(cx, cy, z0, rb, h, phase, sides=8, per=3):
    """Seams up a tent roof's faces (its corners rb out at phase + 2 pi k / sides), converging on its top."""
    for k in range(sides):
        a0, a1 = phase + 2 * math.pi * k / sides, phase + 2 * math.pi * (k + 1) / sides
        for j in range(1, per + 1):
            f = j / (per + 1)
            bx = cx + rb * ((1 - f) * math.cos(a0) + f * math.cos(a1)) * 1.01
            by = cy + rb * ((1 - f) * math.sin(a0) + f * math.sin(a1)) * 1.01
            seam((bx, by, z0 + 0.02), (cx + (bx - cx) * 0.08, cy + (by - cy) * 0.08, z0 + h * 0.92 + 0.02))


def disc(r, zc, n=20):
    return [(r * math.cos(2 * math.pi * j / n), zc + r * math.sin(2 * math.pi * j / n)) for j in range(n)]


def ring(r_out, r_in, zc, n=24, gap=0.04):
    """An annulus as one C-shaped outline, open by a hair at its foot."""
    a0, a1 = -math.pi / 2 + gap, 1.5 * math.pi - gap
    out = [(r_out * math.cos(a0 + (a1 - a0) * j / n), zc + r_out * math.sin(a0 + (a1 - a0) * j / n)) for j in range(n + 1)]
    inn = [(r_in * math.cos(a0 + (a1 - a0) * j / n), zc + r_in * math.sin(a0 + (a1 - a0) * j / n)) for j in range(n + 1)]
    return out + inn[::-1]


def oculus(x, y, nx, ny, zc, r, face):
    """A round window: dark glass in the wall face `face` metres out, its moulded frame standing well proud of it."""
    K.relief('dark', x, y, nx, ny, face - 0.15, face + 0.03, disc(r, zc))
    K.relief('trim', x, y, nx, ny, face - 0.15, face + 0.3, ring(r + 0.22, r, zc))


def window_deep(x, y, z, w, h, nx, ny, shape='round', t=0.32, depth=0.45, hood=False):
    """A window in a deep reveal: its frame stands `depth` out of the wall round the glass, an outer moulding
    (nalichnik) round that, a sill under it, and over a square-headed one a little pediment hood."""
    K.relief('trim', x, y, nx, ny, -0.2, depth, [(u, z + v) for u, v in Kit.arch_band(w + 2 * t, h + t, w, h, shape)])
    K.relief('trim', x, y, nx, ny, -0.2, depth + 0.1, [(u, z + v) for u, v in Kit.arch_band(w + 2 * t + 0.3, h + t + 0.15, w + 2 * t, h + t, shape)])
    K.relief('trim', x, y, nx, ny, -0.2, depth + 0.16, [(-w / 2 - t - 0.2, z - 0.24), (w / 2 + t + 0.2, z - 0.24), (w / 2 + t + 0.2, z), (-w / 2 - t - 0.2, z)])
    K.opening('dark', x, y, z, w, h, nx, ny, shape, 0.08)
    if hood:
        top = z + h + t + 0.15
        hw = w / 2 + t + 0.35
        K.relief('trim', x, y, nx, ny, -0.2, depth + 0.22, [(-hw, top), (hw, top), (hw, top + 0.18), (-hw, top + 0.18)])
        K.relief('trim', x, y, nx, ny, -0.2, depth + 0.14, [(-hw + 0.1, top + 0.18), (hw - 0.1, top + 0.18), (0.0, top + 0.18 + hw * 0.45)])


def keel(w, z, k=1.35, steps=16):
    """A keel arch's outline, w wide at its foot z: round at the haunches, drawn up to a point at the top."""
    pts = []
    for j in range(steps + 1):
        c = math.cos(math.pi * j / steps)
        peak = max(0.0, 1.0 - abs(c) / 0.45) ** 2
        pts.append((w / 2 * c, z + w / 2 * (math.sin(math.pi * j / steps) + (k - 1.0) * peak)))
    return pts


def kokoshnik(x, y, z, w, nx, ny, d0=-0.3, d1=0.2, k=1.35, window=True):
    """A kokoshnik: a keel-arched gable panel, its moulded archivolt standing out round it, a round window in it."""
    K.relief('white', x, y, nx, ny, d0, d1, keel(w, z, k))
    K.relief('trim', x, y, nx, ny, d0, d1 + 0.18, keel(w + 0.5, z, k) + keel(w, z, k)[::-1])
    if window:
        oculus(x, y, nx, ny, z + w * 0.3, w * 0.13, d1)


def cross(name, x, y, z, k):
    """A gilt Orthodox cross k metres tall on its base: the ball (yabloko) and its neck, the post, the two bars and
    the slanted foot bar."""
    lathe(name + 'Base', M['gold'], [(0.0, 0.0), (0.12 * k * S, 0.0), (0.09 * k * S, 0.05 * k * S), (0.16 * k * S, 0.14 * k * S),
                                     (0.12 * k * S, 0.24 * k * S), (0.05 * k * S, 0.28 * k * S), (0.0, 0.3 * k * S)], PL.p(x, y, z), segs=16, smooth=True)
    z += 0.28 * k
    bar(name + 'Post', M['gold'], PL.p(x, y, z), PL.p(x, y, z + k), 0.07 * k * S)
    bar(name + 'Bar', M['gold'], PL.p(x - 0.3 * k, y, z + 0.68 * k), PL.p(x + 0.3 * k, y, z + 0.68 * k), 0.06 * k * S)
    bar(name + 'Top', M['gold'], PL.p(x - 0.15 * k, y, z + 0.86 * k), PL.p(x + 0.15 * k, y, z + 0.86 * k), 0.05 * k * S)
    bar(name + 'Foot', M['gold'], PL.p(x - 0.2 * k, y, z + 0.3 * k), PL.p(x + 0.2 * k, y, z + 0.4 * k), 0.05 * k * S)


def ribbed(name, mat, prof, x, y, z, ribs, rib_r, segs=40):
    """A dome turned from prof ((r, z) metres), with ribs standing proud down its sides."""
    lathe(name, mat, [(a * S, b * S) for a, b in prof], PL.p(x, y, z), segs=segs, smooth=True)
    for k in range(ribs):
        a = 2 * math.pi * k / ribs
        tube(f'{name}Rib{k}', mat, [PL.p(x + (r_ + rib_r * 0.6) * math.cos(a), y + (r_ + rib_r * 0.6) * math.sin(a), z + z_) for r_, z_ in prof if r_ > 0.02],
             rib_r * S)


def onion(name, x, y, z, r, h, mat, ribs=12):
    """An onion dome on its moulded neck, ribbed, its cross on top."""
    neck = r * 0.55
    lathe(name + 'Neck', TRIM, [(neck * S, 0.0), (neck * S, 0.18 * h * S), ((neck + 0.12) * S, 0.2 * h * S), ((neck + 0.12) * S, 0.26 * h * S)],
          PL.p(x, y, z), segs=24)
    prof = [(r * 0.6, 0.0), (r * 0.95, 0.12 * h), (r, 0.24 * h), (r * 0.82, 0.42 * h), (r * 0.5, 0.6 * h), (r * 0.22, 0.75 * h), (r * 0.08, 0.86 * h),
            (0.0, 0.9 * h)]
    ribbed(name, mat, prof, x, y, z + 0.24 * h, ribs, max(0.05, r * 0.05), segs=32)
    cross(name + 'Cross', x, y, z + 0.24 * h + 0.86 * h, max(1.2, h * 0.7))


def drum(name, x, y, z, r, h, windows, arcs):
    """A drum: its base mouldings, windows in deep frames between colonnettes, a belt of little arches under its
    stepped cornice."""
    lathe(name, WHITE, [(r * S, 0.0), (r * S, h * S)], PL.p(x, y, z), segs=48)
    for k, (dr, z0, z1) in enumerate(((0.25, 0.0, 0.35), (0.12, 0.35, 0.55), (0.18, h - 0.75, h - 0.5), (0.32, h - 0.5, h - 0.25), (0.45, h - 0.25, h))):
        lathe(f'{name}Ring{k}', TRIM, [((r + dr) * S, z0 * S), ((r + dr) * S, z1 * S)], PL.p(x, y, z), segs=48)
    wh = min(1.9, h - 2.2)
    for k in range(windows):
        a = 2 * math.pi * (k + 0.5) / windows
        window_deep(x + r * math.cos(a), y + r * math.sin(a), z + 0.9, 0.62, wh, math.cos(a), math.sin(a), t=0.2, depth=0.3)
        b = 2 * math.pi * k / windows
        cylinder(f'{name}Col{k}', TRIM, 0.12 * S, (h - 1.6) * S, PL.p(x + (r + 0.1) * math.cos(b), y + (r + 0.1) * math.sin(b), z + 0.55), segs=8)
    for k in range(arcs):
        a = 2 * math.pi * (k + 0.5) / arcs
        aw = 2 * math.pi * r / arcs * 0.8
        K.relief('trim', x + (r - 0.02) * math.cos(a), y + (r - 0.02) * math.sin(a), math.cos(a), math.sin(a), -0.1, 0.16,
                 [(u, z + h - 1.2 + v) for u, v in Kit.arch_band(aw, 0.55, aw - 0.18, 0.46, 'round')])


def zakomary(ax, ay, bx, by, z, n, nx, ny):
    """n zakomary, the round-arched gables over a facade's bays: the tympanum, its moulded archivolt, the green
    sheet rolled over its curve and a round window in it."""
    L = math.hypot(bx - ax, by - ay)
    w = L / n - 0.2
    ux, uy = -ny, nx
    for k in range(n):
        f = (k + 0.5) / n
        x, y = ax + (bx - ax) * f, ay + (by - ay) * f
        K.relief('white', x, y, nx, ny, -0.6, 0.0, [(u, z + v) for u, v in window_outline(w, w / 2 + 0.05, 'round')])
        K.relief('trim', x, y, nx, ny, -0.6, 0.28, [(u, z + v) for u, v in Kit.arch_band(w, w / 2 + 0.05, w - 0.6, w / 2 - 0.25, 'round')])
        cap = [PL.p(x + ux * (w / 2 + 0.1) * math.cos(math.pi * j / 24) - nx * 0.3, y + uy * (w / 2 + 0.1) * math.cos(math.pi * j / 24) - ny * 0.3,
                    z + 0.05 + (w / 2 + 0.1) * math.sin(math.pi * j / 24)) for j in range(25)]
        tube(f'svZak{round(ax)}_{round(ay)}_{k}', ROOF, cap, 0.36 * S)
        oculus(x, y, nx, ny, z + 0.05 + w * 0.2, 0.55, 0.0)


def facade_pilasters(outline, z0, z1, n, w, out):
    """Pilasters with capitals along each wall of an outline, n bays a wall; each wall's tops a hair apart from the
    next one's, so the two at a corner never share a face."""
    pts = list(outline)
    for k, ((ax, ay), (bx, by)) in enumerate(zip(pts, pts[1:] + pts[:1])):
        if n[k]:
            K.pilasters(ax, ay, bx, by, n[k], z0, z1 + 0.025 * (k % 2), w=w, out=out, role='trim', capitals=True)


# ------------------------------------------------------------------ the Assumption Cathedral: plinth, pilasters, two tiers of windows, zakomary, roof, drum, dome
CZ = foot(CX0, CY0, CX1, CY1)
CO = [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)]
WT = CZ + 12.6                                                        # the walls' top, under the cornice
K.box('white', CX0, CY0, CX1, CY1, CZ - 1.5, WT)
K.plinth('trim', CO, h=CZ + 0.9, out=0.35)
K.cornice('trim', CO, WT + 0.6, out=0.6, h=1.0)
K.string_course('trim', CO, CZ + 6.4, out=0.25, h=0.3)
facade_pilasters(CO, CZ + 1.1, WT - 0.4, (3, 3, 3, 3), 1.0, 0.38)
for side, ((ax, ay), (bx, by)) in enumerate(zip(CO, CO[1:] + CO[:1])):
    L = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / L, -(bx - ax) / L
    for k in range(3):
        f = (k + 0.5) / 3
        x, y = ax + (bx - ax) * f, ay + (by - ay) * f
        if side == 1 and k == 1:
            continue                                                  # the apse covers the east wall's middle bay
        if side == 0 and k == 1:
            K.portal(x, y, CZ + 0.9, 2.2, 3.6, nx, ny, orders=3, shape='round', frame='trim', inner='white', door='door', step=0.35)
        else:
            window_deep(x, y, CZ + 2.4, 1.05, 2.6, nx, ny)
        window_deep(x, y, CZ + 7.6, 0.95, 2.4, nx, ny)
    zakomary(ax, ay, bx, by, WT + 0.6, 3, nx, ny)
seamed_hip(CX0, CY0, CX1, CY1, WT + 0.65, 4.4, over=0.25, step=0.8)

# the apse on the east: its pilaster strips, windows, mouldings and seamed half-cone roof
AX_, AY_, AR = CX1, (CY0 + CY1) / 2, 4.2
lathe('svApse', WHITE, [(AR * S, 0.0), (AR * S, (WT - 2.2 - (CZ - 1.5)) * S)], PL.p(AX_, AY_, CZ - 1.5), segs=48)
for k, (dr, z0, z1) in enumerate(((0.3, CZ - 1.5, CZ + 0.9), (0.4, WT - 2.4, WT - 2.0), (0.55, WT - 2.0, WT - 1.6))):
    lathe(f'svApseRing{k}', TRIM, [((AR + dr) * S, 0.0), ((AR + dr) * S, (z1 - z0) * S)], PL.p(AX_, AY_, z0), segs=48)
for a_deg in (-60.0, -20.0, 20.0, 60.0):
    a = math.radians(a_deg)
    K.turned_box('trim', AX_ + (AR + 0.1) * math.cos(a), AY_ + (AR + 0.1) * math.sin(a), 0.38, 0.8, CZ + 0.9, WT - 2.4, a)
for a_deg in (-40.0, 0.0, 40.0):
    a = math.radians(a_deg)
    window_deep(AX_ + AR * math.cos(a), AY_ + AR * math.sin(a), CZ + 3.6, 0.9, 2.6, math.cos(a), math.sin(a), t=0.26, depth=0.38)
lathe('svApseRoof', ROOF, [((AR + 0.6) * S, 0.0), (0.0, 2.6 * S)], PL.p(AX_, AY_, WT - 1.59), segs=48)
for k in range(-6, 7):
    a = math.pi * k / 14
    seam((AX_ + (AR + 0.62) * math.cos(a), AY_ + (AR + 0.62) * math.sin(a), WT - 1.58),
         (AX_ + 0.5 * math.cos(a), AY_ + 0.5 * math.sin(a), WT - 1.58 + 2.6 * (1.0 - 0.5 / (AR + 0.6))))

# the gallery on the west: arched openings in deep reveals, pilasters, its door, cornice and seamed roof
GO = [(-16.0, 3.0), (CX0, 3.0), (CX0, 17.0), (-16.0, 17.0)]
K.box('white', -16.0, 3.0, CX0, 17.0, CZ - 1.5, CZ + 6.0)
K.plinth('trim', GO, h=CZ + 0.7, out=0.3)
K.cornice('trim', GO, CZ + 6.5, out=0.45, h=0.7)
for y in (5.6, 10.0, 14.4):
    window_deep(-16.0, y, CZ + 1.4, 1.6, 3.2, -1.0, 0.0, t=0.3, depth=0.42)
facade_pilasters(GO, CZ + 0.9, CZ + 5.8, (0, 0, 0, 3), 0.8, 0.3)
K.portal(-13.0, 3.0, CZ + 0.7, 2.0, 3.2, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='white', door='door', step=0.35)
seamed_hip(-16.0, 3.0, CX0 + 0.4, 17.0, CZ + 6.55, 2.0, over=0.35, step=0.8)

# the drum on its square base, the silver helmet dome with its ribs, the cross on its ball
DX, DY = (CX0 + CX1) / 2, (CY0 + CY1) / 2
DB = WT + 0.65 + 4.4 - 1.2
DO = [(DX - 4.4, DY - 4.4), (DX + 4.4, DY - 4.4), (DX + 4.4, DY + 4.4), (DX - 4.4, DY + 4.4)]
K.box('white', DX - 4.4, DY - 4.4, DX + 4.4, DY + 4.4, DB - 2.5, DB + 1.4)
K.cornice('trim', DO, DB + 1.4, out=0.4, h=0.6)
drum('svDrum', DX, DY, DB + 1.4, 3.6, 6.2, 8, 24)
HELMET = [(4.05, 0.0), (4.5, 1.2), (4.6, 2.4), (4.1, 3.8), (2.8, 5.2), (1.2, 6.4), (0.35, 7.0), (0.0, 7.3)]
ribbed('svDome', SILVER, HELMET, DX, DY, DB + 7.6, 16, 0.12, segs=64)
cross('svDomeCross', DX, DY, DB + 14.85, 3.4)

# ------------------------------------------------------------------ the tented belfry of St Nicholas: square base, open octagon of arches with its bells, kokoshniki, tent
BZ = foot(BX - 3.0, BY - 3.0, BX + 3.0, BY + 3.0)
BO = [(BX - 3.0, BY - 3.0), (BX + 3.0, BY - 3.0), (BX + 3.0, BY + 3.0), (BX - 3.0, BY + 3.0)]
K.box('white', BX - 3.0, BY - 3.0, BX + 3.0, BY + 3.0, BZ - 1.5, BZ + 9.38)
K.plinth('trim', BO, h=BZ + 0.8, out=0.3)
K.cornice('trim', BO, BZ + 9.4, out=0.45, h=0.7)
K.string_course('trim', BO, BZ + 4.6, out=0.22, h=0.28)
facade_pilasters(BO, BZ + 1.0, BZ + 8.7, (1, 0, 1, 1), 0.8, 0.3)
K.portal(BX, BY - 3.0, BZ + 0.8, 1.6, 2.8, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='white', door='door', step=0.3)
window_deep(BX, BY - 3.0, BZ + 5.4, 0.8, 1.9, 0.0, -1.0, t=0.26, depth=0.38)
window_deep(BX - 3.0, BY, BZ + 5.4, 0.8, 1.9, -1.0, 0.0, t=0.26, depth=0.38)
for k in range(4):                                                    # kokoshniki on the square's top, before the octagon
    a = math.pi / 2 * k - math.pi / 2
    kokoshnik(BX + 3.0 * math.cos(a), BY + 3.0 * math.sin(a), BZ + 9.4, 3.0, math.cos(a), math.sin(a))
OZ = BZ + 9.4
OR_ = 3.0                                                             # the octagon's corners' radius
ORI = OR_ - 0.75 / math.cos(math.pi / 8)                              # its inside's, the walls 0.75 thick
FC, HW = OR_ * math.cos(math.pi / 8), OR_ * math.sin(math.pi / 8)     # a face's distance out, its half width
RA = HW - 0.42                                                        # the open arches' radius, between piers 0.42 along each face


def oct_pt(r, k):
    a = math.pi / 8 + math.pi * k / 4
    return BX + r * math.cos(a), BY + r * math.sin(a)


OCT = [oct_pt(OR_, k) for k in range(8)]
OB = OZ + 1.8                                                         # the arcade's floor
SPR = OB + 2.5                                                        # its arches' springing
OTOP = SPR + RA + 0.29 + 0.45
K.solid('white', OCT, OZ - 0.4, OB)
K.band('trim', OCT, OB - 0.3, OB, 0.3)
for k in range(8):
    (cx_, cy_), (nx_, ny_), (px_, py_) = oct_pt(OR_, k), oct_pt(OR_, k + 1), oct_pt(OR_, k - 1)
    (ix_, iy_) = oct_pt(ORI, k)
    e1 = ((nx_ - cx_) / (2 * HW), (ny_ - cy_) / (2 * HW))
    e0 = ((px_ - cx_) / (2 * HW), (py_ - cy_) / (2 * HW))
    K.solid('white', [(cx_ + 0.42 * e0[0], cy_ + 0.42 * e0[1]), (cx_, cy_), (cx_ + 0.42 * e1[0], cy_ + 0.42 * e1[1]),
                      (ix_ + 0.42 * e1[0], iy_ + 0.42 * e1[1]), (ix_, iy_), (ix_ + 0.42 * e0[0], iy_ + 0.42 * e0[1])], OB, OTOP)      # the corner piers
    f = math.pi * (k + 1) / 4
    fx, fy, fnx, fny = BX + FC * math.cos(f), BY + FC * math.sin(f), math.cos(f), math.sin(f)
    arc = [(-RA * math.cos(math.pi * j / 12), SPR + 0.04 + RA * math.sin(math.pi * j / 12)) for j in range(13)]
    K.relief('white', fx, fy, fnx, fny, -0.75, 0.0, [(HW, SPR), (HW, OTOP), (-HW, OTOP), (-HW, SPR), (-RA, SPR)] + arc + [(RA, SPR)])     # the spandrel
    K.relief('trim', fx, fy, fnx, fny, -0.2, 0.16, [(u, SPR + v) for u, v in Kit.arch_band(2 * RA + 0.5, RA + 0.29, 2 * RA, RA + 0.04, 'round')])
    for s_ in (-1, 1):                                                # the imposts on the piers
        K.relief('trim', fx, fy, fnx, fny, -0.2, 0.12, [(s_ * RA, SPR - 0.25), (s_ * (HW + 0.05), SPR - 0.25), (s_ * (HW + 0.05), SPR), (s_ * RA, SPR)])
    K.relief('white', fx, fy, fnx, fny, -0.6, -0.15, [(-RA, OB), (RA, OB), (RA, OB + 0.9), (-RA, OB + 0.9)])      # the low parapet in the arch
bar('svBellBeam', TIMBER, PL.p(BX - 2.3, BY, SPR + 0.35), PL.p(BX + 2.3, BY, SPR + 0.35), 0.25 * S)
for k, (bx_, br) in enumerate(((BX, 0.7), (BX + 1.3, 0.4), (BX - 1.3, 0.42))):     # the bells
    lathe(f'svBell{k}', BRONZE, [(0.0, 0.0), (br * S, 0.0), (br * 0.8 * S, br * 0.35 * S), (br * 0.6 * S, br * 1.1 * S), (0.0, br * 1.25 * S)],
          PL.p(bx_, BY, SPR + 0.25 - br * 1.25), segs=16, smooth=True)
K.solid('white', OCT, OTOP, OTOP + 0.5)
K.band('trim', OCT, OTOP - 0.12, OTOP + 0.22, 0.22)
K.band('trim', OCT, OTOP + 0.22, OTOP + 0.5, 0.42)
TZ, TH_, TR = OTOP + 0.5, 10.5, OR_ - 0.1
for k in range(8):                                                    # a tier of kokoshniki round the tent's foot
    f = math.pi * (k + 1) / 4
    kokoshnik(BX + (FC + 0.15) * math.cos(f), BY + (FC + 0.15) * math.sin(f), TZ, 1.9, math.cos(f), math.sin(f), d0=-0.5, d1=0.1, k=1.45)
tb = K.bm('roof')
add_prism(tb, [tb.verts.new(PL.p(*oct_pt(TR, k), TZ)) for k in range(8)], [tb.verts.new(PL.p(*oct_pt(0.15, k), TZ + TH_)) for k in range(8)])
tent_seams(BX, BY, TZ, TR, TH_, math.pi / 8, sides=8, per=3)
for tier, (dz, dw, faces) in enumerate(((3.0, 0.8, (0, 2, 4, 6)), (6.0, 0.6, (1, 3, 5, 7)))):     # the tent's dormer windows (slukhi), two tiers
    for m in faces:
        f = math.pi * m / 4
        rr = TR * math.cos(math.pi / 8) * (1.0 - dz / TH_)
        fx, fy, fnx, fny = BX + rr * math.cos(f), BY + rr * math.sin(f), math.cos(f), math.sin(f)
        K.relief('white', fx, fy, fnx, fny, -0.7, 0.25, keel(dw, TZ + dz, 1.3))
        K.relief('trim', fx, fy, fnx, fny, -0.7, 0.33, keel(dw + 0.2, TZ + dz, 1.3) + keel(dw, TZ + dz, 1.3)[::-1])
        K.relief('dark', fx, fy, fnx, fny, 0.0, 0.27, keel(dw * 0.5, TZ + dz + 0.08, 1.3))
onion('svTentOnion', BX, BY, TZ + TH_ - 0.3, 0.8, 2.2, ROOF)

# ------------------------------------------------------------------ the Church of St Nicholas: pilasters, kokoshniki, windows, seamed roof, drum and onion
NZ = foot(NX0, NY0, NX1, NY1)
NO = [(NX0, NY0), (NX1, NY0), (NX1, NY1), (NX0, NY1)]
K.box('white', NX0, NY0, NX1, NY1, NZ - 1.5, NZ + 7.4)
K.plinth('trim', NO, h=NZ + 0.8, out=0.3)
K.cornice('trim', NO, NZ + 7.9, out=0.5, h=0.8)
facade_pilasters(NO, NZ + 1.0, NZ + 7.0, (3, 2, 0, 0), 0.8, 0.3)
for k in range(3):
    x = NX0 + (NX1 - NX0) * (k + 0.5) / 3
    window_deep(x, NY0, NZ + 2.6, 0.9, 2.3, 0.0, -1.0, t=0.28, depth=0.4)
    kokoshnik(x, NY0, NZ + 7.9, 2.2, 0.0, -1.0, d0=-0.5, d1=0.1)
for k in range(2):
    window_deep(NX1, NY0 + (NY1 - NY0) * (k + 0.5) / 2, NZ + 2.6, 0.9, 2.3, 1.0, 0.0, t=0.28, depth=0.4)
seamed_hip(NX0, NY0, NX1, NY1, NZ + 7.95, 2.6, over=0.3, step=0.75)
drum('svNicDrum', (NX0 + NX1) / 2, (NY0 + NY1) / 2, NZ + 9.6, 1.35, 3.4, 4, 0)
onion('svNicOnion', (NX0 + NX1) / 2, (NY0 + NY1) / 2, NZ + 13.0, 1.7, 3.4, ROOF)

# ------------------------------------------------------------------ the monks' cells: two storeys of framed windows under hoods, the string course, a seamed gable roof
MZ = foot(MX0, MY0, MX1, MY1)
MO = [(MX0, MY0), (MX1, MY0), (MX1, MY1), (MX0, MY1)]
K.box('white', MX0, MY0, MX1, MY1, MZ - 1.5, MZ + 7.2)
K.plinth('trim', MO, h=MZ + 0.6, out=0.25)
K.string_course('trim', MO, MZ + 3.75, out=0.2, h=0.28)
K.cornice('trim', MO, MZ + 7.6, out=0.45, h=0.7)
for k in range(6):
    x = MX0 + (MX1 - MX0) * (k + 0.5) / 6
    for z in (1.2, 4.6):
        window_deep(x, MY0, MZ + z, 0.9, 1.6, 0.0, -1.0, shape='rect', t=0.22, depth=0.32, hood=True)
RZ_, RR_ = MZ + 7.63, 2.4
K.prism_x('roof', MX0 - 0.4, MX1 + 0.4, [(MY0 - 0.6, RZ_), (MY1 + 0.6, RZ_), ((MY0 + MY1) / 2, RZ_ + RR_)])
for xa, xb in ((MX0 - 0.42, MX0 - 0.3), (MX1 + 0.3, MX1 + 0.42)):     # the gables' bargeboards
    K.prism_x('trim', xa, xb, [(MY0 - 0.2, RZ_ + 0.03), (MY1 + 0.2, RZ_ + 0.03), ((MY0 + MY1) / 2, RZ_ + RR_ - 0.2)])
hd_ = (MY1 - MY0) / 2 + 0.6
for k in range(1, int((MX1 - MX0 + 0.8) / 0.75)):
    x = MX0 - 0.4 + k * 0.75
    for ye, sgn in ((MY0 - 0.6, 1), (MY1 + 0.6, -1)):
        seam((x, ye, RZ_ + 0.02), (x, ye + sgn * hd_, RZ_ + RR_ + 0.02))
for x in (-17.0, -8.0):
    K.chimney(x, (MY0 + MY1) / 2 + 1.0, RZ_ + 1.0, 2.2, w=0.8, role='white', cap='trim')

# ------------------------------------------------------------------ the monastery's wall: pilaster strips, a moulded band under a green sheet coping
COPE = bmesh.new()


def wall_run(ax, ay, bx, by):
    spans = [(ax, ay, bx, by)]
    if ay == by and min(ax, bx) < GX < max(ax, bx):
        spans = [(min(ax, bx), ay, GX - 4.0, by), (GX + 4.0, ay, max(ax, bx), by)]
    for xa, ya, xb, yb in spans:
        length = math.hypot(xb - xa, yb - ya)
        dx, dy = (xb - xa) / length, (yb - ya) / length
        n = max(2, int(length / 1.5))
        za, zb = gz(xa, ya), gz(xb, yb)
        ground = [gz(xa + dx * length * k / n, ya + dy * length * k / n) for k in range(n + 1)]
        lift = max(gr - (za + (zb - za) * k / n) for k, gr in enumerate(ground))
        lo = min(ground) - 1.5
        ta, tb = za + lift + 3.2, zb + lift + 3.2
        K.relief('white', xa, ya, dy, -dx, -0.5, 0.5, [(-0.5, lo), (length + 0.5, lo), (length + 0.5, tb), (-0.5, ta)])
        K.relief('trim', xa, ya, dy, -dx, -0.62, 0.62, [(-0.6, ta - 0.3), (length + 0.6, tb - 0.3), (length + 0.6, tb + 0.02), (-0.6, ta + 0.02)])
        px, py = dy * 0.7, -dx * 0.7
        a = [COPE.verts.new(PL.p(xa - dx * 0.6 - px, ya - dy * 0.6 - py, ta + 0.02)), COPE.verts.new(PL.p(xa - dx * 0.6 + px, ya - dy * 0.6 + py, ta + 0.02)),
             COPE.verts.new(PL.p(xa - dx * 0.6, ya - dy * 0.6, ta + 0.47))]
        b = [COPE.verts.new(PL.p(xb + dx * 0.6 - px, yb + dy * 0.6 - py, tb + 0.02)), COPE.verts.new(PL.p(xb + dx * 0.6 + px, yb + dy * 0.6 + py, tb + 0.02)),
             COPE.verts.new(PL.p(xb + dx * 0.6, yb + dy * 0.6, tb + 0.47))]
        add_prism(COPE, a, b)
        m_ = max(1, int(length / 5.5))
        for k in range(1, m_):                                        # pilaster strips on both faces
            f = k / m_
            zt = ta + (tb - ta) * f
            for s_ in (-1, 1):
                K.relief('trim', xa + dx * length * f + s_ * dy * 0.5, ya + dy * length * f - s_ * dx * 0.5, s_ * dy, -s_ * dx, -0.1, 0.22,
                         [(-0.45, lo), (0.45, lo), (0.45, zt - 0.32), (-0.45, zt - 0.32)])


for a_, b_ in zip([(WX0, WY0), (WX1, WY0), (WX1, WY1), (WX0, WY1)], [(WX1, WY0), (WX1, WY1), (WX0, WY1), (WX0, WY0)]):
    wall_run(*a_, *b_)
finish('svCoping', COPE, ROOF, smooth_sides=False)

# the holy gate: two piers and the arched passage between them, its moulded orders, a kokoshnik, a seamed roof, an onion
GZ = foot(GX - 4.0, WY0 - 1.5, GX + 4.0, WY0 + 1.5)
GA, GS = 1.5, GZ + 2.7                                                # the passage's half width, its springing
for x0, x1 in ((GX - 4.0, GX - GA), (GX + GA, GX + 4.0)):
    K.box('white', x0, WY0 - 1.5, x1, WY0 + 1.5, GZ - 1.5, GS)
arc = [(GX - GA * math.cos(math.pi * j / 16), GS + GA * math.sin(math.pi * j / 16)) for j in range(17)]
K.prism_y('white', WY0 - 1.5, WY0 + 1.5, [(GX + 4.0, GS), (GX + 4.0, GZ + 7.0), (GX - 4.0, GZ + 7.0), (GX - 4.0, GS)] + arc)
GOUT = [(GX - 4.0, WY0 - 1.5), (GX + 4.0, WY0 - 1.5), (GX + 4.0, WY0 + 1.5), (GX - 4.0, WY0 + 1.5)]
K.plinth('trim', GOUT, h=GZ + 0.7, out=0.3)
K.cornice('trim', GOUT, GZ + 7.4, out=0.45, h=0.7)
for w_o, d1 in ((2 * GA + 0.7, 0.25), (2 * GA + 1.4, 0.45)):
    K.relief('trim', GX, WY0 - 1.5, 0.0, -1.0, -0.2, d1, [(u, GZ + v) for u, v in Kit.arch_band(w_o, GS - GZ + w_o / 2, w_o - 0.7, GS - GZ + (w_o - 0.7) / 2,
                                                                                                    'round')])
facade_pilasters(GOUT, GZ + 0.9, GZ + 6.8, (1, 0, 0, 0), 0.8, 0.3)
kokoshnik(GX, WY0 - 1.5, GZ + 7.4, 3.2, 0.0, -1.0, d0=-0.6, d1=0.1)
seamed_hip(GX - 4.0, WY0 - 1.5, GX + 4.0, WY0 + 1.5, GZ + 7.45, 1.8, over=0.35, step=0.7)
onion('svGateOnion', GX, WY0, GZ + 8.9, 1.0, 2.4, ROOF)
ribbon('svGatePath', [(GX, WY0 - 1.6), (GX, CY0 - 0.2)], 1.3, PATH)

# ------------------------------------------------------------------ the stair: treads and risers on its bed, a nosing on each, side walls with copings, an iron railing
TREADS = []
q0 = line_z(0.0) + 0.02
u_prev, k_ = -0.8, 0
u = 0.0
while u < SL:
    u += 0.02
    if line_z(u) < q0 - (k_ + 1) * RISE or u >= SL:
        TREADS.append((u_prev, u, q0 - k_ * RISE))
        u_prev, k_ = u, k_ + 1
SA = math.atan2(SDY, SDX)
for u0, u1, top in TREADS:
    cu = (u0 + u1) / 2
    K.turned_box('step', S0[0] + SDX * cu, S0[1] + SDY * cu, u1 - u0 + 0.03, 2.4, line_z(u1) - 0.6, top, SA)
    K.turned_box('trim', S0[0] + SDX * u1, S0[1] + SDY * u1, 0.14, 2.44, top - 0.06, top + 0.03, SA)          # the nosing


def tread_top(u):
    return next((t for u0, u1, t in TREADS if u0 <= u <= u1), TREADS[-1][2])


def left_clear(u):
    """Whether the stair's uphill side wall at u stands clear of the monastery's wall and the holy gate."""
    x, y = S0[0] + SDX * u + SNX * 1.37, S0[1] + SDY * u + SNY * 1.37
    return y < WY0 - 1.3 and not (GX - 4.5 < x < GX + 4.5 and y > WY0 - 2.1)


for side in (-1.0, 1.0):
    us = [k * 0.25 for k in range(int((SL + 0.4) / 0.25) + 1)]
    if side > 0:
        us = [u for u in us if left_clear(u)]
    ox, oy = S0[0] + SNX * 1.37 * side, S0[1] + SNY * 1.37 * side
    top = [line_z(u) + 0.8 for u in us]
    K.relief('white', ox, oy, -SNX, -SNY, -0.17, 0.17, [(u, t) for u, t in zip(us, top)] + [(u, line_z(u) - 1.6) for u in reversed(us)])
    K.relief('trim', ox, oy, -SNX, -SNY, -0.23, 0.23, [(u, t - 0.02) for u, t in zip(us, top)] + [(u, t + 0.12) for u, t in zip(reversed(us), reversed(top))])
    rail = [PL.p(ox + SDX * u, oy + SDY * u, t + 1.05) for u, t in zip(us, top)]
    tube(f'svRail{side:+.0f}', IRON, rail, 0.05 * S)
    for k in range(0, len(us), 8):
        cylinder(f'svRailPost{side:+.0f}{k}', IRON, 0.05 * S, 0.95 * S, PL.p(ox + SDX * us[k], oy + SDY * us[k], top[k] + 0.1), segs=6)

# ------------------------------------------------------------------ the landing stage: piles, planked deck, a rail; the boat with a real hull
for k in range(4):
    y = PY0 - 2.2 * k
    for x in (PX - 1.3, PX + 1.3):
        cylinder(f'svPile{k}{x:.0f}', TIMBER, 0.16 * S, 2.4 * S, PL.p(x, y, ZW - 1.3), segs=8)
for k in range(int(7.0 / 0.32)):                                      # deck boards across the stage, a gap between each
    y = PY0 + 0.5 - k * 0.32
    K.box('timber', PX - 1.45, y - 0.28, PX + 1.45, y, ZW + 0.9, ZW + 1.1)
K.box('timber', PX - 1.5, PY0 - 6.6, PX + 1.5, PY0 + 0.6, ZW + 0.7, ZW + 0.9)
for x in (PX - 1.4, PX + 1.4):
    for k in range(4):
        K.box('timber', x - 0.06, PY0 - 6.2 + 2.0 * k - 0.06, x + 0.06, PY0 - 6.2 + 2.0 * k + 0.06, ZW + 1.1, ZW + 2.1)
    K.box('timber', x - 0.07, PY0 - 6.3, x + 0.07, PY0 + 0.2, ZW + 2.0, ZW + 2.13)


def hull(name, cx, cy, a, L, B, D, z0):
    """A boat's hull lofted through stations: fine at the bow, round in the bilge, a transom at the stern, its
    sheer rising to the bow; and the rail along its gunwales."""
    ca, sa = math.cos(a), math.sin(a)
    rings = []
    for i in range(13):
        t = i / 12
        beam = B / 2 * (math.sin(math.pi / 2 * min(1.0, t / 0.4)) ** 0.6 if t < 0.7 else 1.0 - 0.25 * ((t - 0.7) / 0.3) ** 2)
        beam = max(beam, 0.05)
        dep = D * (0.6 + 0.4 * min(1.0, t * 3.0))
        sheer = 0.35 * D * max(0.0, 1.0 - t / 0.5) ** 2
        sec = [(-beam, sheer), (-beam * 0.92, -dep * 0.55), (-beam * 0.55, -dep * 0.92), (0.0, -dep), (beam * 0.55, -dep * 0.92), (beam * 0.92, -dep * 0.55),
               (beam, sheer)]
        u = (0.5 - t) * L                                             # from the bow (t = 0) aft
        rings.append([(cx + ca * u - sa * w, cy + sa * u + ca * w, z0 + h) for w, h in sec])
    bm = bmesh.new()
    vs = [[bm.verts.new(PL.p(*p)) for p in r] for r in rings]
    for r0, r1 in zip(vs, vs[1:]):
        for k in range(len(r0) - 1):
            bm.faces.new((r0[k], r0[k + 1], r1[k + 1], r1[k]))
    bm.faces.new(vs[0])
    bm.faces.new(vs[-1])
    bm.faces.new([r[0] for r in vs] + [r[-1] for r in reversed(vs)])
    finish(name, bm, HULL, smooth_sides=False)
    for k, j in ((0, 0), (1, -1)):
        tube(f'{name}Rail{k}', HULLW, [PL.p(r[j][0], r[j][1], r[j][2] + 0.4) for r in rings], 0.05 * S)
    return ca, sa


BXB, BYB, BA = PX - 4.6, PY0 - 4.6, 0.2
ca, sa = hull('svBoatHull', BXB, BYB, BA, 6.8, 2.4, 1.1, ZW + 0.55)
K.turned_box('hullW', BXB - ca * 0.6, BYB - sa * 0.6, 2.6, 1.7, ZW + 0.5, ZW + 2.0, BA)                 # the cabin
K.turned_box('roof', BXB - ca * 0.6, BYB - sa * 0.6, 2.9, 2.0, ZW + 2.0, ZW + 2.15, BA)
for o in (-0.7, 0.0, 0.7):
    for s_ in (-1, 1):
        K.opening('dark', BXB - ca * (0.6 + o) - s_ * sa * 0.85, BYB - sa * (0.6 + o) + s_ * ca * 0.85, ZW + 1.25, 0.45, 0.45, -s_ * sa, s_ * ca, 'rect', 0.08)

K.build({'white': WHITE, 'trim': TRIM, 'roof': ROOF, 'dark': DARK, 'door': M['door'], 'step': STEP, 'timber': TIMBER, 'hullW': HULLW}, 'sv')
finish('svSeams', SEAMS, SEAM, smooth_sides=False)

# ------------------------------------------------------------------ lime clumps on the slopes and in the grounds, a few soft tufts of grass
BUILT = [(-17.0, 1.0, 11.0, 19.0), (5.5, -8.5, 20.0, 0.5), (MX0 - 0.5, MY0 - 0.5, MX1 + 0.5, MY1 + 0.5), (GX - 4.5, WY0 - 2.0, GX + 4.5, CY0),
         (PX - 8.5, PY0 - 8.5, PX + 2.0, PY0 + 1.0)]


def outside(x, y, bx0, by0, bx1, by1):
    X, Y = metres(x, y)
    return max(bx0 - X, X - bx1, by0 - Y, Y - by1) * S


def open_ground(x, y):
    """Above 0 on dry open ground, clear of the buildings, the wall, the stair and the landing stage."""
    X, Y = metres(x, y)
    u, v = suv(X, Y)
    stair = abs(v) - 3.0 if -2.0 < u < SL + 2.0 else 9.0
    return min([(PL.reach * S - 0.01 - math.hypot(x, y)) / 0.02, (Y - shore(X) - 4.0) * S / 0.02, (abs(outside(x, y, WX0, WY0, WX1, WY1)) - 1.2 * S) / 0.02,
                stair * S / 0.02] + [outside(x, y, *b) / 0.02 for b in BUILT])


def slopes(x, y):
    return min(open_ground(x, y), outside(x, y, WX0 - 2.0, WY0 - 2.0, WX1 + 2.0, WY1 + 2.0) / 0.02)


def clump(cx, cy, r, area):
    return lambda x, y: min(1.0 - math.hypot(metres(x, y)[0] - cx, metres(x, y)[1] - cy) / r, area(x, y))


for k, (cx, cy, r) in enumerate(((-28.0, 4.0, 6.0), (-25.0, 22.0, 6.0), (27.0, 3.0, 6.0), (26.0, 20.0, 6.0), (-6.0, 34.0, 6.0), (12.0, 33.0, 5.5),
                                 (-24.0, -13.5, 5.0), (-14.0, -17.5, 4.0), (24.0, -13.0, 4.5),
                                 (-30.0, -5.0, 5.0), (31.0, -4.0, 5.0), (-32.0, 13.0, 4.5), (31.5, 12.0, 4.5))):
    wood(land, clump(cx, cy, r, slopes), kind='broadleaf', size=0.065, density=3.0, cap=12, gaps=0.02, edge=0.02, seed=80 + k,
         colours=('#4a7634', '#55803a', '#5e8a3e'))
for k, (cx, cy, r) in enumerate(((-18.5, -5.0, 3.0), (17.0, 12.0, 4.0), (13.0, 21.5, 3.5))):
    wood(land, clump(cx, cy, r, open_ground), kind='broadleaf', size=0.055, density=2.6, cap=5, gaps=0.02, edge=0.02, seed=95 + k,
         colours=('#4a7634', '#55803a', '#3f6b2e'))
grass_drifts(land, slopes, size=0.022, cap=260, seed=61, density=1.2, colours=('#5a8c3e', '#669646', '#4f8136'))

# ------------------------------------------------------------------ people in the grounds, at the gate, on the stair, the beach and the landing stage
SPOTS = [(-4.0, -5.0), (0.5, -2.0), (-8.0, -1.0), (12.0, 4.0), (-14.0, 21.0), (4.0, 22.0), (GX - 0.6, WY0 - 2.3)]
SPOTS = [(x, y, gz(x, y) + 0.12) for x, y in SPOTS]
for u_ in (6.0, 10.5):
    SPOTS.append((S0[0] + SDX * u_ - SNX * 0.4, S0[1] + SDY * u_ - SNY * 0.4, tread_top(u_) + 0.02))
SPOTS += [(10.0, shore(10.0) + 1.6, gz(10.0, shore(10.0) + 1.6) + 0.12), (PX, PY0 - 3.0, ZW + 1.1)]
K2 = Kit(PL)
K2.people(SPOTS, PL.people_scale(1.5), seed=1551)
K2.build({}, 'svP')
R_TURN = Matrix.Rotation(math.radians(-24.0), 4, 'Z')   # the cathedral's front and the holy gate to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('sviyazhsk-assumption-monastery')
