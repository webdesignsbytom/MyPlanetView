# Ohrid in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and drawn close: the Church of
# Saint John at Kaneo on its limestone headland over Lake Ohrid. The church is a cross-in-square, every wall a real skin
# of stone pierced by its openings: the lower walls of rough stone on a moulded plinth, then courses of cloisonne
# stone banded with brick courses standing proud, the brick cornices and toothed (sawtooth) friezes under the eaves;
# windows set deep in stepped niches under arches of brick voussoirs, the glass far back in the reveal, two-light
# windows with their colonnette; the higher cross arms with their gables and gable windows, the lower corner bays
# under hipped roofs, the three-sided apse towards the lake with its windows and band of blind niches, colonnettes on
# its corners, the narthex with its arched doorway and door; over the crossing the octagonal drum with a window
# in a niche on each face, colonnettes at its corners, a sawtooth frieze and a gable on every face, its folded roof
# rising from the eight gables to the iron cross. Every roof is laid in courses of curved tiles, each course standing
# proud of the one above, the cover tiles running down the slopes, ridge tiles along the ridges and hips.
# The headland is real layered limestone (scenery's cliff): its beds standing out as ledges, gullies cut back, scree
# and fallen blocks at its foot in the water, scrub clinging to the ledges; it rises inside the rim and lies back into
# a slope at either end. On the shore below, Kaneo's fishermen's houses in the Ohrid manner: stone ground floors,
# white upper storeys overhanging on dark timber joists and struts, timber bands and corner posts, windows set back
# with their frames and bars, hipped roofs of coursed tiles over deep eaves on rafter ends, chimneys; their pebble
# beach, the wooden jetty on its piles with boats moored, the stepped path up to the church. Behind, a stretch of
# Samuel's Fortress on the hill with its towers and merlons. Umbrella pines and cypresses in grouped crowns. The lake
# deep and clear blue-green, paler over the shallows, matte and level with the base's top at the rim.
# The ground is one piece with the base (ground_tile); the scene is turned on the tile at the end.
# Run: blender -b --factory-startup -P ohrid.py -- ohrid-1024.png 1024 ohrid.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery
import numpy as np

setup(base=False)
S = 0.062
PL = Plan(S)
RCH = PL.reach
rng = random.Random(1295)
TURN = math.radians(-32.0)            # the layout's u runs to the picture's right, v into it


def nz(x, y, s):
    return scenery._nz(x, y, s)


# ------------------------------------------------------------------ the lie of the land (metres: u to the right, v back)
SHORE = [(-30.0, 5.5), (-21.0, 1.6), (-15.0, -1.8), (-9.0, -4.6), (-4.0, -6.6), (2.0, -9.0), (9.0, -11.2), (16.0, -13.6), (30.0, -17.0)]
SU = np.array([p[0] for p in SHORE])
SV = np.array([p[1] for p in SHORE])
CLIFF = [(-9.8, 0.9), (-6.5, -0.6), (-3.5, -2.0), (3.0, -4.6), (10.0, -7.2), (17.0, -9.6), (21.0, -10.4)]
CLIFF_H = 7.6                          # metres
CH_U, CH_V = 2.6, 6.8                  # the church's middle
CH_A = math.radians(-140.0)            # its axis, the apse's way (towards the lake)
KNOLL = (-11.0, 12.0)                  # the hill the fortress stands on


def inland(u, v):
    """How far a point lies inland of the water's edge (metres, below 0 in the lake)."""
    return v - float(np.interp(u, SU, SV)) + 0.5 * nz(u * 0.22, v * 0.22, 2.2)


def village_w(u):
    return sst(-24.0, -20.5, u) * (1.0 - sst(-10.0, -7.0, u))


def high_m(u, v):
    """The height the high ground behind the village and the fortress's knoll should reach (metres)."""
    s = inland(u, v)
    t1 = 8.2 * sst(9.0, 16.5, s) * (1.0 - sst(-4.0, 1.0, u))
    d = math.hypot((u - KNOLL[0]) / 7.5, (v - KNOLL[1]) / 5.0)
    t2 = 9.6 * (1.0 - sst(0.55, 1.35, d))
    t = max(t1, t2) + 0.35 * nz(u * 0.15, v * 0.15, 4.1) * sst(9.0, 12.0, s)
    return t * (1.0 - sst(RCH - 7.5, RCH - 1.8, math.hypot(u, v)))


def smax0(a, k=0.6):
    return 0.5 * (a + math.sqrt(a * a + k * k)) - 0.5 * k


def base_m(u, v):
    s = inland(u, v)
    if s <= 0.0:
        return 0.0
    h = 0.4 * sst(0.0, 2.4, s)                                         # the pebble beach out of the water
    h += 0.55 * sst(2.2, 4.2, s) * village_w(u)                        # the village's terrace
    add = CL.shape(u * S, v * S, 0.0) / S                              # what the cliff's plateau gives already
    h += smax0(high_m(u, v) - h - add)
    return h * (1.0 - sst(RCH - 6.0, RCH - 1.0, math.hypot(u, v)))


def to_church(u, v):
    """A layout point in the church's own frame (x towards the apse, y across)."""
    du, dv = u - CH_U, v - CH_V
    c, s_ = math.cos(CH_A), math.sin(CH_A)
    return du * c + dv * s_, -du * s_ + dv * c


def from_church(x, y):
    c, s_ = math.cos(CH_A), math.sin(CH_A)
    return CH_U + x * c - y * s_, CH_V + x * s_ + y * c


def church_d(u, v):
    """How far a point lies outside the church's walls (metres)."""
    x, y = to_church(u, v)
    def rd(x0, y0, x1, y1):
        return math.hypot(max(x0 - x, 0.0, x - x1), max(y0 - y, 0.0, y - y1))
    return min(rd(-5.0, -5.0, 5.0, 5.0), rd(-8.3, -4.2, -5.0, 4.2), rd(5.0, -2.2, 6.9, 2.2))


PATH = [(-10.9, -0.2), (-10.4, 2.0), (-9.4, 4.1), (-7.6, 6.0), (-5.2, 7.5), (-2.4, 8.7), (0.2, 9.4)]


def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def path_d(u, v):
    return min(seg_d(u, v, *a, *b) for a, b in zip(PATH, PATH[1:]))


class Site:
    """The lake (the ground's own level surface, coloured by the depth under it), the beach, the church's apron of
    flags, the village lane and the path up to the church."""
    order = 1

    def __init__(self, land_):
        def water(name, c, vary, scale):
            m = material(name, c, 0.55, vary=vary, vary_scale=1.0 / (scale * S), bump=0.03, bump_scale=1.0 / (0.7 * S))
            m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.22
            return land_.mat(m)
        self.deep = water('ohLakeDeep', '#1f6b7c', '#236f82', 9.0)
        self.mid = water('ohLakeMid', '#2b8287', '#2f888c', 6.0)
        self.shal = water('ohLakeShallow', '#4c9e8f', '#5aa797', 2.5)
        self.edge = water('ohLakeEdge', '#6aae98', '#78b6a1', 1.5)
        self.beach = land_.mat(material('ohPebbles', '#cdc3ad', 0.9, vary='#bdb29b', vary_scale=1.0 / (0.5 * S), bump=0.6, bump_scale=1.0 / (0.06 * S)))
        self.flags = land_.mat(cavity(ashlar('ohFlags', '#c9bfa9', '#9c9382', '#bdb39c', 0.9, 0.7, S), 0.01, 0.6))
        self.path = land_.mat(material('ohPath', '#c4b291', 0.9, vary='#b3a07f', vary_scale=1.0 / (0.8 * S), bump=0.4, bump_scale=1.0 / (0.08 * S)))
        self.cobble = land_.mat(cavity(rubble('ohCobbles', '#bdb39f', '#857b6b', 0.35, 0.3, S, vary='#a99f8b', joint=0.1), 0.01, 0.6))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        u, v = x / S, y / S
        s = inland(u, v)
        zm = z / S
        if s < 0.0 and zm < 0.05:
            d = -s + 0.6 * nz(u * 0.3, v * 0.3, 7.7)
            return self.edge if d < 0.7 else self.shal if d < 2.2 else self.mid if d < 5.5 else self.deep
        if math.hypot(x, y) > scenery.RIM_IN:
            return None
        if s < 2.4 + 0.5 * nz(u * 0.4, 1.0, 3.3) and zm < 0.7:
            return self.beach
        if village_w(u) > 0.5 and 2.4 < s < 4.4 and zm < 1.2:
            return self.cobble
        if path_d(u, v) < 0.8:
            return self.path
        if church_d(u, v) < 0.8 and nzv > 0.7:
            return self.flags
        return None

    def clear(self, x, y, r):
        return True

    def dress(self):
        """Nothing to lay: the water, the beach and the flags are their colours."""


land = Land(base=lambda x, y: base_m(x / S, y / S) * S, grass=('#6f8c43', '#7b984b'), earth='#86855a', cut='#7a7650')
CL = cliff(land, [(u * S, v * S) for u, v in CLIFF], height=CLIFF_H * S, seed=1295,
           colours=('#b2aa99', '#a29a8a', '#bcb3a1', '#958d7f'), talus='#a8a08f', fade=0.22, back=None)
SITE = land.add(Site(land))
land.build(rings=330, segs=1000)


def gz(u, v):
    """The finished ground's height in metres."""
    return land.z(u * S, v * S) / S


# ------------------------------------------------------------------ helpers for walls pierced by real openings
def qd(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def simplify(pts):
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) > 1e-5 or abs(p[1] - out[-1][1]) > 1e-5:
            out.append(p)
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) < 1e-5 and abs(out[0][1] - out[-1][1]) < 1e-5:
        out.pop()
    k = 0
    while len(out) > 3 and k < len(out):
        a, b, c = out[k - 1], out[k], out[(k + 1) % len(out)]
        cr = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        dt = (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1])
        if abs(cr) < 1e-7 and dt > 0:
            out.pop(k)
        else:
            k += 1
    return out


def parea(pts):
    return 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))


def head_z(uc, w, h1, shape, u):
    if shape == 'round':
        r = w / 2
        return h1 + math.sqrt(max(0.0, r * r - (u - uc) ** 2))
    return h1


def top_of(o):
    uc, w, h0, h1, shape = o
    return h1 + (w / 2 if shape == 'round' else 0.0)


def runs(K, role, x0, y0, nx, ny, d0, d1, ua, ub, lower, upper, step, brk=()):
    """Pieces of a layer between lower(u) and upper(u) from ua to ub, split where they close."""
    if ub - ua < 1e-4:
        return
    n = max(1, int(math.ceil((ub - ua) / step)))
    us = sorted(set([ua + (ub - ua) * i / n for i in range(n + 1)] + [b for b in brk if ua < b < ub]))
    run, prev = [], None

    def flush():
        if len(run) >= 2:
            poly = simplify([(u, lo) for u, lo, hi in run] + [(u, hi) for u, lo, hi in reversed(run)])
            if len(poly) >= 3 and abs(parea(poly)) > 2e-4:
                K.relief(role, x0, y0, nx, ny, d0, d1, poly)
        run.clear()
    for u in us:
        lo, hi = lower(u), upper(u)
        g = hi - lo
        if prev is not None:
            pu, plo, phi = prev
            pg = phi - plo
            if (pg > 1e-6) != (g > 1e-6):
                t = pg / (pg - g) if abs(pg - g) > 1e-9 else 0.5
                uu, zz = pu + (u - pu) * t, plo + (lo - plo) * t
                run.append((uu, zz, zz))
                if pg > 1e-6:
                    flush()
        if g > 1e-6:
            run.append((u, lo, hi))
        prev = (u, lo, hi)
    flush()


def pierce(K, role, x0, y0, nx, ny, d0, d1, ua, ub, z0, z1, outs, topf, brk):
    """A band of wall from ua to ub along a face, z0 to z1 (under the face's top line), d0 to d1 out from its face,
    with the openings `outs` ((uc, w, h0, h1, shape)) cut right through it."""
    act = []
    for o in outs:
        uc, w, h0, h1, shape = o
        a, b = uc - w / 2, uc + w / 2
        if top_of(o) <= z0 or h0 >= z1 or b <= ua or a >= ub:
            continue
        act.append((a, b, uc, w, h0, h1, shape))
    up = lambda u: min(z1, topf(u))
    cuts = sorted(set([ua, ub] + [min(ub, max(ua, o[0])) for o in act] + [min(ub, max(ua, o[1])) for o in act]))
    for ca, cb in zip(cuts, cuts[1:]):
        if cb - ca < 1e-5:
            continue
        mid = (ca + cb) / 2
        cov = sorted([o for o in act if o[0] <= mid <= o[1]], key=lambda o: o[4])
        fine = 0.03 if any(o[6] == 'round' for o in cov) else 0.12
        lo = lambda u: z0
        for a, b, uc, w, h0, h1, shape in cov:
            runs(K, role, x0, y0, nx, ny, d0, d1, ca, cb, lo, lambda u, h0=h0: min(up(u), h0), fine, brk)
            lo = lambda u, uc=uc, w=w, h1=h1, shape=shape: max(z0, head_z(uc, w, h1, shape, u))
        runs(K, role, x0, y0, nx, ny, d0, d1, ca, cb, lo, up, fine, brk)


def ext_of(kind, proud):
    if isinstance(kind, tuple):                                              # a mitre at a corner turning kind[1] degrees
        return proud * math.tan(math.radians(kind[1]) / 2)
    if kind == 'A':
        return proud + 0.004
    if kind == 'B':
        return proud - 0.004
    return kind


FACES = [0]


def face_wall(K, x0, y0, x1, y1, layers, ops=(), t_out=0.2, t_in=0.45, top=None, brk=(), ends=('B', 'A'), lining='brick'):
    """A wall's face from (x0, y0) to (x1, y1), its outward normal to the right: a skin of layers (z0, z1, role,
    proud) t_out deep, each standing `proud` out of the face, pierced right through by the niches; behind it a lining
    down to t_in pierced by the windows themselves, so the glass shows far back. ops: dicts with 'niche' (one
    outline: uc, w, h0, h1, shape) and 'holes' (outlines). ends: 'A' (runs past the corner), 'B' (stops short of it)
    or a number of metres to run on (below 0 to stop short)."""
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / L, -(x1 - x0) / L
    topf = top or (lambda u: 1e9)
    FACES[0] += 1
    zo = 0.0016 * (FACES[0] % 5)                                           # neighbouring faces' courses a hair apart, never sharing a plane
    niches, holes = [], []
    for op in ops:
        if op.get('niche'):
            niches.append(op['niche'])
        for hl in op.get('holes', ()):
            holes.append(hl)
            if not op.get('niche'):
                niches.append(hl)
    for z0, z1, role, proud in layers:
        pierce(K, role, x0, y0, nx, ny, -t_out, proud, -ext_of(ends[0], proud), L + ext_of(ends[1], proud), z0 + zo, z1 + zo, niches, topf, brk)
    if lining:
        zlo, zhi = min(l[0] for l in layers), max(l[1] for l in layers)
        pierce(K, lining, x0, y0, nx, ny, -t_in, -t_out + 0.01, min(t_in, L / 2), max(L - t_in, L / 2), zlo, zhi, holes, topf, brk)
    return L, nx, ny


def teeth(K, role, x0, y0, nx, ny, ua, ub, z0, z1, w=0.24, out=0.12):
    """A toothed frieze: bricks set corner-out in a row along a face."""
    n = max(1, int((ub - ua) / w))
    tx, ty = -ny, nx
    for k in range(n):
        u = ua + (ub - ua) * (k + 0.5) / n
        hw = (ub - ua) / n / 2 * 0.96
        pts = [(x0 + tx * (u - hw) - nx * 0.06, y0 + ty * (u - hw) - ny * 0.06), (x0 + tx * (u + hw) - nx * 0.06, y0 + ty * (u + hw) - ny * 0.06),
               (x0 + tx * u + nx * out, y0 + ty * u + ny * out)]
        K.solid(role, pts, z0, z1)


def arch_ring(K, x0, y0, nx, ny, uc, h1, r0, r1, d0, d1, n=9, roles=('brick', 'brickD')):
    """An arch of voussoirs round a semicircular head: n wedges alternating in the roles given."""
    for k in range(n):
        a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
        poly = []
        for a in (a0, (a0 + a1) / 2, a1):
            poly.append((uc + r1 * math.cos(a), h1 + r1 * math.sin(a)))
        for a in (a1, a0):
            poly.append((uc + r0 * math.cos(a), h1 + r0 * math.sin(a)))
        K.relief(roles[k % len(roles)], x0, y0, nx, ny, d0, d1, poly)


def colonnette(K, x, y, z0, z1, r, shaft='brick', ring='trim', rings=()):
    """A colonnette standing on a corner: an eight-sided shaft, with base and capital rings at the heights given."""
    def oct_(rr):
        return [(x + rr * math.cos(math.pi / 8 + k * math.pi / 4), y + rr * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    K.solid(shaft, oct_(r), z0, z1)
    for za, zb in rings:
        K.solid(ring, oct_(r * 1.4), za, zb)


def window_fill(K, x0, y0, nx, ny, op, t_out, t_in, glass='glass', sill='trim'):
    """Glass far back in each hole, a stone sill in it, a colonnette between two lights, the voussoirs round the
    niche's head and a brick hood over them."""
    for uc, w, h0, h1, shape in (() if op.get('door') else op.get('holes', ())):
        g = [(uc - w / 2 - 0.03, h0 - 0.03), (uc + w / 2 + 0.03, h0 - 0.03)]
        if shape == 'round':
            g += [(uc + (w / 2 + 0.03) * math.cos(a), h1 + (w / 2 + 0.03) * math.sin(a)) for a in [math.pi * k / 10 for k in range(11)]]
        else:
            g += [(uc + w / 2 + 0.03, h1 + 0.03), (uc - w / 2 - 0.03, h1 + 0.03)]
        K.relief(glass, x0, y0, nx, ny, -t_in - 0.03, -t_in + 0.03, g)
        if sill:
            K.relief(sill, x0, y0, nx, ny, -t_in - 0.02, -t_out + 0.04, qd(uc - w / 2 - 0.02, h0 - 0.1, uc + w / 2 + 0.02, h0 + 0.02))
    nic = op.get('niche')
    if nic and nic[4] == 'round' and op.get('arch', True):
        uc, w, h0, h1, shape = nic
        arch_ring(K, x0, y0, nx, ny, uc, h1, w / 2, w / 2 + op.get('ring', 0.26), -0.05, 0.07, n=op.get('vous', 9))
        r = w / 2 + op.get('ring', 0.26)
        arch_ring(K, x0, y0, nx, ny, uc, h1, r - 0.01, r + 0.09, -0.05, 0.13, n=12, roles=('brick',))
        for s_ in (-1, 1):                                                 # the hood's ends, little imposts
            u = uc + s_ * (w / 2 + 0.13)
            K.relief('brick', x0, y0, nx, ny, -0.05, 0.12, qd(u - 0.17, h1 - 0.12, u + 0.17, h1 + 0.02))


# ------------------------------------------------------------------ roofs in coursed tiles
def tiled(K, role, roll_role, pts, course=0.34, lip=0.05, thick=0.16, gap=0.42, roll_r=0.075, rolls=True):
    """A roof facet (a convex planar polygon of (x, y, z) points in metres, its eaves included) laid in courses of
    tiles, each course's lower edge standing proud of the one above, the cover tiles running down the fall line."""
    P = [Vector(p) for p in pts]
    n = Vector((0.0, 0.0, 0.0))
    for i in range(len(P)):                                                # Newell's normal
        a, b = P[i], P[(i + 1) % len(P)]
        n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
    n.normalize()
    if n.z < 0:
        n = -n
    e1 = Vector((0.0, 0.0, 1.0)).cross(n)
    if e1.length < 1e-6:
        e1 = Vector((1.0, 0.0, 0.0))
    e1.normalize()
    e2 = n.cross(e1)
    if e2.z < 0:
        e2 = -e2
    o = P[0]
    Q = [((p - o).dot(e1), (p - o).dot(e2)) for p in P]

    def clip(poly, keep):
        out = []
        for i in range(len(poly)):
            a, b = poly[i - 1], poly[i]
            ka, kb = keep(a), keep(b)
            if kb >= 0:
                if ka < 0:
                    t = ka / (ka - kb)
                    out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
                out.append(b)
            elif ka >= 0:
                t = ka / (ka - kb)
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        return out
    bs = [q[1] for q in Q]
    bmin, bmax = min(bs), max(bs)
    nc = max(1, int(round((bmax - bmin) / course)))
    bm, pl = K.bm(role), K.pl

    def at3(a, b, off):
        p = o + e1 * a + e2 * b + n * off
        return pl.p(p.x, p.y, p.z)
    for i in range(nc):
        b0, b1 = bmin + (bmax - bmin) * i / nc, bmin + (bmax - bmin) * (i + 1) / nc
        poly = clip(clip(Q, lambda q: q[1] - b0), lambda q: b1 - q[1])
        poly = simplify(poly)
        if len(poly) < 3:
            continue
        add_prism(bm, [bm.verts.new(at3(a, b, lip * (b1 - b) / (b1 - b0))) for a, b in poly], [bm.verts.new(at3(a, b, -thick)) for a, b in poly])
    if not rolls:
        return
    as_ = [q[0] for q in Q]
    amin, amax = min(as_), max(as_)
    m = max(1, int(round((amax - amin) / gap)))
    rb = K.bm(roll_role)
    for j in range(m):
        a = amin + (amax - amin) * (j + 0.5) / m
        hits = []
        for i in range(len(Q)):
            (pa, qa), (pb, qb) = Q[i - 1], Q[i]
            if (pa - a) * (pb - a) <= 0 and abs(pb - pa) > 1e-9:
                t = (a - pa) / (pb - pa)
                hits.append(qa + (qb - qa) * t)
        if len(hits) < 2:
            continue
        lo, hi = min(hits) + 0.02, max(hits) - 0.03
        if hi - lo < 0.3:
            continue
        p0, p1 = at3(a, lo, lip * 0.7 + roll_r * 0.4), at3(a, hi, lip * 0.7 + roll_r * 0.4)
        dv = p1 - p0
        rot = dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cone(rb, cap_ends=True, segments=6, radius1=roll_r * S, radius2=roll_r * S, depth=dv.length,
                              matrix=Matrix.Translation((p0 + p1) / 2) @ rot)


def ridge(K, role, a, b, r=0.13, lift=0.05):
    p0, p1 = K.pl.p(a[0], a[1], a[2] + lift), K.pl.p(b[0], b[1], b[2] + lift)
    dv = p1 - p0
    rot = dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(K.bm(role), cap_ends=True, segments=8, radius1=r * S, radius2=r * S, depth=dv.length,
                          matrix=Matrix.Translation((p0 + p1) / 2) @ rot)


def plane_z(p0, p1, p2):
    """z(x, y) on the plane through three points."""
    a, b, c = Vector(p0), Vector(p1), Vector(p2)
    n = (b - a).cross(c - a)
    return lambda x, y: a.z - (n.x * (x - a.x) + n.y * (y - a.y)) / n.z


def placed(objs, matrix):
    for ob in objs:
        ob.matrix_world = matrix @ ob.matrix_world


# ------------------------------------------------------------------ the church, in its own frame (x towards the apse, y across; +y faces the camera)
PLC = Plan(S)
KC = Kit(PLC)
CB = set(bpy.data.objects)
FOOT = [from_church(x, y) for x in (-8.3, -4.0, 0.0, 4.0, 6.9) for y in (-5.0, -2.5, 0.0, 2.5, 5.0)]
CHZ = max(gz(u, v) for u, v in FOOT) + 0.12
W5, ARM, EB, EA, GAB = 5.0, 2.3, 5.6, 7.8, 2.0
TO, TI = 0.2, 0.46

LAY = [(-1.8, 0.4, 'plinth', 0.12), (0.4, 1.15, 'rubble', 0.0), (1.15, 1.35, 'brick', 0.04), (1.35, 2.3, 'rubble', 0.0), (2.3, 2.6, 'brick', 0.05), (2.6, 3.35, 'stone', 0.0), (3.35, 3.65, 'brick', 0.05),
       (3.65, 4.4, 'stone', 0.0), (4.4, 4.7, 'brick', 0.05), (4.7, 5.25, 'stone', 0.0), (5.25, 5.6, 'brick', 0.1), (5.6, 6.35, 'stone', 0.0),
       (6.35, 6.65, 'brick', 0.05), (6.65, 7.45, 'stone', 0.0), (7.45, 7.8, 'brick', 0.1), (7.8, 8.6, 'stone', 0.0), (8.6, 8.9, 'brick', 0.05),
       (8.9, 10.2, 'stone', 0.0)]


def naos_top(u):
    d = abs(u - W5)
    return EA + GAB * (1.0 - d / ARM) if d <= ARM else EB


NAOS_BRK = [W5 - ARM - 1e-3, W5 - ARM, W5, W5 + ARM, W5 + ARM + 1e-3]


def win(u, w, h0, h1, step=0.2, **kw):
    d = {'niche': (u, w + 2 * step, h0 - 0.1, h1, 'round'), 'holes': [(u, w, h0, h1, 'round')]}
    d.update(kw)
    return d


def bifora(u, w, h0, h1, step=0.2):
    lw = (w - 0.2) / 2
    return {'niche': (u, w + 2 * step, h0 - 0.1, h1, 'round'), 'holes': [(u - 0.1 - lw / 2, lw, h0, h1 - 0.05, 'round'), (u + 0.1 + lw / 2, lw, h0, h1 - 0.05, 'round')],
            'ring': 0.3, 'vous': 11}


def church_face(x0, y0, x1, y1, layers, ops, top, brk, ends, eaves=()):
    L, nx, ny = face_wall(KC, x0, y0, x1, y1, layers, ops, TO, TI, top, brk, ends)
    for op in ops:
        window_fill(KC, x0, y0, nx, ny, op, TO, TI)
    for ua, ub, z in eaves:                                                # the toothed frieze under a cornice
        teeth(KC, 'brick', x0, y0, nx, ny, ua, ub, z - 0.3, z - 0.02)
    return L, nx, ny


# the four faces of the naos, anticlockwise from the south-west corner
N_OPS = [win(W5, 0.55, 1.6, 3.0, step=0.22), bifora(W5, 1.25, 4.55, 6.15, step=0.22), win(W5, 0.4, 8.35, 8.8, step=0.15, ring=0.18, vous=7),
         win(1.6, 0.45, 2.15, 3.4, step=0.18), win(8.4, 0.45, 2.15, 3.4, step=0.18)]
E_OPS = [win(W5, 0.4, 8.35, 8.8, step=0.15, ring=0.18, vous=7), win(1.6, 0.45, 2.15, 3.4, step=0.18), win(8.4, 0.45, 2.15, 3.4, step=0.18)]
BAY_EAVES = [(0.0, W5 - ARM - 0.05, EB - 0.35), (W5 + ARM + 0.05, 2 * W5, EB - 0.35)]
church_face(-W5, -W5, W5, -W5, LAY, [win(W5, 0.55, 1.6, 3.0, step=0.22)], naos_top, NAOS_BRK, ('B', 'A'), BAY_EAVES)
church_face(W5, -W5, W5, W5, LAY, E_OPS, naos_top, NAOS_BRK, ('B', 'A'), BAY_EAVES)
church_face(W5, W5, -W5, W5, LAY, N_OPS, naos_top, NAOS_BRK, ('B', 'A'), BAY_EAVES)
church_face(-W5, W5, -W5, -W5, LAY, [win(W5, 0.4, 8.35, 8.8, step=0.15, ring=0.18, vous=7)], naos_top, NAOS_BRK, ('B', 'A'), BAY_EAVES)
# the core behind the skins, the arms rising over the corner bays, their gables
KC.box('stone', -W5 + TI, -W5 + TI, W5 - TI, W5 - TI, -1.8, EB - 0.02)
KC.box('stone', -W5 + TI, -ARM, W5 - TI, ARM, EB - 0.6, EA)
KC.box('stone', -ARM, -W5 + TI, ARM, W5 - TI, EB - 0.6, EA)
KC.prism_x('stone', -W5 + TI, W5 - TI, [(-ARM, EA - 0.01), (ARM, EA - 0.01), (0.0, EA + GAB - 0.01)])
KC.prism_y('stone', -W5 + TI, W5 - TI, [(-ARM, EA - 0.01), (ARM, EA - 0.01), (0.0, EA + GAB - 0.01)])
for ol in ([(-W5 + TI, -ARM), (W5 - TI, -ARM), (W5 - TI, ARM), (-W5 + TI, ARM)], [(-ARM, -W5 + TI), (ARM, -W5 + TI), (ARM, W5 - TI), (-ARM, W5 - TI)]):
    KC.band('brick', ol, 6.35, 6.65, 0.05)                              # the arms' bands and cornices over the bays' roofs
    KC.band('brick', ol, 7.45, 7.8, 0.1)
for sy in (-1, 1):                                                       # toothed friezes along the arms' sides over the bays
    for xa, xb in ((-W5 + 0.1, -ARM - 0.05), (ARM + 0.05, W5 - 0.1)):
        L = xb - xa
        if sy > 0:
            teeth(KC, 'brick', xb, sy * ARM, 0.0, 1.0, 0.0, L, 7.17, 7.45)
        else:
            teeth(KC, 'brick', xa, sy * ARM, 0.0, -1.0, 0.0, L, 7.17, 7.45)
for sx in (-1, 1):
    for ya, yb in ((-W5 + 0.1, -ARM - 0.05), (ARM + 0.05, W5 - 0.1)):
        L = yb - ya
        if sx > 0:
            teeth(KC, 'brick', sx * ARM, ya, 1.0, 0.0, 0.0, L, 7.17, 7.45)
        else:
            teeth(KC, 'brick', sx * ARM, yb, -1.0, 0.0, 0.0, L, 7.17, 7.45)
# the gables' rakes: a brick moulding under the verges
for x0, y0, x1, y1 in ((W5, -W5, W5, W5), (W5, W5, -W5, W5), (-W5, W5, -W5, -W5), (-W5, -W5, W5, -W5)):
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / L, -(x1 - x0) / L
    top_pts = [(W5 - ARM - 0.25, EA - 0.2), (W5, EA + GAB + 0.02), (W5 + ARM + 0.25, EA - 0.2)]
    band = top_pts + [(u, z - 0.26) for u, z in reversed(top_pts)]
    KC.relief('brick', x0, y0, nx, ny, -0.1, 0.14, band)

# the roofs of the naos: the arms' gables, the corner bays' hips
RO = 0.42
for sy in (-1, 1):                                                       # the east-west arm
    ze = EA + 0.05 - RO * GAB / ARM
    tiled(KC, 'tile', 'roll', [(-W5 - 0.32, sy * (ARM + RO), ze), (W5 + 0.32, sy * (ARM + RO), ze), (W5 + 0.32, 0.0, EA + GAB + 0.05), (-W5 - 0.32, 0.0, EA + GAB + 0.05)])
    tiled(KC, 'tile', 'roll', [(sy * (ARM + RO), -W5 - 0.32, ze), (sy * (ARM + RO), W5 + 0.32, ze), (0.0, W5 + 0.32, EA + GAB + 0.05), (0.0, -W5 - 0.32, EA + GAB + 0.05)])
ridge(KC, 'roll', (-W5 - 0.32, 0.0, EA + GAB + 0.05), (W5 + 0.32, 0.0, EA + GAB + 0.05))
ridge(KC, 'roll', (0.0, -W5 - 0.32, EA + GAB + 0.05), (0.0, W5 + 0.32, EA + GAB + 0.05))
ZT = 7.3
MB = (ZT - EB - 0.05) / (W5 - ARM)
for sx in (-1, 1):
    for sy in (-1, 1):
        ze = EB + 0.05 - 0.36 * MB
        a_in = ARM - 0.06
        tiled(KC, 'tile', 'roll', [(sx * a_in, sy * (W5 + 0.36), ze), (sx * (W5 + 0.36), sy * (W5 + 0.36), ze), (sx * a_in, sy * a_in, ZT + (ARM - a_in) * MB)])
        tiled(KC, 'tile', 'roll', [(sx * (W5 + 0.36), sy * a_in, ze), (sx * (W5 + 0.36), sy * (W5 + 0.36), ze), (sx * a_in, sy * a_in, ZT + (ARM - a_in) * MB)])
        ridge(KC, 'roll', (sx * (W5 + 0.36), sy * (W5 + 0.36), ze + 0.06), (sx * a_in, sy * a_in, ZT + (ARM - a_in) * MB + 0.06), r=0.11)

# the apse: three faces of a hexagon about (W5, 0) towards the lake
AR = 1.9
AV = [(W5, -AR / math.cos(math.pi / 6)), (W5 + AR, -AR * math.tan(math.pi / 6)), (W5 + AR, AR * math.tan(math.pi / 6)), (W5, AR / math.cos(math.pi / 6))]
A_TOP = 6.05
A_LAY = [l for l in LAY if l[0] < 4.7] + [(4.7, 5.25, 'stone', 0.0), (5.25, 5.7, 'stone', 0.0), (5.7, A_TOP, 'brick', 0.1)]
for k in range(3):
    (xa, ya), (xb, yb) = AV[k], AV[k + 1]
    L = math.hypot(xb - xa, yb - ya)
    ops = [win(L / 2, 0.5, 1.8, 3.3, step=0.22), {'niche': (L / 2 - 0.5, 0.48, 4.05, 4.7, 'round'), 'holes': [], 'ring': 0.14, 'vous': 5},
           {'niche': (L / 2 + 0.5, 0.48, 4.05, 4.7, 'round'), 'holes': [], 'ring': 0.14, 'vous': 5}]
    church_face(xa, ya, xb, yb, A_LAY, ops, None, (), (0.25 if k == 0 else ('m', 60.0), 0.25 if k == 2 else ('m', 60.0)), [(0.1, L - 0.1, 5.68)])
KC.solid('stone', [(W5 - 0.3, AV[0][1] + 0.1)] + offset_outline(AV, -TI)[1:3] + [(W5 - 0.3, AV[3][1] - 0.1)], -1.8, A_TOP - 0.02)
# its roof: three facets up to the east gable
AO = 0.36
apex = (W5 - 0.12, 0.0, 7.45)
lines = []
for k in range(3):
    (xa, ya), (xb, yb) = AV[k], AV[k + 1]
    L = math.hypot(xb - xa, yb - ya)
    nx, ny = (yb - ya) / L, -(xb - xa) / L
    lines.append(((xa + nx * AO, ya + ny * AO), (xb - xa, yb - ya)))


def meet(l1, l2):
    (p, d), (q, e) = l1, l2
    den = d[0] * e[1] - d[1] * e[0]
    t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den
    return (p[0] + d[0] * t, p[1] + d[1] * t)


ends_ = []
for (p, d) in (lines[0], lines[2]):
    t = (W5 - 0.12 - p[0]) / d[0]
    ends_.append((p[0] + d[0] * t, p[1] + d[1] * t))
EP = [ends_[0], meet(lines[0], lines[1]), meet(lines[1], lines[2]), ends_[1]]
ZE = A_TOP + 0.05 - AO * (apex[2] - A_TOP - 0.05) / (AR + 0.12)
for k in range(3):
    tiled(KC, 'tile', 'roll', [(*EP[k], ZE), (*EP[k + 1], ZE), apex])
for k in (1, 2):
    ridge(KC, 'roll', (*EP[k], ZE + 0.06), (apex[0], apex[1], apex[2] + 0.06), r=0.11)

# the narthex at the west end, its roof's ridge along the axis
NX0, NY = -8.3, 4.2
N_TOP, N_RISE = 5.0, 1.6
N_LAY = [l for l in LAY if l[1] <= 4.71] + [(4.7, 5.0, 'brick', 0.1), (5.0, 7.0, 'stone', 0.0)]
DOOR = {'niche': (1.65, 1.55, -0.02, 1.85, 'round'), 'holes': [(1.65, 1.0, -0.02, 1.85, 'round')], 'ring': 0.3, 'vous': 11, 'door': True}
church_face(NX0, -NY, -W5, -NY, N_LAY, [], lambda u: N_TOP, (), ('B', 0.15))
church_face(-W5, NY, NX0, NY, N_LAY, [DOOR], lambda u: N_TOP, (), (0.15, 'A'), [(0.1, 3.2, 4.7)])
church_face(NX0, NY, NX0, -NY, N_LAY, [win(NY, 0.5, 2.0, 3.3, step=0.2)], lambda u: N_TOP + N_RISE * (1.0 - abs(u - NY) / NY), (NY,), ('B', 'A'))
KC.box('stone', NX0 + TI, -NY + TI, -W5 + 0.05, NY - TI, -1.8, N_TOP - 0.02)
KC.prism_x('stone', NX0 + TI, -W5 + 0.05, [(-NY + TI, N_TOP - 0.03), (NY - TI, N_TOP - 0.03), (0.0, N_TOP + N_RISE * (NY - TI) / NY - 0.03)])
for sy in (-1, 1):
    ze = N_TOP + 0.05 - 0.4 * N_RISE / NY
    tiled(KC, 'tile', 'roll', [(NX0 - 0.32, sy * (NY + 0.4), ze), (-W5 + 0.08, sy * (NY + 0.4), ze), (-W5 + 0.08, 0.0, N_TOP + N_RISE + 0.05), (NX0 - 0.32, 0.0, N_TOP + N_RISE + 0.05)])
ridge(KC, 'roll', (NX0 - 0.32, 0.0, N_TOP + N_RISE + 0.05), (-W5 + 0.08, 0.0, N_TOP + N_RISE + 0.05))
# the door: its planked leaf set far back, the threshold stepping out
u0 = 1.65
KC.relief('door', -W5, NY, 0.0, 1.0, -TI - 0.03, -TI + 0.06, [(u0 - 0.53, -0.02), (u0 + 0.53, -0.02)] + [(u0 + 0.53 * math.cos(a), 1.85 + 0.53 * math.sin(a)) for a in [math.pi * k / 10 for k in range(11)]])
for k in range(-2, 3):
    KC.relief('doorD', -W5, NY, 0.0, 1.0, -TI, -TI + 0.09, qd(u0 + k * 0.2 - 0.025, 0.0, u0 + k * 0.2 + 0.025, 1.85 + math.sqrt(max(0.0, 0.25 - (k * 0.2) ** 2))))
KC.relief('trim', -W5, NY, 0.0, 1.0, -TI, 0.45, qd(u0 - 0.95, -0.25, u0 + 0.95, -0.02))

# the drum on the crossing: eight faces, a gable on each, the folded roof rising to the cross
DA = 2.0
DR = DA / math.cos(math.pi / 8)
DZ0, DZT, DG, DP = 7.6, 13.6, 0.9, 15.9
DV = [(DR * math.cos(math.pi / 8 + k * math.pi / 4), DR * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
D_LAY = [(DZ0, 9.9, 'stone', 0.0), (9.9, 10.2, 'brick', 0.06), (10.2, 12.85, 'stone', 0.0), (12.85, 13.15, 'brick', 0.06), (13.15, DZT + DG + 0.1, 'stone', 0.0)]
DS = math.hypot(DV[1][0] - DV[0][0], DV[1][1] - DV[0][1])
for k in range(8):
    (xa, ya), (xb, yb) = DV[k], DV[(k + 1) % 8]
    ops = [win(DS / 2, 0.42, 10.55, 11.75, step=0.17, ring=0.2, vous=7)]
    L, nx, ny = church_face(xa, ya, xb, yb, D_LAY, ops, lambda u: DZT + DG * (1.0 - abs(u - DS / 2) / (DS / 2)), (DS / 2,), (('m', 45.0), ('m', 45.0)))
    teeth(KC, 'brick', xa, ya, nx, ny, 0.2, DS - 0.2, DZT - 0.38, DZT - 0.08, w=0.2, out=0.1)
    band = [(0.0, DZT - 0.05), (DS / 2, DZT + DG + 0.02), (DS, DZT - 0.05)]
    KC.relief('brick', xa, ya, nx, ny, -0.1, 0.12, band + [(u, z - 0.22) for u, z in reversed(band)])
KC.solid('stone', offset_outline(DV, -TI), DZ0, DZT - 0.02)
for x, y in DV:
    colonnette(KC, x, y, DZ0, DZT - 0.04, 0.15, rings=((10.15, 10.35), (12.7, 12.88)))
# the folded roof: each gable's ridge running in to the apex, valleys from the corners
RX = 0.3
for k in range(8):
    (xa, ya), (xb, yb) = DV[k], DV[(k + 1) % 8]
    mx, my = (xa + xb) / 2, (ya + yb) / 2
    A = (mx, my, DZT + DG + 0.05)
    C0, C1 = (xa, ya, DZT + 0.05), (xb, yb, DZT + 0.05)
    P = (0.0, 0.0, DP)
    for c in (C0, C1):
        f = plane_z(c, A, P)
        cx, cy = c[0] * (1 + RX / DR), c[1] * (1 + RX / DR)
        ax_, ay_ = mx * (1 + RX / DA), my * (1 + RX / DA)
        tiled(KC, 'tile', 'roll', [(cx, cy, f(cx, cy)), (ax_, ay_, f(ax_, ay_)), P], course=0.3, gap=0.36, roll_r=0.065)
    ridge(KC, 'roll', (mx * (1 + RX / DA), my * (1 + RX / DA), DZT + DG + 0.05 - RX * (DP - DZT - DG) / DA + 0.05), (0.0, 0.0, DP + 0.05), r=0.1)
colonnette(KC, 0.0, 0.0, DP - 0.2, DP + 0.5, 0.2, shaft='trim', rings=((DP - 0.05, DP + 0.2),))      # the knob under the cross
KC.box('iron', -0.06, -0.06, 0.06, 0.06, DP + 0.45, DP + 2.0)
KC.box('iron', -0.06, -0.5, 0.06, 0.5, DP + 1.4, DP + 1.52)
KC.box('iron', -0.05, -0.3, 0.05, 0.3, DP + 1.78, DP + 1.86)

CMATS = {
    'stone': cavity(ashlar('ohCloisonne', '#cdb791', '#a65f40', '#c0a882', 0.62, 0.42, S), 0.012, 0.5),
    'rubble': cavity(rubble('ohRubble', '#bba78a', '#87785f', 0.55, 0.32, S, vary='#cbb99c', joint=0.09), 0.012, 0.5),
    'plinth': cavity(ashlar('ohPlinth', '#b9ae98', '#8f8675', '#aca28c', 0.9, 0.45, S), 0.012, 0.5),
    'brick': cavity(banded(material('ohBrick', '#b3613f', 0.8, vary='#a25438', vary_scale=1.0 / (0.6 * S), bump=0.2, bump_scale=1.0 / (0.05 * S)),
                           'Z', 0.6 / (0.115 * S), 0.35), 0.012, 0.5),
    'brickD': cavity(material('ohBrickD', '#9a4d33', 0.8, vary='#8b452e', vary_scale=1.0 / (0.6 * S), bump=0.2, bump_scale=1.0 / (0.05 * S)), 0.012, 0.5),
    'trim': cavity(material('ohTrim', '#d8ccb2', 0.75, vary='#cbbfa4', vary_scale=1.0 / (0.5 * S), bump=0.15, bump_scale=1.0 / (0.05 * S)), 0.012, 0.55),
    'tile': cavity(material('ohTile', '#b65b3c', 0.75, vary='#9d4b32', vary_scale=1.0 / (1.2 * S), bump=0.25, bump_scale=1.0 / (0.08 * S)), 0.015, 0.45),
    'roll': cavity(material('ohRoll', '#c26a49', 0.72, vary='#a9573a', vary_scale=1.0 / (0.9 * S), bump=0.2, bump_scale=1.0 / (0.08 * S)), 0.015, 0.5),
    'glass': material('ohGlass', '#2f3b46', 0.45, vary='#3a4855', vary_scale=1.0 / (0.3 * S)),
    'door': material('ohDoor', '#5b3d27', 0.7, vary='#4c3220', vary_scale=1.0 / (0.2 * S), bump=0.2, bump_scale=1.0 / (0.04 * S)),
    'doorD': material('ohDoorD', '#47301f', 0.7),
    'iron': material('ohIron', '#3b3632', 0.5, metallic=0.5),
}
KC.build(CMATS, name='ohChurch')
CHURCH = set(bpy.data.objects) - CB
M_CH = Matrix.Translation(PL.p(CH_U, CH_V, CHZ) - Vector((0.0, 0.0, G))) @ Matrix.Rotation(CH_A, 4, 'Z')
placed(CHURCH, M_CH)

# ------------------------------------------------------------------ Kaneo's houses in the Ohrid manner, each in its own frame (x along its front, its front to -y)
HMATS = {
    'hstone': cavity(rubble('ohHouseStone', '#bdb29d', '#8a806e', 0.5, 0.3, S, vary='#cbc1ad', joint=0.09), 0.012, 0.5),
    'plaster': cavity(material('ohPlaster', '#efeadf', 0.85, vary='#e5dfd2', vary_scale=1.0 / (1.5 * S), bump=0.12, bump_scale=1.0 / (0.08 * S)), 0.012, 0.6),
    'timber': cavity(material('ohTimber', '#4d3727', 0.8, vary='#3f2c1f', vary_scale=1.0 / (0.4 * S), bump=0.25, bump_scale=1.0 / (0.03 * S)), 0.012, 0.6),
    'timberD': material('ohTimberD', '#3a291d', 0.8, vary='#30221a', vary_scale=1.0 / (0.3 * S)),
    'glass': material('ohHouseGlass', '#3c4a57', 0.4, vary='#4a5a68', vary_scale=1.0 / (0.3 * S)),
    'tile': CMATS['tile'], 'roll': CMATS['roll'],
}


def bars(K, role, x0, y0, nx, ny, d0, d1, a, b, z0, z1, w=0.07):
    """A frame of four bars round the rectangle a..b, z0..z1, standing d0 to d1 out of a face."""
    K.relief(role, x0, y0, nx, ny, d0, d1, qd(a, z0, b, z0 + w))
    K.relief(role, x0, y0, nx, ny, d0, d1, qd(a, z1 - w, b, z1))
    K.relief(role, x0, y0, nx, ny, d0, d1, qd(a, z0, a + w, z1))
    K.relief(role, x0, y0, nx, ny, d0, d1, qd(b - w, z0, b, z1))


def house_fill(K, x0, y0, nx, ny, op, T, sill='timber'):
    """A house's window set back in its reveal: the glass, the frame, a mullion and a transom, the sill standing out;
    or its door: the planked leaf and the step."""
    for uc, w, h0, h1, shape in op['holes']:
        a, b = uc - w / 2, uc + w / 2
        if op.get('door'):
            K.relief('timberD', x0, y0, nx, ny, -T - 0.02, -T + 0.06, qd(a - 0.02, h0 - 0.02, b + 0.02, h1 + 0.02))
            for k in range(1, 4):
                u = a + w * k / 4
                K.relief('timber', x0, y0, nx, ny, -T, -T + 0.1, qd(u - 0.025, h0, u + 0.025, h1))
            bars(K, 'timber', x0, y0, nx, ny, -T, -T + 0.12, a, b, h0, h1, 0.08)
            K.relief('hstone', x0, y0, nx, ny, -T, 0.38, qd(a - 0.15, h0 - 0.22, b + 0.15, h0 + 0.01))
            continue
        K.relief('glass', x0, y0, nx, ny, -T - 0.02, -T + 0.03, qd(a - 0.02, h0 - 0.02, b + 0.02, h1 + 0.02))
        bars(K, 'timber', x0, y0, nx, ny, -T, -T + 0.09, a, b, h0, h1, 0.08)
        K.relief('timber', x0, y0, nx, ny, -T, -T + 0.08, qd(uc - 0.03, h0, uc + 0.03, h1))
        zt = h0 + 0.68 * (h1 - h0)
        K.relief('timber', x0, y0, nx, ny, -T, -T + 0.08, qd(a, zt - 0.03, b, zt + 0.03))
        K.relief(sill, x0, y0, nx, ny, -T, 0.1, qd(a - 0.08, h0 - 0.1, b + 0.08, h0 + 0.01))


def hip_roof(K, x0, y0, x1, y1, zt, eo=0.75, pitch=0.5, chimney=None, rafters=((0.0, -1.0), (1.0, 0.0))):
    """A hipped roof of coursed tiles over the walls x0..x1, y0..y1 whose tops are at zt, its eaves `eo` out: the hips
    and ridge in ridge tiles, the rafters' ends under the eaves, and a chimney."""
    ex0, ey0, ex1, ey1 = x0 - eo, y0 - eo, x1 + eo, y1 + eo
    ze = zt + 0.03 - eo * pitch
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if ex1 - ex0 >= ey1 - ey0:
        hl = (ex1 - ex0 - (ey1 - ey0)) / 2
        zr = ze + (ey1 - ey0) / 2 * pitch
        ra, rb = (cx - hl, cy, zr), (cx + hl, cy, zr)
        faces = [[(ex0, ey0, ze), (ex1, ey0, ze), rb, ra], [(ex1, ey1, ze), (ex0, ey1, ze), ra, rb], [(ex0, ey1, ze), (ex0, ey0, ze), ra], [(ex1, ey0, ze), (ex1, ey1, ze), rb]]
    else:
        hl = (ey1 - ey0 - (ex1 - ex0)) / 2
        zr = ze + (ex1 - ex0) / 2 * pitch
        ra, rb = (cx, cy - hl, zr), (cx, cy + hl, zr)
        faces = [[(ex1, ey0, ze), (ex1, ey1, ze), rb, ra], [(ex0, ey1, ze), (ex0, ey0, ze), ra, rb], [(ex0, ey0, ze), (ex1, ey0, ze), ra], [(ex1, ey1, ze), (ex0, ey1, ze), rb]]
    for f in faces:
        tiled(K, 'tile', 'roll', f, course=0.32, gap=0.4)
    if hl > 0.05:
        ridge(K, 'roll', ra, rb, r=0.13, lift=0.08)
    for (px, py), r_ in (((ex0, ey0), ra), ((ex1, ey0), rb if ex1 - ex0 >= ey1 - ey0 else ra), ((ex1, ey1), rb), ((ex0, ey1), ra if ex1 - ex0 >= ey1 - ey0 else rb)):
        ridge(K, 'roll', (px, py, ze + 0.02), r_, r=0.11, lift=0.06)
    for fx, fy in rafters:                                               # the rafters' ends under the eaves
        if fy:
            yw = y0 if fy < 0 else y1
            n = int((x1 - x0) / 0.55)
            for k in range(n + 1):
                x = x0 + (x1 - x0) * k / n
                K.side_prism('timber', x, yw, 0.0, fy, 0.1, [(-0.15, zt - 0.17), (eo - 0.07, zt - 0.17 - (eo - 0.07) * pitch), (eo - 0.07, zt - 0.3 - (eo - 0.07) * pitch), (-0.15, zt - 0.3)])
        else:
            xw = x0 if fx < 0 else x1
            n = int((y1 - y0) / 0.55)
            for k in range(n + 1):
                y = y0 + (y1 - y0) * k / n
                K.side_prism('timber', xw, y, fx, 0.0, 0.1, [(-0.15, zt - 0.17), (eo - 0.07, zt - 0.17 - (eo - 0.07) * pitch), (eo - 0.07, zt - 0.3 - (eo - 0.07) * pitch), (-0.15, zt - 0.3)])
    if chimney:
        hx, hy = chimney
        K.box('plaster', hx - 0.32, hy - 0.32, hx + 0.32, hy + 0.32, zt - 0.6, zr + 0.95)
        K.box('hstone', hx - 0.45, hy - 0.45, hx + 0.45, hy + 0.45, zr + 0.95, zr + 1.05)
        for sx in (-1, 1):
            for sy in (-1, 1):
                K.box('plaster', hx + sx * 0.3 - 0.07, hy + sy * 0.3 - 0.07, hx + sx * 0.3 + 0.07, hy + sy * 0.3 + 0.07, zr + 1.05, zr + 1.3)
        K.polygon_roof('tile', [(hx - 0.5, hy - 0.5), (hx + 0.5, hy - 0.5), (hx + 0.5, hy + 0.5), (hx - 0.5, hy + 0.5)], (hx, hy, zr + 1.6), zr + 1.3)
    return zr


def kaneo_house(name, cu, cv, ang, W, D, uppers=1, ovf=0.8, ovr=0.6, door_u=0.32, front_n=None, chim=(0.22, 0.25), side_win=True):
    KH = Kit(PLC)
    hb = set(bpy.data.objects)
    GF, FH, T = 2.85, 2.75, 0.24
    x0, x1, y0, y1 = -W / 2, W / 2, -D / 2, D / 2
    lay = [(-2.6, 0.3, 'hstone', 0.07), (0.3, GF, 'hstone', 0.0)]
    du = W * door_u
    fops = [{'holes': [(du, 1.05, 0.0, 2.35, 'rect')], 'door': True}]
    for u in (W * 0.62, W * 0.86):
        fops.append({'holes': [(u, 0.62, 1.05, 1.85, 'rect')]})
    sops = [{'holes': [(D * 0.5, 0.6, 1.05, 1.85, 'rect')]}] if side_win else []
    for (a, b, ops) in (((x0, y0), (x1, y0), fops), ((x1, y0), (x1, y1), sops), ((x1, y1), (x0, y1), []), ((x0, y1), (x0, y0), [])):
        L, nx, ny = face_wall(KH, a[0], a[1], b[0], b[1], lay, ops, T, T, None, (), ('B', 'A'), lining=None)
        for op in ops:
            house_fill(KH, a[0], a[1], nx, ny, op, T, sill='hstone')
    KH.box('hstone', x0 + T - 0.01, y0 + T - 0.01, x1 - T + 0.01, y1 - T + 0.01, -2.6, GF + 0.02)
    tx0, ty0, tx1, ty1 = x0, y0, x1, y1
    for k in range(1, uppers + 1):
        zb = GF + (k - 1) * FH
        px0, py0, px1 = tx0, ty0, tx1
        tx0, ty0, tx1, ty1 = x0, y0 - ovf * k, x1 + ovr * k, y1
        lay = [(zb - 0.02, zb + 0.24, 'timber', 0.07), (zb + 0.24, zb + FH - 0.22, 'plaster', 0.0), (zb + FH - 0.22, zb + FH, 'timber', 0.07)]
        n = front_n or max(2, int((tx1 - tx0) / 1.25))
        wins = [(tx0 + (tx1 - tx0) * (j + 0.5) / n - tx0, 0.78, zb + 0.72, zb + 1.95) for j in range(n)]
        fops = [{'holes': [(u, w, h0, h1, 'rect')]} for u, w, h0, h1 in wins]
        sd = ty1 - ty0
        sops = [{'holes': [(sd * f, 0.78, zb + 0.72, zb + 1.95, 'rect')]} for f in ((0.3, 0.72) if side_win else (0.3,))]
        for (a, b, ops) in (((tx0, ty0), (tx1, ty0), fops), ((tx1, ty0), (tx1, ty1), sops), ((tx1, ty1), (tx0, ty1), []), ((tx0, ty1), (tx0, ty0), [])):
            L, nx, ny = face_wall(KH, a[0], a[1], b[0], b[1], lay, ops, T, T, None, (), ('B', 'A'), lining=None)
            for op in ops:
                house_fill(KH, a[0], a[1], nx, ny, op, T)
            posts = [0.09, L - 0.09]
            us = sorted(op['holes'][0][0] for op in ops)
            posts += [(p + q) / 2 for p, q in zip(us, us[1:])]
            for u in posts:                                              # the timber posts at the corners and between the windows
                KH.relief('timber', a[0], a[1], nx, ny, -0.05, 0.06, qd(u - 0.09, zb + 0.24, u + 0.09, zb + FH - 0.22))
        KH.box('plaster', tx0 + T - 0.01, ty0 + T - 0.01, tx1 - T + 0.01, ty1 - T + 0.01, zb - 0.25, zb + FH + 0.02)
        # the joists carrying the overhang, their ends showing; struts under it
        for j in range(int((tx1 - tx0) / 0.5) + 1):
            x = tx0 + 0.1 + (tx1 - tx0 - 0.2) * j / int((tx1 - tx0) / 0.5)
            KH.box('timber', x - 0.07, ty0 - 0.14, x + 0.07, py0 + 0.3, zb - 0.24, zb - 0.02)
        if ovr:
            for j in range(int((ty1 - ty0) / 0.5) + 1):
                y = ty0 + 0.1 + (ty1 - ty0 - 0.2) * j / int((ty1 - ty0) / 0.5)
                KH.box('timber', px1 - 0.3, y - 0.07, tx1 + 0.14, y + 0.07, zb - 0.24, zb - 0.02)
        for x in (tx0 + 0.35, (tx0 + tx1) / 2, tx1 - 0.35):
            KH.side_prism('timber', x, py0, 0.0, -1.0, 0.13, [(-0.1, zb - 1.15), (0.06, zb - 1.15), (ovf - 0.1, zb - 0.22), (ovf - 0.35, zb - 0.22), (-0.1, zb - 0.85)])
        if ovr:
            for y in (ty0 + 0.6, ty1 - 0.6):
                KH.side_prism('timber', px1, y, 1.0, 0.0, 0.13, [(-0.1, zb - 1.15), (0.06, zb - 1.15), (ovr - 0.1, zb - 0.22), (ovr - 0.35, zb - 0.22), (-0.1, zb - 0.85)])
    ztop = GF + uppers * FH
    hip_roof(KH, tx0, ty0, tx1, ty1, ztop, chimney=(tx0 + (tx1 - tx0) * chim[0], ty0 + (ty1 - ty0) * (1 - chim[1])))
    KH.build(HMATS, name=name)
    pts = [(cu + math.cos(ang) * x - math.sin(ang) * y, cv + math.sin(ang) * x + math.cos(ang) * y) for x in (x0, 0, x1) for y in (y0,)]
    hz = min(gz(*p) for p in pts) + 0.12
    placed(set(bpy.data.objects) - hb, Matrix.Translation(PL.p(cu, cv, hz) - Vector((0.0, 0.0, G))) @ Matrix.Rotation(ang, 4, 'Z'))
    return hz


HA = math.atan2(-3.4, 6.0)                                               # the shore's way along the village
H1Z = kaneo_house('ohHouse1', -18.1, 7.0, HA + 0.05, 4.8, 4.8, uppers=1, ovf=0.75, ovr=0.55, door_u=0.3, front_n=3, chim=(0.3, 0.3))
H2Z = kaneo_house('ohHouse2', -13.1, 4.3, HA - 0.04, 6.0, 5.8, uppers=2, ovf=0.6, ovr=0.45, door_u=0.28, chim=(0.25, 0.62))

# ------------------------------------------------------------------ the jetty, the boats
KJ = Kit(PL)
JX, JY = -15.3, -0.4                                                     # the jetty's foot on the beach
JD = (-0.5, -0.866)
JP = (0.866, -0.5)
JL, JW, JZ = 8.6, 1.8, 0.78
JA = math.atan2(JD[1], JD[0])
for k in range(int(JL / 0.26)):                                          # the boards, their gaps open
    t = 0.2 + k * 0.26
    KJ.turned_box('plank', JX + JD[0] * t, JY + JD[1] * t, 0.21, JW, JZ - 0.06, JZ, JA)
for s_ in (-0.6, 0.6):                                                   # the stringers and the piles in pairs
    KJ.turned_box('pile', JX + JD[0] * JL / 2 + JP[0] * s_, JY + JD[1] * JL / 2 + JP[1] * s_, JL, 0.16, JZ - 0.24, JZ - 0.06, JA)
    for k in range(6):
        t = 0.6 + k * (JL - 0.8) / 5
        px, py = JX + JD[0] * t + JP[0] * (s_ * 1.45), JY + JD[1] * t + JP[1] * (s_ * 1.45)
        colonnette(KJ, px, py, -1.2, JZ + (0.25 if k in (2, 5) else -0.05), 0.12, shaft='pile', ring='pile')
for k in range(6):
    t = 0.6 + k * (JL - 0.8) / 5
    KJ.turned_box('pile', JX + JD[0] * t, JY + JD[1] * t, 0.14, JW + 0.3, JZ - 0.36, JZ - 0.2, JA)


def hull(K, cu, cv, ang, L, Wd, Dp, outer, inner='hullIn', rim='rim', z0=0.0, seats=(-0.35, 0.3)):
    """A wooden boat: its hull lofted from U-shaped stations, open, its planked inside, the gunwale capped, a transom
    stern and a pointed bow, thwarts across it."""
    NS, NA, th = 14, 7, 0.07
    c, s_ = math.cos(ang), math.sin(ang)
    pt = lambda a, b, z: K.pl.p(cu + c * a - s_ * b, cv + s_ * a + c * b, z)
    rings = []
    for i in range(NS + 1):
        t = -1.0 + 2.0 * i / NS
        w = Wd / 2 * max(0.03, (1.0 - max(0.0, t) ** 2.2) ** 0.6) * (1.0 - 0.15 * max(0.0, -t) ** 2)
        d = Dp * (1.0 - 0.3 * t * t)
        zt = z0 + Dp * 0.55 + 0.16 * t * t + 0.06 * max(0.0, t) ** 3
        o, n_ = [], []
        for k in range(NA):
            th_a = -math.pi / 2 + math.pi * k / (NA - 1)
            cz = math.cos(th_a) ** 0.7
            o.append((t * L / 2, w * math.sin(th_a), zt - d * cz))
            n_.append((t * L / 2, max(0.0, w - th) * math.sin(th_a), zt - max(0.02, d - th) * cz))
        rings.append((o, n_))
    bo, bi, br = K.bm(outer), K.bm(inner), K.bm(rim)
    vo = [[bo.verts.new(pt(*p)) for p in o] for o, n_ in rings]
    vi = [[bi.verts.new(pt(*p)) for p in n_] for o, n_ in rings]
    for i in range(NS):
        for k in range(NA - 1):
            bo.faces.new((vo[i][k], vo[i + 1][k], vo[i + 1][k + 1], vo[i][k + 1]))
            bi.faces.new((vi[i][k], vi[i][k + 1], vi[i + 1][k + 1], vi[i + 1][k]))
    bo.faces.new(vo[0])
    bi.faces.new(vi[0][::-1])
    for i in range(NS):                                                  # the gunwales' caps
        for k in (0, NA - 1):
            a0, a1 = rings[i][0][k], rings[i + 1][0][k]
            b0, b1 = rings[i][1][k], rings[i + 1][1][k]
            q = [br.verts.new(pt(*p)) for p in (a0, a1, b1, b0)]
            q2 = [br.verts.new(pt(p[0], p[1], p[2] + 0.06)) for p in (a0, a1, b1, b0)]
            add_prism(br, q, q2)
    for f in seats:
        i = int((f + 1.0) / 2.0 * NS)
        o, n_ = rings[i]
        wv = abs(n_[0][1])
        K.turned_box('thwart', cu + c * f * L / 2, cv + s_ * f * L / 2, 0.24, 2 * wv - 0.02, o[0][2] - 0.2, o[0][2] - 0.13, ang)


BOATS = []
for t, side, col, a_off in ((5.6, 1.95, 'hullB', 0.05), (4.2, -1.95, 'hullG', -0.08)):
    BOATS.append((JX + JD[0] * t + JP[0] * side, JY + JD[1] * t + JP[1] * side, JA + a_off, col))
for bx, by, ba, col in BOATS:
    hull(KJ, bx, by, ba, 4.4, 1.45, 0.62, col, z0=-0.1)
hull(KJ, -20.4, 2.1, HA + 1.3, 4.2, 1.4, 0.6, 'hullW', z0=gz(-20.4, 2.1) + 0.05)              # one drawn up on the beach
ROW = (-5.5, -14.5, 0.5)
hull(KJ, ROW[0], ROW[1], ROW[2], 4.0, 1.4, 0.6, 'hullB', z0=-0.12, seats=(0.0,))
for sd in (-1, 1):                                                       # the oars out
    c, s_ = math.cos(ROW[2]), math.sin(ROW[2])
    a0 = (ROW[0] - s_ * sd * 0.6, ROW[1] + c * sd * 0.6)
    a1 = (ROW[0] - s_ * sd * 2.4 - c * 0.5, ROW[1] + c * sd * 2.4 - s_ * 0.5)
    ridge(KJ, 'oar', (a0[0], a0[1], 0.55), (a1[0], a1[1], 0.02), r=0.05, lift=0.0)
# the little tour boat: its hull, the deck, the benches under an awning on posts
TB = (8.5, -18.2, 2.75)
hull(KJ, TB[0], TB[1], TB[2], 7.4, 2.5, 0.95, 'hullW', z0=-0.2, seats=(-0.55, -0.2, 0.15))
c, s_ = math.cos(TB[2]), math.sin(TB[2])
for a in (-2.4, -0.2):
    for b in (-0.95, 0.95):
        x, y = TB[0] + c * a - s_ * b, TB[1] + s_ * a + c * b
        KJ.box('iron', x - 0.04, y - 0.04, x + 0.04, y + 0.04, 0.05, 2.35)
KJ.turned_box('canopy', TB[0] + c * -1.3, TB[1] + s_ * -1.3, 3.0, 2.35, 2.33, 2.43, TB[2])
for b in (-1.18, 1.18):
    KJ.turned_box('canopyB', TB[0] + c * -1.3 - s_ * b, TB[1] + s_ * -1.3 + c * b, 3.0, 0.04, 2.08, 2.43, TB[2])

# ------------------------------------------------------------------ the stepped path from the village up to the church
STEPS = []
acc = 0.0
for (ax, ay), (bx, by) in zip(PATH, PATH[1:]):
    L = math.hypot(bx - ax, by - ay)
    a = math.atan2(by - ay, bx - ax)
    n = max(1, int(L / 0.62))
    for k in range(n):
        t = (k + 0.5) / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        c, s_ = math.cos(a), math.sin(a)
        foot = [(x + c * du_ - s_ * dv_, y + s_ * du_ + c * dv_) for du_ in (-0.3, 0.0, 0.3) for dv_ in (-0.7, 0.0, 0.7)]
        zs = [gz(*p) for p in foot]
        STEPS.append((x, y, a, max(zs) + 0.07, min(zs) - 0.5, L / n))
top = -1e9
for x, y, a, zt, zb, ln in STEPS:
    zt = max(zt, top)
    top = zt
    KJ.turned_box('step', x, y, ln + 0.04, 1.4, zb, zt, a)
    c, s_ = math.cos(a), math.sin(a)
    KJ.turned_box('kerb', x - s_ * 0.8, y + c * 0.8, ln + 0.06, 0.22, zb, zt + 0.32, a)            # its low wall on the downhill side

# ------------------------------------------------------------------ Samuel's Fortress on the knoll behind the village
FW = [(-13.6, 10.8), (-9.3, 12.6), (-5.4, 14.6)]
TOWERS = [(0, 4.0)]
FMATS = {'fstone': cavity(rubble('ohFort', '#a79b84', '#6f6656', 0.7, 0.42, S, vary='#b9ad95', joint=0.08), 0.015, 0.5),
         'fdark': material('ohFortDark', '#3a3530', 0.9), 'plank': material('ohPlank', '#8c7864', 0.85, vary='#7a6754', vary_scale=1.0 / (0.3 * S), bump=0.2, bump_scale=1.0 / (0.04 * S)),
         'pile': material('ohPile', '#5d4a3a', 0.85, vary='#4f3e30', vary_scale=1.0 / (0.3 * S)),
         'hullW': material('ohHullW', '#eeebe3', 0.6), 'hullB': material('ohHullB', '#2f6699', 0.6), 'hullG': material('ohHullG', '#3f7d61', 0.6),
         'hullIn': material('ohHullIn', '#9c6f4b', 0.75, vary='#8a6141', vary_scale=1.0 / (0.3 * S)), 'rim': material('ohRim', '#5a3f2b', 0.7),
         'thwart': material('ohThwart', '#a37a55', 0.75), 'oar': material('ohOar', '#b08b62', 0.7), 'iron': CMATS['iron'],
         'canopy': material('ohCanopy', '#2f6f9e', 0.8), 'canopyB': material('ohCanopyB', '#e8e4da', 0.8),
         'step': cavity(material('ohStep', '#cbbfa6', 0.85, vary='#bdb096', vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.05 * S)), 0.01, 0.55),
         'quoin': cavity(material('ohQuoin', '#bfb39b', 0.8, vary='#cdc1a8', vary_scale=1.0 / (0.5 * S), bump=0.3, bump_scale=1.0 / (0.05 * S)), 0.01, 0.55),
         'kerb': cavity(rubble('ohKerb', '#b3a78f', '#7d7362', 0.4, 0.28, S, vary='#c2b69e'), 0.01, 0.55)}
KF = KJ
for (ax, ay), (bx, by) in zip(FW, FW[1:]):
    L = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / L, -(bx - ax) / L
    za, zb = gz(ax, ay), gz(bx, by)
    zlo = min(za, zb, gz((ax + bx) / 2, (ay + by) / 2)) - 2.0
    topf = lambda u, za=za, zb=zb, L=L: za + (zb - za) * u / L + 5.2
    slits = [{'holes': [(u, 0.2, za + (zb - za) * u / L + 2.6, za + (zb - za) * u / L + 3.7, 'rect')]} for u in [L * f for f in (0.25, 0.5, 0.75)]]
    face_wall(KF, ax, ay, bx, by, [(zlo, max(za, zb) + 6.0, 'fstone', 0.0)], slits, 0.35, 0.7, topf, (), (0.0, 0.0), lining='fdark')
    KF.relief('fstone', ax, ay, nx, ny, -2.2, -0.69, [(0.0, zlo), (L, zlo), (L, topf(L) - 0.01), (0.0, topf(0.0) - 0.01)])
    KF.relief('fstone', ax, ay, nx, ny, -2.2, -1.9, [(0.0, zlo), (L, zlo), (L, topf(L) + 1.1), (0.0, topf(0.0) + 1.1)])   # the parapet behind the wall walk
    m = max(2, int(L / 1.6))
    for k in range(m):                                                   # the merlons
        u = (k + 0.3) * L / m
        KF.relief('fstone', ax, ay, nx, ny, -0.55, 0.0, qd(u, topf(u) - 0.05, u + 0.75 * L / m * 0.62, topf(u) + 1.15))
for i, w_ in TOWERS:
    x, y = FW[i]
    zt = max(gz(x + dx, y + dy) for dx in (-w_ / 2, w_ / 2) for dy in (-w_ / 2, w_ / 2)) + 7.4
    zl = min(gz(x + dx, y + dy) for dx in (-w_ / 2, w_ / 2) for dy in (-w_ / 2, w_ / 2)) - 2.0
    j0, j1 = max(i - 1, 0), min(i + 1, len(FW) - 1)
    a = math.atan2(FW[j1][1] - FW[j0][1], FW[j1][0] - FW[j0][0])
    c, s_ = math.cos(a), math.sin(a)
    cs = [(x + c * p - s_ * q, y + s_ * p + c * q) for p, q in ((-w_ / 2, -w_ / 2 - 0.8), (w_ / 2, -w_ / 2 - 0.8), (w_ / 2, w_ / 2 - 0.8), (-w_ / 2, w_ / 2 - 0.8))]
    for k in range(4):
        (ax, ay), (bx, by) = cs[k], cs[(k + 1) % 4]
        ops = [{'holes': [(w_ / 2, 0.4, zt - 3.9, zt - 2.5, 'round')]}] + ([{'holes': [(w_ / 2, 0.4, zt - 6.2, zt - 5.0, 'round')]}] if k == 0 else [])
        L, nx, ny = face_wall(KF, ax, ay, bx, by, [(zl, zt, 'fstone', 0.0), (zt - 0.5, zt - 0.1, 'fstone', 0.18)], ops, 0.35, 0.7, None, (), ('B', 'A'), lining='fdark')
        qz, c_ = zl + 1.0, 0
        while qz + 0.5 < zt - 0.55:                                      # the dressed quoins, long and short in turn round each corner
            wrap = (c_ + k) % 2 == 0
            ln, e = (0.72, 0.077) if wrap else (0.42, 0.0)
            KF.relief('quoin', ax, ay, nx, ny, -0.03, 0.07, qd(-e, qz + 0.025, ln, qz + 0.475))
            KF.relief('quoin', ax, ay, nx, ny, -0.03, 0.07, qd(L - ln, qz + 0.025, L + e, qz + 0.475))
            qz, c_ = qz + 0.5, c_ + 1
        m = 3
        for j in range(m):
            u = (j + 0.2) * L / m
            KF.relief('fstone', ax, ay, nx, ny, -0.6, 0.12, qd(u, zt - 0.12, u + 0.55 * L / m, zt + 1.15))
    KF.solid('fstone', offset_outline(cs, -0.69), zl, zt - 0.3)
KJ.build({**FMATS}, name='ohJetty')

# ------------------------------------------------------------------ umbrella pines and cypresses, scrub on the ledges
PINE = [material(f'ohPine{i}', c, 0.85, vary=v, vary_scale=1.0 / (1.2 * S), bump=0.45, bump_scale=1.0 / (0.12 * S))
        for i, (c, v) in enumerate((('#3d6233', '#46703a'), ('#4a6e37', '#557a40'), ('#33572d', '#3c6334')))]
CYPM = material('ohCypress', '#2c4f29', 0.85, vary='#335a2f', vary_scale=1.0 / (0.8 * S), bump=0.5, bump_scale=1.0 / (0.1 * S))
SCRUB = [material(f'ohScrub{i}', c, 0.88, vary=v, vary_scale=1.0 / (0.6 * S), bump=0.5, bump_scale=1.0 / (0.08 * S))
         for i, (c, v) in enumerate((('#5d7a3c', '#6a8644'), ('#4d6b35', '#58763c'), ('#6f7f45', '#7b8b4c')))]
CROWNS = [[] for _ in PINE]
CYPB, SCB = [], [[] for _ in SCRUB]
TRUNK = bmesh.new()


def limb(p0, p1, r0, r1):
    a, b = Vector(PL.p(*p0)), Vector(PL.p(*p1))
    dv = b - a
    rot = dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(TRUNK, cap_ends=True, segments=7, radius1=r0 * S, radius2=r1 * S, depth=dv.length, matrix=Matrix.Translation((a + b) / 2) @ rot)


def umbrella_pine(u, v, h, spread, seed):
    """A stone pine: a bare trunk leaning a little, forking high into limbs, each carrying a flat pad of crowns."""
    rr = random.Random(seed)
    z = gz(u, v) - 0.3
    la = rr.uniform(0, 2 * math.pi)
    lean = rr.uniform(0.05, 0.14) * h
    fork = (u + math.cos(la) * lean, v + math.sin(la) * lean, z + h * 0.66)
    limb((u, v, z), fork, 0.3, 0.2)
    tone = rr.randrange(3)
    n = rr.randint(3, 4)
    for i in range(n):
        a = la + 2 * math.pi * i / n + rr.uniform(-0.4, 0.4)
        r = spread * rr.uniform(0.38, 0.62)
        pad = spread * rr.uniform(0.42, 0.55)
        ex, ey = fork[0] + math.cos(a) * r, fork[1] + math.sin(a) * r
        d, lim = math.hypot(ex, ey), RCH - 0.8 - 1.5 * pad                 # a limb near the rim is drawn in, so no crown hangs over the edge
        if d > lim:
            ex, ey = ex * lim / d, ey * lim / d
        end = (ex, ey, z + h * rr.uniform(0.84, 0.95))
        limb(fork, end, 0.16, 0.08)
        for j in range(8):
            b = rr.uniform(0, 2 * math.pi)
            e = rr.uniform(0.0, 0.75) * pad
            CROWNS[(tone + (j % 3 == 0)) % 3].append((PL.p(end[0] + math.cos(b) * e, end[1] + math.sin(b) * e, end[2] + rr.uniform(-0.15, 0.45)).to_tuple(),
                                                      pad * rr.uniform(0.5, 0.72) * S, rr.uniform(0.42, 0.55)))
        CROWNS[tone].append((PL.p(end[0], end[1], end[2] + 0.6).to_tuple(), pad * 0.6 * S, 0.45))


def cypress(u, v, h, r, seed):
    """A cypress: a tall narrow column of crowns, tapering to its tip."""
    rr = random.Random(seed)
    z = gz(u, v) - 0.2
    n = int(h / 0.75)
    for k in range(n):
        t = k / (n - 1)
        rad = r * (1.0 - 0.82 * t ** 1.4) * rr.uniform(0.85, 1.05)
        CYPB.append((PL.p(u + rr.uniform(-0.1, 0.1), v + rr.uniform(-0.1, 0.1), z + 0.9 + t * (h - 1.4)).to_tuple(), rad * S, 1.6))
        for _ in range(2):
            a = rr.uniform(0, 2 * math.pi)
            CYPB.append((PL.p(u + math.cos(a) * rad * 0.55, v + math.sin(a) * rad * 0.55, z + 0.9 + t * (h - 1.4) + rr.uniform(-0.3, 0.3)).to_tuple(),
                         rad * 0.6 * S, 1.4))


def scrub(u, v, z, r, seed, n=4):
    rr = random.Random(seed)
    tone = rr.randrange(3)
    for k in range(n):
        a, e = rr.uniform(0, 2 * math.pi), rr.uniform(0.0, 0.8) * r
        SCB[tone].append((PL.p(u + math.cos(a) * e, v + math.sin(a) * e, z + rr.uniform(0.0, 0.35) * r).to_tuple(), r * rr.uniform(0.45, 0.75) * S, rr.uniform(0.6, 0.85)))


for k, (u, v, h, sp) in enumerate([(12.0, 13.0, 9.5, 6.0), (15.5, 7.0, 9.5, 6.5), (16.0, 0.5, 8.5, 6.0), (13.0, -4.5, 7.5, 5.5), (6.5, 16.0, 9.0, 6.0),
                                   (0.5, 16.5, 10.0, 6.5), (-3.0, 17.5, 9.0, 5.5), (-8.0, 7.6, 8.0, 6.0), (-12.5, 15.5, 8.5, 5.5),
                                   (-5.6, 4.2, 7.5, 5.0), (18.5, -4.0, 7.5, 5.0)]):
    umbrella_pine(u, v, h, sp, 300 + k)
for k, (u, v, h) in enumerate([(9.8, 15.8, 10.5), (11.3, 14.4, 9.0), (-6.4, 10.6, 9.5), (-11.0, 9.0, 8.5), (5.0, 15.5, 9.5), (20.0, -0.5, 7.5)]):
    cypress(u, v, h, 1.0, 400 + k)
for k in range(120):                                                     # scrub on the cliff's face and ledges
    i = rng.randrange(len(CL.P))
    T_ = CL.T[i]
    if T_ < 0.25 * CLIFF_H * S:
        continue
    x, y, nx, ny = CL.F[i][:4]
    bk, wf = CL.bk[i], CL.wf[i]
    zin = land.z_upto(CL, x + nx * (bk - wf), y + ny * (bk - wf))
    ztop = land.z_upto(CL, x + nx * bk, y + ny * bk) + T_
    t = rng.uniform(0.1, 0.95)
    zz = zin - 0.012 + (ztop - zin + 0.012) * t
    dd = bk - wf * (1.0 - t) ** 1.3 - 0.15 * S
    if math.hypot(x + nx * dd, y + ny * dd) > PLINTH_R - 0.12:
        continue
    scrub((x + nx * dd) / S, (y + ny * dd) / S, zz / S, rng.uniform(0.45, 0.9), 600 + k, n=3)
for k in range(260):                                                     # macchia on the slopes and the headland, kept off the church and the path
    u, v = rng.uniform(-24, 24), rng.uniform(-24, 24)
    if math.hypot(u, v) > RCH - 2.5 or inland(u, v) < 3.0 or church_d(u, v) < 3.0 or path_d(u, v) < 1.6:
        continue
    if village_w(u) > 0.2 and inland(u, v) < 11.0 or min(seg_d(u, v, *a, *b) for a, b in zip(FW, FW[1:])) < 2.0:
        continue
    if rng.random() > 0.55:
        continue
    scrub(u, v, gz(u, v) - 0.1, rng.uniform(0.6, 1.2), 900 + k, n=4)
for k in range(70):                                                      # the headland's slope east of the church: macchia in clumps
    u, v = rng.uniform(9.0, 23.0), rng.uniform(-15.0, 9.0)
    if math.hypot(u, v) > RCH - 1.8 or inland(u, v) < 2.0 or church_d(u, v) < 3.5:
        continue
    scrub(u, v, gz(u, v) - 0.1, rng.uniform(0.7, 1.3), 1300 + k, n=5)
for n_, lst in enumerate(CROWNS):
    blob_cloud(f'ohPineCrowns{n_}', PINE[n_], lst, subdivisions=2)
blob_cloud('ohCypresses', CYPM, CYPB, subdivisions=2)
for n_, lst in enumerate(SCB):
    blob_cloud(f'ohScrub{n_}', SCRUB[n_], lst, subdivisions=1)
finish('ohTrunks', TRUNK, M['trunk'], smooth_sides=True)

# ------------------------------------------------------------------ people
KP = Kit(PL)
SPOTS = []
for x, y in ((-6.65, 6.0), (1.5, 6.1), (7.9, 1.6), (-2.0, -6.2)):
    u, v = from_church(x, y)
    SPOTS.append((u, v, gz(u, v)))
for u, v in ((-8.9, 4.4), (-17.0, 2.6), (-11.0, 0.6), (-15.6, 3.6)):
    SPOTS.append((u, v, gz(u, v)))
for t in (3.0, 7.4):
    SPOTS.append((JX + JD[0] * t + JP[0] * 0.3, JY + JD[1] * t + JP[1] * 0.3, JZ))
SPOTS.append((ROW[0], ROW[1], -0.55))                                     # the rower, sitting low in the boat
KP.people(SPOTS, PL.people_scale(1.25), seed=1295)                      # about 2.2 m: a little shorter than a house door

# ------------------------------------------------------------------ turned on the tile
R = Matrix.Rotation(TURN, 4, 'Z')
for ob in list(bpy.data.objects):
    if ob.type in ('MESH', 'CURVE'):
        ob.matrix_world = R @ ob.matrix_world
render('ohrid')
