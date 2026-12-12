# The Sassi of Matera in the high-quality look (hq.py), laid out in metres: the old town of pale tufa
# rising like an amphitheatre from the Gravina gorge, row upon row of cave houses stacked on their
# terraces, each one's roof the street of the houses above, with arched doors and small windows cut in
# the stone, some under red tiled roofs, little stairways and alleys between; the cliff below them
# pitted with caves, the stream in the gorge and the Murgia's rocky edge in front; Santa Maria de
# Idris on its rock; and on the top of the Civita the Romanesque cathedral with its rose window and its
# tall bell tower, and people on the terraces.
# Run: blender -b --factory-startup -P matera.py -- matera-1024.png 1024 matera.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(2404)
M['mtTufa'] = [material(f'mtTufa{i}', c, 0.88, vary=v, vary_scale=50, bump=0.35, bump_scale=500) for i, (c, v) in
               enumerate((('#dccaa4', '#cfbd97'), ('#d3bf96', '#c6b289'), ('#e4d5b4', '#d8c9a8'), ('#c9b48b', '#bca77f')))]
M['mtRock'] = material('mtRock', '#bca984', 0.92, vary='#a9966f', vary_scale=30, bump=0.6, bump_scale=200)
M['mtStreet'] = material('mtStreet', '#cdbd9b', 0.88, vary='#c1b08e', vary_scale=60, bump=0.3, bump_scale=400)
M['mtScrub'] = material('mtScrub', '#9a9462', 0.92, vary='#8a8556', vary_scale=40, bump=0.3, bump_scale=200)
M['mtRoof'] = banded(material('mtRoof', '#a9643e', 0.8, vary='#975838', vary_scale=40), 'Z', 70.0, 0.4)
M['mtDark'] = material('mtDark', '#3a2e25', 0.9)
M['mtBush'] = material('mtBush', '#6d7a45', 0.85, vary='#7c8a50', vary_scale=40, bump=0.3, bump_scale=200)
bpy.data.objects['turf'].data.materials[0] = M['mtScrub']

S = 0.0172              # metres to the tile's units
Z0 = G + 0.002
RC = (PLINTH_R - 0.006) / S
CC = (0.0, -132.0)      # the amphitheatre's middle, out over the gorge
ROW, RISE, NROW, R0 = 6.0, 2.7, 12, -46.0
TOP = 12.0 + RISE * NROW


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def rho(u, v):
    return math.hypot(u - CC[0], v - CC[1]) + CC[1]


def level(u, v):
    p = rho(u, v)
    if p < -60.0:
        return 1.0 + 6.0 * (1.0 - sst(-68.0, -61.0, p)) + 0.8 * math.sin(u * 0.09)
    if p < -54.0:
        return 0.9
    if p < R0:
        return 1.0 + 11.0 * sst(-54.0, R0 + 0.6, p)
    if p < R0 + ROW * NROW:
        return 12.0 + RISE * int((p - R0) / ROW)
    return TOP


def smooth(u, v):
    p = rho(u, v)
    if R0 <= p < R0 + ROW * NROW:
        return 12.0 + RISE * (p - R0) / ROW
    return level(u, v)


def hgt(u, v):
    b = sst(46.0, 58.0, abs(u))
    h = (1.0 - b) * level(u, v) + b * smooth(u, v) * (1.0 - 0.85 * sst(56.0, 86.0, abs(u)))
    return h * (1.0 - sst(RC - 2.6, RC - 0.4, math.hypot(u, v)))


def rot_pts(cx, cy, pts, a):
    c, s = math.cos(a), math.sin(a)
    return [(cx + c * x - s * y, cy + s * x + c * y) for x, y in pts]


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def section(bm, cx, cy, a, x0, x1, yz):
    f = [bm.verts.new(P(*rot_pts(cx, cy, [(x0, y)], a)[0], z)) for y, z in yz]
    b = [bm.verts.new(P(*rot_pts(cx, cy, [(x1, y)], a)[0], z)) for y, z in yz]
    add_prism(bm, f, b)


def window(x, y, z, w, h, n, shape='rect'):
    q = P(x, y, z)
    WIN.append((q.x, q.y, q.z, w * S, h * S, n, shape))


BEFORE = set(bpy.data.objects)
WIN = []
tufa = [bmesh.new() for _ in M['mtTufa']]
roofs, rock = bmesh.new(), bmesh.new()

# ------------------------------------------------------------------ the houses on their terraces
k_house = 0
SPOTS, FLAT = [], []
for k in range(NROW + 1):
    Rf = R0 + ROW * k - CC[1]                     # the row's front edge, from the amphitheatre's middle
    z = 12.0 + RISE * k if k < NROW else TOP
    phi = -0.62
    while phi < 0.62:
        w = rng.uniform(5.0, 9.0)
        gap = rng.choice((0.3, 0.3, 0.6, 1.6, 2.6))
        dphi = (w + gap) / Rf
        mid = phi + w / 2 / Rf
        phi += dphi
        d = (math.sin(mid), math.cos(mid))
        t = (math.cos(mid), -math.sin(mid))
        dep = rng.uniform(6.0, 9.0) if k < NROW else rng.uniform(8.0, 12.0)
        back = 0.0 if k < NROW else rng.uniform(0.0, 6.0)
        fx, fy = CC[0] + (Rf + back) * d[0], CC[1] + (Rf + back) * d[1]
        cx, cy = fx + d[0] * dep / 2, fy + d[1] * dep / 2
        pts = [(fx + t[0] * s * w / 2 + d[0] * e, fy + t[1] * s * w / 2 + d[1] * e) for s, e in ((-1, 0), (1, 0), (1, dep), (-1, dep))]
        if max(math.hypot(x, y) for x, y in pts) > RC - 2.0 or max(abs(x) for x, y in pts) > 47.0:
            continue
        if k == NROW and -26.0 < cx < 46.0 and cy > 20.0:
            continue                                                      # the cathedral's place
        if k < NROW and rng.random() < 0.08:
            continue
        hh = rng.choice((3.6, 4.4, 5.2, 6.4, 7.6)) if k < NROW else rng.choice((7.0, 9.0, 11.0))
        bm = tufa[k_house % len(tufa)]
        prism(bm, pts, z - 1.5, z + hh)
        a = math.atan2(t[1], t[0])
        if rng.random() < 0.3 or k == NROW:                               # a tiled roof
            ry = dep / 2 + 0.35
            section(roofs, cx, cy, a, -w / 2 - 0.35, w / 2 + 0.35, [(-ry, z + hh), (ry, z + hh), (0.0, z + hh + dep * 0.22)])
        else:
            prism(bm, [(fx + t[0] * s * (w / 2 - 0.0) + d[0] * e, fy + t[1] * s * (w / 2 - 0.0) + d[1] * e) for s, e in ((-1, -0.25), (1, -0.25), (1, 0.4), (-1, 0.4))], z + hh, z + hh + 0.5)
            if k < NROW:
                FLAT.append((fx + d[0] * (dep * 0.6), fy + d[1] * (dep * 0.6), z + hh))
        n = (-d[0], -d[1])
        dx = rng.uniform(-0.25, 0.25) * w
        window(fx + t[0] * dx, fy + t[1] * dx, z, 1.4, 2.4, n, 'round')
        if hh > 4.2:
            for s in (-1, 1):
                if rng.random() < 0.7:
                    ox = dx + s * w * 0.3
                    if abs(ox) < w / 2 - 0.6:
                        window(fx + t[0] * ox, fy + t[1] * ox, z + hh - 2.2, 0.8, 1.0, n)
        if k < NROW and gap > 1.5 and rng.random() < 0.6:                 # a stair up through the gap
            g0 = phi - gap / 2 / Rf
            gd, gt = (math.sin(g0), math.cos(g0)), (math.cos(g0), -math.sin(g0))
            for i in range(4):
                e0, e1 = ROW - 3.6 + i * 0.9, ROW - 2.7 + i * 0.9
                sp = [(CC[0] + (Rf + e) * gd[0] + gt[0] * s * 0.7, CC[1] + (Rf + e) * gd[1] + gt[1] * s * 0.7) for s, e in ((-1, e0), (1, e0), (1, e1), (-1, e1))]
                prism(rock, sp, z - 1.6, z + RISE * (i + 1) / 4)
        SPOTS.append((cx, cy, z + hh))
        k_house += 1
    if k < NROW:                                                          # caves in the terrace's face between the houses
        for j in range(5):
            mid = rng.uniform(-0.55, 0.55)
            d = (math.sin(mid), math.cos(mid))
            x, y = CC[0] + (Rf + ROW) * d[0], CC[1] + (Rf + ROW) * d[1]
            if math.hypot(x, y) < RC - 4.0 and abs(x) < 44.0:
                window(x, y, z + 0.2, 1.2, 1.8, (-d[0], -d[1]), 'round')

# ------------------------------------------------------------------ caves in the cliff over the gorge
for j in range(26):
    mid = rng.uniform(-0.6, 0.6)
    d = (math.sin(mid), math.cos(mid))
    rr = R0 - CC[1] - rng.uniform(1.0, 5.0)
    x, y = CC[0] + rr * d[0], CC[1] + rr * d[1]
    if math.hypot(x, y) > RC - 4.0 or abs(x) > 44.0:
        continue
    window(x, y, hgt(x, y) - 1.6, rng.uniform(1.2, 2.4), rng.uniform(1.4, 2.4), (-d[0], -d[1]), 'round')

# ------------------------------------------------------------------ Santa Maria de Idris on its rock
IX, IY = -40.0, -24.0
iz = level(IX, IY)
lathe('idrisrock', M['mtRock'], [(r * S, h * S) for r, h in ((9.0, 0.0), (8.0, 4.0), (6.5, 9.0), (4.5, 12.5), (0.0, 13.0))], P(IX, IY, iz - 1.0), segs=10)
prism(tufa[2], [(IX - 3.0, IY - 2.4), (IX + 3.0, IY - 2.4), (IX + 3.0, IY + 2.4), (IX - 3.0, IY + 2.4)], iz + 10.5, iz + 15.0)
section(roofs, IX, IY, 0.0, -3.4, 3.4, [(-2.8, iz + 15.0), (2.8, iz + 15.0), (0.0, iz + 16.4)])
prism(tufa[2], [(IX - 3.0, IY - 0.6), (IX - 2.0, IY - 0.6), (IX - 2.0, IY + 0.6), (IX - 3.0, IY + 0.6)], iz + 15.0, iz + 18.0)
window(IX, IY - 2.4, iz + 11.6, 1.2, 2.2, (0, -1), 'round')

# ------------------------------------------------------------------ the cathedral on the Civita
KX0, KX1, KY0, KY1 = -20.0, 24.0, 30.0, 47.0
prism(tufa[0], [(KX0, KY0), (KX1, KY0), (KX1, KY1), (KX0, KY1)], TOP - 1.0, TOP + 17.0)
section(roofs, (KX0 + KX1) / 2, (KY0 + KY1) / 2, 0.0, KX0 - 0.5, KX1 + 0.5, [((KY0 - KY1) / 2 - 0.6, TOP + 17.0), ((KY1 - KY0) / 2 + 0.6, TOP + 17.0), (0.0, TOP + 21.0)])
prism(tufa[0], [(KX0 - 0.6, KY0 + 3.5), (KX0 + 0.4, KY0 + 3.5), (KX0 + 0.4, KY1 - 3.5), (KX0 - 0.6, KY1 - 3.5)], TOP - 1.0, TOP + 22.5)   # the façade's gable
section(tufa[0], KX0 - 0.1, (KY0 + KY1) / 2, 0.0, -0.5, 0.5, [((KY0 - KY1) / 2 + 3.5, TOP + 22.5), ((KY1 - KY0) / 2 - 3.5, TOP + 22.5), (0.0, TOP + 25.5)])
cylinder('rosewindow', M['mtDark'], 2.6 * S, 0.5 * S, (0, 0, 0), segs=24, matrix=Matrix.Translation(P(KX0 - 0.7, (KY0 + KY1) / 2, TOP + 15.0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Y'))
annulus('roserim', M['mtTufa'][2], 3.1 * S, 2.5 * S, -0.9 * S, -0.5 * S, segs=24, matrix=Matrix.Translation(P(KX0 - 0.1, (KY0 + KY1) / 2, TOP + 15.0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Y'))
for i in range(8):
    a = math.pi * i / 8
    bar(f'spoke{i}', M['mtTufa'][2], P(KX0 - 0.8, (KY0 + KY1) / 2 + 2.5 * math.cos(a), TOP + 15.0 + 2.5 * math.sin(a)),
        P(KX0 - 0.8, (KY0 + KY1) / 2 - 2.5 * math.cos(a), TOP + 15.0 - 2.5 * math.sin(a)), 0.3 * S)
window(KX0 - 0.6, (KY0 + KY1) / 2, TOP, 2.6, 5.0, (-1, 0), 'round')
for j in range(9):                                                        # blind arcading and windows along the side
    x = KX0 + 3.0 + j * (KX1 - KX0 - 6.0) / 8
    window(x, KY0, TOP + 11.0, 1.4, 3.0, (0, -1), 'round')
    window(x, KY0, TOP + 15.2, 2.6, 1.2, (0, -1), 'round')
window(4.0, KY0, TOP, 2.4, 4.6, (0, -1), 'round')
TX0, TX1, TY0, TY1 = 25.0, 32.0, 36.0, 43.0
TCX, TCY = (TX0 + TX1) / 2, (TY0 + TY1) / 2
prism(tufa[0], [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)], TOP - 1.0, TOP + 38.0)
for zc in (TOP + 12.0, TOP + 22.0, TOP + 31.0, TOP + 38.0):
    prism(tufa[2], [(TX0 - 0.4, TY0 - 0.4), (TX1 + 0.4, TY0 - 0.4), (TX1 + 0.4, TY1 + 0.4), (TX0 - 0.4, TY1 + 0.4)], zc - 0.7, zc)
for zc, w in ((TOP + 15.0, 1.0), (TOP + 24.5, 1.4), (TOP + 32.5, 1.8)):
    for n, (x, y) in (((0, -1), (TCX, TY0)), ((-1, 0), (TX0, TCY))):
        for o in (-0.9, 0.9):
            window(x + (o if n[1] else 0.0), y + (0.0 if n[1] else o), zc, w * 0.7, 3.4, n, 'round')
q = P(TCX, TCY, TOP + 38.0)
pyramid('towercap', M['mtRoof'], q.x, q.y, q.z, 6.6 * S, 5.0 * S)

for i, bm in enumerate(tufa):
    finish(f'tufa{i}', bm, M['mtTufa'][i], smooth_sides=False)
finish('roofs', roofs, M['mtRoof'], smooth_sides=False)
finish('stairs', rock, M['mtRock'], smooth_sides=False)
windows('openings', M['mtDark'], WIN, depth=0.5 * S)


# ------------------------------------------------------------------ the ground: streets on the terraces, rock faces, the gorge, the scrub
def ground(x, y):
    return hgt(x / S, y / S) * S


def pick(z, nz, x, y):
    u, v = x / S, y / S
    p = rho(u, v)
    if p < -54.0:
        return 2
    if nz < 0.75:
        return 1
    if abs(u) > 50.0:
        return 2
    return 0


terrain('ground', ground, [M['mtStreet'], M['mtRock'], M['mtScrub']], pick, rings=200, segs=520)
st = bmesh.new()                                                          # the stream in the gorge
for j in range(80):
    a0, a1 = -0.75 + 1.5 * j / 80, -0.75 + 1.5 * (j + 1) / 80
    pts = [(CC[0] + r * math.sin(a), CC[1] + r * math.cos(a)) for r, a in ((-58.6 - CC[1], a0), (-58.6 - CC[1], a1), (-55.2 - CC[1], a1), (-55.2 - CC[1], a0))]
    if max(math.hypot(x, y) for x, y in pts) > RC - 1.0:
        continue
    st.faces.new([st.verts.new(P(x, y, 1.05)) for x, y in pts])
finish('stream', st, M['water'], smooth_sides=False)
BUSH = []
for tries in range(4000):
    if len(BUSH) >= 220:
        break
    u, v = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    p = rho(u, v)
    if math.hypot(u, v) > RC - 4.0 or not (p < -48.0 or p > R0 + ROW * NROW + 14.0 or abs(u) > 53.0):
        continue
    if R0 + ROW * NROW + 14.0 < p and -28.0 < u < 50.0 and v < 60.0:
        continue
    BUSH.append(((P(u, v, hgt(u, v) + 0.6).x, P(u, v, 0).y, P(u, v, hgt(u, v) + 0.6).z), rng.uniform(1.4, 2.6) * S, 0.7))
blob_cloud('bushes', M['mtBush'], BUSH, subdivisions=2)
SHIRTS = ('red', 'yellow', 'white', 'blue', 'green', 'denim')
for i, (u, v, zt) in enumerate(rng.sample(FLAT, min(14, len(FLAT)))):
    q = P(u, v, zt)
    person(f'visitor{i}', q.x, q.y, rng.uniform(0, 2 * math.pi), SHIRTS[i % len(SHIRTS)], scale=1.75 * S / 0.075 * 1.5, z=q.z)

R = Matrix.Rotation(math.radians(-24.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('matera')
