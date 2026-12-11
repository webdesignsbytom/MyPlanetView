# Monte Albán in the high-quality look (hq.py), laid out in metres: the Zapotec city's Great Plaza on its
# levelled mountain top, a long lawn between the North Platform, with its broad staircase, the stumps of
# its portico's columns and the sunken patio with its altar, and the South Platform rising in tiers with
# two temple mounds on top; down the middle the stepped platforms of Buildings G, H and I and the
# arrowhead of Building J; on the west System IV and System M, each a walled patio before a stepped
# temple base, and the Danzantes platform between them; on the east the I-shaped ballcourt, Building P
# and the Palace; dry forest on the hill's slopes, and visitors on the plaza and the stairs.
# Run: blender -b --factory-startup -P monte-alban.py -- monte-alban-1024.png 1024 monte-alban.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(16743)
M['maLawn'] = material('maLawn', '#8eaa5a', 0.88, vary='#7f9c4e', vary_scale=7, bump=0.2, bump_scale=360)
M['maScrub'] = material('maScrub', '#a39a63', 0.92, vary='#8d8a52', vary_scale=5, bump=0.35, bump_scale=260)
M['maStone'] = masonry('maStone', '#bdb39f', '#958b77', scale=110.0, vary='#b0a690')
M['maStoneLight'] = material('maStoneLight', '#cfc6b3', 0.82, vary='#c2b8a3', vary_scale=10, bump=0.3, bump_scale=220)
M['maPath'] = material('maPath', '#d6cbb2', 0.9, vary='#c8bca1', vary_scale=12, bump=0.2, bump_scale=300)
M['maTree'] = material('maTree', '#6f8a46', 0.85, vary='#5f7a3c', vary_scale=14, bump=0.35, bump_scale=90)
M['maTreeDry'] = material('maTreeDry', '#99a15a', 0.85, vary='#87904e', vary_scale=14, bump=0.35, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['maScrub']

S = 0.0150              # metres to the tile's units
CX0, CY0 = 0.0, 0.0
RC = (PLINTH_R - 0.006) / S
ZP = 12.0               # the plaza's level above the base


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def smooth(a, b, t):
    t = min(1.0, max(0.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def H(x, y):
    d = ((x / 68.0) ** 4 + (y / 90.0) ** 4) ** 0.25
    h = ZP * (1.0 - smooth(1.0, 1.55, d))
    h += (0.8 * math.sin(x * 0.21 + y * 0.13) + 0.5 * math.sin(x * 0.47 - y * 0.31)) * smooth(1.02, 1.2, d)
    return max(0.0, h) * (1.0 - smooth(0.9, 0.997, rad(x, y) / RC))


def pick(z, nz, xs, ys):
    return 0 if z > (ZP - 0.15) * S else 1


land = terrain('ground', lambda xs, ys: H(xs / S + CX0, ys / S + CY0) * S, [M['maLawn'], M['maScrub']], pick, rings=150, segs=440)
BEFORE = set(bpy.data.objects)
ST, LT = bmesh.new(), bmesh.new()


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def frustum(bm, x0, y0, x1, y1, z0, z1, inset):
    """A sloping-sided tier (the talud): a rectangle narrowing by `inset` on every side to its top."""
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))],
              [bm.verts.new(P(x, y, z1)) for x, y in ((x0 + inset, y0 + inset), (x1 - inset, y0 + inset), (x1 - inset, y1 - inset), (x0 + inset, y1 - inset))])


def stepped(x0, y0, x1, y1, z0, tiers):
    """Tiers of talud with a vertical tablero band on each: (height, inset) from the bottom up."""
    z = z0
    for h, inset in tiers:
        frustum(ST, x0, y0, x1, y1, z - 0.2, z + h * 0.7, inset)
        x0, y0, x1, y1 = x0 + inset, y0 + inset, x1 - inset, y1 - inset
        box3(LT, x0 - 0.25, y0 - 0.25, x1 + 0.25, y1 + 0.25, z + h * 0.7, z + h)
        x0, y0, x1, y1 = x0 + 0.4, y0 + 0.4, x1 - 0.4, y1 - 0.4
        z += h
    return x0, y0, x1, y1, z


def stair(cx, cy, d, width, z0, z1, run=0.55, rise=0.42):
    """A staircase from z0 up to z1, climbing towards direction d (unit (dx, dy)), with its sloping
    balustrades; (cx, cy) is where its top step meets the platform's top edge."""
    dx, dy = d
    n = max(1, int(round((z1 - z0) / rise)))
    rise = (z1 - z0) / n
    tx, ty = -dy, dx
    for k in range(n):
        a = -(n - k) * run                                                       # how far out from the face
        p0 = (cx + dx * a, cy + dy * a)
        q = [(p0[0] + tx * u + dx * v, p0[1] + ty * u + dy * v) for u, v in ((-width / 2, 0.0), (width / 2, 0.0), (width / 2, -a + 0.8), (-width / 2, -a + 0.8))]
        top = z0 + rise * (k + 1) - (0.04 if k == n - 1 else 0.0)                # the last step just under the top, never on it
        add_prism(LT, [LT.verts.new(P(x, y, z0 - 0.2)) for x, y in q], [LT.verts.new(P(x, y, top)) for x, y in q])
    for s in (-1, 1):                                                            # the balustrades
        out = [(-n * run - 0.4, z0 - 0.2), (0.8, z0 - 0.2), (0.8, z1 + 0.5), (-0.4, z1 + 0.5), (-n * run - 0.4, z0 + 0.9)]
        u0, u1 = s * width / 2, s * (width / 2 + 1.4)
        add_prism(ST, [ST.verts.new(P(cx + tx * u0 + dx * v, cy + ty * u0 + dy * v, z)) for v, z in out],
                  [ST.verts.new(P(cx + tx * u1 + dx * v, cy + ty * u1 + dy * v, z)) for v, z in out])


# ------------------------------------------------------------------ the North Platform: stair, portico, sunken patio
x0, y0, x1, y1, zt = stepped(-42.0, 50.0, 42.0, 84.0, ZP, [(5.0, 1.6), (4.0, 1.4)])
stair(0.0, y0, (0.0, 1.0), 34.0, ZP, zt, run=0.62)
for row, yy in enumerate((58.5, 61.5)):                                          # the portico's column stumps
    for k in range(6):
        x = -15.0 + k * 6.0
        cylinder(f'column{row}{k}', M['maStoneLight'], 0.85 * S, 3.4 * S, P(x, yy, zt), segs=18)
PATIO = (-13.0, 66.0, 13.0, 78.0)
box3(LT, PATIO[0], PATIO[1], PATIO[2], PATIO[3], zt, zt + 0.08)
for (a, b, c, d) in ((-21.0, 64.0, PATIO[0], 80.0), (PATIO[2], 64.0, 21.0, 80.0), (PATIO[0], PATIO[3], PATIO[2], 80.0), (-21.0, 64.0, -9.0, PATIO[1]), (9.0, 64.0, 21.0, PATIO[1])):
    frustum(ST, a, b, c, d, zt - 0.1, zt + 3.0, 0.9)
frustum(ST, -2.0, 70.5, 2.0, 73.5, zt, zt + 1.4, 0.3)                            # the altar
for x, y in ((-30.0, 70.0), (30.0, 70.0)):                                       # mounds at the platform's ends
    stepped(x - 7.0, y - 8.0, x + 7.0, y + 8.0, zt - 0.1, [(3.0, 1.0), (2.4, 0.9)])

# ------------------------------------------------------------------ the South Platform and its temples
x0, y0, x1, y1, zs = stepped(-32.0, -84.0, 32.0, -52.0, ZP, [(4.5, 1.6), (4.0, 1.4), (3.5, 1.2)])
stair(0.0, y1, (0.0, -1.0), 22.0, ZP, zs, run=0.48, rise=0.5)
for x in (-15.0, 15.0):
    a0, b0, a1, b1, zz = stepped(x - 7.0, -78.0, x + 7.0, -66.0, zs - 0.1, [(2.6, 0.8), (2.2, 0.8)])
    stair(x, b1, (0.0, -1.0), 5.0, zs, zz, run=0.5)

# ------------------------------------------------------------------ the middle: Buildings G, H, I and J
stepped(-8.0, -20.0, 8.0, -9.0, ZP, [(3.0, 1.0), (2.2, 0.9)])                      # I
a0, b0, a1, b1, zh = stepped(-12.0, -9.0, 12.0, 13.0, ZP, [(3.6, 1.2), (3.2, 1.0)])   # H
stair(a1, 2.0, (-1.0, 0.0), 9.0, ZP, zh, run=0.55)
box3(ST, -6.0, -2.0, 6.0, 6.0, zh, zh + 3.2)
box3(LT, -6.3, -2.3, 6.3, 6.3, zh + 3.2, zh + 3.6)
stepped(-8.0, 13.0, 8.0, 24.0, ZP, [(3.0, 1.0), (2.2, 0.9)])                       # G
J = [(-6.0, -43.5), (5.5, -38.5), (7.0, -27.0), (-7.0, -27.0), (-8.5, -36.0)]       # J, the arrowhead pointing south-west
for k, (h, ins) in enumerate(((3.2, 0.0), (2.4, 1.0))):
    zb = ZP + (0.0 if k == 0 else 3.2)
    shrink = [(x * (1 - ins / 9.0), (y + 34.0) * (1 - ins / 10.0) - 34.0) for x, y in J]
    top = [(x * (1 - (ins + 0.9) / 9.0), (y + 34.0) * (1 - (ins + 0.9) / 10.0) - 34.0) for x, y in J]
    add_prism(ST, [ST.verts.new(P(x, y, zb - 0.2)) for x, y in shrink], [ST.verts.new(P(x, y, zb + h)) for x, y in top])
stair(0.0, -27.0 - 7.0 * 1.9 / 10.0, (0.0, -1.0), 6.0, ZP, ZP + 5.6, run=0.5)

# ------------------------------------------------------------------ the east side: the ballcourt, Building P, the Palace
for xa, xb, s in ((29.0, 33.5, 1), (42.5, 47.0, -1)):                            # the benches with their sloping faces
    xin = xb if s == 1 else xa
    out = [(xa, ZP - 0.2), (xb, ZP - 0.2), (xb, ZP + 4.6), (xa, ZP + 4.6)]
    if s == 1:
        out = [(xa, ZP - 0.2), (xb + 2.6, ZP - 0.2), (xb + 0.2, ZP + 2.6), (xb, ZP + 4.6), (xa, ZP + 4.6)]
    else:
        out = [(xa - 2.6, ZP - 0.2), (xb, ZP - 0.2), (xb, ZP + 4.6), (xa, ZP + 4.6), (xa - 0.2, ZP + 2.6)]
    add_prism(ST, [ST.verts.new(P(x, 30.0, z)) for x, z in out], [ST.verts.new(P(x, 46.0, z)) for x, z in out])
box3(LT, 29.0, 26.0, 47.0, 30.0, ZP - 0.2, ZP + 1.0)
box3(LT, 29.0, 46.0, 47.0, 50.0, ZP - 0.2, ZP + 1.0)
box3(LT, 33.5, 30.0, 42.5, 46.0, ZP - 0.2, ZP + 0.1)
a0, b0, a1, b1, zp = stepped(35.0, 0.0, 47.0, 14.0, ZP, [(3.6, 1.1), (3.0, 1.0)])     # P
stair(a0, 7.0, (1.0, 0.0), 6.0, ZP, zp, run=0.55)
a0, b0, a1, b1, zq = stepped(34.0, -28.0, 48.0, -10.0, ZP, [(2.6, 0.9)])            # the Palace and its rooms
for (a, b, c, d) in ((a0, b0, a1, b0 + 0.8), (a0, b1 - 0.8, a1, b1), (a0, b0, a0 + 0.8, b1), (a1 - 0.8, b0, a1, b1),
                     ((a0 + a1) / 2 - 0.4, b0, (a0 + a1) / 2 + 0.4, b0 + 5.0), (a0, (b0 + b1) / 2 - 0.4, a0 + 4.0, (b0 + b1) / 2 + 0.4)):
    box3(LT, a, b, c, d, zq, zq + 1.2)

# ------------------------------------------------------------------ the west side: System IV, the Danzantes, System M
for yc in (31.0, -31.0):
    for (a, b, c, d) in ((-33.0, yc - 11.0, -29.5, yc + 11.0), (-44.0, yc - 11.0, -33.0, yc - 9.5), (-44.0, yc + 9.5, -33.0, yc + 11.0)):
        box3(ST, a, b, c, d, ZP - 0.2, ZP + 2.6)
    box3(LT, -33.2, yc - 11.2, -29.3, yc + 11.2, ZP + 2.6, ZP + 2.9)
    stair(-29.5, yc, (-1.0, 0.0), 6.0, ZP, ZP + 2.6, run=0.5)
    a0, b0, a1, b1, zz = stepped(-50.0, yc - 10.0, -40.0, yc + 10.0, ZP, [(3.4, 1.0), (3.0, 0.9)])
    stair(a1, yc, (-1.0, 0.0), 7.0, ZP, zz, run=0.55)

stepped(-47.0, -8.0, -34.0, 12.0, ZP, [(3.0, 1.0)])

# ------------------------------------------------------------------ paths, the hill's forest, visitors
for (a, b, c, d) in ((-27.0, -48.0, -23.0, 48.0), (23.0, -48.0, 27.0, 48.0), (-23.0, -48.0, 23.0, -45.0), (-23.0, 45.0, 23.0, 48.0)):          # never overlapping: coplanar tops render black
    box3(LT, a, b, c, d, ZP - 0.2, ZP + 0.06)
CROWNS, DRY = [], []
TREES = []
for _ in range(9000):
    x, y = rng.uniform(-RC, RC) + CX0, rng.uniform(-RC, RC) + CY0
    if rad(x, y) > RC - 3.0 or len(TREES) >= 240:


        continue
    d = ((x / 68.0) ** 4 + (y / 90.0) ** 4) ** 0.25
    if d < 1.06:
        continue
    if any(math.hypot(x - a, y - b) < 3.3 for a, b in TREES):
        continue
    TREES.append((x, y))
for x, y in TREES:
    z = H(x, y)
    h = rng.uniform(3.2, 5.6)
    bar(f't{x:.0f}{y:.0f}', M['trunk'], P(x, y, z - 0.2), P(x, y, z + h * 0.6), 0.28 * S)
    target = DRY if rng.random() < 0.4 else CROWNS
    for j in range(4):
        a = rng.uniform(0, 2 * math.pi)
        dd = rng.uniform(0.0, 1.1)
        target.append((P(x + dd * math.cos(a), y + dd * math.sin(a), z + h * rng.uniform(0.75, 0.95)).to_tuple(), rng.uniform(1.4, 2.0) * S, 0.75))
blob_cloud('trees', M['maTree'], CROWNS, subdivisions=2)
blob_cloud('treesDry', M['maTreeDry'], DRY, subdivisions=2)

SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(rng.uniform(-22.0, 22.0), rng.uniform(-44.0, 44.0), ZP) for _ in range(24)]
SPOTS += [(rng.uniform(-14.0, 14.0), 50.0 - rng.uniform(1.0, 4.0), ZP + 2.0) for _ in range(3)]
for k, (x, y, z) in enumerate(SPOTS):
    if z == ZP and (abs(x) < 13.0 and -21.0 < y < 25.0 or abs(x) < 8.0 and -51.0 < y < -29.0):
        continue
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.0015)

finish('stone', ST, M['maStone'], smooth_sides=False)
finish('tableros', LT, M['maStoneLight'], smooth_sides=False)

R = Matrix.Rotation(math.radians(-102.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE) + [land]:
    ob.matrix_world = R @ ob.matrix_world
render('monte-alban')
