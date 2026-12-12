# The Villa Savoye in the high-quality look (hq.py), laid out in metres: Le Corbusier's white box at
# Poissy lifted on its slender pilotis above the meadow, the ribbon windows run round all four sides,
# set back in the wall; the hanging garden cut into the box behind with its open slots in the walls and
# the ramp climbing from it to the roof; the curved screens of the roof's solarium; under the box the
# ground floor's dark green and glass wall curving round as a car turns, and the gravel drive looping
# past it; the ring of trees round the meadow, and visitors.
# Run: blender -b --factory-startup -P villa-savoye.py -- villa-savoye-1024.png 1024 villa-savoye.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(2310)
S = 0.064                       # scene units per metre

M['white'] = material('savoyeWhite', '#f3f0e8', 0.55, vary='#e9e5db', vary_scale=12, bump=0.05, bump_scale=200)
M['shade'] = material('savoyeSoffit', '#e4e0d6', 0.6)
M['green'] = material('savoyeGreen', '#2f4d3d', 0.6, vary='#2a4536', vary_scale=10)
M['frame'] = material('steelFrame', '#3c4046', 0.45, metallic=0.4)
M['meadow'] = material('poissyMeadow', '#76b347', 0.85, vary='#6ba73f', vary_scale=7, bump=0.12, bump_scale=420)
M['planter'] = material('roofPlants', '#5f9a3e', 0.8, vary='#4e8a33', vary_scale=40, bump=0.4, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['meadow']
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = 0.0, 0.0
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def inset(pts, d):
    """A square-cornered outline (anticlockwise) shrunk by d on every side."""
    out = []
    for i in range(len(pts)):
        (ax, ay), (bx, by), (cx_, cy_) = pts[i - 1], pts[i], pts[(i + 1) % len(pts)]
        e1 = Vector((bx - ax, by - ay)).normalized()
        e2 = Vector((cx_ - bx, cy_ - by)).normalized()
        out.append((bx - (e1.y + e2.y) * d, by + (e1.x + e2.x) * d))
    return out


def path_wall(bm, pts, t, z0, z1):
    """A wall of thickness t along a path of points (each (u, v)), standing from z0 to z1."""
    n = len(pts)
    left, right = [], []
    for i in range(n):
        a = Vector(pts[max(0, i - 1)])
        b = Vector(pts[min(n - 1, i + 1)])
        d = (b - a).normalized()
        nn = Vector((-d.y, d.x))
        left.append(Vector(pts[i]) + nn * t / 2)
        right.append(Vector(pts[i]) - nn * t / 2)
    ring = left + list(reversed(right))
    add_prism(bm, [bm.verts.new(P(q.x, q.y, z0)) for q in ring], [bm.verts.new(P(q.x, q.y, z1)) for q in ring])


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


# ------------------------------------------------------------------ the box
BW, BD = 10.75, 9.5             # the box's half-width and half-depth
F0, F1 = 3.3, 3.65              # the first floor's slab
RF0, RF1 = 6.4, 6.75            # the roof's slab
W0, W1 = 4.55, 5.85             # the ribbon windows
WT = 0.3
TU, TV = 0.8, 0.4               # the hanging garden: u > TU, v > TV
CORE = [(-BW, -BD), (BW, -BD), (BW, TV), (TU, TV), (TU, BD), (-BW, BD)]
box = bmesh.new()
mbox(box, -BW, BW, -BD, BD, F0, F1)                                             # the first floor's slab
prism(box, CORE, F1, W0)                                                        # the rooms' walls under the windows
prism(box, CORE, W1, RF0)                                                       # and over them
prism(box, CORE, RF0, RF1)                                                      # the roof
for x0, x1, y0, y1 in ((BW - WT, BW, TV, BD), (TU, BW - WT, BD - WT, BD)):       # the garden's walls, the slot left open
    mbox(box, x0, x1, y0, y1, F1, W0)
    mbox(box, x0, x1, y0, y1, W1, RF1)
finish('box', box, M['white'], smooth_sides=False)
glass = bmesh.new()                                                             # the ribbon windows, set back
prism(glass, inset(CORE, 0.18), W0 - 0.05, W1 + 0.05)
gl = finish('ribbon', glass, M['window'], smooth_sides=False)
mull = bmesh.new()
for (ax, ay), (bx, by) in zip(CORE, CORE[1:] + CORE[:1]):
    if (ax, ay) in ((BW, TV), (TU, TV)):                                        # the garden's sides have their tall glass walls
        continue
    L = math.hypot(bx - ax, by - ay)
    k = max(1, round(L / 1.15))
    tx, ty = (bx - ax) / L, (by - ay) / L
    nx, ny = ty, -tx
    for i in range(1, k):
        x, y = ax + tx * i * L / k, ay + ty * i * L / k
        xs = (x - tx * 0.05 - nx * 0.2, x + tx * 0.05 + nx * 0.02)
        ys = (y - ty * 0.05 - ny * 0.2, y + ty * 0.05 + ny * 0.02)
        mbox(mull, min(xs), max(xs), min(ys), max(ys), W0, W1)
finish('mullions', mull, M['frame'], smooth_sides=False)
# the rooms' tall glass walls on the garden
GSPEC = []
for (x, y, w, n) in ((TU + (BW - WT - TU) / 2, TV, BW - WT - TU - 0.6, (0.0, 1.0)), (TU, TV + (BD - WT - TV) / 2, BD - WT - TV - 0.6, (1.0, 0.0))):
    q = P(x, y, F1 + 0.1)
    GSPEC.append((q.x, q.y, q.z, w * S, (RF0 - F1 - 0.5) * S, n, 'rect'))
windows('gardenGlass', M['window'], GSPEC, depth=0.012 * S / 0.064)
gm = bmesh.new()
for (x, y, w, n) in ((TU + (BW - WT - TU) / 2, TV, BW - WT - TU - 0.6, (0.0, 1.0)), (TU, TV + (BD - WT - TV) / 2, BD - WT - TV - 0.6, (1.0, 0.0))):
    k = max(1, round(w / 1.6))
    for i in range(k + 1):
        o = -w / 2 + i * w / k
        cx, cy = (x + o, y + n[1] * 0.12) if n[1] else (x + n[0] * 0.12, y + o)
        mbox(gm, cx - 0.05, cx + 0.05, cy - 0.05, cy + 0.05, F1, RF0 - 0.3)
    if n[1]:
        mbox(gm, x - w / 2, x + w / 2, y + 0.05, y + 0.17, RF0 - 0.45, RF0 - 0.35)
    else:
        mbox(gm, x + 0.05, x + 0.17, y - w / 2, y + w / 2, RF0 - 0.45, RF0 - 0.35)
finish('gardenFrames', gm, M['frame'], smooth_sides=False)

# the ramp from the garden up to the roof, along the rooms' glass wall
rp = bmesh.new()
RU0, RU1, RV0, RV1 = 10.1, TU - 0.1, TV + 0.25, TV + 1.55
prof = [(RU0, F1 - 0.02), (RU0, F1 + 0.01), (RU1, RF1 - 0.01), (RU1, RF1 - 0.36), (RU0 - 1.0, F1 - 0.02)]
add_prism(rp, [rp.verts.new(P(u, RV0, z)) for u, z in prof], [rp.verts.new(P(u, RV1, z)) for u, z in prof])
par = [(RU0, F1 - 0.02), (RU1, RF1 - 0.01), (RU1, RF1 + 0.95), (RU0, F1 + 0.95)]
add_prism(rp, [rp.verts.new(P(u, RV1, z)) for u, z in par], [rp.verts.new(P(u, RV1 + 0.2, z)) for u, z in par])
finish('ramp', rp, M['white'], smooth_sides=False)

# the solarium's curved screens on the roof
SCREEN = [(-10.35, 9.1), (-6.0, 9.1)] + arc(-3.8, 9.1, 2.2, 180.0, 360.0, 28)[1:] + arc(-1.6, 7.1, 2.0, 90.0, 0.0, 12)[1:] + [(0.4, 3.0)]
sc = bmesh.new()
path_wall(sc, SCREEN, 0.25, RF1 - 0.05, RF1 + 2.8)
finish('screens', sc, M['white'], smooth_sides=True)
pl = bmesh.new()
for x0, x1, y0, y1 in ((-9.6, -6.2, -7.6, -6.6), (-4.6, -1.0, -7.6, -6.6), (-9.6, -8.6, -5.6, -1.0)):
    mbox(pl, x0, x1, y0, y1, RF1 - 0.05, RF1 + 0.5)
finish('planters', pl, M['white'], smooth_sides=False)
plants = []
for x0, x1, y0, y1 in ((-9.6, -6.2, -7.6, -6.6), (-4.6, -1.0, -7.6, -6.6), (-9.6, -8.6, -5.6, -1.0)):
    for _ in range(int((x1 - x0) * (y1 - y0) * 2.2)):
        q = P(rng.uniform(x0 + 0.3, x1 - 0.3), rng.uniform(y0 + 0.3, y1 - 0.3), RF1 + 0.5)
        plants.append(((q.x, q.y, q.z), rng.uniform(0.32, 0.5) * S, 0.8))
blob_cloud('roofPlants', M['planter'], plants, subdivisions=2)

# ------------------------------------------------------------------ the ground floor: its curved wall, the pilotis
GC, GR, FV = 1.5, 5.5, -7.0     # the ground floor's curve (its centre's v and radius: a car's turning circle) and its flat front
GF = [(-GR, FV), (GR, FV)] + arc(0.0, GC, GR, 0.0, 180.0, 48)
gf = bmesh.new()
prism(gf, GF, -0.1, F0 + 0.05)
gfo = finish('groundFloor', gf, M['green'], smooth_sides=True)
cur = bmesh.new()
NPANE = 24
for k in range(1, NPANE):                                                       # the curve's glazing bars
    a = math.radians(180.0 * k / NPANE)
    bmesh.ops.create_cone(cur, cap_ends=True, cap_tris=False, segments=6, radius1=0.05 * S, radius2=0.05 * S, depth=(F0 - 0.4) * S,
                          matrix=Matrix.Translation(P((GR + 0.06) * math.cos(a), GC + (GR + 0.06) * math.sin(a), 0.4 + (F0 - 0.4) / 2)))
finish('curveBars', cur, M['frame'])
CURVE_GLASS = []
for k in range(NPANE):
    a = math.radians(180.0 * (k + 0.5) / NPANE)
    q = P(GR * math.cos(a), GC + GR * math.sin(a), 0.4)
    CURVE_GLASS.append((q.x, q.y, q.z, 0.66 * S, (F0 - 0.45) * S, (math.cos(a), math.sin(a)), 'rect'))
windows('curveGlass', M['window'], CURVE_GLASS, depth=0.06 * S)
q = P(0.0, FV, 0.0)
windows('entrance', M['frame'], [(q.x, q.y, q.z, 1.6 * S, 2.6 * S, (0.0, -1.0), 'rect')], depth=0.1 * S)
DR, LW = 8.0, 1.6                # the drive: in under the house, round the curve, and out again; its half width
pil = bmesh.new()
for u in (-10.4, -5.2, 0.0, 5.2, 10.4):
    for v in (-9.2, -4.6, 0.0, 4.6, 9.2):
        inside = (abs(u) < GR + 0.4 and FV - 0.4 <= v <= GC) or (v > GC and math.hypot(u, v - GC) < GR + 0.4)
        on_drive = abs(math.hypot(u, v - GC) - DR) < LW + 0.3 if v > GC else abs(abs(u) - DR) < LW + 0.3
        if inside or on_drive:
            continue
        bmesh.ops.create_cone(pil, cap_ends=True, cap_tris=False, segments=16, radius1=0.17 * S, radius2=0.17 * S, depth=(F0 + 0.15) * S,
                              matrix=Matrix.Translation(P(u, v, (F0 + 0.15) / 2 - 0.1)))
finish('pilotis', pil, M['white'])

# ------------------------------------------------------------------ the gravel drive, the meadow's trees, visitors
line = [(-DR, -RC - 2.0)] + arc(0.0, GC, DR, 180.0, 0.0, 32) + [(DR, -RC - 2.0)]
left, right = [], []
for i in range(len(line)):
    a = Vector(line[max(0, i - 1)])
    b = Vector(line[min(len(line) - 1, i + 1)])
    d = (b - a).normalized()
    nn = Vector((-d.y, d.x))
    left.append(Vector(line[i]) + nn * LW)
    right.append(Vector(line[i]) - nn * LW)
poly = [((q.x + XO) * S, (q.y + YO) * S) for q in left + list(reversed(right))]
slab('drive', M['gravel'], poly, G - 0.002, G + 0.006)

crowns, dark, trunks = [], [], bmesh.new()
placed = tries = 0
while placed < 46 and tries < 4000:
    tries += 1
    a = rng.uniform(0.0, 2 * math.pi)
    rad = rng.uniform(2.0, 3.0)
    r = rng.uniform(16.5, RC - rad - 0.4)
    u, v = r * math.cos(a), r * math.sin(a)
    cam = math.radians(-122.0)
    if math.cos(a - cam) > 0.55:                                                # keep the camera's side open
        continue
    if v < GC + 2.0 and abs(abs(u) - DR) < LW + rad + 0.3:                       # off the drive
        continue
    if any(math.hypot(u - c[3], v - c[4]) < rad + c[5] - 0.8 for c in crowns + dark):
        continue
    h = rng.uniform(4.5, 7.0)
    q = P(u, v, h)
    (crowns if rng.random() < 0.55 else dark).append(((q.x, q.y, q.z), rad * S, rng.uniform(0.85, 1.0), u, v, rad))
    bmesh.ops.create_cone(trunks, cap_ends=True, cap_tris=False, segments=8, radius1=0.25 * S, radius2=0.18 * S, depth=(h + 0.2) * S,
                          matrix=Matrix.Translation(P(u, v, h / 2 - 0.1)))
    placed += 1
finish('trunks', trunks, M['trunk'])
blob_cloud('trees', M['leaf'], [c[:3] for c in crowns], subdivisions=2)
blob_cloud('treesDark', M['leafDark'], [c[:3] for c in dark], subdivisions=2)
for i, (u, v, z, rot, shirt) in enumerate(((-8.2, -12.0, 0.0, 1.4, 'red'), (-7.2, -12.8, 0.0, 2.0, 'white'), (-12.5, -4.0, 0.0, 0.3, 'blue'),
                                           (12.0, -9.0, 0.0, 3.6, 'yellow'), (-5.0, -4.5, RF1, 1.1, 'green'), (6.0, 3.0, F1, 4.2, 'denim'),
                                           (-14.0, 6.0, 0.0, 5.0, 'white'))):
    q = P(u, v, z)
    person(f'visitor{i}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('villa-savoye')
