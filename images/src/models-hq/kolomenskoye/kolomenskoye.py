# The Church of the Ascension at Kolomenskoye in the high-quality look (hq.py, parts.py), laid out in
# metres: the white church on its podium and open gallery, the gallery's parapet of panels and its blind
# arcade below, three stairs down in two flights from the west, south and north with their sloping
# parapets, arches under the landings and capped posts at the foot. The cross-shaped body with corner
# pilasters, round-headed portals in their orders under keel-arched hoods, windows under keel hoods, a
# cornice, keel-arched kokoshnik gables in tiers on every arm in front of seamed metal roofs; the
# octagon with pilasters and hooded windows; three staggered tiers of kokoshniks round its top; the tall
# octagonal tent with ribs on its edges and a raised diamond lattice on its faces; the little drum with
# its slits, the cupola and the gold Orthodox cross. Round it a paved apron, paths, the lawn of the high
# bank, old oaks and people.
# Run: blender -b --factory-startup -P kolomenskoye.py -- kolomenskoye-1024.png 1024 kolomenskoye.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1532)
PL = Plan(0.046, origin=(-3.0, -1.5))
S = PL.S
GF = 4.0                 # the gallery's floor
Z1 = 17.0                # the cross-shaped body's cornice
ZO = 27.5                # the octagon's cornice
TB = ZO + 5.4            # the tent's foot
TT = TB + 20.5           # the tent's top
T8 = math.tan(math.pi / 8)

M['koWall'] = cavity(material('koWall', '#f4f1ea', 0.75, vary='#ebe7de', vary_scale=8, bump=0.12, bump_scale=140), 0.03, 0.55)
M['koTrim'] = cavity(material('koTrim', '#efe7d6', 0.65, vary='#e8dfcc', vary_scale=10, bump=0.1, bump_scale=160), 0.02, 0.6)
M['koRecess'] = material('koRecess', '#d8d2c6', 0.8)
M['koBase'] = cavity(ashlar('koBase', '#ece7dc', '#cfc7b9', '#e3ddd1', 1.4, 0.6, S), 0.03, 0.6)
M['koFloor'] = ashlar('koFloor', '#d9d2c4', '#bbb2a2', '#cfc7b8', 1.2, 1.2, S)
M['koStep'] = ashlar('koStep', '#e2dccf', '#c4bcae', '#d9d2c5', 1.5, 0.36, S)
for ax in ('X', 'Y'):
    M['koRoof' + ax] = cavity(banded(material('koRoof' + ax, '#6c7c75', 0.45, vary='#62726b', vary_scale=10, metallic=0.3), ax, 0.314 / (0.6 * S), strength=0.4),
                              0.02, 0.6)
M['koDome'] = material('koDome', '#5c6b66', 0.4, vary='#54625d', vary_scale=8, metallic=0.4)
M['koDoor'] = material('koDoor', '#5a3d28', 0.7)
M['koGlass'] = material('koGlass', '#3b4652', 0.3, vary='#465567', vary_scale=4)
M['koShade'] = material('koShade', '#3a3631', 0.85)
M['koLawn'] = material('koLawn', '#6fa04a', 0.88, vary='#7cae55', vary_scale=12, bump=0.3, bump_scale=200)
M['koPave'] = ashlar('koPave', '#cfc8ba', '#aea595', '#c6bfb0', 1.0, 1.0, S)
M['koGravel'] = material('koGravel', '#d2c7b0', 0.95, vary='#c3b79f', vary_scale=60, bump=0.35, bump_scale=300)

CROSS = [(10.0, -4.5), (10.0, 4.5), (6.5, 4.5), (6.5, 6.5), (4.5, 6.5), (4.5, 10.0), (-4.5, 10.0), (-4.5, 6.5), (-6.5, 6.5), (-6.5, 4.5),
         (-10.0, 4.5), (-10.0, -4.5), (-6.5, -4.5), (-6.5, -6.5), (-4.5, -6.5), (-4.5, -10.0), (4.5, -10.0), (4.5, -6.5), (6.5, -6.5), (6.5, -4.5)]
GAL = offset_outline(CROSS, 4.0)
APRON = offset_outline(CROSS, 6.2)
ARMS = [(1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.0, -1.0)]          # east, north, west, south
STAIRS = [(-1.0, 0.0), (0.0, -1.0), (0.0, 1.0)]                  # west, south, north
RUN = 10.1                                                         # a stair's length from the gallery's edge


# ------------------------------------------------------------------ the ground
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def inside(poly, x, y):
    hit = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            hit = not hit
    return hit


def H(X, Y):
    return 0.25 * math.sin(X / 7.0 + 0.4) * math.sin(Y / 9.0 + 1.1) * min(1.0, max(0.0, (math.hypot(X, Y) - 22.0) / 6.0))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if inside(APRON, X, Y):
        return 1
    for dx, dy in STAIRS:
        along, lat = X * dx + Y * dy, -X * dy + Y * dx
        if along > 13.0 and abs(lat) < 2.6:
            return 2
    return 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['koLawn'], M['koPave'], M['koGravel']], pick, rings=300, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ shared pieces
def keel(w, h, steps=6):
    """A keel arch's outline as (u, z) points from its left foot over its tip to its right foot."""
    r = w / 2
    z0 = max(h - 1.6 * r, 0.0)
    left = [(-r, 0.0), (-r, z0)]
    for j in range(1, steps + 1):
        a = math.pi - math.radians(70.0) * j / steps
        left.append((r * math.cos(a), z0 + r * math.sin(a)))
    (px, pz) = left[-1]
    cx, cz = -0.05 * r, pz + 0.106 * r
    for t in (0.3, 0.55, 0.8):
        left.append(((1 - t) ** 2 * px + 2 * (1 - t) * t * cx, (1 - t) ** 2 * pz + 2 * (1 - t) * t * cz + t * t * h))
    return left + [(0.0, h)] + [(-u, z) for u, z in reversed(left)]


def keel_band(wo, ho, wi, hi):
    return keel(wo, ho) + list(reversed(keel(wi, hi)))


def lift(pts, z):
    return [(u, z + v) for u, v in pts]


def kokoshnik(x, y, nx, ny, z, w, h):
    """A keel-arched gable: its white face, its moulded rim and its shaded field."""
    K.relief('wall', x, y, nx, ny, -0.5, 0.2, lift(keel(w, h), z))
    K.relief('trim', x, y, nx, ny, -0.1, 0.42, lift(keel_band(w, h, w - 0.5, h - 0.45), z))
    K.relief('recess', x, y, nx, ny, -0.1, 0.3, lift(keel(w - 1.0, h - 0.95), z))


def hooded(x, y, nx, ny, z, w, h):
    """A round-headed window under a keel-arched hood."""
    K.window(x, y, z, w, h, nx, ny, shape='round', frame='trim', glass='glass', bars=False)
    K.relief('trim', x, y, nx, ny, -0.1, 0.4, lift(keel_band(w + 1.0, w * 0.9 + 1.4, w + 0.6, w * 0.9 + 1.0), z + h - w / 2 - 0.2))


def octagon(a, rot=0.0):
    R = a / math.cos(math.pi / 8)
    return [(R * math.cos(rot + math.pi / 8 + k * math.pi / 4), R * math.sin(rot + math.pi / 8 + k * math.pi / 4)) for k in range(8)]


def frustum(role, a0, a1, z0, z1, rot=0.0):
    """An octagonal prism or tapering octagon, apothem a0 at z0 and a1 at z1."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(x, y, z1)) for x, y in octagon(a1, rot)], [bm.verts.new(PL.p(x, y, z0)) for x, y in octagon(a0, rot)])


def faces(a, rot=0.0):
    """Each face of an octagon as (its middle x, y, its normal nx, ny)."""
    return [(a * math.cos(rot + k * math.pi / 4), a * math.sin(rot + k * math.pi / 4), math.cos(rot + k * math.pi / 4), math.sin(rot + k * math.pi / 4))
            for k in range(8)]


def edges(poly):
    """Each edge of an anticlockwise outline as (start, end, its outward normal, its length)."""
    out = []
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        ln = math.hypot(bx - ax, by - ay)
        out.append(((ax, ay), (bx, by), ((by - ay) / ln, -(bx - ax) / ln), ln))
    return out


# ------------------------------------------------------------------ the podium, its gallery and parapet
K.solid('base', GAL, -0.3, GF)
K.solid('floor', offset_outline(GAL, -0.02), GF - 0.1, GF + 0.06)
K.band('trim', GAL, -0.3, 0.5, 0.2)
K.band('trim', GAL, GF - 0.45, GF - 0.1, 0.25)


def gap_at(a, n, ln):
    """Where along an edge a stair leaves the gallery: (from, to) or nothing."""
    for dx, dy in STAIRS:
        if abs(n[0] - dx) < 1e-6 and abs(n[1] - dy) < 1e-6 and ln > 16.0:
            return ((ln / 2 - 2.0, ln / 2 + 2.0),)
    return ()


for a, b, n, ln in edges(GAL):
    d = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln)
    gaps = gap_at(a, n, ln)
    cuts = [0.0] + [v for g in gaps for v in g] + [ln]
    for t0, t1 in zip(cuts[::2], cuts[1::2]):
        p0 = (a[0] + d[0] * t0, a[1] + d[1] * t0)
        p1 = (a[0] + d[0] * t1, a[1] + d[1] * t1)
        K.solid('wall', [p0, p1, (p1[0] - n[0] * 0.45, p1[1] - n[1] * 0.45), (p0[0] - n[0] * 0.45, p0[1] - n[1] * 0.45)], GF, GF + 1.15)
        K.solid('trim', [(p0[0] + n[0] * 0.1, p0[1] + n[1] * 0.1), (p1[0] + n[0] * 0.1, p1[1] + n[1] * 0.1),
                         (p1[0] - n[0] * 0.55, p1[1] - n[1] * 0.55), (p0[0] - n[0] * 0.55, p0[1] - n[1] * 0.55)], GF + 1.15, GF + 1.35)
        k = int((t1 - t0) / 1.5)
        for j in range(k):
            t = t0 + (t1 - t0) * (j + 0.5) / k
            px, py = a[0] + d[0] * t, a[1] + d[1] * t
            K.opening('recess', px, py, GF + 0.3, 0.9, 0.6, n[0], n[1], 'rect', 0.2)
    k = int(ln / 2.7)
    for j in range(k):
        t = ln * (j + 0.5) / k
        if any(g0 - 1.2 < t < g1 + 1.2 for g0, g1 in gaps):
            continue
        K.opening('recess', a[0] + d[0] * t, a[1] + d[1] * t, 0.5, 1.5, 2.6, n[0], n[1], 'round', 0.24)
for x, y in GAL:
    K.box('wall', x - 0.35, y - 0.35, x + 0.35, y + 0.35, GF, GF + 1.6)
    K.solid('trim', [(x + 0.45 * math.cos(a), y + 0.45 * math.sin(a)) for a in (0.0, math.pi / 2, math.pi, 3 * math.pi / 2)], GF + 1.6, GF + 1.75)

# ------------------------------------------------------------------ the stairs: two flights, a landing, parapets, posts
NS, TR, RS = 11, 0.36, GF / 22
for dx, dy in STAIRS:
    ex, ey = dx * 14.0, dy * 14.0
    tx, ty = -dy, dx

    def P(a, u):
        return (ex + dx * a + tx * u, ey + dy * a + ty * u)

    def quad(role, a0, a1, u0, u1, z0, z1):
        K.solid(role, [P(a0, u0), P(a1, u0), P(a1, u1), P(a0, u1)], z0, z1)

    for k in range(NS):
        quad('step', TR * k - 0.01, TR * (k + 1), -2.0 - 0.01 * (k % 2), 2.0 + 0.01 * (k % 2), -0.3, GF - RS * (k + 1))
    L0 = TR * NS
    quad('step', L0 - 0.01, L0 + 2.2, -2.0, 2.0, -0.3, GF - RS * (NS + 1))
    for k in range(NS):
        a0 = L0 + 2.2 + TR * k
        quad('step', a0 - 0.01, a0 + TR, -2.0 - 0.01 * (k % 2), 2.0 + 0.01 * (k % 2), -0.3, GF - RS * (NS + 2 + k))
    prof = [(-0.3, -0.3), (RUN + 0.4, -0.3), (RUN + 0.4, 1.0), (L0 + 2.2, GF - RS * (NS + 1) + 1.0), (L0, GF - RS * (NS + 1) + 1.0), (-0.3, GF + 1.15)]
    for u0, u1 in ((-2.55, -2.0), (2.0, 2.55)):
        bm = K.bm('wall')
        add_prism(bm, [bm.verts.new(PL.p(*P(a, u1), z)) for a, z in prof], [bm.verts.new(PL.p(*P(a, u0), z)) for a, z in prof])
        bm = K.bm('trim')
        top = [(RUN + 0.5, 0.95), (L0 + 2.2, GF - RS * (NS + 1) + 0.95), (L0, GF - RS * (NS + 1) + 0.95), (-0.3, GF + 1.1),
               (-0.3, GF + 1.3), (L0, GF - RS * (NS + 1) + 1.15), (L0 + 2.2, GF - RS * (NS + 1) + 1.15), (RUN + 0.5, 1.15)]
        add_prism(bm, [bm.verts.new(PL.p(*P(a, u1 + 0.08), z)) for a, z in top], [bm.verts.new(PL.p(*P(a, u0 - 0.08), z)) for a, z in top])
        side = 1.0 if u0 > 0 else -1.0
        ox, oy = P(L0 + 1.1, u1 if u0 > 0 else u0)
        K.opening('shade', ox, oy, 0.0, 1.4, 1.5, tx * side, ty * side, 'round', 0.3)
        px, py = P(RUN + 0.1, (u0 + u1) / 2)
        K.box('wall', px - 0.45, py - 0.45, px + 0.45, py + 0.45, -0.3, 1.7)
        K.box('trim', px - 0.55, py - 0.55, px + 0.55, py + 0.55, 1.7, 1.9)
        lathe(f'postCap{dx:.0f}{dy:.0f}{side:.0f}', M['koTrim'], [(0.6 * S, 0.0), (0.0, 0.8 * S)], PL.p(px, py, 1.9), segs=4)

# ------------------------------------------------------------------ the cross-shaped body
K.solid('wall', CROSS, -0.3, Z1)
K.band('trim', CROSS, GF - 0.1, GF + 0.7, 0.3)
K.cornice('trim', CROSS, Z1, out=0.6, h=0.9)
K.band('trim', CROSS, Z1 - 2.6, Z1 - 2.2, 0.2)
for a, b, n, ln in edges(CROSS):
    d = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln)
    K.pilasters(a[0] + d[0] * 0.45, a[1] + d[1] * 0.45, b[0] - d[0] * 0.45, b[1] - d[1] * 0.45, 1, GF + 0.7, Z1 - 2.6, w=0.9, out=0.25)
for nx, ny in ARMS:
    tx, ty = -ny, nx
    ex, ey = nx * 10.0, ny * 10.0
    if (nx, ny) == (1.0, 0.0):
        hooded(ex, ey, nx, ny, GF + 2.2, 1.4, 3.0)
    else:
        K.portal(ex, ey, GF + 0.06, 2.2, 4.0, nx, ny, orders=3, shape='round', frame='trim', inner='recess', door='door', step=0.45)
        K.relief('trim', ex, ey, nx, ny, -0.1, 1.35, lift(keel_band(5.6, 6.0, 5.0, 5.4), GF + 2.0))
    hooded(ex, ey, nx, ny, GF + 7.6, 1.5, 3.2)
    for side in (-1.0, 1.0):
        hooded(ex - nx * 1.75 + tx * side * 4.5, ey - ny * 1.75 + ty * side * 4.5, tx * side, ty * side, GF + 5.2, 1.2, 2.8)
    # the tiers of gables on the arm, its roof behind them
    for u in (-3.0, 0.0, 3.0):
        kokoshnik(ex + tx * u, ey + ty * u, nx, ny, Z1, 3.0, 2.9)
    for side in (-1.0, 1.0):
        kokoshnik(ex - nx * 1.75 + tx * side * 4.5, ey - ny * 1.75 + ty * side * 4.5, tx * side, ty * side, Z1, 3.3, 2.8)
    kokoshnik(nx * 9.0, ny * 9.0, nx, ny, Z1 + 0.4, 7.6, 5.6)
    prof = [(-4.85, Z1 - 0.25), (4.85, Z1 - 0.25), (0.0, Z1 + 4.4)]
    if nx:
        K.prism_x('roofX', min(0.0, nx * 10.3), max(0.0, nx * 10.3), prof)
    else:
        K.prism_y('roofY', min(0.0, ny * 10.3), max(0.0, ny * 10.3), prof)
for x, y, nx, ny in faces(6.0, math.pi / 4)[::2]:
    kokoshnik(x, y, nx, ny, Z1, 4.0, 3.4)
K.solid('roofX', [(-6.6, -6.6), (6.6, -6.6), (6.6, 6.6), (-6.6, 6.6)], Z1 - 0.3, Z1 + 0.15)

# ------------------------------------------------------------------ the octagon and its three tiers of kokoshniks
frustum('wall', 6.0, 6.0, Z1 - 0.5, ZO)
K.cornice('trim', octagon(6.0), ZO, out=0.5, h=0.7)
K.band('trim', octagon(6.0), ZO - 3.2, ZO - 2.85, 0.15)
for k, (x, y, nx, ny) in enumerate(faces(6.0)):
    hw = 6.0 * T8
    K.relief('trim', x, y, nx, ny, -0.2, 0.25, [(-hw - 0.05, Z1), (-hw + 0.75, Z1), (-hw + 0.75, ZO - 0.7), (-hw - 0.05, ZO - 0.7)])
    K.relief('trim', x, y, nx, ny, -0.2, 0.25, [(hw - 0.75, Z1), (hw + 0.05, Z1), (hw + 0.05, ZO - 0.7), (hw - 0.75, ZO - 0.7)])
    if k % 2:
        hooded(x, y, nx, ny, Z1 + 4.2, 1.3, 3.6)
    else:
        K.window(x, y, Z1 + 8.1, 1.1, 1.1, nx, ny, shape='round', frame='trim', glass='glass', sill=False, bars=False)
for x, y, nx, ny in faces(6.0):
    kokoshnik(x, y, nx, ny, ZO, 4.6, 3.0)
frustum('wall', 5.3, 5.3, ZO - 0.2, ZO + 2.2)
frustum('roofX', 5.4, 4.9, ZO + 2.2, ZO + 2.5)
for x, y, nx, ny in faces(5.3, math.pi / 8):
    kokoshnik(x, y, nx, ny, ZO + 1.7, 4.0, 2.8)
frustum('wall', 4.7, 4.7, ZO + 1.7, ZO + 4.0, math.pi / 8)
frustum('roofX', 4.8, 4.3, ZO + 4.0, ZO + 4.25, math.pi / 8)
for x, y, nx, ny in faces(4.7):
    kokoshnik(x, y, nx, ny, ZO + 3.5, 3.5, 2.6)
frustum('wall', 4.4, 4.4, ZO + 3.5, TB)
K.band('trim', octagon(4.4), TB - 0.25, TB + 0.3, 0.35)

# ------------------------------------------------------------------ the tent: its faces, edge ribs and diamond lattice
A0, A1 = 4.4, 1.15
SLOPE = (A0 - A1) / (TT - TB)
frustum('wall', A0, A1, TB, TT)


def tent_point(phi, s, t, out):
    a = A0 + (A1 - A0) * t
    hw = a * T8
    nl = math.hypot(1.0, SLOPE)
    x = a * math.cos(phi) - s * hw * math.sin(phi) + math.cos(phi) * out / nl
    y = a * math.sin(phi) + s * hw * math.cos(phi) + math.sin(phi) * out / nl
    return Vector((x, y, TB + (TT - TB) * t + SLOPE * out / nl))


def strip(role, phi, pts, w, th):
    """A raised strip along the tent's face through (s, t) points, w wide and th proud."""
    bm = K.bm(role)
    for (s0, t0), (s1, t1) in zip(pts, pts[1:]):
        p0, p1 = tent_point(phi, s0, t0, 0.0), tent_point(phi, s1, t1, 0.0)
        n = (tent_point(phi, s0, t0, 1.0) - p0).normalized()
        side = n.cross(p1 - p0).normalized() * (w / 2)

        def end(p):
            return [bm.verts.new(PL.p(*(p + v))) for v in (-side + n * th, side + n * th, side - n * 0.06, -side - n * 0.06)]
        add_prism(bm, end(p1), end(p0))


KAPPA, GAP = 6.0, 0.62
for k in range(8):
    phi = k * math.pi / 4
    for sign in (-1.0, 1.0):
        c = -1.0 - KAPPA
        while c < 1.0:
            ta, tb = max(0.0, (-1.0 - c) / KAPPA), min(1.0, (1.0 - c) / KAPPA)
            if tb - ta > 0.02:
                n = max(2, int((tb - ta) / 0.05) + 1)
                ts = [ta + (tb - ta) * j / n for j in range(n + 1)]
                strip('trim', phi, [(sign * (c + KAPPA * t), t) for t in ts], 0.24, 0.12)
            c += GAP
    for s_edge in (-0.97, 0.97):
        strip('trim', phi, [(s_edge, j / 20) for j in range(21)], 0.42, 0.26)

# ------------------------------------------------------------------ the drum, the cupola and the cross
frustum('wall', 1.4, 1.4, TT - 0.4, TT + 2.8)
for x, y, nx, ny in faces(1.4):
    K.opening('shade', x, y, TT + 0.5, 0.35, 1.5, nx, ny, 'round', 0.25)
K.band('trim', octagon(1.4), TT + 2.6, TT + 3.0, 0.25)
lathe('cupola', M['koDome'], [(r * S, z * S) for r, z in ((1.35, 0.0), (1.7, 0.6), (1.85, 1.2), (1.6, 1.9), (0.9, 2.6), (0.35, 3.1), (0.15, 3.5), (0.0, 3.6))],
      PL.p(0.0, 0.0, TT + 3.0), segs=32, smooth=True)
CZ = TT + 6.4
K.box('gold', -0.1, -0.1, 0.1, 0.1, CZ, CZ + 3.4)
K.box('gold', -0.85, -0.08, 0.85, 0.08, CZ + 2.25, CZ + 2.45)
K.box('gold', -0.45, -0.08, 0.45, 0.08, CZ + 2.85, CZ + 3.0)
K.turned_box('gold', 0.0, 0.0, 1.1, 0.16, CZ + 0.85, CZ + 1.05, 0.0)

# ------------------------------------------------------------------ old oaks on the high bank, people
spots = []
for k, (ang, rad, h) in enumerate(((-35, 27.0, 10.5), (-5, 26.5, 11.5), (25, 27.0, 10.0), (55, 26.0, 12.0), (85, 27.0, 10.5), (115, 26.5, 11.0))):
    x, y = PL.ox + rad * math.cos(math.radians(ang)), PL.oy + rad * math.sin(math.radians(ang))
    if PL.r(x, y) < PL.reach - 4.0:
        tree(f'oak{k}', *PL.xy(x, y), h=h * S, r=3.4 * S, mat='leaf', z=PL.p(0, 0, H(x, y)).z)
spots += [(-12.5, 3.0, GF + 0.06), (-11.8, -6.5, GF + 0.06), (2.0, -12.6, GF + 0.06), (8.0, -12.0, GF + 0.06), (12.5, 2.0, GF + 0.06), (-8.0, 12.0, GF + 0.06),
          (-17.0, 0.8, GF - RS * 8), (-20.3, -0.9, GF - RS * 13), (0.6, -16.5, GF - RS * 7), (-1.0, -22.5, GF - RS * 18),
          (-26.0, 0.5), (-28.5, -1.0), (0.8, -27.0), (-16.0, -14.0), (-13.0, -18.5), (15.0, -17.0), (-19.0, 13.0), (18.5, 6.0)]
K.people(spots, PL.people_scale(), seed=1532)

K.build({'wall': M['koWall'], 'trim': M['koTrim'], 'recess': M['koRecess'], 'base': M['koBase'], 'floor': M['koFloor'], 'step': M['koStep'],
         'roofX': M['koRoofX'], 'roofY': M['koRoofY'], 'door': M['koDoor'], 'glass': M['koGlass'], 'shade': M['koShade'], 'gold': M['gold']})

R = Matrix.Rotation(math.radians(20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('kolomenskoye')
