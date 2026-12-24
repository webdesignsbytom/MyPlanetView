# The abbey church of Saint-Savin-sur-Gartempe in the high-quality look (hq.py, parts.py, scenery.py), laid out in
# metres, every detail built in depth: the Romanesque church of the 11th century on its terrace above the river;
# the west porch tower with its great portal in orders, paired corner buttresses stepping in, blind arcading and the
# belfry's twin openings under a relieving arch, crowned in the 14th century with crocketed corner pinnacles, gablets
# on each face and the octagonal stone spire with its crockets up every arris and three tiers of lucarnes, 77 metres
# to the cross; the hall nave of nine bays under one great slate roof laid in courses, its buttresses, deep
# round-headed windows in their orders and the corbel table under the eaves, the south portal in its frontispiece;
# the transept with its gable windows and apsidioles, the crossing tower with its arcades, twin openings and coursed
# pyramid; the choir, the apse, the ambulatory and its five radiating chapels, each under a coursed cone; all in pale
# limestone; the forecourt at the west; the Gartempe below the terrace between grassy banks, shingle at the
# waterline, reeds and stones; the Pont-Vieux's four pointed arches in voussoirs on piers with cutwaters, its
# parapets and ramps; the path and the road; trees and people.
# The ground is one piece with the base (scenery.py's Land), its surface wrapping over the rounded edge.
# Run: blender -b --factory-startup -P saint-savin.py -- saint-savin-1024.png 1024 saint-savin.blend [samples]
import math, os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery as sc
import hq
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(230)
PL = Plan(0.0272, origin=(28.0, -8.0))
S = PL.S
H = 2.0                                             # the terrace the church stands on, metres over the river's level
LEVEL = -0.003                                      # the river's surface, tile units above G: level with the turf at the rim
ZW = LEVEL / S
WATER = '#4f8796'


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def metres(x, y):
    return x / S + PL.ox, y / S + PL.oy


def nz(x, y, f, s):
    return mnoise.noise(Vector((x * f, y * f, s)))


def yc(X):
    """The Gartempe's middle line."""
    return -33.0 + 1.2 * math.sin(X / 22.0 + 0.4)


def hw(X):
    """Its half width, to the waterline."""
    return 6.2 + 0.5 * math.sin(X / 15.0 + 1.1)


def height(X, Y):
    """The ground, metres: the terrace, the banks down to the river's bed, the meadow over the river rolling a little
    away from the bridge; at the rim the land comes down to the turf top and the bed up to just under the water."""
    d, w = abs(Y - yc(X)), hw(X)
    z = -1.3 + (H + 1.3) * smooth((d - (w - 1.8)) / 4.6)
    if Y < yc(X) - w - 2.8:
        z += 0.35 * nz(X, Y, 0.06, 2.3) * smooth((yc(X) - w - 2.8 - Y) / 6.0) * smooth((abs(X - 15.5) - 6.0) / 6.0)
    r = PL.r(X, Y)
    if z > 0.0:
        z *= smooth((PL.reach - 0.8 - r) / 4.0)
    if z < ZW - 0.1:
        z = ZW - 0.1 - (ZW - 0.1 - z) * smooth((PL.reach - 0.4 - r) / 2.5)
    return z


def wet(X, Y):
    return height(X, Y) < ZW


class Gartempe:
    """The river: its bed, level water to the base's edge in a flat matte cut at the wood's height, and shingle along
    both waterlines as a skin of its own, so its edges are smooth curves and not the ground's faces."""
    order = 1

    def __init__(self, land_):
        self.land = land_
        self.i_side = land_.mat(material('ssWaterSide', sc._shade(WATER, 0.85), 0.75))
        self.i_bed = land_.mat(material('ssBed', '#7d7660', 0.9, vary='#736c57', vary_scale=30.0))
        self.shingle = material('ssShingle', '#a99d84', 0.95, vary='#9a8e76', vary_scale=40.0, bump=0.3, bump_scale=300.0)

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        X, Y = metres(x, y)
        if math.hypot(x, y) > sc.RIM_IN:
            return self.i_side if wet(X, Y) else 0
        if z < LEVEL + 0.002:
            return self.i_bed
        return 0                                                      # grass on the banks, never the earth shade

    def clear(self, x, y, r):
        X, Y = metres(x, y)
        return abs(Y - yc(X)) - r / S > hw(X) + 2.6

    def dress(self):
        self.water()
        self.strand()

    def water(self):
        r_edge, nr, ns = PLINTH_R - 0.005, 200, 640
        bottom = -hq.TURF + 0.002
        mat = material('ssWater', WATER, 0.1, vary=sc._shade(WATER, 1.1), vary_scale=7.0, bump=0.04, bump_scale=40.0, coat=0.5)
        cut = sc._water_cut('ssWaterCut', WATER, LEVEL, bottom)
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
                if abs(Y - yc(X)) > hw(X) + 1.4:
                    continue
                if not (wet(X, Y) or r < sc.RIM_IN - 0.01):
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
        sc._mesh('ssRiver', V, F, [mat, cut], idx, smooth=False)

    def strand(self):
        """Shingle a hair over the ground from under the water to a ragged line up each bank, clipped to the base."""
        rc = sc.RIM_IN - 0.004
        x0, x1 = PL.ox - PL.reach, PL.ox + PL.reach
        n_x, n_t = int((x1 - x0) / 0.3), 10
        V, F = [], []
        for side in (-1.0, 1.0):
            grid = {}
            for i in range(n_x + 1):
                X = x0 + (x1 - x0) * i / n_x
                d0, d1 = hw(X) - 1.2, hw(X) + 0.55 + 0.35 * nz(X, side, 0.35, 5.0)
                for j in range(n_t + 1):
                    tx, ty = PL.xy(X, yc(X) + side * (d0 + (d1 - d0) * j / n_t))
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
        sc._mesh('ssStrand', V, F, [self.shingle], [0] * len(F), smooth=True)


land = Land(base=lambda x, y: height(*metres(x, y)) * S, grass=('#6f9a43', '#79a34a'))
land.add(Gartempe(land))
land.build(rings=420, segs=1260)


def gz(x, y):
    return land.z(*PL.xy(x, y)) / S


# ------------------------------------------------------------------ materials
STONE = cavity(ashlar('ssStone', '#ddd4c1', '#cac0ac', '#d4cab6', 0.5, 0.22, S), 0.02, 0.45)
SPIREM = cavity(ashlar('ssSpire', '#cbc3b2', '#b9b19f', '#c2baa8', 0.5, 0.22, S), 0.02, 0.45)
TRIM = cavity(material('ssTrim', '#e9e2d3', 0.6, vary='#e0d8c8', vary_scale=14, bump=0.05, bump_scale=200), 0.02, 0.45)
SLATE = cavity(material('ssSlate', '#5e6571', 0.55, vary='#555c68', vary_scale=40), 0.02, 0.5)
RIDGEM = material('ssRidge', '#4b515c', 0.5)
GRAVEL = material('ssGravel', '#d9cfba', 0.95, vary='#cdc2ab', vary_scale=60, bump=0.15, bump_scale=400)
BRIDGEM = cavity(ashlar('ssBridge', '#cdbfa3', '#b6a98e', '#c3b69b', 0.6, 0.3, S), 0.02, 0.5)
COPING = cavity(material('ssCoping', '#ddd3bf', 0.7, vary='#d2c8b3', vary_scale=40), 0.02, 0.5)
ROAD = material('ssRoad', '#c4b89f', 0.95, vary='#b8ac93', vary_scale=60, bump=0.2, bump_scale=300)
PEBBLE = material('ssPebble', '#9b927f', 0.9, vary='#8c8371', vary_scale=60)
REED = material('ssReed', '#7f8f4a', 0.8, vary='#6f7f3f', vary_scale=30)


# ------------------------------------------------------------------ helpers
def faces(x0, y0, x1, y1):
    return (((x0 + x1) / 2, y0, 0.0, -1.0), (x1, (y0 + y1) / 2, 1.0, 0.0), ((x0 + x1) / 2, y1, 0.0, 1.0), (x0, (y0 + y1) / 2, -1.0, 0.0))


def arch_at(span, zs, rise, t):
    """A point on an arch, (u, z), from its left springing (t 0) over its crown (t 0.5) to its right (t 1): round
    when its rise is half its span, two-centred and pointed when more."""
    h = span / 2
    c = max(0.0, (rise * rise - h * h) / span)
    R_ = h + c
    th_a = math.acos(-c / R_)
    s_ = t if t <= 0.5 else 1.0 - t
    th = math.pi + (th_a - math.pi) * s_ / 0.5
    u, z = c + R_ * math.cos(th), zs + R_ * math.sin(th)
    return (u, z) if t <= 0.5 else (-u, z)


def arc_pts(span, zs, rise, n=16):
    return [arch_at(span, zs, rise, i / n) for i in range(n + 1)]


def voussoirs(k, role, x, y, nx, ny, span, zs, rise, band, n, d0, d1, gap=0.07):
    """An arch's ring in separate voussoirs standing out of a wall from d0 to d1, a gap between each."""
    for i in range(n):
        ta, tb = i / n, (i + 1) / n
        pa, pb = arch_at(span, zs, rise, ta), arch_at(span, zs, rise, tb)
        qa, qb = arch_at(span + 2 * band, zs, rise + band, ta), arch_at(span + 2 * band, zs, rise + band, tb)

        def mix(p, q, f):
            return (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)
        g_in = gap / max(0.05, math.hypot(pb[0] - pa[0], pb[1] - pa[1]))
        g_out = gap / max(0.05, math.hypot(qb[0] - qa[0], qb[1] - qa[1]))
        k.relief(role, x, y, nx, ny, d0, d1, [mix(pa, pb, g_in), mix(qa, qb, g_out), mix(qb, qa, g_out), mix(pb, pa, g_in)])


def deep(k, x, y, z, w, h, nx, ny, shape='round', depth=0.6, orders=2, fill='glass', t=0.32, sill=True):
    """A window or an opening deep in a wall: its glass (or the dark of a belfry) at the wall's face, its orders of
    arches stepping out round it, the inner standing furthest out, an outer moulding round them and a sill."""
    k.opening(fill, x, y, z, w, h, nx, ny, shape, 0.06)
    for i in range(orders):
        k.relief('trim', x, y, nx, ny, -0.15, depth * (1.0 - 0.4 * i),
                 [(u, z + v) for u, v in Kit.arch_band(w + 2 * t * (i + 1), h + t * (i + 1), w + 2 * t * i, h + t * i, shape)])
    wo, ho = w + 2 * t * orders, h + t * orders
    k.relief('trim', x, y, nx, ny, -0.15, depth * 0.3, [(u, z + v) for u, v in Kit.arch_band(wo + 0.36, ho + 0.18, wo, ho, shape)])
    if sill:
        k.relief('trim', x, y, nx, ny, -0.15, depth + 0.12, [(-wo / 2 - 0.15, z - 0.3), (wo / 2 + 0.15, z - 0.3), (wo / 2 + 0.15, z), (-wo / 2 - 0.15, z)])


def corbels(k, ax, ay, bx, by, z, nx, ny, step=0.95):
    """A corbel table under the eaves from (ax, ay) to (bx, by): a row of moulded corbels standing out of the wall."""
    n = max(1, int(math.hypot(bx - ax, by - ay) / step))
    for i in range(n):
        f = (i + 0.5) / n
        k.side_prism('trim', ax + (bx - ax) * f, ay + (by - ay) * f, nx, ny, 0.32, [(-0.1, z - 0.75), (0.18, z - 0.75), (0.5, z - 0.3), (0.5, z), (-0.1, z)])


def ring_corbels(k, cx, cy, r, z, a0, a1, step=0.9):
    n = max(1, int(r * (a1 - a0) / step))
    for i in range(n):
        a = a0 + (a1 - a0) * (i + 0.5) / n
        k.side_prism('trim', cx + r * math.cos(a), cy + r * math.sin(a), math.cos(a), math.sin(a), 0.3,
                     [(-0.1, z - 0.7), (0.16, z - 0.7), (0.45, z - 0.28), (0.45, z), (-0.1, z)])


def coursed_lathe(name, mat, r0, r1, rise, n, base, lip=0.18, segs=40):
    """A cone or a ring of roof in n courses of slates from radius r0 up to r1, each course's foot standing a lip
    proud of the course under it; closed over at the top when r1 is more than nothing."""
    prof = [(r0 * S, 0.0)]
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        prof.append(((r0 + (r1 - r0) * t0) * S, (rise * t0 + lip) * S))
        prof.append(((r0 + (r1 - r0) * t1) * S, rise * t1 * S))
    if r1 > 0.0:
        prof.append((0.0, rise * S))
    lathe(name, mat, prof, base, segs=segs)


def coursed_pyramid(k, role, cx, cy, half, z, rise, n, lip=0.18):
    """A square pyramid roof in n courses, each course's foot standing a lip proud of the one under it."""
    bm = k.bm(role)
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        a = [bm.verts.new(PL.p(cx + sx * (half * (1 - t0) + lip), cy + sy * (half * (1 - t0) + lip), z + rise * t0)) for sx, sy in corners]
        if i == n - 1:
            tip = bm.verts.new(PL.p(cx, cy, z + rise))
            for j in range(4):
                bm.faces.new((a[j], a[(j + 1) % 4], tip))
        else:
            b = [bm.verts.new(PL.p(cx + sx * half * (1 - t1), cy + sy * half * (1 - t1), z + rise * t1)) for sx, sy in corners]
            for j in range(4):
                bm.faces.new((a[j], a[(j + 1) % 4], b[(j + 1) % 4], b[j]))
        bm.faces.new(list(reversed(a)))


def stone_cross(k, x, y, z, nx, ny, s=1.0):
    """A stone cross on a gable's apex, standing in the wall's plane."""
    k.relief('trim', x, y, nx, ny, -0.18 * s, 0.18 * s, [(-0.16 * s, z), (0.16 * s, z), (0.16 * s, z + 1.6 * s), (-0.16 * s, z + 1.6 * s)])
    k.relief('trim', x, y, nx, ny, -0.18 * s, 0.18 * s, [(-0.55 * s, z + 0.95 * s), (0.55 * s, z + 0.95 * s), (0.55 * s, z + 1.27 * s), (-0.55 * s, z + 1.27 * s)])


# ================================================================== the church, built on the terrace's level and lifted onto it at the end
CHURCH0 = set(bpy.data.objects)
KC = Kit(PL)
HALL, ROOF = 17.0, 26.0                                               # the walls' and the ridges' heights

# ------------------------------------------------------------------ the west porch tower
TX0, TX1, TW, TH = -10.0, 0.0, 5.0, 30.0
TCX = (TX0 + TX1) / 2
TOWER = [(TX0, -TW), (TX1, -TW), (TX1, TW), (TX0, TW)]
KC.box('stone', TX0, -TW, TX1, TW, -0.2, TH)
KC.plinth('trim', TOWER, h=1.2, out=0.4)
for z in (14.0, 21.0):
    KC.string_course('trim', TOWER, z, out=0.32, h=0.4)
KC.cornice('trim', TOWER, TH, out=0.7, h=0.9)
for x, y in TOWER:                                                    # a pair of buttresses at each corner, stepping in
    sx, sy = math.copysign(1.0, x - TCX), math.copysign(1.0, y)
    KC.buttress(x, y - sy * 1.3, sx, 0.0, 1.5, 1.7, 24.0, steps=3, role='stone')
    KC.buttress(x - sx * 1.3, y, 0.0, sy, 1.5, 1.7, 24.0, steps=3, role='stone')
for mx, my, nx, ny in faces(TX0, -TW, TX1, TW):
    tx, ty = -ny, nx
    if nx < 0.5:                                                      # all but the east face, against the nave
        if ny != 0.0:                                                 # the porch's side arches, deep and blind
            deep(KC, mx, my, 0.9, 3.0, 7.2, nx, ny, depth=0.8, orders=2, fill='shade', t=0.4, sill=False)
        for u in (-2.6, 2.6):                                         # the middle stage's blind arcading round a window
            KC.relief('trim', mx + tx * u, my + ty * u, nx, ny, -0.1, 0.3, [(uu, 15.0 + v) for uu, v in Kit.arch_band(1.9, 4.6, 1.3, 4.3, 'round')])
            KC.relief('trim', mx + tx * u, my + ty * u, nx, ny, -0.1, 0.42, [(-0.95, 14.6), (0.95, 14.6), (0.95, 15.0), (-0.95, 15.0)])
        deep(KC, mx, my, 15.6, 1.1, 3.0, nx, ny, depth=0.55, orders=1)
    KC.relief('trim', mx, my, nx, ny, -0.1, 0.35, [(u, 21.7 + v) for u, v in Kit.arch_band(6.6, 7.6, 5.9, 7.25, 'round')])   # the relieving arch
    for u in (-1.45, 1.45):                                           # the belfry's twin openings under it
        deep(KC, mx + tx * u, my + ty * u, 22.4, 1.6, 4.8, nx, ny, depth=0.75, orders=1, fill='dark', t=0.3)
    KC.relief('trim', mx, my, nx, ny, -0.1, 0.5, [(-0.2, 22.2), (0.2, 22.2), (0.2, 25.9), (-0.2, 25.9)])                    # the colonnette between
    KC.relief('trim', mx, my, nx, ny, -0.1, 0.62, [(-0.42, 25.9), (0.42, 25.9), (0.3, 26.4), (-0.3, 26.4)])
    corbels(KC, mx - tx * 4.6, my - ty * 4.6, mx + tx * 4.6, my + ty * 4.6, TH - 0.9, nx, ny, step=0.9)
KC.portal(TX0, 0.0, 0.0, 4.4, 8.0, -1.0, 0.0, orders=3, shape='round', frame='trim', inner='shade', step=0.55)

# ------------------------------------------------------------------ the tower's Gothic crown: pinnacles, gablets, the spire and its lucarnes
for x, y in TOWER:
    KC.pinnacle(x + (TCX - x) * 0.1, y * 0.9, TH, 7.4, 1.4, shaft='spire', top='spire', crockets='spire')
for mx, my, nx, ny in faces(TX0, -TW, TX1, TW):
    tx, ty = -ny, nx
    KC.pediment(mx - tx * 2.5, my - ty * 2.5, mx + tx * 2.5, my + ty * 2.5, TH, 3.6, out=0.3, role='spire', fill='spire')
    KC.relief('trim', mx, my, nx, ny, -0.3, 0.32, [(u, TH + 0.9 + v) for u, v in Kit.arch_band(1.3, 2.2, 0.8, 1.95, 'pointed')])
    KC.opening('dark', mx, my, TH + 0.9, 0.8, 1.95, nx, ny, 'pointed', 0.3)
    for s_ in (-1.0, 1.0):                                            # crockets up the gablet's rakes and a finial on top
        for f in (0.2, 0.45, 0.7):
            u, z = s_ * 2.9 * (1.0 - f), TH + 0.5 + 3.7 * f
            KC.blob('spire', mx + tx * u + nx * 0.2, my + ty * u + ny * 0.2, z + 0.15, 0.3, 0.9)
    KC.blob('spire', mx + nx * 0.1, my + ny * 0.1, TH + 4.55, 0.42, 1.5)
SH = 44.5                                                             # the spire's height over the cornice


def spire_r(z):
    return 4.3 * (1.0 - (z - TH) / SH)


OCT_A = [math.pi / 8 + k * math.pi / 4 for k in range(8)]             # its corners, so a face looks down each side
bm = KC.bm('spire')
ring0 = [bm.verts.new(PL.p(TCX + 4.3 * math.cos(a), 4.3 * math.sin(a), TH - 0.5)) for a in OCT_A]
ring1 = [bm.verts.new(PL.p(TCX + 4.3 * math.cos(a), 4.3 * math.sin(a), TH + 0.6)) for a in OCT_A]
tip = bm.verts.new(PL.p(TCX, 0.0, TH + SH))
for k in range(8):
    bm.faces.new((ring0[k], ring0[(k + 1) % 8], ring1[(k + 1) % 8], ring1[k]))
    bm.faces.new((ring1[k], ring1[(k + 1) % 8], tip))
bm.faces.new(list(reversed(ring0)))
for t in (0.3, 0.62):                                                 # bands round it
    z = TH + SH * t
    KC.solid('trim', [(TCX + (spire_r(z) + 0.2) * math.cos(a), (spire_r(z) + 0.2) * math.sin(a)) for a in OCT_A], z - 0.25, z + 0.25)
for a in OCT_A:                                                       # crockets up every arris
    for k in range(9):
        t = 0.07 + 0.1 * k
        z = TH + SH * t
        rr = spire_r(z) + 0.12
        KC.blob('spire', TCX + rr * math.cos(a), rr * math.sin(a), z, 0.42 * (1.0 - 0.6 * t), 0.8)
for tier, (dz, w, h, out, first) in enumerate(((5.2, 1.5, 2.8, 1.2, 0.0), (17.0, 0.95, 1.8, 0.9, math.pi / 4), (27.0, 0.6, 1.2, 0.6, 0.0))):
    for k in range(4):                                                # three tiers of lucarnes, on alternate faces
        a = first + k * math.pi / 2
        ap = spire_r(TH + dz) * math.cos(math.pi / 8)
        KC.dormer(TCX + ap * math.cos(a), ap * math.sin(a), TH + dz, w, h, math.cos(a), math.sin(a), wall='spire', roof='spire', glass='dark', out=out)
lathe('ssSpireBall', M['iron'], [(0.0, 0.0), (0.45 * S, 0.22 * S), (0.45 * S, 0.62 * S), (0.0, 0.9 * S)], PL.p(TCX, 0.0, TH + SH - 0.2), segs=12, smooth=True)
cylinder('ssSpireCross', M['iron'], 0.09 * S, 2.6 * S, PL.p(TCX, 0.0, TH + SH + 0.5), segs=6)
bar('ssSpireCrossBar', M['iron'], PL.p(TCX - 0.7, 0.0, TH + SH + 2.3), PL.p(TCX + 0.7, 0.0, TH + SH + 2.3), 0.16 * S)

# ------------------------------------------------------------------ the hall nave: nine bays
NX0, NX1, NW = TX1, 42.0, 8.5
NAVE = [(NX0, -NW), (NX1, -NW), (NX1, NW), (NX0, NW)]
BAY = (NX1 - NX0) / 9
PX = NX0 + 4.5 * BAY                                                  # the south portal's bay
KC.box('stone', NX0, -NW, NX1, NW, -0.2, HALL)
KC.plinth('trim', NAVE, h=1.0, out=0.35)
KC.cornice('trim', NAVE, HALL, out=0.7, h=0.75)
for sy in (-1.0, 1.0):
    corbels(KC, NX0 + 0.3, sy * NW, NX1 - 0.3, sy * NW, HALL - 0.75, 0.0, sy)
    for k in range(1, 9):
        KC.buttress(NX0 + k * BAY, sy * NW, 0.0, sy, 1.7, 1.2, 14.6, steps=2, role='stone')
    for k in range(9):
        xc = NX0 + (k + 0.5) * BAY
        if sy < 0 and k == 4:
            deep(KC, xc, sy * NW, 10.4, 1.3, 3.6, 0.0, sy, depth=0.55, orders=2)
        else:
            deep(KC, xc, sy * NW, 5.2, 1.6, 5.6, 0.0, sy, depth=0.65, orders=2)
KC.prism_x('slate', NX0 - 0.2, 47.0, coursed_profile(-NW - 0.9, NW + 0.9, HALL - 0.1, 0.0, ROOF, 10, lip=0.2))
KC.box('ridge', NX0, -0.2, 47.0, 0.2, ROOF - 0.15, ROOF + 0.3)
KC.box('stone', PX - 3.4, -NW - 1.0, PX + 3.4, -NW + 0.1, -0.2, 7.6)                  # the south portal's frontispiece
KC.prism_x('trim', PX - 3.55, PX + 3.55, [(-NW - 1.15, 7.55), (-NW + 0.1, 7.55), (-NW + 0.1, 8.5)])
KC.pediment(PX - 3.4, -NW - 1.0, PX + 3.4, -NW - 1.0, 7.6, 2.3, out=0.25, role='trim', fill='stone')
KC.portal(PX, -NW - 1.0, 0.0, 2.6, 4.8, 0.0, -1.0, orders=3, shape='round', frame='trim', inner='shade', step=0.45)

# ------------------------------------------------------------------ the transept, its gables and apsidioles
RX0, RX1, RY = NX1, 52.0, 14.0
RXC = (RX0 + RX1) / 2
TRANS = [(RX0, -RY), (RX1, -RY), (RX1, RY), (RX0, RY)]
KC.box('stone', RX0, -RY, RX1, RY, -0.2, HALL)
KC.plinth('trim', TRANS, h=1.0, out=0.35)
KC.cornice('trim', TRANS, HALL, out=0.7, h=0.75)
KC.prism_y('slate', -RY - 0.6, RY + 0.6, coursed_profile(RX0 - 0.9, RX1 + 0.9, HALL - 0.1, RXC, ROOF, 10, lip=0.2))
KC.box('ridge', RXC - 0.2, -RY - 0.6, RXC + 0.2, RY + 0.6, ROOF - 0.15, ROOF + 0.3)
for sy in (-1.0, 1.0):
    KC.relief('stone', RXC, sy * RY, 0.0, sy, -0.6, 0.0, [(-5.6, HALL - 0.1), (5.6, HALL - 0.1), (0.0, ROOF - 0.7)])
    for s_ in (-1.0, 1.0):                                            # the gable's raking copings
        KC.relief('trim', RXC, sy * RY, 0.0, sy, -0.6, 0.3, [(s_ * 6.0, HALL - 0.1), (s_ * 5.2, HALL - 0.1), (0.0, ROOF - 0.9), (0.0, ROOF - 0.05)])
    stone_cross(KC, RXC, sy * RY, ROOF - 0.2, 0.0, sy)
    deep(KC, RXC, sy * RY, 6.0, 2.0, 6.4, 0.0, sy, depth=0.75, orders=2)
    deep(KC, RXC, sy * RY, HALL + 1.5, 1.0, 2.4, 0.0, sy, depth=0.45, orders=1)
    for x in (RX0 + 0.95, RX1 - 0.95):
        KC.buttress(x, sy * RY, 0.0, sy, 1.6, 1.3, 15.0, steps=2, role='stone')
    KC.buttress(RX0, sy * (RY - 0.95), -1.0, 0.0, 1.6, 1.3, 15.0, steps=2, role='stone')
    deep(KC, RX0, sy * 11.0, 6.0, 1.5, 5.2, -1.0, 0.0, depth=0.6, orders=2)
    corbels(KC, RX0, sy * (NW + 0.4), RX0, sy * (RY - 0.3), HALL - 0.75, -1.0, 0.0)
    KC.apse(RX1, sy * 11.0, 2.4, 8.5, 2.2, 0.0, wall='stone', roof='slate', trim='trim', recess='dark', bays=3, windows=(0.0,),
            window_w=0.8, window_h=2.4, plinth=0.6, frieze=2)

# ------------------------------------------------------------------ the crossing tower
CT0, CT1, CTH = 44.0, 50.0, 31.0
CTO = [(CT0, -3.0), (CT1, -3.0), (CT1, 3.0), (CT0, 3.0)]
KC.box('stone', CT0, -3.0, CT1, 3.0, HALL, CTH)
KC.string_course('trim', CTO, 25.4, out=0.3, h=0.35)
KC.cornice('trim', CTO, CTH, out=0.6, h=0.7)
for mx, my, nx, ny in faces(CT0, -3.0, CT1, 3.0):
    tx, ty = -ny, nx
    for u in (-1.9, 0.0, 1.9):                                        # blind arcading over the roofs
        KC.relief('trim', mx + tx * u, my + ty * u, nx, ny, -0.1, 0.28, [(uu, 21.9 + v) for uu, v in Kit.arch_band(1.6, 3.1, 1.1, 2.85, 'round')])
    for u in (-1.3, 1.3):                                             # twin openings in the belfry stage
        deep(KC, mx + tx * u, my + ty * u, 26.1, 1.1, 3.3, nx, ny, depth=0.6, orders=1, fill='dark', t=0.28)
    KC.relief('trim', mx, my, nx, ny, -0.1, 0.4, [(-0.17, 26.0), (0.17, 26.0), (0.17, 29.0), (-0.17, 29.0)])
    corbels(KC, mx - tx * 2.8, my - ty * 2.8, mx + tx * 2.8, my + ty * 2.8, CTH - 0.7, nx, ny, step=0.8)
coursed_pyramid(KC, 'slate', (CT0 + CT1) / 2, 0.0, 3.7, CTH - 0.1, 5.4, 7)
lathe('ssCrossingBall', M['iron'], [(0.0, 0.0), (0.3 * S, 0.15 * S), (0.3 * S, 0.45 * S), (0.0, 0.6 * S)], PL.p((CT0 + CT1) / 2, 0.0, CTH + 5.2), segs=10, smooth=True)
cylinder('ssCrossingCross', M['iron'], 0.07 * S, 2.0 * S, PL.p((CT0 + CT1) / 2, 0.0, CTH + 5.7), segs=6)
bar('ssCrossingCrossBar', M['iron'], PL.p((CT0 + CT1) / 2 - 0.5, 0.0, CTH + 7.1), PL.p((CT0 + CT1) / 2 + 0.5, 0.0, CTH + 7.1), 0.12 * S)

# ------------------------------------------------------------------ the chevet: the choir, the apse, the ambulatory and five radiating chapels
CX1, AX, AR = 57.0, 57.0, 6.0
KC.box('stone', RX1, -6.0, CX1, 6.0, -0.2, 15.0)
KC.prism_x('slate', RXC, CX1, coursed_profile(-6.8, 6.8, 14.9, 0.0, 21.0, 7, lip=0.18))
for sy in (-1.0, 1.0):
    deep(KC, 54.5, sy * 6.0, 11.8, 1.0, 2.3, 0.0, sy, depth=0.45, orders=1)
    corbels(KC, RX1 + 0.3, sy * 6.0, CX1, sy * 6.0, 14.3, 0.0, sy)
lathe('ssApse', STONE, [(AR * S, 0.0), (AR * S, 15.2 * S)], PL.p(AX, 0.0, -0.2), segs=40)
lathe('ssApseCornice', TRIM, [(AR * S, 0.0), ((AR + 0.55) * S, 0.2 * S), ((AR + 0.55) * S, 0.55 * S), (AR * S, 0.55 * S)], PL.p(AX, 0.0, 14.5), segs=40)
coursed_lathe('ssApseRoof', SLATE, AR + 0.6, 0.0, 5.2, 6, PL.p(AX, 0.0, 14.95))
ring_corbels(KC, AX, 0.0, AR, 14.4, -math.pi / 2, math.pi / 2)
for k in range(5):
    a = math.radians(-60 + 30 * k)
    deep(KC, AX + AR * math.cos(a), AR * math.sin(a), 11.9, 0.9, 2.2, math.cos(a), math.sin(a), depth=0.4, orders=1)
for k in range(6):
    a = math.radians(-75 + 30 * k)
    KC.turned_box('trim', AX + (AR + 0.1) * math.cos(a), (AR + 0.1) * math.sin(a), 0.5, 0.45, 11.0, 14.4, a)
AMB = 9.4
lathe('ssAmbulatory', STONE, [(AMB * S, 0.0), (AMB * S, 8.8 * S)], PL.p(AX, 0.0, -0.2), segs=56)
lathe('ssAmbCornice', TRIM, [(AMB * S, 0.0), ((AMB + 0.5) * S, 0.2 * S), ((AMB + 0.5) * S, 0.5 * S), (AMB * S, 0.5 * S)], PL.p(AX, 0.0, 8.1), segs=56)
coursed_lathe('ssAmbulatoryRoof', SLATE, AMB + 0.6, AR - 0.1, 3.3, 4, PL.p(AX, 0.0, 8.55))
ring_corbels(KC, AX, 0.0, AMB, 8.1, -math.pi / 2 - 0.25, math.pi / 2 + 0.25)
for d in (-90, -54, -18, 18, 54, 90):
    a = math.radians(d)
    deep(KC, AX + AMB * math.cos(a), AMB * math.sin(a), 2.6, 1.0, 2.8, math.cos(a), math.sin(a), depth=0.45, orders=1)
for k, d in enumerate((-72, -36, 0, 36, 72)):
    a = math.radians(d)
    ca, sa = math.cos(a), math.sin(a)
    cx, cy = AX + 9.6 * ca, 9.6 * sa
    lathe(f'ssChapel{k}', STONE, [(3.0 * S, 0.0), (3.0 * S, 6.4 * S)], PL.p(cx, cy, -0.2), segs=32)
    lathe(f'ssChapelCornice{k}', TRIM, [(3.0 * S, 0.0), (3.4 * S, 0.15 * S), (3.4 * S, 0.42 * S), (3.0 * S, 0.42 * S)], PL.p(cx, cy, 5.8), segs=32)
    coursed_lathe(f'ssChapelRoof{k}', SLATE, 3.45, 0.0, 2.2, 4, PL.p(cx, cy, 6.2), lip=0.16, segs=32)
    ring_corbels(KC, cx, cy, 3.0, 5.8, a - 1.4, a + 1.4, step=0.75)
    for dd in (-50, 0, 50):
        b = a + math.radians(dd)
        deep(KC, cx + 3.0 * math.cos(b), cy + 3.0 * math.sin(b), 2.2, 0.75, 2.1, math.cos(b), math.sin(b), depth=0.35, orders=1)
    for dd in (-25, 25, -75, 75):
        b = a + math.radians(dd)
        KC.turned_box('trim', cx + 3.08 * math.cos(b), cy + 3.08 * math.sin(b), 0.38, 0.36, 0.6, 5.7, b)

KC.build({'stone': STONE, 'spire': SPIREM, 'trim': TRIM, 'slate': SLATE, 'ridge': RIDGEM, 'glass': M['window'], 'dark': M['shadow'],
          'shade': M['shadow'], 'recess': M['shadow'], 'door': M['door'], 'iron': M['iron']}, 'ssC')
LIFT = Matrix.Translation((0.0, 0.0, H * S))
for ob in set(bpy.data.objects) - CHURCH0:
    ob.matrix_world = LIFT @ ob.matrix_world

# ================================================================== the Pont-Vieux
K = Kit(PL)
BX0, BX1 = 12.3, 18.7
PT = 0.6                                                              # the parapets' thickness
BXC = (BX0 + BX1) / 2
YB = yc(BXC)
NA, SPAN, PIER = 4, 3.4, 1.6
LB = NA * SPAN + (NA - 1) * PIER
Y0 = YB - LB / 2
ZS, RISE, DZ, BED = -0.25, 2.05, 3.1, -1.6                          # the arches' springing and rise, the roadway's top, the bed
ARCHES = [Y0 + SPAN / 2 + k * (SPAN + PIER) for k in range(NA)]
PIERS = [Y0 + SPAN + PIER / 2 + k * (SPAN + PIER) for k in range(NA - 1)]
YN0, YN1 = Y0 - 1.2, Y0 + LB + 1.2                                    # the abutments' ends
for yk in ARCHES:
    K.prism_x('bridge', BX0, BX1, [(yk - SPAN / 2, DZ)] + [(yk + u, z) for u, z in arc_pts(SPAN, ZS, RISE, 18)] + [(yk + SPAN / 2, DZ)])
    for x, nx in ((BX0, -1.0), (BX1, 1.0)):
        voussoirs(K, 'coping', x, yk, nx, 0.0, SPAN, ZS, RISE, 0.75, 14, -0.05, 0.24)
for yp in PIERS:
    K.box('bridge', BX0, yp - PIER / 2, BX1, yp + PIER / 2, BED, DZ)
    for x, sx in ((BX0, -1.0), (BX1, 1.0)):                           # the cutwaters, pointed upstream and down, under their hoods
        tri = [(x - sx * 0.1, yp - PIER / 2), (x + sx * 2.4, yp), (x - sx * 0.1, yp + PIER / 2)]
        K.solid('bridge', tri, BED, 1.3)
        K.polygon_roof('coping', tri, (x - sx * 0.1, yp, 2.85), 1.3)
for ya, yb in ((YN0, Y0), (Y0 + LB, YN1)):
    K.box('bridge', BX0, ya, BX1, yb, BED, DZ)
for x0, x1 in ((BX0, BX0 + PT), (BX1 - PT, BX1)):                     # the parapets, their copings, the string course under them
    K.box('bridge', x0, YN0, x1, YN1, DZ, DZ + 0.9)
    K.box('coping', x0 - 0.08, YN0, x1 + 0.08, YN1, DZ + 0.9, DZ + 1.08)
for x, sx in ((BX0, -1.0), (BX1, 1.0)):
    K.box('coping', min(x, x + sx * 0.24), YN0, max(x, x + sx * 0.24), YN1, DZ - 0.38, DZ - 0.02)
K.box('road', BX0 + PT, YN0, BX1 - PT, YN1, DZ - 0.1, DZ + 0.04)
RAMP = 3.4
for ya, s_ in ((YN0, -1.0), (YN1, 1.0)):                              # the ramps down onto each bank
    yb = ya + s_ * RAMP
    K.prism_x('bridge', BX0, BX1, [(ya, H - 0.9), (yb, H - 0.9), (yb, H - 0.05), (ya, DZ)])
    K.prism_x('road', BX0 + PT, BX1 - PT, [(ya, DZ - 0.3), (yb, H - 0.3), (yb, H + 0.04), (ya, DZ + 0.04)])
    for x0, x1 in ((BX0, BX0 + PT), (BX1 - PT, BX1)):
        K.prism_x('bridge', x0, x1, [(ya, DZ - 0.1), (yb, H - 0.1), (yb, H + 0.7), (ya, DZ + 0.9)])
        K.prism_x('coping', x0 - 0.08, x1 + 0.08, [(ya, DZ + 0.9), (yb, H + 0.7), (yb, H + 0.88), (ya, DZ + 1.08)])
        K.box('coping', x0 - 0.1, min(yb, yb - s_ * 0.6), x1 + 0.1, max(yb, yb - s_ * 0.6), H - 0.1, H + 1.05)   # a block at each end

# ------------------------------------------------------------------ the forecourt, the path to the south door, the road over the bridge
FC = []
for k in range(64):                                                   # a rounded oblong, kept off the terrace's fall to the rim
    a = 2 * math.pi * k / 64
    ca, sa = math.cos(a), math.sin(a)
    x = -17.6 + math.copysign(abs(ca) ** 0.25, ca) * 7.6
    y = math.copysign(abs(sa) ** 0.25, sa) * 12.5
    r = PL.r(x, y)
    if r > PL.reach - 5.6:
        f = (PL.reach - 5.6) / r
        x, y = PL.ox + (x - PL.ox) * f, PL.oy + (y - PL.oy) * f
    FC.append(PL.xy(x, y))
slab('ssForecourt', GRAVEL, FC, G + H * S - 0.003, G + H * S + 0.0015, margin=0.005, ground=False)


def ribbon(name, pts, half, mat, lift=0.04):
    """A path laid on the ground along pts (metres), half metres either side, its edges smooth curves, clipped to
    the base's round edge."""
    rc = sc.RIM_IN - 0.004
    dense = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 0.3))
        dense += [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n) for k in range(n)]
    dense.append(pts[-1])
    V, F, outs = [], [], []
    for i, (x, y) in enumerate(dense):
        (ax, ay), (bx, by) = dense[max(0, i - 1)], dense[min(len(dense) - 1, i + 1)]
        L = math.hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / L, (bx - ax) / L
        for s_ in (-1.0, -0.5, 0.0, 0.5, 1.0):
            tx, ty = PL.xy(x + nx * half * s_, y + ny * half * s_)
            r = math.hypot(tx, ty)
            outs.append(r > rc)
            if r > rc:
                tx, ty = tx * rc / r, ty * rc / r
            V.append((tx, ty, G + land.z(tx, ty) + lift * S))
        if i:
            for k in range(4):
                q = (5 * (i - 1) + k, 5 * i + k, 5 * i + k + 1, 5 * (i - 1) + k + 1)
                if sum(outs[v] for v in q) <= 2:
                    F.append(q)
    sc._mesh(name, V, F, [mat], [0] * len(F), smooth=True)


PATH = [(BXC, YN1 + RAMP - 0.2), (BXC + 0.6, YN1 + RAMP + 2.0), (PX - 1.2, -NW - 4.0), (PX, -NW - 1.4)]
ROADS = [(BXC, YN0 - RAMP + 0.2), (BXC - 0.4, YN0 - RAMP - 4.0), (BXC - 2.5, -60.0), (BXC - 5.0, -70.0)]
ribbon('ssPath', PATH, 1.3, GRAVEL)
ribbon('ssRoad', ROADS, 2.0, ROAD)


def near_line(X, Y, pts, m):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L2 = (bx - ax) ** 2 + (by - ay) ** 2
        f = max(0.0, min(1.0, ((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / L2))
        if math.hypot(X - ax - (bx - ax) * f, Y - ay - (by - ay) * f) < m:
            return True
    return False


def busy(X, Y, m=0.0):
    """Whether (X, Y) metres lies on the church, the forecourt, the bridge or a path, m metres round them."""
    return ((-12.5 - m < X < 42.0 + m and abs(Y) < 10.6 + m) or (40.0 - m < X < 54.5 + m and abs(Y) < 16.0 + m)
            or math.hypot(X - AX, Y) < 13.2 + m or (-26.0 - m < X < -9.0 and abs(Y) < 13.5 + m)
            or (BX0 - 2.5 - m < X < BX1 + 2.5 + m and YN0 - RAMP - 0.5 - m < Y < YN1 + RAMP + 0.5 + m)
            or near_line(X, Y, PATH, 1.8 + m) or near_line(X, Y, ROADS, 2.6 + m))


def avoid(x, y, r):
    return busy(*metres(x, y), r / S)


# ------------------------------------------------------------------ reeds and stones along the waterlines
V, F = [], []
for k in range(16):
    side = -1.0 if k % 2 else 1.0
    X0_ = rng.uniform(PL.ox - PL.reach + 6.0, PL.ox + PL.reach - 6.0)
    for j in range(rng.randint(4, 7)):
        X = X0_ + rng.uniform(-2.5, 2.5)
        Y = yc(X) + side * (hw(X) + rng.uniform(-0.2, 0.6))
        if abs(X - BXC) < 5.5 or PL.r(X, Y) > PL.reach - 2.0:
            continue
        tx, ty = PL.xy(X, Y)
        sc._sedge(V, F, tx, ty, land.z(tx, ty), rng.uniform(0.9, 1.4) * S, rng)
sc._mesh('ssReeds', V, F, [REED], [0] * len(F), smooth=True)
n_s = 0
while n_s < 46:
    side = rng.choice((-1.0, 1.0))
    X = rng.uniform(PL.ox - PL.reach + 3.0, PL.ox + PL.reach - 3.0)
    Y = yc(X) + side * (hw(X) + rng.uniform(-0.5, 0.3))
    if abs(X - BXC) < 3.5 or PL.r(X, Y) > PL.reach - 1.6:
        continue
    r = rng.uniform(0.25, 0.55)
    K.blob('pebble', X, Y, max(gz(X, Y), ZW) - 0.3 * r, r, rng.uniform(0.5, 0.75))
    n_s += 1

K.build({'bridge': BRIDGEM, 'coping': COPING, 'road': ROAD, 'pebble': PEBBLE}, 'ssB')

# ------------------------------------------------------------------ trees where they stood, grass drifts, people
for k, (x, y) in enumerate(((-20.0, -21.5), (-4.0, -21.5), (32.0, -21.5), (46.0, -22.0), (-24.0, 20.0), (64.0, 16.0), (8.0, 20.0), (34.0, 22.0),
                            (-8.0, -52.0), (44.0, -50.0))):
    if PL.r(x, y) < PL.reach - 4.0:
        tx, ty = PL.xy(x, y)
        wood(land, (tx, ty, 4.2 * S), kind='broadleaf', size=0.085, density=1.3, cap=6, seed=11 + 7 * k, edge=0.1, gaps=0.1, avoid=avoid)
grass_drifts(land, None, size=0.03, density=1.2, cap=520, seed=23, avoid=avoid)
SPOTS = [(rng.uniform(-20.0, -12.5), rng.uniform(-9.0, 9.0)) for _ in range(8)]
K2 = Kit(PL)
K2.people([(x, y, H + 0.05) for x, y in SPOTS] + [(BXC - 0.9, YB + 2.0, DZ + 0.04), (BXC + 0.8, YB - 3.5, DZ + 0.04),
                                                   (BXC + 1.4, YN1 + RAMP + 3.0, H + 0.05), (PX - 0.6, -NW - 6.5, H + 0.05)],
          PL.people_scale(), seed=230)
K2.build({}, 'ssP')

R = Matrix.Rotation(math.radians(30.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('saint-savin')
