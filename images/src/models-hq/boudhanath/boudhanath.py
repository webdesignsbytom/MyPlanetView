# Boudhanath Stupa in the high-quality look (hq.py), laid out in metres: the great whitewashed dome on
# its round steps and its three terraces, each a square with stepped corners as a mandala's, their
# stairs and low walls; the gilded harmika on top with the Buddha's eyes painted on its four sides, the
# brows, the third eye and the curl below for a nose; the thirteen gilded steps of the spire, its
# parasol and pinnacle; strings of prayer flags in their five colours from the spire to the terraces'
# edges; the square round it with people walking the kora, and the ring of houses and monasteries with
# their carved dark windows and shopfronts, kept low on the near side.
# Run: blender -b --factory-startup -P boudhanath.py -- boudhanath-1024.png 1024 boudhanath.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1979)
M['wash'] = material('whitewash', '#f3efe6', 0.8, vary='#e9e3d6', vary_scale=16, bump=0.06, bump_scale=200)
M['eyeBlack'] = material('eyeBlack', '#141414', 0.5)
M['eyeWhite'] = material('eyeWhite', '#f7f5ef', 0.5)
M['iris'] = material('eyeIris', '#2e4f86', 0.4)
M['nose'] = material('noseCurl', '#d8521c', 0.5)
M['thirdEye'] = material('thirdEye', '#c8102e', 0.5)
M['plaza'] = masonry('boudhaPlaza', '#968c7d', '#7a7265', scale=140, rough=0.85, vary='#8b8172')
M['square'] = masonry('boudhaSquare', '#a89e8e', '#8a8173', scale=150, rough=0.85, vary='#9d9383')
M['darkWood'] = material('newariWood', '#3b2a1e', 0.7, vary='#33241a', vary_scale=30)
M['bShadow'] = material('shopShadow', '#2a2724', 0.85)
FLAG = [material(f'flag{k}', c, 0.7) for k, c in enumerate(('#2f6fd1', '#f6f4ee', '#d42a26', '#2e9a4a', '#f1c61d'))]
FACADES = [material(f'facade{k}', c, 0.8, vary=c, vary_scale=20, bump=0.05, bump_scale=200)
           for k, c in enumerate(('#ead9bd', '#c4694a', '#e6bf76', '#f2eee6', '#a9c3c6', '#d99f7c', '#b65d3c', '#e3cfa6'))]
bpy.data.objects['turf'].data.materials[0] = M['plaza']

S = 0.021               # metres to the tile's units
Z0 = G + 0.004


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


BEFORE = set(bpy.data.objects)


GAP = 2.7               # the openings in the terrace walls where the stairs come up


def mandala(a, s):
    """A square of half-width a with each corner stepped in twice by s, counter-clockwise."""
    q = [(a, -GAP), (a, GAP), (a, a - 2 * s), (a - s, a - 2 * s), (a - s, a - s), (a - 2 * s, a - s), (a - 2 * s, a)]
    pts = []
    for k in range(4):
        c, s_ = math.cos(k * math.pi / 2), math.sin(k * math.pi / 2)
        pts += [(c * x - s_ * y, s_ * x + c * y) for x, y in q]
    return pts


def offset(pts, t):
    """The polygon moved t inward (mitred corners); pts counter-clockwise."""
    out = []
    n = len(pts)
    for k in range(n):
        p0, p1, p2 = Vector(pts[k - 1]), Vector(pts[k]), Vector(pts[(k + 1) % n])
        e1, e2 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n1, n2 = Vector((-e1.y, e1.x)), Vector((-e2.y, e2.x))
        out.append(tuple(p1 + (n1 + n2) * (t / (1 + n1.dot(n2)))))
    return out


def prism(name, mat, pts, z0, z1):
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])
    return finish(name, bm, mat, smooth_sides=False)


def wall_ring(name, mat, pts, t, z0, z1):
    """A low wall along a polygon's edge, t thick, open below."""
    inner = offset(pts, t)
    bm = bmesh.new()
    ob = [bm.verts.new(P(x, y, z0)) for x, y in pts]
    ot = [bm.verts.new(P(x, y, z1)) for x, y in pts]
    it = [bm.verts.new(P(x, y, z1)) for x, y in inner]
    ib = [bm.verts.new(P(x, y, z0)) for x, y in inner]
    n = len(pts)
    for k in range(n):
        j = (k + 1) % n
        (xa, ya), (xb, yb) = pts[k], pts[j]
        if abs(xa) < GAP + 0.01 and abs(xb) < GAP + 0.01 and abs(ya) > 10.0:
            # the opening for the stairs: close the wall's two ends instead
            bm.faces.new((ob[k], ot[k], it[k], ib[k]))
            bm.faces.new((ob[j], ib[j], it[j], ot[j]))
            continue
        bm.faces.new((ob[k], ob[j], ot[j], ot[k]))
        bm.faces.new((ot[k], ot[j], it[j], it[k]))
        bm.faces.new((it[k], it[j], ib[j], ib[k]))
    return finish(name, bm, mat, smooth_sides=False)


def stairs(name, x0, x1, y_out, y_in, z0, z1, n):
    """A flight of n steps across x0..x1, rising from y_out (z0) to y_in (z1)."""
    d, h = (y_in - y_out) / n, (z1 - z0) / n
    prof = [(y_out, z0)]
    for i in range(n):
        prof += [(y_out + d * i, z0 + h * (i + 1)), (y_out + d * (i + 1), z0 + h * (i + 1))]
    prof += [(y_in, z0)]
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(P(x0, y, z)) for y, z in prof], [bm.verts.new(P(x1, y, z)) for y, z in prof])
    return finish(name, bm, M['wash'], smooth_sides=False)


# ------------------------------------------------------------------ the square, the terraces, their stairs
cylinder('plaza', M['square'], 54.0 * S, 0.1 * S, P(0, 0, -0.08), segs=128)
TERRACES = [(38.0, 4.0, -0.2, 3.0), (32.5, 3.5, 2.8, 6.0), (27.0, 3.0, 5.8, 9.0)]
for k, (a, s_, z0, z1) in enumerate(TERRACES):
    pts = mandala(a, s_)
    prism(f'terrace{k}', M['wash'], pts, z0, z1)
    wall_ring(f'terraceWall{k}', M['wash'], pts, 0.6, z1, z1 + 1.0)
    prism(f'terraceBand{k}', M['terracotta'], offset(pts, -0.06), z1 - 0.45, z1 - 0.15)
    for sgn in (-1, 1):
        # stairs up the front and back, cut through the wall
        y_face = sgn * a
        stairs(f'stairs{k}{sgn}', -2.6, 2.6, y_face + sgn * 3.6, y_face - sgn * 0.7, z0 if k == 0 else TERRACES[k - 1][3], z1 + 0.05, 9)
# the round steps the dome stands on, and the dome
DR, DH, DZ = 21.0, 17.0, 12.1       # the dome's radius, its height, its foot
cylinder('domeStepA', M['wash'], 23.4 * S, 1.7 * S, P(0, 0, 8.9), segs=96)
cylinder('domeStepB', M['wash'], 22.2 * S, 1.6 * S, P(0, 0, 10.5), segs=96)
TOPR = 6.0
DOME = [(0.0, 0.0)] + [(DR * math.cos(t), DH * math.sin(t)) for t in (math.acos(TOPR / DR) * k / 28 for k in range(29))] + [(0.0, DH * math.sin(math.acos(TOPR / DR)))]
lathe('dome', M['wash'], [(r * S, z * S) for r, z in DOME], P(0, 0, DZ), segs=96, smooth=True)
# niches for the prayer wheels round the lowest terrace
NICHES = []
pts = mandala(38.0, 4.0)
for k in range(len(pts)):
    a, b = Vector(pts[k]), Vector(pts[(k + 1) % len(pts)])
    L = (b - a).length
    if L < 2.5 or (abs(a.x) < GAP + 0.01 and abs(b.x) < GAP + 0.01):
        continue
    d = (b - a).normalized()
    nrm = Vector((d.y, -d.x))
    n = int(L / 2.6)
    for j in range(n):
        c = a + d * L * (j + 0.5) / n + nrm * 0.03
        q = P(c.x, c.y, 0.4)
        NICHES.append((q.x, q.y, q.z, 1.1 * S, 1.5 * S, (nrm.x, nrm.y), 'round'))
windows('niches', M['terracotta'], NICHES, depth=0.3 * S)

# the saffron garlands painted round the dome's top: sixteen scallops, each a thin band lying on the dome
for k in range(16):
    a0, da = 2 * math.pi * k / 16, 2 * math.pi / 16
    up, dn = [], []
    for j in range(17):
        f = j / 16
        t = math.radians(70.0 - 16.0 * math.sin(math.pi * f))
        for lst, dt in ((up, 0.9), (dn, -0.9)):
            tt = t + math.radians(dt)
            lst.append(((DR + 0.06) * math.cos(tt), (DH + 0.06) * math.sin(tt), a0 + da * f))
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(P(r * math.cos(b), r * math.sin(b), DZ + z)) for r, z, b in up + dn[::-1]])
    finish(f'garland{k}', bm, M['yellow'], smooth_sides=False)

# ------------------------------------------------------------------ the harmika with the eyes, the thirteen steps, the parasol
HZ0, HZ1, HW = 27.6, 35.6, 10.0
EY = 1.35               # the eyes drawn bigger with the harmika
box('harmika', M['gold'], P(0, 0, (HZ0 + HZ1) / 2), (HW * S, HW * S, (HZ1 - HZ0) * S), bevel=0.0004)
box('harmikaCap', M['gold'], P(0, 0, HZ1 + 0.25), ((HW + 0.8) * S, (HW + 0.8) * S, 0.5 * S), bevel=0.0003)
PAINT = {name: bmesh.new() for name in ('eyeBlack', 'eyeWhite', 'iris', 'nose', 'thirdEye')}


def paint(mat, pts, nrm, tan, centre, off):
    """A flat shape (face coordinates u across, v up) laid on a face, off metres out from it."""
    bm = PAINT[mat]
    front = [bm.verts.new(centre + tan * u * EY * S + Vector((0, 0, v * EY * S)) + nrm * (off + 0.03) * S) for u, v in pts]
    back = [bm.verts.new(centre + tan * u * EY * S + Vector((0, 0, v * EY * S)) + nrm * off * S) for u, v in pts]
    add_prism(bm, front, back)


def lens(cx, cy, w, h_up, h_dn, n=12):
    up = [(cx - w / 2 + w * k / n, cy + h_up * math.sin(math.pi * k / n)) for k in range(n + 1)]
    dn = [(cx + w / 2 - w * k / n, cy - h_dn * math.sin(math.pi * k / n)) for k in range(1, n)]
    return up + dn


def strip(path, w):
    """A thick line along a path of (u, v) points, as one polygon."""
    left, right = [], []
    for k, p in enumerate(path):
        a = Vector(path[max(0, k - 1)])
        b = Vector(path[min(len(path) - 1, k + 1)])
        d = (b - a).normalized()
        nrm = Vector((-d.y, d.x)) * w / 2
        left.append(tuple(Vector(p) + nrm))
        right.append(tuple(Vector(p) - nrm))
    return left + right[::-1]


for k in range(4):
    a = k * math.pi / 2 - math.pi / 2
    nrm = Vector((math.cos(a), math.sin(a), 0))
    tan = Vector((-nrm.y, nrm.x, 0))
    centre = P(0, 0, 31.6) + nrm * (HW / 2) * S
    for s_ in (-1, 1):
        paint('eyeBlack', lens(s_ * 1.6, 0.0, 2.5, 0.62, 0.32), nrm, tan, centre, 0.0)
        paint('eyeWhite', lens(s_ * 1.6, 0.0, 2.1, 0.42, 0.2), nrm, tan, centre, 0.04)
        paint('iris', [(s_ * 1.6 + 0.36 * math.cos(2 * math.pi * j / 14), -0.02 + 0.36 * math.sin(2 * math.pi * j / 14)) for j in range(14)], nrm, tan, centre, 0.08)
        paint('eyeBlack', [(s_ * 1.6 + 0.16 * math.cos(2 * math.pi * j / 10), -0.02 + 0.16 * math.sin(2 * math.pi * j / 10)) for j in range(10)], nrm, tan, centre, 0.12)
        brow = [(s_ * (0.35 + 2.6 * t), 1.05 + 0.55 * math.sin(math.pi * (0.25 + 0.75 * t))) for t in (j / 10 for j in range(11))]
        paint('eyeBlack', strip(brow, 0.24), nrm, tan, centre, 0.0)
    paint('thirdEye', [(0.0, 1.0), (0.22, 1.3), (0.0, 1.6), (-0.22, 1.3)], nrm, tan, centre, 0.0)
    curl = [(-0.32, -0.18), (-0.36, -0.42), (-0.2, -0.62), (0.06, -0.66), (0.26, -0.82), (0.24, -1.08), (0.04, -1.22), (0.0, -1.5), (0.0, -1.9)]
    paint('nose', strip(curl, 0.2), nrm, tan, centre, 0.0)
for name, bm in PAINT.items():
    finish(name, bm, M[name], smooth_sides=False)
TZ = HZ1 + 0.5
for i in range(13):
    w = 9.2 - (9.2 - 3.0) * i / 12
    box(f'step{i}', M['gold'], P(0, 0, TZ + 1.0 * i + 0.48), (w * S, w * S, 1.02 * S), bevel=0.0003)
TOP = TZ + 1.0 * 13
lathe('parasol', M['gold'], [(0.0, 0.0), (0.9 * S, 0.0), (3.4 * S, 0.7 * S), (3.5 * S, 1.2 * S), (1.2 * S, 2.1 * S), (0.0, 2.2 * S)], P(0, 0, TOP), segs=32, smooth=False)
lathe('pinnacle', M['gold'], [(0.0, 0.0), (0.9 * S, 0.0), (1.2 * S, 0.9 * S), (0.65 * S, 1.8 * S), (1.0 * S, 2.6 * S), (0.4 * S, 3.9 * S), (0.0, 4.7 * S)], P(0, 0, TOP + 2.1), segs=24, smooth=True)

# ------------------------------------------------------------------ prayer flags from the spire to the terraces' edges
FLAGS = [bmesh.new() for _ in FLAG]
STRING = bmesh.new()
top = P(0, 0, TOP - 1.0)
for k in range(16):
    a = 2 * math.pi * (k + 0.5) / 16
    d = Vector((math.cos(a), math.sin(a)))
    # where the line meets the lowest terrace's wall
    reach = 38.0 / max(abs(d.x), abs(d.y)) - 0.3
    end = P(d.x * reach, d.y * reach, 3.9)
    v = end - top
    L = v.length
    sag = 2.2
    n = int(L / (1.5 * S))
    prev = None
    for j in range(n):
        t0, t1 = j / n, (j + 0.68) / n
        p0 = top + v * t0 - Vector((0, 0, sag * S * math.sin(math.pi * t0)))
        p1 = top + v * t1 - Vector((0, 0, sag * S * math.sin(math.pi * t1)))
        drop = Vector((0, 0, 0.95 * S))
        bm = FLAGS[(j + k) % len(FLAG)]
        bm.faces.new([bm.verts.new(p) for p in (p0, p1, p1 - drop, p0 - drop)])
    bmesh.ops.create_cube(STRING, size=1.0, matrix=Matrix.Translation((top + end) / 2) @ (v.to_track_quat('X', 'Z').to_matrix().to_4x4()) @ Matrix.Diagonal((L, 0.06 * S, 0.06 * S, 1)))
for k, bm in enumerate(FLAGS):
    finish(f'flags{k}', bm, FLAG[k], smooth_sides=False)
finish('strings', STRING, M['eyeBlack'], smooth_sides=False)

# ------------------------------------------------------------------ the ring of houses and monasteries round the square
NEAR = math.radians(-104)        # the side nearest the camera: low shops only
WIN, SHOPS = [], []
th, END = math.radians(-82), math.radians(-98) + 2 * math.pi     # the street out of the square between them, by the gate
while th < END - 0.02:
    span = min(math.radians(rng.uniform(8.5, 13.0)), END - th)
    mid = th + span / 2
    near = abs(math.atan2(math.sin(mid - NEAR), math.cos(mid - NEAR)))
    floors = 1 if near < math.radians(48) else (2 if near < math.radians(70) else rng.choice((3, 4, 4, 5)))
    h = 3.4 * floors + 0.8
    r0, r1 = 55.0, 65.0
    w = 2 * r0 * math.sin(span / 2) - 0.3
    c = Vector((math.cos(mid), math.sin(mid)))
    t = Vector((-c.y, c.x, 0.0))
    body = box(f'house{len(SHOPS)}', rng.choice(FACADES), P(c.x * (r0 + r1) / 2, c.y * (r0 + r1) / 2, h / 2), (w * S, (r1 - r0) * S, h * S), rot_z=mid + math.pi / 2, bevel=0.0003)
    box(f'parapet{len(SHOPS)}', M['wash'], P(c.x * (r0 + 0.3), c.y * (r0 + 0.3), h + 0.4), (w * S, 0.6 * S, 0.8 * S), rot_z=mid + math.pi / 2, bevel=0)
    if floors >= 3 and rng.random() < 0.5:
        cylinder(f'tank{len(SHOPS)}', M['eyeBlack'], 0.8 * S, 1.6 * S, P(c.x * (r0 + 6.0), c.y * (r0 + 6.0), h), segs=12)
    face = P(c.x * (r0 - 0.03), c.y * (r0 - 0.03), 0.0)
    n_bays = max(1, int(w / 3.2))
    for b in range(n_bays):
        u = (b + 0.5) / n_bays * w - w / 2
        base = face + t * u * S
        SHOPS.append((base.x, base.y, Z0 + 0.1 * S, 2.2 * S, 2.6 * S, (-c.x, -c.y), 'rect'))
        for f in range(1, floors):
            WIN.append((base.x, base.y, Z0 + (3.4 * f + 0.9) * S, 1.3 * S, 1.7 * S, (-c.x, -c.y), 'rect'))
    th += span
glazed('windows', WIN, M['darkWood'], depth=0.3 * S)
windows('shops', M['bShadow'], SHOPS, depth=0.3 * S)
# the gate on the street out of the square
g = Vector((math.cos(-math.pi / 2), math.sin(-math.pi / 2)))
for s_ in (-1, 1):
    box(f'gatePier{s_}', M['wash'], P(s_ * 4.4, -56.0, 3.0), (1.4 * S, 1.4 * S, 6.0 * S), bevel=0.0002)
box('gateLintel', M['wash'], P(0, -56.0, 6.5), (10.6 * S, 1.6 * S, 1.0 * S), bevel=0.0002)
gable_roof('gateRoof', M['gold'], -5.6 * S, 5.6 * S, -57.2 * S, -54.8 * S, Z0 + 7.0 * S, 1.4 * S, over=0.0, along='x')

# ------------------------------------------------------------------ people walking the kora, a few on the terraces
for k in range(26):
    a = rng.uniform(0, 2 * math.pi)
    r = rng.uniform(41.0, 52.0)
    c = P(r * math.cos(a), r * math.sin(a), 0.0)
    person(f'p{k}', c.x, c.y, a + math.pi, ('red', 'blue', 'yellow', 'green', 'white')[k % 5], z=c.z, scale=1.2)
for k, (x, y, z) in enumerate(((-12.0, -30.0, 6.0), (10.0, -30.5, 6.0), (-20.0, -25.0, 9.0), (22.0, -18.0, 9.0), (30.0, 6.0, 6.0))):
    c = P(x, y, z)
    person(f'q{k}', c.x, c.y, rng.random() * 6, ('red', 'yellow', 'green')[k % 3], z=c.z, scale=1.2)

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('boudhanath')
