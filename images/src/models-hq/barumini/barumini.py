# Su Nuraxi di Barumini, Sardinia, Italy, in the high-quality look (hq.py, parts.py), laid out in metres: the
# Bronze Age nuraghe begun about 1500 BC, its towers built dry of rough basalt blocks in courses, each course a
# little further in. The central tower, tapering, its top broken off, its low doorway; the bastion round it
# with a tower at each of its four corners and the curtain walls between them, the high doorway in its
# front wall; the outer wall with its seven towers; round it the village's round huts, their stone walls
# standing a little way up, their doorways, the meeting hut with its stone bench; the dry grass, prickly
# pears, an olive tree and people.
# Run: blender -b --factory-startup -P barumini.py -- barumini-1024.png 1024 barumini.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1500)
PL = Plan(0.051, origin=(0.0, 1.0))
S = PL.S
M['bmGrass'] = material('bmGrass', '#b6b06a', 0.92, vary='#99a05a', vary_scale=6, bump=0.3, bump_scale=380)
bpy.data.objects['turf'].data.materials[0] = M['bmGrass']   # hq.py paints the rim as the ground meeting it
M['bmBasalt'] = cavity(material('bmBasalt', '#7d776b', 0.92, vary='#8f8c74', vary_scale=7, bump=0.7, bump_scale=120), 0.03, 0.35)
M['bmCore'] = material('bmCore', '#4d4943', 0.95, vary='#5a554c', vary_scale=10, bump=0.5, bump_scale=120)
M['bmDark'] = material('bmDark', '#221d18', 0.95)
M['bmPear'] = material('bmPear', '#5d8b3c', 0.75, vary='#6f9a46', vary_scale=10, bump=0.2, bump_scale=200)
M['bmOlive'] = material('bmOlive', '#7f9a62', 0.85, vary='#6f8a55', vary_scale=14, bump=0.4, bump_scale=90)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def sector(bm, cx, cy, r_out, r_in, a0, a1, z0, z1, steps=3):
    outer = [(cx + r_out * math.cos(a0 + (a1 - a0) * k / steps), cy + r_out * math.sin(a0 + (a1 - a0) * k / steps)) for k in range(steps + 1)]
    inner = [(cx + r_in * math.cos(a1 - (a1 - a0) * k / steps), cy + r_in * math.sin(a1 - (a1 - a0) * k / steps)) for k in range(steps + 1)]
    pts = outer + inner
    add_prism(bm, [bm.verts.new(PL.p(x, y, z0)) for x, y in pts], [bm.verts.new(PL.p(x, y, z1)) for x, y in pts])


def round_tower(cx, cy, r0, r1, z1, course=0.62, depth=1.2, ruin=1.6, door=None):
    """A tower of rough blocks in courses, tapering from r0 to r1, its top broken: the last courses gappy.
    door: (angle, width, height) left open in the courses."""
    bm = K.bm('basalt')
    lathe(f'core{cx:.1f}{cy:.1f}', M['bmCore'], [((r0 - depth + 0.1) * S, 0.0), ((r1 - depth + 0.1) * S, (z1 - 0.3) * S), (0.0, (z1 - 0.3) * S)], PL.p(cx, cy, -0.2),
          segs=24)
    z = -0.2
    while z < z1:
        t = (z + 0.2) / (z1 + 0.2)
        r = r0 + (r1 - r0) * t
        h = course * rng.uniform(0.85, 1.15)
        n = max(8, int(2 * math.pi * r / rng.uniform(1.1, 1.5)))
        phase = rng.random()
        for j in range(n):
            a0 = 2 * math.pi * (j + phase) / n
            a1 = 2 * math.pi * (j + 1 + phase) / n
            am = (a0 + a1) / 2
            if door and abs(math.atan2(math.sin(am - door[0]), math.cos(am - door[0]))) * r < door[1] / 2 and z < door[2]:
                continue
            if z > z1 - ruin and rng.random() < (z - (z1 - ruin)) / ruin * 0.75:
                continue
            gap = 0.035 / r
            sector(bm, cx, cy, r + rng.uniform(-0.08, 0.08), r - depth, a0 + gap, a1 - gap, z - 0.02, z + h)
        z += h
    if door:
        a, w, h = door
        K.opening('dark', cx + (r0 - 0.15) * math.cos(a), cy + (r0 - 0.15) * math.sin(a), 0.0, w * 0.9, h, math.cos(a), math.sin(a), 'trap', 0.5)


def straight_wall(x0, y0, x1, y1, z1, thick=2.4, course=0.62):
    """A curtain wall of rough blocks in courses along both faces, its core between."""
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = -uy, ux
    K.solid('core', [(x0 + nx * (thick / 2 - 0.5), y0 + ny * (thick / 2 - 0.5)), (x1 + nx * (thick / 2 - 0.5), y1 + ny * (thick / 2 - 0.5)),
                     (x1 - nx * (thick / 2 - 0.5), y1 - ny * (thick / 2 - 0.5)), (x0 - nx * (thick / 2 - 0.5), y0 - ny * (thick / 2 - 0.5))], -0.2, z1 - 0.2)
    bm = K.bm('basalt')
    z = -0.2
    while z < z1:
        h = course * rng.uniform(0.85, 1.15)
        u = rng.uniform(-0.6, 0.0)
        while u < length:
            w = rng.uniform(1.0, 1.6)
            ua, ub = max(0.0, u) + 0.03, min(length, u + w) - 0.03
            if ub > ua + 0.2 and not (z > z1 - 1.2 and rng.random() < 0.3):
                for side in (-1, 1):
                    out = thick / 2 + rng.uniform(-0.06, 0.06)
                    pts = [(ua, side * out), (ub, side * out), (ub, side * (out - 0.6)), (ua, side * (out - 0.6))]
                    pts = [(x0 + ux * a + nx * b, y0 + uy * a + ny * b) for a, b in pts]
                    add_prism(bm, [bm.verts.new(PL.p(x, y, z - 0.02)) for x, y in pts], [bm.verts.new(PL.p(x, y, z + h)) for x, y in pts])
            u += w
        z += h


# ------------------------------------------------------------------ the central tower and the bastion with its four towers
CX, CY = 0.0, 3.0
round_tower(CX, CY, 5.6, 3.9, 14.2, ruin=1.8, door=(math.radians(-80), 1.3, 2.4))
D = 9.0
CORNERS = [(CX - D, CY - D), (CX + D, CY - D), (CX + D, CY + D), (CX - D, CY + D)]
for k, (x, y) in enumerate(CORNERS):
    round_tower(x, y, 3.8, 3.1, 9.2 + 0.6 * (k % 2), ruin=1.5)
for (xa, ya), (xb, yb) in zip(CORNERS, CORNERS[1:] + CORNERS[:1]):
    ux, uy = (xb - xa) / (2 * D), (yb - ya) / (2 * D)
    straight_wall(xa + ux * 3.0, ya + uy * 3.0, xb - ux * 3.0, yb - uy * 3.0, 8.4)
K.opening('dark', CX, CY - D - 1.2, 4.6, 1.0, 1.8, 0.0, -1.0, 'trap', 0.5)               # the high doorway in the front wall
K.solid('core', [(x * 0.62 + CX * 0.38, y * 0.62 + CY * 0.38) for x, y in CORNERS], -0.2, 0.25)     # the bastion's courtyard floor

# ------------------------------------------------------------------ the outer wall and its seven towers
OUTER = [(CX + 19.5 * math.cos(a), CY - 1.5 + 18.0 * math.sin(a)) for a in (math.radians(-90 + 360 * k / 7 + 12) for k in range(7))]
for k, (x, y) in enumerate(OUTER):
    if PL.r(x, y) + 2.8 < PL.reach - 0.5:
        round_tower(x, y, 2.6, 2.3, rng.uniform(3.4, 5.0), depth=1.0, ruin=1.2)
for (xa, ya), (xb, yb) in zip(OUTER, OUTER[1:] + OUTER[:1]):
    length = math.hypot(xb - xa, yb - ya)
    ux, uy = (xb - xa) / length, (yb - ya) / length
    if max(PL.r(xa, ya), PL.r(xb, yb)) < PL.reach - 1.5:
        straight_wall(xa + ux * 2.2, ya + uy * 2.2, xb - ux * 2.2, yb - uy * 2.2, rng.uniform(2.2, 3.2), thick=1.8)

# ------------------------------------------------------------------ the village's round huts
HUTS = []
for _ in range(400):
    a, d = rng.uniform(0, 2 * math.pi), rng.uniform(22.0, 28.0)
    x, y = CX + d * math.cos(a), CY - 1.5 + d * math.sin(a) * 0.95
    r = rng.uniform(1.8, 2.6)
    if PL.r(x, y) + r < PL.reach - 0.6 and all(math.hypot(x - hx, y - hy) > r + hr + 0.8 for hx, hy, hr in HUTS):
        HUTS.append((x, y, r))
    if len(HUTS) >= 22:
        break
for k, (x, y, r) in enumerate(HUTS):
    bm = K.bm('basalt')
    door_a = math.atan2(CY - y, CX - x)
    z = -0.2
    for c in range(2 + (k % 2)):
        h = 0.55 * rng.uniform(0.85, 1.15)
        n = max(7, int(2 * math.pi * r / 1.0))
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            if abs(math.atan2(math.sin((a0 + a1) / 2 - door_a), math.cos((a0 + a1) / 2 - door_a))) * r < 0.6:
                continue
            sector(bm, x, y, r + rng.uniform(-0.06, 0.06), r - 0.7, a0 + 0.03 / r, a1 - 0.03 / r, z - 0.02, z + h)
        z += h
# the meeting hut with its stone bench
MX, MY = CX - 15.0, CY + 15.5
if PL.r(MX, MY) + 4.0 < PL.reach:
    round_tower(MX, MY, 3.6, 3.5, 1.6, depth=0.8, ruin=0.6)
    lathe('bench', M['bmBasalt'], [(2.8 * S, 0.0), (2.8 * S, 0.65 * S), (2.2 * S, 0.65 * S), (2.2 * S, 0.0)], PL.p(MX, MY, -0.2), segs=28)

# ------------------------------------------------------------------ prickly pears, an olive tree, people
PADS = []
for k, (x, y) in enumerate(((-22.0, -6.0), (21.0, -9.0), (-8.0, -19.0), (12.0, -17.5), (24.0, 8.0))):
    if PL.r(x, y) < PL.reach - 2.0:
        for j in range(14):
            a = rng.uniform(0.0, 6.283)
            dd = rng.uniform(0.0, 1.0)
            PADS.append((PL.p(x + dd * math.cos(a), y + dd * math.sin(a), rng.uniform(0.4, 2.2)).to_tuple(), rng.uniform(0.32, 0.45) * S, 1.3))
blob_cloud('pears', M['bmPear'], PADS, subdivisions=2)
OX, OY = 14.0, 21.0
if PL.r(OX, OY) + 3.5 < PL.reach:
    tube('olive', M['trunk'], [PL.p(OX, OY, -0.2), PL.p(OX + 0.4, OY, 2.2), PL.p(OX - 0.4, OY + 0.4, 3.6)], 0.45 * S)
    blob_cloud('oliveCrown', M['bmOlive'], [(PL.p(OX + rng.uniform(-2.2, 2.2), OY + rng.uniform(-2.2, 2.2), 4.4 + rng.uniform(-0.6, 0.8)).to_tuple(),
                                            rng.uniform(1.1, 1.5) * S, 0.75) for _ in range(16)], subdivisions=3)
K.people([(rng.uniform(-6.0, 6.0), rng.uniform(-14.0, -9.0)) for _ in range(6)] + [(rng.uniform(-3.0, 3.0), rng.uniform(-22.0, -18.0)) for _ in range(3)],
         PL.people_scale(), seed=1500)

K.build({'basalt': M['bmBasalt'], 'core': M['bmCore'], 'dark': M['bmDark']})

R = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('barumini')
