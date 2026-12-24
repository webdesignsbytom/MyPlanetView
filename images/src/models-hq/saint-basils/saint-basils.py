# Saint Basil's Cathedral in the high-quality look (hq.py), on Red Square's cobbles: the red brick
# church on its arcaded gallery, the central tower with tiers of white kokoshnik gables, its tall
# tent roof in a diamond pattern and little gold dome; round it four big and four small octagonal
# towers, each with white pilasters and bands, gables, a drum and an onion dome in its own pattern
# (spirals, zigzags, facets), every one with a gold Orthodox cross; the bell tower with its open
# belfry and green tent; all on its raised terrace, a grey stone retaining wall with an iron railing on
# top, small lawns and grouped trees on it; Red Square's grey cobbles all round, down over the base's
# edge; Minin and Pozharsky's monument in front on the square, people.
# Run: blender -b --factory-startup -P saint-basils.py -- saint-basils-1024.png 1024 saint-basils.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from scenery import *

setup(base=False)
rng = random.Random(1561)
M['basilBrick'] = banded(material('basilBrick', '#b4423a', 0.7, vary='#9e352e', vary_scale=24, bump=0.1, bump_scale=200), 'Z', 18.0, strength=0.12)
M['trim'] = material('trim', '#f3eee2', 0.5, vary='#e7e0cf', vary_scale=20, bump=0.05, bump_scale=120)
M['cobble'] = material('cobble', '#a29c93', 0.85, vary='#8c867d', vary_scale=40, bump=0.35, bump_scale=260)
M['dkGranite'] = material('dkGranite', '#77716b', 0.55, vary='#67625c', vary_scale=40, bump=0.08, bump_scale=200)
DOME = {
    'gold': material('domeGold', '#e8b84a', 0.24, metallic=1.0),
    'green': material('domeGreen', '#2f9a5c', 0.3, coat=0.5),
    'yellow': material('domeYellow', '#f0c545', 0.3, coat=0.5),
    'red': material('domeRed', '#cf3b30', 0.3, coat=0.5),
    'white': material('domeWhite', '#f5f2ea', 0.3, coat=0.5),
    'blue': material('domeBlue', '#2f63b6', 0.3, coat=0.5),
    'cream': material('domeCream', '#efe3c4', 0.4, coat=0.3),
}


def multi(name, bm, mats, smooth=True):
    """A mesh whose faces carry their own material index (domes in patterns)."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = smooth
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for m in mats:
        me.materials.append(m)
    return ob


def smooth_profile(pts, sub=4):
    """Catmull-Rom through (r, z) points, `sub` samples between each pair."""
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = (Vector(P[j]) for j in (i - 1, i, i + 1, i + 2))
        for s in range(sub):
            t = s / sub
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(Vector(pts[-1]))
    return [(max(0.0, v.x), v.y) for v in out]


def patterned_lathe(name, mats, profile, base, segs, pattern, poly=0, smooth=True):
    """A solid of revolution whose faces take mats[pattern(i, k, rings, segs)]; `poly` > 0 makes its
    sections a polygon of that many straight sides instead of a circle (a tent roof)."""
    bm = bmesh.new()
    x0, y0, z0 = base

    def ring_pt(r, k):
        if poly:
            per = segs // poly
            j, f = k // per, (k % per) / per
            a0, a1 = 2 * math.pi * j / poly, 2 * math.pi * (j + 1) / poly
            c = Vector((math.cos(a0), math.sin(a0))).lerp(Vector((math.cos(a1), math.sin(a1))), f)
            return x0 + r * c.x, y0 + r * c.y
        a = 2 * math.pi * k / segs
        return x0 + r * math.cos(a), y0 + r * math.sin(a)
    rings = []
    for r, z in profile[:-1]:
        rings.append([bm.verts.new((*ring_pt(r, k), z0 + z)) for k in range(segs)])
    pole = bm.verts.new((x0, y0, z0 + profile[-1][1]))
    n = len(rings)
    for i in range(n - 1):
        for k in range(segs):
            f = bm.faces.new((rings[i][k], rings[i][(k + 1) % segs], rings[i + 1][(k + 1) % segs], rings[i + 1][k]))
            f.material_index = pattern(i, k, n, segs)
    for k in range(segs):
        f = bm.faces.new((rings[-1][k], rings[-1][(k + 1) % segs], pole))
        f.material_index = pattern(n - 1, k, n, segs)
    bm.faces.new(list(reversed(rings[0])))
    return multi(name, bm, mats, smooth)


def spiral(stripes, twist):
    return lambda i, k, ni, nk: int(math.floor((k + 0.5) / nk * stripes + (i + 0.5) / ni * twist)) % 2


def zigzag(bands, teeth):
    return lambda i, k, ni, nk: int(math.floor((i + 0.5) / ni * bands + 0.6 * abs(((k + 0.5) / nk * teeth) % 1 * 2 - 1))) % 2


def facets(cols, rows):
    return lambda i, k, ni, nk: int(math.floor((k + 0.5) / nk * cols + 0.5 * (math.floor((i + 0.5) / ni * rows) % 2)) + math.floor((i + 0.5) / ni * rows)) % 2


ONION = smooth_profile([(0.11, 0.0), (0.15, 0.06), (0.172, 0.13), (0.157, 0.2), (0.118, 0.26), (0.068, 0.31), (0.028, 0.35), (0.006, 0.385), (0.0, 0.39)], 4)


def cross(name, x, y, z, s):
    """A gold Orthodox cross on an orb: the upright, the bar, the little top bar and the slanted foot."""
    lathe(name + 'Orb', M['gold'], [(0.0, 0.0), (0.014 * s, 0.006 * s), (0.018 * s, 0.018 * s), (0.012 * s, 0.03 * s), (0.0, 0.034 * s)], (x, y, z), segs=16, smooth=True)
    z += 0.03 * s
    bar(name + 'Up', M['gold'], (x, y, z), (x, y, z + 0.13 * s), 0.008 * s)
    bar(name + 'Bar', M['gold'], (x - 0.04 * s, y, z + 0.085 * s), (x + 0.04 * s, y, z + 0.085 * s), 0.007 * s)
    bar(name + 'Top', M['gold'], (x - 0.022 * s, y, z + 0.112 * s), (x + 0.022 * s, y, z + 0.112 * s), 0.006 * s)
    bar(name + 'Foot', M['gold'], (x - 0.026 * s, y, z + 0.03 * s), (x + 0.026 * s, y, z + 0.048 * s), 0.006 * s)


def onion(name, x, y, z, s, colours, pattern):
    patterned_lathe(name, [DOME[c] for c in colours], [(r * s, h * s) for r, h in ONION], (x, y, z), 96, pattern)
    cross(name + 'Cross', x, y, z + 0.385 * s, s * 1.2)


def octagon(name, mat, x, y, r, z0, h):
    return lathe(name, mat, [(r, 0), (r, h)], (x, y, z0), segs=8)


def faces8(x, y, r):
    """Each flat face of an octagon of corner radius r: (centre x, y, normal, width)."""
    d, w = r * math.cos(math.pi / 8), 2 * r * math.sin(math.pi / 8)
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        yield x + d * math.cos(a), y + d * math.sin(a), (math.cos(a), math.sin(a)), w


def gables(name, x, y, r, z0, scale=1.0):
    """A tier of kokoshniks round an octagon: white pointed gables with a brick infill."""
    outer, inner = [], []
    for fx, fy, nrm, w in faces8(x, y, r):
        outer.append((fx + nrm[0] * 0.004, fy + nrm[1] * 0.004, z0, w * 0.96, w * 1.05 * scale, nrm, 'pointed'))
        inner.append((fx + nrm[0] * 0.01, fy + nrm[1] * 0.01, z0 + w * 0.12, w * 0.68, w * 0.8 * scale, nrm, 'pointed'))
    windows(name + 'White', M['trim'], outer, depth=0.014)
    windows(name + 'Brick', M['basilBrick'], inner, depth=0.008)


def tower(name, x, y, r, h, z0, drum_h):
    """An octagonal brick tower: white base and bands, corner pilasters, windows, a tier of gables,
    then a narrower drum with its own windows; returns the drum's top."""
    octagon(name, M['basilBrick'], x, y, r, z0, h)
    for zz, hh in ((z0, 0.03), (z0 + h * 0.48, 0.018), (z0 + h - 0.02, 0.025)):
        lathe(f'{name}Band{zz:.3f}', M['trim'], [(r * 1.04, 0), (r * 1.04, hh)], (x, y, zz), segs=8)
    for k in range(8):
        a = 2 * math.pi * k / 8
        cx, cy = x + r * 1.01 * math.cos(a), y + r * 1.01 * math.sin(a)
        bar(f'{name}Pilaster{k}', M['trim'], (cx, cy, z0), (cx, cy, z0 + h), r * 0.12)
    specs = []
    for fx, fy, nrm, w in faces8(x, y, r):
        specs.append((fx + nrm[0] * 0.002, fy + nrm[1] * 0.002, z0 + h * 0.18, w * 0.34, h * 0.22, nrm, 'round'))
        specs.append((fx + nrm[0] * 0.002, fy + nrm[1] * 0.002, z0 + h * 0.56, w * 0.3, h * 0.2, nrm, 'round'))
    windows(name + 'Windows', M['shadow'], specs, depth=0.008)
    gables(name + 'Gables', x, y, r, z0 + h - 0.02)
    # the drum
    rd = r * 0.66
    top = z0 + h + r * 0.25
    lathe(name + 'Step', M['trim'], [(r * 0.92, 0), (r * 0.92, 0.012), (rd * 1.08, r * 0.25)], (x, y, z0 + h), segs=8)
    octagon(name + 'Drum', M['basilBrick'], x, y, rd, top, drum_h)
    lathe(name + 'DrumCornice', M['trim'], [(rd * 1.08, 0), (rd * 1.08, 0.016)], (x, y, top + drum_h - 0.016), segs=8)
    windows(name + 'DrumWindows', M['shadow'], [(fx, fy, top + drum_h * 0.25, w * 0.34, drum_h * 0.5, nrm, 'round') for fx, fy, nrm, w in faces8(x, y, rd)], depth=0.008)
    return top + drum_h


# ------------------------------------------------------------------ Red Square, the terrace with its wall and railing, its lawns and trees
TH = 0.045                                                 # the terrace's height over the square (its top at G, where the church stands)
GS = G - TH                                                # the square
TC, TB, TR = (0.04, 0.08), (1.18, 1.01), 0.5               # the terrace: a rounded box (centre, half sizes, corner radius)


def tsd(x, y):
    """Signed distance to the terrace's edge (below 0 on the terrace)."""
    qx, qy = abs(x - TC[0]) - (TB[0] - TR), abs(y - TC[1]) - (TB[1] - TR)
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - TR


def rbox_sd(x, y, x0, y0, x1, y1, r):
    cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    qx, qy = abs(x - cx) - (hx - r), abs(y - cy) - (hy - r)
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r


LAWNS = ((-1.11, -0.38, -0.85, 0.84), (0.86, -0.74, 1.17, 0.34))   # small lawns on the terrace


def lawn(x, y, m=0.0):
    return any(rbox_sd(x, y, *b, 0.04) < -m for b in LAWNS) and tsd(x, y) < -0.03 - m


class Square:
    """The ground between the setts: Red Square a step below the terrace (its rise hidden in the retaining
    wall), the terrace, the lawns."""
    order = 5

    def __init__(self, land):
        self.cobble = land.mat(material('sbJoint', '#706b65', 0.95, vary='#66625c', vary_scale=30.0))
        self.flags = land.mat(material('sbTerraceJoint', '#8b8680', 0.95, vary='#827d77', vary_scale=30.0))

    def shape(self, x, y, z):
        return z if tsd(x, y) < 0.003 else z - TH

    def pick(self, z, nzv, x, y):
        if tsd(x, y) >= 0.003:
            return self.cobble
        return 0 if lawn(x, y) else self.flags

    def clear(self, x, y, r):
        return lawn(x, y, r * 0.5)

    def dress(self):
        pass


land = Land(base=lambda x, y: 0.0, grass=('#6e9a45', '#78a24c'), earth='#706b65', cut='#706b65')
SQ = land.add(Square(land))
land.build()


def outline(o, ds=0.004):
    """The terrace's edge pushed out by o, as evenly spaced points (counter-clockwise)."""
    pts = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        cx, cy = TC[0] + sx * (TB[0] - TR), TC[1] + sy * (TB[1] - TR)
        for j in range(25):
            a = math.pi / 2 * (k + j / 24)
            pts.append((cx + (TR + o) * math.cos(a), cy + (TR + o) * math.sin(a)))
    out, acc = [pts[0]], 0.0
    loop = pts + [pts[0]]
    for (ax, ay), (bx, by) in zip(loop, loop[1:]):
        L = math.hypot(bx - ax, by - ay)
        t = ds - acc
        while t <= L:
            out.append((ax + (bx - ax) * t / L, ay + (by - ay) * t / L))
            t += ds
        acc = L - (t - ds)
    return out[:-1] if math.hypot(out[-1][0] - out[0][0], out[-1][1] - out[0][1]) < ds * 0.5 else out


def ring_band(bm, o0, o1, z0, z1, keep=None):
    """A band round the terrace's edge between offsets o0 and o1, z0 to z1; keep(x, y) False leaves a gap."""
    a, b = outline(o0, 0.006), outline(o1, 0.006)
    n = min(len(a), len(b))
    for i in range(n):
        j = (i + 1) % n
        if keep and not (keep(*a[i]) and keep(*a[j])):
            continue
        fa = [bm.verts.new(v) for v in ((*a[i], z0), (*b[i], z0), (*b[i], z1), (*a[i], z1))]
        fb = [bm.verts.new(v) for v in ((*a[j], z0), (*b[j], z0), (*b[j], z1), (*a[j], z1))]
        add_prism(bm, fa, fb)


STEPS = (0.30, 0.46)                                       # the steps from the square up to the terrace, before the porch
FRONT = TC[1] - TB[1]


def off_steps(x, y):
    return not (STEPS[0] - 0.012 < x < STEPS[1] + 0.012 and y < FRONT + 0.1)


M['sbWall'] = ashlar('sbWall', '#a9a399', '#77726b', '#b4aea4', 1.2, 0.6, 0.023)
M['sbIron'] = material('sbIron', '#303235', 0.5, metallic=0.5)
def sweep(bm, a, b, z0, z1):
    """A solid along two matching polylines (inner a, outer b), from z0 to z1, its ends closed."""
    rings = [[bm.verts.new(v) for v in ((*p, z0), (*q, z0), (*q, z1), (*p, z1))] for p, q in zip(a, b)]
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((r0[k], r0[(k + 1) % 4], r1[(k + 1) % 4], r1[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


bm = bmesh.new()
ring_band(bm, -0.008, 0.0115, GS - 0.004, G + 0.003, keep=off_steps)   # the retaining wall's core
WA, WB = outline(0.009, 0.002), outline(0.0148, 0.002)
NW = min(len(WA), len(WB))
wr = random.Random(5)
for c in range(4):                                         # its blocks, in four courses, each joint pressed in
    z0 = GS - 0.002 + c * 0.012
    i = int(wr.uniform(0, 14))
    while i < NW - 4:
        L = wr.randint(11, 17)
        j = min(i + L, NW - 1)
        seg = list(range(i, j + 1))
        if all(off_steps(*WA[k]) for k in seg):
            sweep(bm, [WA[k] for k in seg], [WB[k] for k in seg], z0 + 0.0006, z0 + 0.0114)
        i = j + 1
ring_band(bm, -0.01, 0.017, G + 0.001, G + 0.006, keep=off_steps)   # its coping
finish('terraceWall', bm, M['sbWall'], smooth_sides=False)
bm = bmesh.new()
posts = outline(0.003, 0.02)
for i, (x, y) in enumerate(posts):
    if off_steps(x, y):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x, y, G + 0.019)) @ Matrix.Diagonal((0.0035, 0.0035, 0.026, 1.0)))
ring_band(bm, 0.0012, 0.0048, G + 0.027, G + 0.031, keep=off_steps)   # the top rail
ring_band(bm, 0.0015, 0.0045, G + 0.01, G + 0.013, keep=off_steps)    # the bottom rail
finish('terraceRailing', bm, M['sbIron'], smooth_sides=False)
bm = bmesh.new()
for i, (x, y) in enumerate(outline(0.003, 0.42)):
    if off_steps(x, y):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x, y, G + 0.022)) @ Matrix.Diagonal((0.012, 0.012, 0.032, 1.0)))   # stone piers in the railing


def slab_box(bm, x0, y0, x1, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1.0)))


XM = (STEPS[0] + STEPS[1]) / 2
slab_box(bm, STEPS[0] - 0.018, FRONT - 0.0146, STEPS[1] + 0.018, FRONT + 0.012, GS - 0.004, G + 0.0005)   # the threshold in the wall's gap
for x in (STEPS[0] - 0.025, STEPS[1] + 0.025):             # the piers either side of it
    slab_box(bm, x - 0.008, FRONT - 0.011, x + 0.008, FRONT + 0.005, G, G + 0.04)
for k in range(3):                                         # the steps down to the square, outward from the wall
    hw = 0.08 + 0.003 * k
    slab_box(bm, XM - hw, FRONT - 0.014 - 0.02 * (k + 1), XM + hw, FRONT - 0.012, GS - 0.004, G - (k + 1) * TH / 4)
finish('terracePiers', bm, M['sbWall'], smooth_sides=False)


def sett(bm, x, y, a, t, z0, z1, rot):
    """A stone: a square a across at its foot, t at its top, from z0 to z1, turned rot."""
    c, s_ = math.cos(rot), math.sin(rot)
    ring = lambda h, z: [bm.verts.new((x + c * u - s_ * v, y + s_ * u + c * v, z)) for u, v in ((-h, -h), (h, -h), (h, h), (-h, h))]
    lo, hi = ring(a / 2, z0), ring(t / 2, z1)
    for k in range(4):
        bm.faces.new((lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k]))
    bm.faces.new(hi)


def under_church(x, y, m=0.0):
    return ((-0.765 - m < x < 0.765 + m and -0.665 - m < y < 0.865 + m) or (0.85 - m < x < 1.11 + m and 0.59 - m < y < 0.85 + m) or
            (-0.47 - m < x < -0.23 + m and -0.82 - m < y < -0.6) or (0.27 - m < x < 0.49 + m and -0.75 - m < y < -0.6))


sr = random.Random(11)
bm = bmesh.new()
P_S = 0.018                                                # Red Square's setts, in rows set over by half a stone
for j in range(int(3.0 / P_S) + 1):
    y = -1.5 + j * P_S
    for i in range(int(3.0 / P_S) + 1):
        x = -1.5 + i * P_S + (j % 2) * P_S / 2
        if math.hypot(x, y) > PLINTH_R - 0.02 or tsd(x, y) < 0.026:
            continue
        if -0.39 < x < -0.11 and -1.18 < y < -0.98:        # the monument's plinth
            continue
        if STEPS[0] - 0.02 < x < STEPS[1] + 0.02 and y > FRONT - 0.09:
            continue
        a = P_S * sr.uniform(0.74, 0.84)
        sett(bm, x + sr.uniform(-0.0012, 0.0012), y + sr.uniform(-0.0012, 0.0012), a, a * 0.7, GS - 0.0005, GS + sr.uniform(0.0016, 0.0026), sr.uniform(-0.08, 0.08))
finish('squareSetts', bm, material('sbSett', '#908b84', 0.85, vary='#7c776f', vary_scale=90.0, bump=0.2, bump_scale=600.0), smooth_sides=False)
bm = bmesh.new()
P_F = 0.03                                                 # the terrace's flags
for j in range(int(3.0 / P_F) + 1):
    y = -1.5 + j * P_F
    for i in range(int(3.0 / P_F) + 1):
        x = -1.5 + i * P_F + (j % 2) * P_F / 2
        if tsd(x, y) > -0.024 or lawn(x, y, -0.02) or under_church(x, y, 0.012):
            continue
        a = P_F * sr.uniform(0.86, 0.9)
        sett(bm, x, y, a, a * 0.9, G - 0.001, G + sr.uniform(0.0009, 0.0014), sr.uniform(-0.02, 0.02))
finish('terraceFlags', bm, material('sbFlag', '#aba69e', 0.85, vary='#9f9a92', vary_scale=60.0, bump=0.15, bump_scale=500.0), smooth_sides=False)


def keep_off(x, y, r):
    """The church, its porch and stairs, and the bell tower stay clear of the trees."""
    return (-0.8 - r < x < 0.8 + r and -0.84 - r < y < 0.9 + r) or (0.82 - r < x < 1.14 + r and 0.56 - r < y < 0.88 + r)


CLUMPS = ((-0.98, 0.56, 0.24), (1.02, -0.4, 0.2))
wood(land, lambda x, y: max((r - math.hypot(x - cx, y - cy)) / r for cx, cy, r in CLUMPS), kind='broadleaf', size=0.06, density=2.0, cap=30, seed=41,
     gaps=0.0, colours=('#3f6a2c', '#4b7532', '#58803a'), avoid=keep_off)

# ------------------------------------------------------------------ the arcaded gallery the church stands on
TX, TY = 0.0, 0.1
GW, GH = 1.5, 0.2
P = G + GH
box('gallery', M['basilBrick'], (TX, TY, G + GH / 2), (GW, GW, GH), bevel=0.004)
box('galleryCornice', M['trim'], (TX, TY, P - 0.01), (GW + 0.025, GW + 0.025, 0.02), bevel=0.002)
M['roofGreen'] = banded(material('roofGreen', '#3f7d5b', 0.45, vary='#376f50', vary_scale=12, metallic=0.2), 'X', 9.0, strength=0.2)
box('galleryRoof', M['roofGreen'], (TX, TY, P + 0.004), (GW - 0.03, GW - 0.03, 0.012), bevel=0.003)
box('galleryPlinth', M['trim'], (TX, TY, G + 0.012), (GW + 0.02, GW + 0.02, 0.024), bevel=0.002)
frames, holes = [], []
for nrm in ((0, -1), (1, 0), (0, 1), (-1, 0)):
    for i in range(9):
        u = -GW / 2 + (i + 0.5) * GW / 9
        x, y = TX + nrm[0] * GW / 2 + (-nrm[1]) * u, TY + nrm[1] * GW / 2 + nrm[0] * u
        frames.append((x, y, G + 0.035, 0.11, 0.135, nrm, 'round'))
        holes.append((x + nrm[0] * 0.004, y + nrm[1] * 0.004, G + 0.04, 0.08, 0.115, nrm, 'round'))
windows('galleryFrames', M['trim'], frames, depth=0.01)
windows('galleryArches', M['shadow'], holes, depth=0.01)
# the stairs up to it, with a tented porch
for k in range(6):
    box(f'stair{k}', M['trim'], (TX - 0.35, TY - GW / 2 - 0.13 + k * 0.022, G + (k + 1) * GH / 12), (0.2, 0.05, (k + 1) * GH / 6), bevel=0.002)
box('porch', M['basilBrick'], (TX + 0.38, TY - GW / 2 - 0.08, G + 0.15), (0.2, 0.16, 0.3), bevel=0.003)
windows('porchArch', M['shadow'], [(TX + 0.38, TY - GW / 2 - 0.16, G + 0.03, 0.1, 0.17, (0, -1), 'round')], depth=0.01)
patterned_lathe('porchTent', [M['basilBrick'], DOME['green']], [(0.15, 0.0), (0.02, 0.22), (0.0, 0.23)], (TX + 0.38, TY - GW / 2 - 0.08, G + 0.3), 32, lambda i, k, ni, nk: 1, poly=4)

# ------------------------------------------------------------------ the central tower and its tent
CR = 0.25
ctop = P + 0.6
octagon('central', M['basilBrick'], TX, TY, CR, P, 0.6)
for zz in (P + 0.29, ctop - 0.02):
    lathe(f'centralBand{zz:.3f}', M['trim'], [(CR * 1.03, 0), (CR * 1.03, 0.02)], (TX, TY, zz), segs=8)
for k in range(8):
    a = 2 * math.pi * k / 8
    bar(f'centralPilaster{k}', M['trim'], (TX + CR * 1.01 * math.cos(a), TY + CR * 1.01 * math.sin(a), P), (TX + CR * 1.01 * math.cos(a), TY + CR * 1.01 * math.sin(a), ctop), 0.026)
windows('centralWindows', M['shadow'], [(fx, fy, P + 0.36, w * 0.3, 0.16, nrm, 'round') for fx, fy, nrm, w in faces8(TX, TY, CR)], depth=0.008)
# three tiers of gables, stepping in
r = CR
z = ctop - 0.02
for t in range(3):
    gables(f'centralGables{t}', TX, TY, r, z, scale=1.0)
    lathe(f'centralTier{t}', M['basilBrick'], [(r * 0.98, 0), (r * 0.98, 0.06), (r * 0.86, 0.075)], (TX, TY, z), segs=8)
    z += 0.075
    r *= 0.86
# the tent: cream with a green diamond pattern, on its own corner pilasters
patterned_lathe('tent', [DOME['cream'], DOME['green']], [(r * 1.02, 0.0), (r * 0.18 + 0.03, 0.66), (0.0, 0.67)], (TX, TY, z), 64,
                lambda i, k, ni, nk: 1 if (k % 8 in (3, 4)) and (i % 3 == 1) else 0, poly=8)
for k in range(8):
    a = 2 * math.pi * k / 8
    bar(f'tentRib{k}', M['trim'], (TX + r * 1.03 * math.cos(a), TY + r * 1.03 * math.sin(a), z), (TX + (r * 0.18 + 0.03) * math.cos(a), TY + (r * 0.18 + 0.03) * math.sin(a), z + 0.66), 0.012)
z += 0.6
octagon('lantern', M['basilBrick'], TX, TY, 0.06, z, 0.09)
windows('lanternWindows', M['shadow'], [(fx, fy, z + 0.02, w * 0.4, 0.05, nrm, 'round') for fx, fy, nrm, w in faces8(TX, TY, 0.06)], depth=0.006)
onion('centralDome', TX, TY, z + 0.085, 0.5, ('gold', 'gold'), lambda *a: 0)

# ------------------------------------------------------------------ four big towers and four small ones
BIG = (((0.0, -0.52), ('green', 'yellow'), spiral(8, 1.3)), ((-0.52, 0.0), ('red', 'white'), zigzag(6, 8)),
       ((0.52, 0.0), ('blue', 'white'), spiral(10, -1.1)), ((0.0, 0.52), ('green', 'gold'), facets(14, 7)))
for k, ((dx, dy), cols, pat) in enumerate(BIG):
    x, y = TX + dx, TY + dy
    top = tower(f'big{k}', x, y, 0.15, 0.42, P, 0.1)
    onion(f'bigDome{k}', x, y, top - 0.008, 1.08, cols, pat)
SMALL = (((-0.4, -0.4), ('red', 'green'), spiral(8, 1.0)), ((0.4, -0.4), ('yellow', 'green'), facets(12, 6)),
         ((-0.4, 0.4), ('blue', 'yellow'), zigzag(5, 7)), ((0.4, 0.4), ('green', 'white'), spiral(9, -1.2)))
for k, ((dx, dy), cols, pat) in enumerate(SMALL):
    x, y = TX + dx, TY + dy
    top = tower(f'small{k}', x, y, 0.105, 0.3, P, 0.07)
    onion(f'smallDome{k}', x, y, top - 0.006, 0.74, cols, pat)

# ------------------------------------------------------------------ the bell tower
BX, BY = 0.98, 0.72
box('bellBase', M['basilBrick'], (BX, BY, G + 0.17), (0.24, 0.24, 0.34), bevel=0.003)
box('bellBaseBand', M['trim'], (BX, BY, G + 0.34), (0.26, 0.26, 0.02), bevel=0.002)
windows('bellBaseWindows', M['shadow'], [(BX + nx * 0.121, BY + ny * 0.121, G + 0.12, 0.05, 0.12, (nx, ny), 'round') for nx, ny in ((0, -1), (-1, 0), (1, 0), (0, 1))], depth=0.006)
arcade_ring('belfry', M['basilBrick'], 0.11, 0.02, G + 0.35, 0.16, 8, 0.032, phase=math.pi / 8, matrix=Matrix.Translation((BX, BY, 0)))
octagon('belfryCore', M['shadow'], BX, BY, 0.07, G + 0.35, 0.14)
for zz in (G + 0.35, G + 0.5):
    lathe(f'belfryBand{zz:.3f}', M['trim'], [(0.12, 0), (0.12, 0.018)], (BX, BY, zz), segs=8)
patterned_lathe('bellTent', [DOME['green'], DOME['cream']], [(0.12, 0.0), (0.03, 0.3), (0.0, 0.305)], (BX, BY, G + 0.518), 64,
                lambda i, k, ni, nk: 0, poly=8)
onion('bellDome', BX, BY, G + 0.8, 0.3, ('gold', 'gold'), lambda *a: 0)

# ------------------------------------------------------------------ Minin and Pozharsky, and people
MX, MY = -0.25, -1.08                                      # on the square, before the terrace's wall
box('monPlinth', M['dkGranite'], (MX, MY, GS + 0.02), (0.26, 0.18, 0.04), bevel=0.003)
box('monPedestal', M['dkGranite'], (MX, MY, GS + 0.12), (0.2, 0.12, 0.16), bevel=0.004)
box('monRelief', M['bronze'], (MX, MY - 0.061, GS + 0.12), (0.14, 0.004, 0.08), bevel=0.001)
PZ = GS + 0.2
cylinder('mininBody', M['bronze'], 0.022, 0.1, (MX - 0.03, MY, PZ), segs=12, r2=0.016)
lathe('mininHead', M['bronze'], [(0.0, 0), (0.013, 0.006), (0.012, 0.018), (0.0, 0.026)], (MX - 0.03, MY, PZ + 0.1), segs=12, smooth=True)
bar('mininArm', M['bronze'], (MX - 0.03, MY, PZ + 0.085), (MX - 0.06, MY - 0.02, PZ + 0.15), 0.01)
box('pozharskySeat', M['dkGranite'], (MX + 0.045, MY, PZ + 0.02), (0.05, 0.05, 0.04), bevel=0.002)
cylinder('pozharskyBody', M['bronze'], 0.02, 0.07, (MX + 0.045, MY, PZ + 0.03), segs=12, r2=0.015)
lathe('pozharskyHead', M['bronze'], [(0.0, 0), (0.012, 0.006), (0.011, 0.017), (0.0, 0.024)], (MX + 0.045, MY, PZ + 0.1), segs=12, smooth=True)
box_m('pozharskyShield', M['bronze'], Matrix.Translation((MX + 0.07, MY - 0.01, PZ + 0.04)) @ Matrix.Rotation(0.3, 4, 'Z'), (0.006, 0.035, 0.05), bevel=0.002)
for k, (x, y, shirt) in enumerate(((-0.6, -1.0, 'red'), (0.15, -0.98, 'blue'), (0.45, -1.1, 'yellow'), (-0.85, -0.7, 'green'), (0.75, -0.85, 'red'), (0.9, -0.3, 'blue'))):
    person(f'p{k}', x, y, rng.random() * 6, shirt, z=G + land.z(x, y) + (0.0012 if tsd(x, y) < 0.0 else 0.002))   # on the stones

render('saint-basils')
