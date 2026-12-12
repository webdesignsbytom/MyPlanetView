# The Kandariya Mahadeva temple at Khajuraho in the high-quality look (hq.py), laid out in metres: the
# great platform with its moulded sides and the steps up to it; the temple on its own high base, its
# walls stepped out in projections and banded with carved courses; the open balconies along the halls
# and round the sanctum, each with its sloping parapet, pillars and deep eave; the roofs of the porch
# and the halls rising one behind another, each a stack of horizontal tiers crowned by a ribbed bell,
# up to the great spire over the sanctum with its half-spires and little spirelets clustered on its
# sides like a range of peaks, and the ribbed amalaka and pot on top; the lawns, paths, flame trees and
# people round it. (The figure carvings are left out: the carved courses are texture only.)
# Run: blender -b --factory-startup -P khajuraho.py -- khajuraho-1024.png 1024 khajuraho.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(2311)
M['khSand'] = material('khajurahoSand', '#dab48b', 0.85, vary='#cda57b', vary_scale=18, bump=0.35, bump_scale=160)
M['khCarved'] = material('khajurahoCarved', '#c49c72', 0.9, vary='#a9835b', vary_scale=140, bump=0.9, bump_scale=380)
M['khSpire'] = banded(material('khajurahoSpire', '#d7af85', 0.85, vary='#c89f76', vary_scale=26, bump=0.45, bump_scale=260), 'Z', 9.0, 0.25)
M['khDark'] = material('khajurahoDark', '#36261c', 0.9)
M['khLawn'] = material('khajurahoLawn', '#68aa42', 0.85, vary='#78b84f', vary_scale=12)
M['khPath'] = material('khajurahoPath', '#d6c29a', 0.9, vary='#c9b48c', vary_scale=40)
M['bloom'] = material('flameTree', '#e0652c', 0.75, vary='#f0913c', vary_scale=20, bump=0.3, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['khLawn']

S = 0.042               # metres to the tile's units
XO, YO = 7.0, 0.0       # the layout's middle moved to the tile's
Z0 = G + 0.004
RC = (PLINTH_R - 0.006) / S
JZ = 3.2                # the platform's top
AZ = 6.4                # the temple's base: its floor
EZ = 10.4               # the balconies' eaves
WZ = 11.9               # the walls' cornice
ZB = 12.8               # where the roofs begin


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def Q(x, y):
    q = P(x, y, 0.0)
    return (q.x, q.y)


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def offset_poly(pts, d):
    """A square-cornered outline (anticlockwise) grown by d on every side."""
    out = []
    for i in range(len(pts)):
        (ax, ay), (bx, by), (cx_, cy_) = pts[i - 1], pts[i], pts[(i + 1) % len(pts)]
        e1 = Vector((bx - ax, by - ay)).normalized()
        e2 = Vector((cx_ - bx, cy_ - by)).normalized()
        out.append((bx + (e1.y + e2.y) * d, by - (e1.x + e2.x) * d))
    return out


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def ratha(cx, cy, hx, hy, f=1.0):
    """A plan stepped out in projections, as a Nagara temple's: the corners, a projection either side,
    the broad middle one standing furthest out, notches between (anticlockwise; always 68 points)."""
    m = min(hx, hy)
    pts = []
    for k, (L, H) in enumerate(((hx, hy), (hy, hx), (hx, hy), (hy, hx))):
        kw, nw, bw = 0.3 * m, 0.08 * m, 0.3 * L
        p, b, r = 0.07 * m * f, 0.16 * m * f, 0.05 * m * f
        segs = [(-L, -L + kw, 0.0), (-L + kw, -L + kw + nw, -r), (-L + kw + nw, -bw - nw, p), (-bw - nw, -bw, -r), (-bw, bw, b),
                (bw, bw + nw, -r), (bw + nw, L - kw - nw, p), (L - kw - nw, L - kw, -r), (L - kw, L, 0.0)]
        side = []
        for s0, s1, off in segs:
            side += [(s0, off), (s1, off)]
        for s, off in side[1:]:
            d = H + off
            pts.append([(cx + s, cy - d), (cx + d, cy + s), (cx - s, cy + d), (cx - d, cy - s)][k])
    return pts


def rev(bm, cx, cy, z0, prof, segs=24, lobes=0):
    """A turned solid from (radius, height, lobe depth) rings: an amalaka's ribs."""
    rings = []
    for r, dz, a in prof:
        rings.append([bm.verts.new(P(cx + r * (1 + a * math.cos(lobes * t)) * math.cos(t), cy + r * (1 + a * math.cos(lobes * t)) * math.sin(t), z0 + dz))
                      for t in (2 * math.pi * k / segs for k in range(segs))])
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(segs):
            bm.faces.new((a_[k], a_[(k + 1) % segs], b_[(k + 1) % segs], b_[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


st, cv, dk, sp, am = (bmesh.new() for _ in range(5))
BEFORE = set(bpy.data.objects)


def crown(cx, cy, a, z, k=1.0):
    """The neck, the ribbed amalaka, a smaller one and the pot on top."""
    rev(st, cx, cy, z, ((0.62 * a, 0.0, 0), (0.55 * a, 0.45 * k, 0)), segs=24)
    rev(am, cx, cy, z + 0.45 * k, ((0.6 * a, 0.0, 0.0), (1.0 * a, 0.3 * k, 0.06), (1.08 * a, 0.62 * k, 0.08), (1.0 * a, 0.95 * k, 0.06), (0.55 * a, 1.2 * k, 0.0)),
        segs=96, lobes=24)
    rev(am, cx, cy, z + 1.65 * k, ((0.32 * a, 0.0, 0.0), (0.45 * a, 0.18 * k, 0.07), (0.45 * a, 0.36 * k, 0.07), (0.28 * a, 0.52 * k, 0.0)), segs=48, lobes=16)
    zt = z + 2.17 * k
    lathe(f'kalasha{cx:.0f}_{cy:.0f}_{z:.0f}', M['khSand'], [(r * S, q * S) for r, q in ((0.22 * a, 0.0), (0.4 * a, 0.3 * k), (0.4 * a, 0.5 * k), (0.16 * a, 0.8 * k),
                                                                                       (0.22 * a, 0.95 * k), (0.07 * a, 1.15 * k), (0.11 * a, 1.4 * k), (0.0, 1.8 * k))],
          P(cx, cy, zt), segs=24, smooth=True)


def nagara(cx, cy, hw, z0, h, storeys, top=0.42, f=1.0, cap=True):
    """A curved Nagara spire on a stepped plan: storeys of courses, each with its projecting moulding,
    narrowing in a curve to the neck; returns its half-width at the top."""
    def w(t):
        return hw * (1.0 - (1.0 - top) * t ** 1.6)
    rings = []
    for k in range(storeys):
        ta = k / storeys
        za, dz = z0 + h * ta, h / storeys
        tb = ta + 0.18 / storeys
        rings += [(za, w(ta)), (za, w(ta) * 1.045), (za + 0.18 * dz, w(tb) * 1.045), (za + 0.18 * dz, w(tb))]
    rings.append((z0 + h, w(1.0)))
    vs = [[sp.verts.new(P(x, y, z)) for x, y in ratha(cx, cy, r, r, f)] for z, r in rings]
    n = len(vs[0])
    for a_, b_ in zip(vs, vs[1:]):
        for k in range(n):
            sp.faces.new((a_[k], a_[(k + 1) % n], b_[(k + 1) % n], b_[k]))
    sp.faces.new(list(reversed(vs[0])))
    sp.faces.new(vs[-1])
    if cap:
        crown(cx, cy, w(1.0) * 1.3, z0 + h, k=max(0.35, hw / 5.6 * 1.25))
    return w(1.0)


def grown(x0, x1, y0, y1):
    """A part's plan as a function of how far it is grown (mouldings stand out from the wall)."""
    return lambda d: rect(x0 - d, x1 + d, y0 - d, y1 + d)


def bands(plan, z0, z1):
    """A wall's carved courses between plain mouldings, with the cornice on top."""
    prism(cv, plan(0.0), z0, WZ + 0.1)
    prism(st, plan(0.15), z0, z0 + 0.6)
    prism(st, plan(0.12), 8.9, 9.35)
    prism(st, plan(0.35), WZ, z1)


def base(plan):
    """The temple's own high base under a part: mouldings, a carved course, the top moulding."""
    prism(st, plan(0.9), JZ, JZ + 0.6)
    prism(cv, plan(0.55), JZ + 0.6, AZ - 0.5)
    prism(st, plan(0.8), AZ - 0.5, AZ)


def balcony(x0, x1, y0, y1, open_sides, parapet_sides=None):
    """An open balcony: the sloping parapet, its pillars, the dark hall behind them, the deep eave and
    the carved course and cornice over it. Sides: 'S' (-y), 'N' (+y), 'E' (-x), 'W' (+x)."""
    parapet_sides = open_sides if parapet_sides is None else parapet_sides
    t = 0.35
    for sd in parapet_sides:
        a, b, c, d = {'S': (x0, x1, y0, y0 + t), 'N': (x0, x1, y1 - t, y1), 'E': (x0, x0 + t, y0, y1), 'W': (x1 - t, x1, y0, y1)}[sd]
        mbox(cv, a, b, c, d, AZ, AZ + 1.0)
        g = 0.25
        a2, b2, c2, d2 = {'S': (x0 - g, x1 + g, y0 - g, y0 + t), 'N': (x0 - g, x1 + g, y1 - t, y1 + g), 'E': (x0 - g, x0 + t, y0 - g, y1 + g), 'W': (x1 - t, x1 + g, y0 - g, y1 + g)}[sd]
        mbox(st, a2, b2, c2, d2, AZ + 1.0, AZ + 1.3)
    ins = {sd: 0.7 for sd in open_sides}
    mbox(dk, x0 + ins.get('E', 0.0), x1 - ins.get('W', 0.0), y0 + ins.get('S', 0.0), y1 - ins.get('N', 0.0), AZ + 0.9, EZ + 0.05)
    pw = 0.5
    pil = set()
    for sd in open_sides:
        if sd in 'SN':
            yy = y0 + pw / 2 + 0.05 if sd == 'S' else y1 - pw / 2 - 0.05
            k = max(2, round((x1 - x0) / 1.6) + 1)
            for i in range(k):
                pil.add((round(x0 + pw / 2 + 0.05 + (x1 - x0 - pw - 0.1) * i / (k - 1), 3), round(yy, 3)))
        else:
            xx = x0 + pw / 2 + 0.05 if sd == 'E' else x1 - pw / 2 - 0.05
            k = max(2, round((y1 - y0) / 1.6) + 1)
            for i in range(k):
                pil.add((round(xx, 3), round(y0 + pw / 2 + 0.05 + (y1 - y0 - pw - 0.1) * i / (k - 1), 3)))
    for x, y in pil:
        mbox(st, x - pw / 2, x + pw / 2, y - pw / 2, y + pw / 2, AZ + 1.3, EZ)
        mbox(st, x - pw / 2 - 0.1, x + pw / 2 + 0.1, y - pw / 2 - 0.1, y + pw / 2 + 0.1, EZ - 0.35, EZ)
    outl = rect(x0, x1, y0, y1)
    add_prism(st, [st.verts.new(P(x, y, EZ - 0.05)) for x, y in offset_poly(outl, 1.15)], [st.verts.new(P(x, y, EZ + 0.6)) for x, y in offset_poly(outl, 0.15)])
    prism(cv, outl, EZ + 0.55, WZ + 0.1)
    prism(st, offset_poly(outl, 0.35), WZ, ZB)


def pidhas(cx, cy, hx, hy, z0, n, inset, th, bell=1.0):
    """A hall's roof: a stack of horizontal tiers, each a moulded slab over a carved course, set in step
    by step, crowned by a ribbed bell, its amalaka and pot."""
    z = z0
    for k in range(n):
        ax, ay = max(0.6, hx + 0.45 - k * inset), max(0.6, hy + 0.45 - k * inset)
        prism(st, ratha(cx, cy, ax, ay, 0.6), z, z + th * 0.62)
        prism(cv, ratha(cx, cy, max(0.4, ax - 0.35), max(0.4, ay - 0.35), 0.6), z + th * 0.6, z + th)
        z += th
    r0 = max(0.7, min(hx, hy) + 0.45 - n * inset) * 1.1 * bell
    rev(am, cx, cy, z, ((r0, 0.0, 0.0), (r0 * 1.06, 0.35 * r0, 0.05), (r0 * 0.96, 0.85 * r0, 0.06), (r0 * 0.68, 1.25 * r0, 0.04), (r0 * 0.3, 1.5 * r0, 0.0)),
        segs=64, lobes=16)
    crown(cx, cy, r0 * 0.75, z + 1.5 * r0, k=r0 * 0.55)


# ------------------------------------------------------------------ the ground: lawn, paths round the platform and out to the edge
slab('lawn', M['khLawn'], [(-2.0, -2.0), (2.0, -2.0), (2.0, 2.0), (-2.0, 2.0)], Z0 - 0.003, Z0, margin=0.02)
PU0, PU1, PV = -30.0, 22.0, 15.0
ring = offset_poly(rect(PU0, PU1, -PV, PV), 3.6)
slab('pathRing', M['khPath'], [Q(x, y) for x, y in ring], Z0, Z0 + 0.14 * S, margin=0.02)
slab('pathFront', M['khPath'], [Q(-60.0, -3.4), Q(PU0 - 3.0, -3.4), Q(PU0 - 3.0, 3.4), Q(-60.0, 3.4)], Z0, Z0 + 0.08 * S, margin=0.02)
slab('pathSide', M['khPath'], [Q(-2.5, -60.0), Q(2.5, -60.0), Q(2.5, -PV - 3.0), Q(-2.5, -PV - 3.0)], Z0, Z0 + 0.08 * S, margin=0.02)

# ------------------------------------------------------------------ the platform and its steps
prism(cv, rect(PU0, PU1, -PV, PV), 0.0, JZ - 0.2)
prism(st, offset_poly(rect(PU0, PU1, -PV, PV), 0.3), 0.0, 0.6)
prism(st, offset_poly(rect(PU0, PU1, -PV, PV), 0.15), 1.6, 1.9)
prism(st, offset_poly(rect(PU0, PU1, -PV, PV), 0.25), JZ - 0.5, JZ)
for i in range(8):                                                    # each tread its own block, so no two sides share a plane
    mbox(st, PU0 - 6.0 + 0.72 * i, PU0 - 6.0 + 0.72 * (i + 1) if i < 7 else PU0 - 0.2, -3.0, 3.0, 0.0, JZ * (i + 1) / 8.6)
JCHEEK = ((PU0 - 6.4, 0.0), (PU0 - 0.1, 0.0), (PU0 - 0.1, JZ + 0.35), (PU0 - 0.9, JZ + 0.35), (PU0 - 6.4, 0.7))
for s in (-1, 1):
    add_prism(st, [st.verts.new(P(x, s * 2.95, z)) for x, z in JCHEEK], [st.verts.new(P(x, s * 3.5, z)) for x, z in JCHEEK])

# ------------------------------------------------------------------ the temple's parts, east to west: porch, hall, great hall, vestibule, sanctum
SC, HW = 9.0, 7.0                                                     # the sanctum's middle and its half-width
PORCH = grown(-21.0, -16.0, -3.0, 3.0)
HALL = grown(-16.0, -10.0, -4.4, 4.4)
GREAT = grown(-10.0, -1.0, -5.6, 5.6)
VEST = grown(-1.0, 2.6, -4.4, 4.4)
SANCT = lambda d: ratha(SC, 0.0, HW + d, HW + d)
BHADRA = HW * 1.16                                                    # the sanctum's middle projections
BALCONIES = [(-15.2, -10.8, -6.4, -4.4, 'SEW'), (-15.2, -10.8, 4.4, 6.4, 'NEW'),
             (-7.4, -3.6, -9.2, -5.6, 'SEW'), (-7.4, -3.6, 5.6, 9.2, 'NEW'),
             (SC - 2.1, SC + 2.1, -10.8, -BHADRA, 'SEW'), (SC - 2.1, SC + 2.1, BHADRA, 10.8, 'NEW'),
             (SC + BHADRA, SC + BHADRA + 2.4, -2.1, 2.1, 'NSW')]
for plan in (PORCH, HALL, GREAT, VEST, SANCT):
    base(plan)
for x0, x1, y0, y1, _ in BALCONIES:
    base(grown(x0, x1, y0, y1))
for i in range(9):                                                    # the steep steps up to the porch
    mbox(st, -27.5 + 0.62 * i, -27.5 + 0.62 * (i + 1) if i < 8 else -21.0, -1.85, 1.85, JZ - 0.1, JZ + (AZ - JZ) * (i + 1) / 9.0)
CHEEK = ((-27.9, JZ - 0.1), (-21.9, JZ - 0.1), (-21.9, AZ + 0.6), (-22.5, AZ + 0.6), (-27.9, JZ + 0.5))
for s in (-1, 1):                                                     # the steps' sloping side walls
    add_prism(st, [st.verts.new(P(x, s * 1.8, z)) for x, z in CHEEK], [st.verts.new(P(x, s * 2.25, z)) for x, z in CHEEK])
for plan in (HALL, GREAT, VEST, SANCT):
    bands(plan, AZ, ZB)
balcony(-21.0, -16.0, -3.0, 3.0, 'ENS', parapet_sides='NS')
for x0, x1, y0, y1, sides in BALCONIES:
    balcony(x0, x1, y0, y1, sides)

# ------------------------------------------------------------------ the roofs: porch, hall, great hall, the balconies', the vestibule's frontal
pidhas(-18.5, 0.0, 2.5, 3.0, ZB, 4, 0.5, 0.9)
pidhas(-13.0, 0.0, 3.0, 4.4, ZB, 6, 0.55, 0.95)
pidhas(-5.5, 0.0, 4.5, 5.6, ZB, 9, 0.52, 1.0, bell=1.15)
for x0, x1, y0, y1, _ in BALCONIES:
    cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    pidhas(cx, cy, hx, hy, ZB, 3 if min(hx, hy) < 1.5 else 4, 0.42, 0.85)
FRONTAL = [(-0.4, ZB), (0.6, ZB + 4.0), (1.5, ZB + 7.0), (2.7, ZB + 8.8), (4.6, ZB + 9.2), (4.6, ZB)]
add_prism(sp, [sp.verts.new(P(x, -2.8, z)) for x, z in FRONTAL], [sp.verts.new(P(x, 2.8, z)) for x, z in FRONTAL])

# ------------------------------------------------------------------ the great spire, its half-spires and the spirelets clustered on it
ZS, SW = ZB, 5.6                                                      # the spire's foot and half-width, set in from the walls
top = nagara(SC, 0.0, SW, ZS, 19.5, 12, top=0.36)
for face in ((0, -1), (0, 1), (1, 0)):                                # the half-spires up the middle of three faces
    nx, ny = face
    nagara(SC + nx * 5.6, ny * 5.6, 3.2, ZS, 13.0, 8, top=0.4)
    nagara(SC + nx * 7.6, ny * 7.6, 2.0, ZS, 8.0, 5, top=0.45)
for sx in (-1, 1):                                                    # the corners: two spirelets, one above the other
    for sy in (-1, 1):
        nagara(SC + sx * 5.6, sy * 5.6, 1.6, ZS, 6.5, 4, top=0.45)
        nagara(SC + sx * 4.3, sy * 4.3, 1.5, ZS + 5.0, 6.0, 4, top=0.45)
for nx, ny, tx, ty in ((0, -1, 1, 0), (0, 1, 1, 0), (1, 0, 0, 1), (-1, 0, 0, 1)):   # along the faces, either side of the half-spires
    for s in (-1, 1):
        nagara(SC + nx * 5.8 + tx * s * 3.4, ny * 5.8 + ty * s * 3.4, 1.3, ZS, 5.0, 3, top=0.45)

finish('temple', st, M['khSand'], smooth_sides=False)
finish('carving', cv, M['khCarved'], smooth_sides=False)
finish('darkHalls', dk, M['khDark'], smooth_sides=False)
finish('spires', sp, M['khSpire'], smooth_sides=False)
finish('amalakas', am, M['khSand'], smooth_sides=True)

# ------------------------------------------------------------------ trees, flame trees, people
crowns, dark, bloom, trunks = [], [], [], bmesh.new()
placed = tries = 0
cam = math.radians(-122.0)
while placed < 34 and tries < 5000:
    tries += 1
    a = rng.uniform(0.0, 2 * math.pi)
    rad = rng.uniform(2.6, 3.8)
    r = rng.uniform(18.0, RC - rad - 0.4)
    u, v = r * math.cos(a) - XO, r * math.sin(a) - YO
    if math.cos(a - cam) > 0.45:
        continue
    if PU0 - 4.5 - rad < u < PU1 + 4.5 + rad and -PV - 4.5 - rad < v < PV + 4.5 + rad:
        continue
    if abs(v) < 4.0 + rad and u < PU0 or abs(u) < 3.0 + rad and v < -PV:
        continue
    if any(math.hypot(u - c[3], v - c[4]) < rad + c[5] - 1.0 for c in crowns + dark + bloom):
        continue
    h = rng.uniform(5.0, 7.5)
    q = P(u, v, h)
    pick = rng.random()
    (bloom if pick < 0.22 else crowns if pick < 0.62 else dark).append(((q.x, q.y, q.z), rad * S, rng.uniform(0.8, 0.95), u, v, rad))
    bmesh.ops.create_cone(trunks, cap_ends=True, cap_tris=False, segments=8, radius1=0.3 * S, radius2=0.2 * S, depth=(h + 0.2) * S,
                          matrix=Matrix.Translation(P(u, v, h / 2 - 0.1)))
    placed += 1
finish('trunks', trunks, M['trunk'])
blob_cloud('trees', M['leaf'], [c[:3] for c in crowns], subdivisions=2)
blob_cloud('treesDark', M['leafDark'], [c[:3] for c in dark], subdivisions=2)
blob_cloud('flameTrees', M['bloom'], [c[:3] for c in bloom], subdivisions=2)
HEDGE = []
for u in [PU0 - 5.0 - 0.9 * i for i in range(30)]:
    for s in (-1, 1):
        if math.hypot(u + XO, s * 4.3 + YO) > RC - 1.4:
            continue
        q = P(u, s * 4.3, 0.55)
        HEDGE.append(((q.x, q.y, q.z), 0.85 * S, 0.75))
blob_cloud('hedges', M['leafDark'], HEDGE, subdivisions=1)
for i, (u, v, z, rot, shirt) in enumerate(((-33.0, -1.0, 0.0, 1.4, 'red'), (-38.0, 1.2, 0.0, 4.6, 'yellow'), (-28.6, 2.6, JZ, 1.6, 'white'),
                                           (-12.0, -12.0, JZ, 0.4, 'blue'), (4.0, -13.0, JZ, 2.6, 'green'), (0.0, -20.0, 0.0, 5.0, 'denim'),
                                           (14.0, 12.5, JZ, 3.2, 'red'), (-19.0, -2.0, AZ, 1.5, 'yellow'))):
    q = P(u, v, z)
    person(f'visitor{i}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('khajuraho')
