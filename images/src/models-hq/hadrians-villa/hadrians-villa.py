# Hadrian's Villa at Tivoli in the high-quality look (hq.py), laid out in metres (the pool drawn
# shorter than its 119 metres): the Canopus, the long pool with its rounded end, edged in white marble,
# the gravel walk round it on the lawn; round its rounded end the famous colonnade of marble columns
# joined in turn by flat lintels and by arches, mirrored in the water; down one long side a straight
# colonnade under its architrave, down the other the stumps of the columns that stood there; at the
# square end the Serapeum, the great brick half-dome over its plastered hollow, its niches, the
# stepped semicircle of the dining couch and the channel that brought its water down to the pool; the
# ruins of the villa's brick halls, their broken walls and arches, among cypresses and stone pines;
# olives, and people on the walk. The statues that stand round the pool are left out (we draw only
# scanned statues).
# Run: blender -b --factory-startup -P hadrians-villa.py -- hadrians-villa-1024.png 1024 hadrians-villa.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='lawn')
rng = random.Random(134)
S = 0.030               # metres to the tile's units
RC = 1.48 / S

M['hvMarble'] = cavity(material('hvMarble', '#f3efe6', 0.45, vary='#e6e0d4', vary_scale=30, bump=0.08, bump_scale=200), 0.015, 0.5)
M['hvGravel'] = cavity(material('hvGravel', '#a8977a', 0.92, vary='#9a896d', vary_scale=60, bump=0.4, bump_scale=700), 0.02, 0.6)
M['hvBrick'] = cavity(material('hvBrick', '#a3624a', 0.9, vary='#8a533f', vary_scale=25, bump=0.5, bump_scale=500), 0.02, 0.5)
M['hvBrickTop'] = material('hvBrickTop', '#6f7d48', 0.9, vary='#5f6d3c', vary_scale=30, bump=0.5, bump_scale=300)
M['hvPlaster'] = cavity(material('hvPlaster', '#dccdb2', 0.85, vary='#cdbd9f', vary_scale=14, bump=0.3, bump_scale=200), 0.03, 0.45)
M['hvWater'] = material('hvWater', '#3f8d90', 0.06, vary='#4c9a9c', vary_scale=3, bump=0.02, bump_scale=40, coat=0.7)
M['hvOlive'] = material('hvOlive', '#8a9a62', 0.8, vary='#7c8c56', vary_scale=20, bump=0.4, bump_scale=90)
M['hvPine'] = material('hvPine', '#3f6a33', 0.8, vary='#4a7a3c', vary_scale=18, bump=0.4, bump_scale=90)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


BEFORE = set(bpy.data.objects)
MARBLE, BRICK = bmesh.new(), bmesh.new()
DARK = []
Y0, YC, RP = -20.0, 22.0, 9.0       # the pool's square end, where its rounded end begins, its half width
H = 9.6                             # the columns' height


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def outline(r, n=40, y_from=Y0):
    """The pool's outline grown by r: the straight sides from y_from, the half circle at the end."""
    pts = [(-r, y_from), (r, y_from)]
    pts += [(r * math.cos(t), YC + r * math.sin(t)) for t in [math.pi * k / n for k in range(n + 1)]]
    return pts


def sweep(name, mat, section, cx, cy, z0, a0, a1, segs=40):
    """A closed section in (r, z) swept round (cx, cy) from angle a0 to a1, both ends capped: a half
    dome, a curved wall, a stepped half-round."""
    bm = bmesh.new()
    rings = []
    for k in range(segs + 1):
        a = a0 + (a1 - a0) * k / segs
        rings.append([bm.verts.new(P(cx + r * math.cos(a), cy + r * math.sin(a), z0 + z)) for r, z in section])
    n = len(section)
    for k in range(segs):
        for j in range(n):
            bm.faces.new((rings[k][j], rings[k][(j + 1) % n], rings[k + 1][(j + 1) % n], rings[k + 1][j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(name, bm, mat, smooth_sides=False)


# ------------------------------------------------------------------ the pool, its marble kerb, the gravel walk
slab('walk', M['hvGravel'], [(x * S, y * S) for x, y in outline(RP + 7.5, y_from=Y0 - 4.0)], G - 0.003, G + 0.2 * S, margin=0.05)
slab('kerb', M['hvMarble'], [(x * S, y * S) for x, y in outline(RP + 1.0, y_from=Y0 - 1.0)], G - 0.003, G + 0.65 * S, margin=0.05)
slab('pool', M['hvWater'], [(x * S, y * S) for x, y in outline(RP)], G - 0.002, G + 0.78 * S, margin=0.06)


def lintel(bm, a, b, z, depth=1.1, h=1.0):
    """A flat stone beam from column top a to column top b, a cornice along its top."""
    ux, uy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(ux, uy)
    for grow, z0, z1 in ((1.0, z, z + h), (1.25, z + h, z + h + 0.35)):
        nx, ny = -uy / L * depth / 2 * grow, ux / L * depth / 2 * grow
        ex, ey = ux / L * 0.6 * grow, uy / L * 0.6 * grow
        pts = [(a[0] - ex - nx, a[1] - ey - ny), (b[0] + ex - nx, b[1] + ey - ny), (b[0] + ex + nx, b[1] + ey + ny), (a[0] - ex + nx, a[1] - ey + ny)]
        add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def arch(bm, a, b, z, depth=1.1, band=1.0, n=16):
    """An arch springing from column top a to column top b: a half ring of stone in their plane."""
    cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    ux, uy = (b[0] - a[0]) / 2, (b[1] - a[1]) / 2
    r = math.hypot(ux, uy)
    ux, uy = ux / r, uy / r
    nx, ny = -uy * depth / 2, ux * depth / 2
    rings = []
    for rr in (r - 0.15, r - 0.15 + band):
        rings.append([(cx - ux * rr * math.cos(math.pi * k / n), cy - uy * rr * math.cos(math.pi * k / n), z + rr * math.sin(math.pi * k / n)) for k in range(n + 1)])
    for k in range(n):
        quad = [rings[0][k], rings[0][k + 1], rings[1][k + 1], rings[1][k]]
        f = [bm.verts.new(P(x + nx, y + ny, zz)) for x, y, zz in quad]
        g = [bm.verts.new(P(x - nx, y - ny, zz)) for x, y, zz in quad]
        add_prism(bm, f, g)


def col(name, x, y, z0, h, r):
    """A marble column: its base, its shaft tapering, its capital and abacus."""
    lathe(name, M['hvMarble'], [(rr * S, zz * S) for rr, zz in ((r * 1.45, 0.0), (r * 1.45, 0.25), (r * 1.2, 0.4), (r * 1.08, 0.55), (r, 0.7), (r * 0.88, h - 1.0),
                                                                (r * 0.98, h - 0.85), (r * 1.25, h - 0.45), (r * 1.5, h - 0.35), (r * 1.5, h))], P(x, y, z0), segs=16)


# ------------------------------------------------------------------ the rounded end's colonnade: lintels and arches in turn
NCOL = 8
RCOL = RP + 0.3
tops = []
for i in range(NCOL):
    t = math.pi * (i + 0.5) / NCOL
    x, y = RCOL * math.cos(t), YC + RCOL * math.sin(t)
    col(f'curveCol{i}', x, y, 1.0, H, 0.45)
    box3(MARBLE, x - 0.8, y - 0.8, x + 0.8, y + 0.8, 0.5, 1.0)
    tops.append((x, y))
for i in range(NCOL - 1):
    if i % 2 == 0:
        lintel(MARBLE, tops[i], tops[i + 1], H + 1.0)
    else:
        arch(MARBLE, tops[i], tops[i + 1], H + 1.0)

# ------------------------------------------------------------------ the long sides: a colonnade under its architrave, and broken stumps
SIDE_Y = [Y0 + 3.0 + k * 5.2 for k in range(12) if Y0 + 3.0 + k * 5.2 < YC - 2.0]
for k, y in enumerate(SIDE_Y):
    col(f'sideCol{k}', RP + 2.6, y, 0.5, H - 0.6, 0.42)
    box3(MARBLE, RP + 1.9, y - 0.7, RP + 3.3, y + 0.7, 0.2, 0.5)
box3(MARBLE, RP + 2.0, SIDE_Y[0] - 0.8, RP + 3.2, SIDE_Y[-1] + 0.8, H - 0.1, H + 0.8)
box3(MARBLE, RP + 1.8, SIDE_Y[0] - 1.0, RP + 3.4, SIDE_Y[-1] + 1.0, H + 0.8, H + 1.2)
for k, y in enumerate(SIDE_Y):
    hh = rng.choice((0.8, 1.6, 2.6, 3.4, 1.2, 4.8))
    q = P(-RP - 2.6, y + 1.3, 0.25)
    cylinder(f'stump{k}', M['hvMarble'], 0.42 * S, hh * S, q, segs=16, r2=0.4 * S)
    box3(MARBLE, -RP - 3.3, y + 0.6, -RP - 1.9, y + 2.0, 0.2, 0.5)

# ------------------------------------------------------------------ the Serapeum: the half-dome over its hollow, at the square end
SX, SY = 0.0, Y0 - 13.0
RI, RO, WH = 8.0, 10.4, 7.0        # its hollow's radius, the outside, the walls' height under the dome
A0, A1 = math.pi, 2 * math.pi
QS = [math.pi / 2 * k / 10 for k in range(1, 10)]
dome_out = [(RO, 0.0), (RO, WH)] + [(RO * math.cos(t), WH + RO * 0.95 * math.sin(t)) for t in QS] + [(0.3, WH + RO * 0.95)]
dome_in = [(0.3, WH + RI * 0.92)] + [(RI * math.cos(t), WH + RI * 0.92 * math.sin(t)) for t in QS[::-1]] + [(RI, WH), (RI, 0.0)]
sweep('serapeum', M['hvBrick'], dome_out + dome_in, SX, SY, 0.0, A0, A1, segs=36)
pl_out = [(RI + 0.02, 0.6), (RI + 0.02, WH)] + [((RI + 0.02) * math.cos(t), WH + (RI * 0.92 + 0.02) * math.sin(t)) for t in QS] + [(0.3, WH + RI * 0.92 + 0.02)]
pl_in = [(0.3, WH + RI * 0.92 - 0.3)] + [((RI - 0.3) * math.cos(t), WH + (RI * 0.92 - 0.3) * math.sin(t)) for t in QS[::-1]] + [(RI - 0.3, WH), (RI - 0.3, 0.6)]
sweep('serapeumPlaster', M['hvPlaster'], pl_out + pl_in, SX, SY, 0.0, A0 + 0.01, A1 - 0.01, segs=36)
QM = [math.pi / 2 * k / 10 for k in range(2, 10)]
moss = [(RO * 1.01 * math.cos(t), WH + RO * 0.96 * math.sin(t)) for t in QM] + [(0.2, WH + RO * 0.96 + 0.15), (0.2, WH + RO * 0.92)] + [((RO - 0.4) * math.cos(t), WH + (RO * 0.95 - 0.4) * math.sin(t)) for t in QM[::-1]]
sweep('serapeumMoss', M['hvBrickTop'], moss, SX, SY, 0.0, A0 + 0.35, A1 - 0.35, segs=28)
for s in (-1, 1):                                                     # the great piers either side of its mouth
    x0, x1 = sorted((SX + s * (RI - 0.3), SX + s * (RO + 1.6)))
    box3(BRICK, x0, SY - 1.0, x1, SY + 1.6, 0.0, WH + 2.4)
NICHE = []
for k in range(7):                                                    # niches round the hollow
    a = A0 + (A1 - A0) * (k + 0.5) / 7
    q = P(SX + (RI - 0.3) * math.cos(a), SY + (RI - 0.3) * math.sin(a), 1.4)
    NICHE.append((q.x, q.y, q.z, 1.6 * S, 3.6 * S, (-math.cos(a), -math.sin(a)), 'round'))
windows('serapeumNicheFrames', M['hvPlaster'], [(x, y, z - 0.2 * S, w + 0.8 * S, h + 0.5 * S, f, sh) for x, y, z, w, h, f, sh in NICHE], depth=0.5 * S)
windows('serapeumNiches', M['shadow'], NICHE, depth=0.6 * S)
sweep('stibadium', M['hvMarble'], [(0.0, 0.0), (6.4, 0.0), (6.4, 0.5), (5.6, 0.5), (5.6, 1.0), (4.8, 1.0), (4.8, 1.5), (0.0, 1.5)], SX, SY, 0.0, A0, A1, segs=32)
sweep('stibadiumBasin', M['hvWater'], [(0.0, 0.0), (2.4, 0.0), (2.4, 1.7), (0.0, 1.7)], SX, SY, 0.0, A0, A1, segs=24)
box3(MARBLE, SX - 2.2, SY, SX + 2.2, Y0 - 0.9, 0.0, 0.9)              # the channel down to the pool
slab('channelWater', M['hvWater'], [((SX - 1.4) * S, SY * S), ((SX + 1.4) * S, SY * S), ((SX + 1.4) * S, (Y0 - 0.9) * S), ((SX - 1.4) * S, (Y0 - 0.9) * S)], G + 0.78 * S, G + 1.0 * S, margin=0.05)
box3(BRICK, SX - RO - 1.6, SY - 10.0, SX - RI + 0.3 - 0.6, SY - 1.0, 0.0, 6.0)   # the vaulted halls behind it, broken
box3(BRICK, SX + RI - 0.3 + 0.6, SY - 10.0, SX + RO + 1.6, SY - 1.0, 0.0, 4.2)
DARK.append((*P(SX - RO - 1.6, SY - 5.5, 0.0)[:3], 2.6 * S, 4.0 * S, (-1.0, 0.0), 'round'))
DARK.append((*P(SX + RO + 1.6, SY - 5.5, 0.0)[:3], 2.6 * S, 3.2 * S, (1.0, 0.0), 'round'))


# ------------------------------------------------------------------ the brick ruins behind and beside
def ruin(x0, y0, x1, y1, z1, arches=0, along='x', rough=2.2):
    """A broken brick wall: its top ragged and sloping where it has crumbled (a smoothed random walk,
    lower towards its ends), a few arched openings right through it."""
    L = (x1 - x0) if along == 'x' else (y1 - y0)
    n = max(3, int(L / 0.9))
    hs, h = [], z1 - rng.uniform(0.0, rough)
    for k in range(n + 1):
        h += rng.uniform(-1.0, 1.0) * rough * 0.5
        h = min(z1, max(z1 - rough * 2.2, h))
        if rng.random() < 0.08:
            h -= rough * 1.2
        hs.append(h)
    hs = [(hs[max(0, k - 1)] + 2 * hs[k] + hs[min(n, k + 1)]) / 4 for k in range(n + 1)]
    for k in (0, n):
        hs[k] -= rough * 0.8
    for k in range(n):
        u0, u1 = k / n, (k + 1) / n
        if along == 'x':
            xa, xb = x0 + (x1 - x0) * u0, x0 + (x1 - x0) * u1
            base = [(xa, y0), (xb, y0), (xb, y1), (xa, y1)]
            top = [hs[k], hs[k + 1], hs[k + 1], hs[k]]
        else:
            ya, yb = y0 + (y1 - y0) * u0, y0 + (y1 - y0) * u1
            base = [(x0, ya), (x1, ya), (x1, yb), (x0, yb)]
            top = [hs[k], hs[k], hs[k + 1], hs[k + 1]]
        add_prism(BRICK, [BRICK.verts.new(P(x, y, -0.2)) for x, y in base], [BRICK.verts.new(P(x, y, zz)) for (x, y), zz in zip(base, top)])
    for j in range(arches):                             # openings right through the wall
        u = (j + 0.5) / arches
        if along == 'x':
            q = P(x0 + (x1 - x0) * u, (y0 + y1) / 2, 0.0)
            DARK.append((q.x, q.y, q.z, 3.2 * S, min(6.0, z1 - 3.0) * S, (0.0, -1.0), 'round'))
        else:
            q = P((x0 + x1) / 2, y0 + (y1 - y0) * u, 0.0)
            DARK.append((q.x, q.y, q.z, 3.2 * S, min(6.0, z1 - 3.0) * S, (1.0, 0.0), 'round'))


ruin(26.0, -14.0, 28.0, 16.0, 9.5, arches=4, along='y', rough=2.6)      # behind the straight colonnade
ruin(28.0, 16.0, 40.0, 18.0, 7.5, arches=2, rough=2.4)
ruin(38.0, -8.0, 40.0, 16.0, 6.0, along='y', rough=2.0)
ruin(-20.0, 40.0, 20.0, 42.0, 8.5, arches=4, rough=2.6)                # beyond the rounded end
ruin(-22.0, 30.0, -20.0, 42.0, 6.0, along='y', rough=2.2)
ruin(20.0, 30.0, 22.0, 42.0, 7.0, along='y', rough=2.2)
ruin(-34.0, -10.0, -32.0, 4.0, 3.0, along='y', rough=1.2)              # low remains on the near side
ruin(-36.0, 14.0, -26.0, 16.0, 2.6, rough=1.0)

# ------------------------------------------------------------------ cypresses, stone pines, olives, people
for k, (x, y) in enumerate(((22.0, -20.0), (22.0, -12.0), (32.0, 22.0), (32.0, 28.0), (-14.0, 36.0), (14.0, 36.0), (-26.0, 24.0), (26.0, 34.0), (16.0, -36.0))):
    if math.hypot(x, y) < RC - 4.0:
        q = P(x, y, 0.0)
        cypress(f'cyp{k}', q.x, q.y, h=rng.uniform(12.0, 15.0) * S, r=1.6 * S)
CROWNS = []
for k, (x, y) in enumerate(((34.0, -24.0), (-6.0, 47.0), (42.0, 6.0))):
    if math.hypot(x, y) > RC - 6.0:
        continue
    q = P(x, y, 0.0)
    cylinder(f'pineTrunk{k}', M['trunk'], 0.35 * S, 12.0 * S, q, segs=8, r2=0.25 * S)
    for j in range(9):
        a = 2 * math.pi * j / 9
        CROWNS.append((P(x + 3.6 * math.cos(a), y + 3.6 * math.sin(a), 12.6).to_tuple(), 3.0 * S, 0.45))
    CROWNS.append((P(x, y, 13.2).to_tuple(), 3.2 * S, 0.45))
blob_cloud('pines', M['hvPine'], CROWNS)
OLIVES, SPOTS = [], []
for k in range(400):
    x, y = rng.uniform(-48.0, -20.0), rng.uniform(-40.0, 30.0)
    if math.hypot(x, y) > RC - 4.0 or any(math.hypot(x - a, y - b) < 4.5 for a, b in SPOTS):
        continue
    if -36.5 < x < -25.0 and -12.0 < y < 18.0 or x > -RP - 8.0:
        continue
    SPOTS.append((x, y))
    q = P(x, y, 0.0)
    cylinder(f'oliveTrunk{k}', M['trunk'], 0.35 * S, 2.6 * S, q, segs=8, r2=0.25 * S)
    for j in range(4):
        OLIVES.append((P(x + rng.uniform(-1.4, 1.4), y + rng.uniform(-1.4, 1.4), 3.4 + rng.uniform(-0.3, 0.6)).to_tuple(), rng.uniform(1.5, 2.1) * S, 0.7))
    if len(SPOTS) >= 12:
        break
blob_cloud('olives', M['hvOlive'], OLIVES)
SC = 1.75 * S / 0.075 * 1.5
for k in range(26):
    side = rng.choice((-1, 1))
    x, y = side * rng.uniform(RP + 4.0, RP + 6.8), rng.uniform(Y0 - 2.0, YC)
    if rng.random() < 0.2:
        a = rng.uniform(0.15, math.pi - 0.15)
        x, y = (RP + 4.5) * math.cos(a), YC + (RP + 4.5) * math.sin(a)
    if math.hypot(x, y) > RC - 3.0:
        continue
    q = P(x, y, 0.2)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)

finish('marble', MARBLE, M['hvMarble'], smooth_sides=False)
finish('brick', BRICK, M['hvBrick'], smooth_sides=False)
windows('openings', M['shadow'], DARK, depth=2.4 * S)

R = Matrix.Rotation(math.radians(20.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('hadrians-villa')
