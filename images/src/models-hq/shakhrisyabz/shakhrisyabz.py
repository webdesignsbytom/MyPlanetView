# The Ak-Saray palace at Shakhrisyabz in the high-quality look (hq.py, parts.py), laid out in metres, drawn
# smaller and closer together than it is. The two huge brick pylons of the fallen portal, their tops broken
# and the stump of the great arch on their inner faces: on their fronts and sides blue-framed panels of
# blue lozenge brickwork with white dots, gold bands and white inscription bands, a tiled pointed niche,
# octagonal corner shafts in blue chequer; on their inner faces deep blue and white mosaic round a tall
# niche. Behind, the low walls of the dug-out palace; in front, the plaza with no statue: its long pool
# with fountains, hedges, lawns with flower beds, trees, lamps and benches. Beside it the Kok Gumbaz
# mosque: its portal with the pointed iwan, the corner turrets with their little domes, the tiled hall,
# the drum with its inscription band and windows, and the great blue dome with its gold finial; people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P shakhrisyabz.py -- shakhrisyabz-1024.png 1024 shakhrisyabz.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import window_outline
from parts import *

setup(base=False)
PL = Plan(0.053, origin=(7.0, 0.0))
S = PL.S
M['saBrick'] = cavity(banded(material('saBrick', '#b8946a', 0.85, vary='#ac885f', vary_scale=10, bump=0.25, bump_scale=300), 'Z', 0.314 / (0.45 * S),
                             strength=0.18), 0.03, 0.45)
M['saDado'] = cavity(material('saDado', '#ddd3bf', 0.75, vary='#d2c7b1', vary_scale=14, bump=0.08, bump_scale=200), 0.03, 0.4)
M['saBlue'] = material('saBlue', '#1f4f9a', 0.35, vary='#24589f', vary_scale=20)
M['saTurq'] = material('saTurq', '#3aa5b5', 0.35, vary='#41adbc', vary_scale=20)
M['saWhite'] = material('saWhite', '#f2efe6', 0.4)
M['saMosaic'] = chequer('saMosaic', '#f0ece2', '#2a5ea8', 1 / (0.55 * S))
M['saGoldBand'] = chequer('saGoldBand', '#d4a640', '#1f4f9a', 1 / (0.6 * S))
M['saShaft'] = chequer('saShaft', '#b8946a', '#2a5ea8', 1 / (0.7 * S))
M['saDome'] = chequer('saDome', '#2e7cc4', '#2a72b8', 1 / (0.9 * S), rough=0.3)
M['saPool'] = material('saPool', '#3f8fb0', 0.08, vary='#4a9aba', vary_scale=6, bump=0.15, bump_scale=40)
M['saFlower'] = material('saFlower', '#e9a81c', 0.8, vary='#f3c93a', vary_scale=30, bump=0.4, bump_scale=300)
Z0 = 0.05
PY0, PY1 = -4.0, 6.0                               # the pylons' front and back
MQ = (21.0, -2.5, 32.0, 8.5)                       # the Kok Gumbaz hall
DC = (26.5, 3.0)                                   # its dome


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def height(x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    return (Z0 - 0.3 * smooth((my - PY1 - 1.0) / 2.0) * smooth((16.0 - abs(mx)) / 2.0)) * S


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if my > PY1 + 0.5 and abs(mx) < 17.5:
        return 2
    if 3.0 < abs(mx) < 9.5 and -25.5 < my < -7.5:
        return 0
    if (abs(mx) < 19.0 and -27.0 < my < PY1 + 0.5) or (17.0 < mx < 34.0 and -9.0 < my < 10.5):
        return 1
    return 0


land = ground_tile(height, [M['lawn'], M['paving'], M['sand']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rect_uz(u0, u1, z0, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def rel(role, face, d1, pts):
    """A shape on a face (its point on the wall and outward normal), standing out d1 metres."""
    cx, cy, nx, ny = face
    K.relief(role, cx, cy, nx, ny, -0.1, d1, pts)


def clip(poly, u0, u1, z0, z1):
    """The part of a polygon inside a rectangle (Sutherland-Hodgman)."""
    for f in (lambda p: p[0] - u0, lambda p: u1 - p[0], lambda p: p[1] - z0, lambda p: z1 - p[1]):
        out = []
        for i, b in enumerate(poly):
            a = poly[i - 1]
            fa, fb = f(a), f(b)
            if (fa >= 0) != (fb >= 0):
                t = fa / (fa - fb)
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            if fb >= 0:
                out.append(b)
        poly = out
        if not poly:
            return []
    kept = [p for i, p in enumerate(poly) if math.dist(p, poly[i - 1]) > 1e-4]
    area = sum(kept[i - 1][0] * p[1] - p[0] * kept[i - 1][1] for i, p in enumerate(kept)) / 2
    return kept if abs(area) > 0.02 else []


def lattice(face, u0, u1, z0, z1, sp=2.3, slope=1.6, w=0.42):
    """Banna'i brickwork: a net of blue glazed lozenges on the brick, a white dot in each."""
    n = int(((u1 - u0) + (z1 - z0) / slope) / sp) + 2
    for s in (-1, 1):
        ln = math.hypot(1.0, slope)
        dx, dz = 1.0 / ln, s * slope / ln
        px, pz = -dz * w / 2, dx * w / 2
        for i in range(-n, n + 1):
            c = i * sp
            q = clip([(c - dx * 60 + px, z0 - dz * 60 + pz), (c + dx * 60 + px, z0 + dz * 60 + pz),
                      (c + dx * 60 - px, z0 + dz * 60 - pz), (c - dx * 60 - px, z0 - dz * 60 - pz)], u0, u1, z0, z1)
            if q:
                rel('blue', face, 0.16, q)
    for k in range(-n, n + 1):
        for j in range(-1, n):
            if (k - j) % 2:
                continue
            u, z = k * sp / 2, z0 + slope * sp / 2 * (j + 1)
            if u0 + 0.6 < u < u1 - 0.6 and z0 + 0.6 < z < z1 - 0.6:
                rel('white', face, 0.16, [(u - 0.28, z), (u, z - 0.42), (u + 0.28, z), (u, z + 0.42)])


def inscription(face, u0, u1, z0, z1, rnd):
    """A white band of writing: tall blue strokes on a base line."""
    rel('white', face, 0.18, rect_uz(u0, u1, z0, z1))
    rel('blue', face, 0.24, rect_uz(u0 + 0.3, u1 - 0.3, z0 + 0.25, z0 + 0.42))
    u = u0 + 0.35
    while u < u1 - 0.5:
        rel('blue', face, 0.24, rect_uz(u, u + 0.16, z0 + 0.25, z0 + 0.25 + rnd.uniform(0.35, 1.0) * (z1 - z0 - 0.55)))
        u += rnd.uniform(0.3, 0.55)


def frame(face, hw, z0, z1, wb=0.9):
    rel('blue', face, 0.22, rect_uz(-hw, -hw + wb, z0, z1))
    rel('blue', face, 0.22, rect_uz(hw - wb, hw, z0, z1))
    rel('blue', face, 0.22, rect_uz(-hw + wb, hw - wb, z1 - wb, z1))
    rel('blue', face, 0.22, rect_uz(-hw + wb, hw - wb, z0, z0 + wb))


def niche(face, w, h, z0, inner):
    rel('turq', face, 0.4, [(u, z0 + v) for u, v in K.arch_band(w + 0.9, h + 0.6, w, h, 'pointed')])
    rel(inner, face, 0.3, [(u, z0 + v) for u, v in window_outline(w, h, 'pointed')])


def tiled_face(face, hw, z1, seed, mosaic=False):
    """A pylon face: the blue frame, the gold band and inscription at the top, and below them blue lozenge
    brickwork round a tiled niche (or, inside the portal, mosaic round a deep niche)."""
    rnd = random.Random(seed)
    frame(face, hw, 2.6, z1)
    zi = z1 - 3.5
    rel('goldband', face, 0.2, rect_uz(-hw + 0.9, hw - 0.9, zi - 0.6, zi))
    inscription(face, -hw + 0.9, hw - 0.9, zi, z1 - 0.9, rnd)
    if mosaic:
        rel('mosaic', face, 0.14, rect_uz(-hw + 0.9, hw - 0.9, 3.5, zi - 0.6))
        niche(face, 4.2, 11.0, 3.5, 'shade')
    else:
        lattice(face, -hw + 0.9, hw - 0.9, 3.5, zi - 0.6)
        niche(face, 3.6, 8.0, 3.5, 'mosaic')


# ------------------------------------------------------------------ the two pylons of the fallen portal
def broken_top(sil, rnd):
    """A pylon's broken top, course by course: its silhouette (a in from the inner face, z), outer end
    first, cut into steps of brickwork, as a profile standing on the body's top."""
    pts = sorted(sil)
    a, out = sil[0][0], [(0.0, 26.9), (sil[0][0], 26.9)]
    while a > 0.0:
        a_next = max(0.0, a - rnd.uniform(0.5, 0.9))
        am = (a + a_next) / 2
        z = next(z0 + (z1 - z0) * (am - a0) / (a1 - a0) for (a0, z0), (a1, z1) in zip(pts, pts[1:]) if a0 <= am <= a1)
        z = round(z / 0.5) * 0.5 + rnd.uniform(-0.15, 0.15)
        out += [(a, z), (a_next, z)]
        a = a_next
    return out


def pylon(x_in, x_out, seed):
    sg = 1 if x_out > x_in else -1
    wd = abs(x_out - x_in)

    def X(a):
        return x_in + sg * a
    x0, x1 = min(x_in, x_out), max(x_in, x_out)
    K.box('brick', x0, PY0, x1, PY1, -0.5, 27.0)
    K.band('dado', rect(x0, PY0, x1, PY1), -0.4, 2.4, 0.15)
    rnd = random.Random(seed)
    K.prism_y('brick', PY0, 2.0, [(X(a), z) for a, z in broken_top(((wd, 28.4), (wd - 1.4, 28.9), (wd - 2.6, 30.3), (wd - 4.0, 30.7), (wd - 5.4, 31.9),
                                                                    (wd - 6.8, 32.4), (wd - 8.0, 33.4), (wd - 9.4, 33.1), (0.0, 33.8)), rnd)])
    K.prism_y('brick', 2.0, PY1, [(X(a), z) for a, z in broken_top(((wd - 2.0, 27.4), (wd - 3.0, 28.6), (wd - 4.8, 29.0), (wd - 6.5, 30.4),
                                                                    (wd - 8.8, 30.9), (0.0, 31.6)), rnd)])
    K.box('brick', X(0.0), PY0, X(1.4), PY0 + 2.2, 33.6, 34.6)
    # the stump of the great arch springing from the inner face
    K.prism_y('brick', PY0, PY0 + 3.2, [(X(-a), z) for a, z in ((-0.3, 25.6), (0.0, 25.6), (0.25, 27.3), (0.8, 28.8), (1.5, 29.9), (1.9, 31.0),
                                                                (1.4, 32.4), (0.8, 33.2), (0.0, 33.6), (-0.3, 33.6))])
    for a in (0.0, wd):
        x, tag = X(a), f'{seed}{int(a)}'
        cylinder(f'shaftBase{tag}', M['saDado'], 1.05 * S, 2.8 * S, PL.p(x, PY0, -0.4), segs=8)
        cylinder(f'shaft{tag}', M['saShaft'], 0.85 * S, 24.0 * S, PL.p(x, PY0, 2.4), segs=8)
        for z in (9.0, 18.0):
            cylinder(f'shaftRing{tag}_{int(z)}', M['gold'], 0.97 * S, 0.45 * S, PL.p(x, PY0, z), segs=8)
        cylinder(f'shaftCap{tag}', M['saBlue'], 1.0 * S, 0.8 * S, PL.p(x, PY0, 26.2), segs=8)
    tiled_face((X(wd / 2), PY0, 0.0, -1.0), wd / 2 - 0.95, 25.4, seed)
    rel('mosaic', (X(wd / 2), PY0, 0.0, -1.0), 0.2, rect_uz(-wd / 2 + 0.9, wd / 2 - 0.9, 25.8, 26.6))
    tiled_face((x_in, (PY0 + PY1) / 2, -sg, 0.0), (PY1 - PY0) / 2 - 0.5, 25.0, seed + 1, mosaic=True)
    tiled_face((x_out, (PY0 + PY1) / 2, sg, 0.0), (PY1 - PY0) / 2 - 0.8, 24.0, seed + 2)


pylon(-6.0, -17.0, 10)
pylon(6.0, 17.0, 20)
# the raised floor and steps of the gateway, with fallen blocks
K.box('dado', -6.0, PY0 - 1.2, 6.0, PY0, -0.3, 0.25)
K.box('dado', -6.0, PY0, 6.0, PY1, -0.3, 0.5)
K.turned_box('brick', -2.4, 3.6, 2.2, 1.4, 0.3, 1.4, 0.4)
K.turned_box('brick', 3.2, 1.2, 1.6, 1.0, 0.3, 1.0, -0.3)

# ------------------------------------------------------------------ the dug-out palace behind
for x0, y0, x1, y1, h in ((-16.0, 8.0, -4.0, 9.0, 1.6), (4.0, 8.0, 16.0, 9.0, 2.2), (-14.0, 9.0, -13.0, 15.0, 1.2), (15.0, 9.0, 16.0, 19.0, 1.8),
                          (-10.0, 14.0, -9.0, 19.0, 0.9), (-3.0, 15.0, 8.0, 16.0, 1.4), (8.0, 16.0, 9.0, 21.0, 1.1)):
    K.box('brick', x0, y0, x1, y1, -0.5, h)

# ------------------------------------------------------------------ the Kok Gumbaz mosque
x0, y0, x1, y1 = MQ
K.box('brick', x0, y0, x1, y1, -0.3, 10.5)
K.band('dado', rect(*MQ), -0.3, 1.8, 0.12)
K.band('blue', rect(*MQ), 10.1, 10.5, 0.2)
side = (x0, DC[1], -1.0, 0.0)
rel('mosaic', side, 0.14, rect_uz(-5.3, 5.3, 9.0, 9.9))
for u in (-3.4, 0.0, 3.4):
    rel('turq', side, 0.22, [(u + a, b) for a, b in K.arch_band(2.8, 5.4, 2.2, 5.0, 'pointed')])
    K.opening('shade', x0, DC[1] - u, 2.2, 2.2, 5.0, -1.0, 0.0, 'pointed', 0.3)
    K.opening('shade', x0, DC[1] - u, 7.0, 1.2, 1.8, -1.0, 0.0, 'pointed', 0.3)
# the portal: two piers, the pointed iwan between them and its tiled front
for px0, px1 in ((DC[0] - 4.5, DC[0] - 2.0), (DC[0] + 2.0, DC[0] + 4.5)):
    K.box('brick', px0, -5.0, px1, y0, -0.3, 15.0)
K.prism_y('brick', -5.0, y0, [(DC[0] + u, z) for u, z in ((-2.05, 8.6), (-2.0, 8.6), (-2.0, 8.92), (-1.2, 10.6), (0.0, 11.4), (1.2, 10.6), (2.0, 8.92),
                                                          (2.0, 8.6), (2.05, 8.6), (2.05, 15.0), (-2.05, 15.0))])
K.box('blue', DC[0] - 4.7, -5.2, DC[0] + 4.7, y0 + 0.1, 15.0, 15.35)
pf = (DC[0], -5.0, 0.0, -1.0)
rel('blue', pf, 0.22, rect_uz(-4.5, -3.7, 1.8, 14.2))
rel('blue', pf, 0.22, rect_uz(3.7, 4.5, 1.8, 14.2))
rel('blue', pf, 0.22, rect_uz(-3.7, 3.7, 13.4, 14.2))
inscription(pf, -3.7, 3.7, 12.6, 13.4, random.Random(5))
rel('white', pf, 0.18, rect_uz(-3.7, -3.1, 1.8, 12.6))
rel('white', pf, 0.18, rect_uz(3.1, 3.7, 1.8, 12.6))
rel('mosaic', pf, 0.15, [(-3.1, 8.0), (-2.4, 8.0), (-2.4, 8.82), (-1.44, 10.84), (0.0, 11.8), (1.44, 10.84), (2.4, 8.82), (2.4, 8.0), (3.1, 8.0),
                         (3.1, 12.6), (-3.1, 12.6)])
rel('turq', pf, 0.25, K.arch_band(4.8, 11.8, 4.0, 11.4, 'pointed'))
rel('mosaic', pf, 0.14, rect_uz(-2.0, 2.0, 14.35, 14.95))
back = (DC[0], y0, 0.0, -1.0)
rel('mosaic', back, 0.12, rect_uz(-2.0, 2.0, 0.2, 8.6))
K.opening('door', DC[0], y0, 0.0, 1.8, 3.4, 0.0, -1.0, 'pointed', 0.36)
K.opening('shade', DC[0], y0, 4.6, 2.2, 3.2, 0.0, -1.0, 'pointed', 0.36)
for fx, nx in ((DC[0] - 2.0, 1.0), (DC[0] + 2.0, -1.0)):
    rel('mosaic', (fx, (y0 - 5.0) / 2, nx, 0.0), 0.14, rect_uz(-1.1, 1.1, 1.5, 8.4))
pier = (DC[0] - 4.5, (y0 - 5.0) / 2, -1.0, 0.0)
rel('blue', pier, 0.18, rect_uz(-1.15, 1.15, 1.8, 13.6))
rel('mosaic', pier, 0.24, rect_uz(-0.8, 0.8, 2.2, 13.2))
# the corner turrets with their little domes
for tx in (DC[0] - 4.5, DC[0] + 4.5):
    cylinder(f'turret{int(tx)}', M['saShaft'], 0.75 * S, 16.4 * S, PL.p(tx, -5.0, -0.3), segs=8)
    cylinder(f'turretRing{int(tx)}', M['gold'], 0.92 * S, 0.3 * S, PL.p(tx, -5.0, 16.1), segs=8)
    cylinder(f'turretLantern{int(tx)}', M['saWhite'], 0.62 * S, 0.9 * S, PL.p(tx, -5.0, 16.4), segs=8)
    lathe(f'turretDome{int(tx)}', M['saDome'], [(a * S, b * S) for a, b in ((0.0, 0.0), (0.72, 0.0), (0.74, 0.35), (0.55, 0.8), (0.2, 1.1), (0.0, 1.15))],
          PL.p(tx, -5.0, 17.3), segs=16)
    cylinder(f'turretFinial{int(tx)}', M['gold'], 0.06 * S, 0.7 * S, PL.p(tx, -5.0, 18.4), segs=6)
# the drum, its inscription band and windows, and the great blue dome
cylinder('octagon', M['saBrick'], 5.6 * S, 1.5 * S, PL.p(*DC, 10.5), segs=8)
cylinder('octagonBand', M['saMosaic'], 5.66 * S, 0.7 * S, PL.p(*DC, 11.0), segs=8)
cylinder('drum', M['saBrick'], 4.6 * S, 5.2 * S, PL.p(*DC, 12.0), segs=48)
cylinder('drumBand', M['saBlue'], 4.66 * S, 2.4 * S, PL.p(*DC, 12.8), segs=48)
rnd = random.Random(1405)
for k in range(64):
    t = 2 * math.pi * k / 64
    K.turned_box('white', DC[0] + 4.7 * math.cos(t), DC[1] + 4.7 * math.sin(t), 0.2, 0.14, 13.1, 13.1 + rnd.uniform(0.6, 1.8), t + math.pi / 2)
for k in range(12):
    t = 2 * math.pi * (k + 0.5) / 12
    K.opening('shade', DC[0] + 4.6 * math.cos(t), DC[1] + 4.6 * math.sin(t), 15.6, 0.8, 1.3, math.cos(t), math.sin(t), 'pointed', 0.3)
cylinder('drumRim', M['saGoldBand'], 4.78 * S, 0.35 * S, PL.p(*DC, 17.2), segs=48)
lathe('dome', M['saDome'], [(a * S, b * S) for a, b in ((0.0, 0.0), (4.6, 0.0), (4.95, 0.9), (5.15, 2.1), (5.05, 3.5), (4.6, 4.8), (3.85, 6.0), (2.8, 7.0),
                                                       (1.6, 7.7), (0.5, 8.05), (0.0, 8.1))], PL.p(*DC, 17.5), segs=64, smooth=True)
cylinder('finialRod', M['gold'], 0.08 * S, 2.2 * S, PL.p(*DC, 25.5), segs=8)
for z, r in ((26.0, 0.32), (26.8, 0.24)):
    K.blob('gold', DC[0], DC[1], z, r, 1.0)
lathe('finialTip', M['gold'], [(a * S, b * S) for a, b in ((0.0, 0.0), (0.16, 0.0), (0.0, 0.6))], PL.p(*DC, 27.7), segs=8)

# ------------------------------------------------------------------ the plaza: pool, fountains, hedges, lawns, trees, lamps, benches, people
K.box('pool', -2.2, -22.0, 2.2, -7.5, -0.2, 0.3)
K.band('dado', rect(-2.2, -22.0, 2.2, -7.5), -0.2, 0.45, 0.35)
for y in (-10.0, -14.75, -19.5):
    K.blob('foam', 0.0, y, 0.3, 0.35, 3.0)
for sd in (-1, 1):
    for k in range(17):
        K.blob('hedge', sd * 3.35, -24.5 + k, Z0 + 0.35, 0.55, 0.9)
    for y in (-11.5, -16.0):
        K.blob('flowers', sd * 6.2, y, Z0, 1.5, 0.25)
    K.lamp(sd * 10.2, -8.5, h=4.5, role='iron')
    K.lamp(sd * 10.2, -15.0, h=4.5, role='iron')
    K.box('wood', sd * 10.6 - 0.25, -13.0, sd * 10.6 + 0.25, -11.0, 0.4, 0.5)
    K.box('iron', sd * 10.6 - 0.05, -13.0, sd * 10.6 + 0.05, -11.0, -0.1, 0.4)
for k, (x, y) in enumerate(((-7.5, -20.0), (-12.0, -15.5), (9.0, -21.0), (13.5, -16.5), (19.0, 13.5), (28.5, 12.5))):
    tree(f'plane{k}', *PL.xy(x, y), h=6.5 * S, r=2.3 * S, mat=('leaf', 'leafDark')[k % 2], z=PL.p(0, 0, Z0).z)
SPOTS = [(-1.0, -5.6, Z0), (1.6, -6.3, Z0), (-4.6, -6.0, Z0), (4.8, -5.2, Z0), (-1.5, 1.0, 0.5), (-2.9, -13.0, Z0), (2.9, -17.5, Z0), (-11.0, -5.5, Z0),
         (23.0, -8.0, Z0), (26.1, -6.8, Z0), (14.0, -9.0, Z0)]
K.people(SPOTS, PL.people_scale(), seed=1380)
K.build({'brick': M['saBrick'], 'dado': M['saDado'], 'blue': M['saBlue'], 'turq': M['saTurq'], 'white': M['saWhite'], 'mosaic': M['saMosaic'],
         'goldband': M['saGoldBand'], 'gold': M['gold'], 'shade': M['shadow'], 'door': M['door'], 'pool': M['saPool'], 'foam': M['saWhite'],
         'hedge': M['leafDark'], 'flowers': M['saFlower'], 'wood': M['wood'], 'iron': M['iron'], 'lampGlass': M['glass']})

# turned so the pylons' fronts and the mosque's portal face the camera across the plaza
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('shakhrisyabz')
