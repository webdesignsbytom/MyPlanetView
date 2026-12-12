# The Citadelle Laferrière in northern Haiti in the high-quality look (hq.py), laid out in metres (drawn a
# little shorter, and only the summit of its mountain): the great fortress of weathered brown stone on the
# top of Bonnet à l'Évêque, its high battered walls drawn to the sharp prow that points out over the valley,
# rows of dark gun ports in its faces, the round bastion at its flank, the parapet round its roof; on the
# prow's battery the cannon and the flag of Haiti; inside, the open courtyard with the roofless walls of
# the governor's quarters and pyramids of cannonballs; round it the summit's grass and the thick green
# tropical forest down the slopes, the path winding up, and visitors.
# Run: blender -b --factory-startup -P citadelle.py -- citadelle-1024.png 1024 citadelle.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1820)
S = 0.0195              # metres to the tile's units
CY0 = -3.0              # the plan's middle
RC = 1.48 / S

M['ctStone'] = cavity(masonry('ctStone', '#a68d70', '#7b6853', scale=1.0 / (1.1 * S), rough=0.88, vary='#94806a'), 0.03, 0.5)
M['ctMoss'] = cavity(masonry('ctMoss', '#8f8468', '#6b624d', scale=1.0 / (1.1 * S), rough=0.9, vary='#7f7a5c'), 0.03, 0.5)
M['ctTop'] = material('ctTop', '#b9a68c', 0.85, vary='#a99579', vary_scale=40, bump=0.3, bump_scale=300)
M['ctGrass'] = material('ctGrass', '#7aa548', 0.9, vary='#6c9840', vary_scale=10, bump=0.3, bump_scale=300)
M['ctPath'] = material('ctPath', '#b79a77', 0.9, vary='#a88b69', vary_scale=40, bump=0.3, bump_scale=400)
M['ctForest'] = material('ctForest', '#3f7f35', 0.85, vary='#4f9240', vary_scale=14, bump=0.4, bump_scale=90)
M['ctForest2'] = material('ctForest2', '#5c9a3c', 0.85, vary='#6aa848', vary_scale=14, bump=0.4, bump_scale=90)
M['ctIron'] = material('ctIron', '#2d2b29', 0.5, vary='#3a3633', vary_scale=40, metallic=0.6)
M['ctBlue'] = material('ctBlue', '#1d3f99', 0.6)
M['ctRed'] = material('ctRed', '#c4202e', 0.6)
bpy.data.objects['turf'].data.materials[0] = M['ctGrass']


def P(x, y, z):
    return Vector((x * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x, y - CY0)


BEFORE = set(bpy.data.objects)
ZG = 16.0              # the summit's level round the walls
ZT = 42.0              # the walls' top
ZC = 34.5              # the courtyard's floor
OUT = [(0.0, -50.0), (13.0, -30.0), (23.0, -11.0), (29.0, 7.0), (26.0, 26.0), (12.0, 38.0), (-10.0, 40.0), (-26.0, 28.0), (-30.0, 10.0), (-24.0, -11.0), (-13.0, -30.0)]
INN = [(-16.0, -14.0), (15.0, -14.0), (20.0, 6.0), (18.0, 22.0), (8.0, 30.0), (-8.0, 31.0), (-19.0, 21.0), (-21.0, 6.0)]


def offset(poly, d):
    """The polygon pushed out by d (in metres) along each corner's bisector."""
    n = len(poly)
    out = []
    for i in range(n):
        a, b, c = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        n1 = Vector(((b - a).y, -(b - a).x)).normalized()
        n2 = Vector(((c - b).y, -(c - b).x)).normalized()
        m = (n1 + n2).normalized()
        k = d / max(0.35, m.dot(n1))
        out.append((b.x + m.x * k, b.y + m.y * k))
    return out


def ellip(x, y):
    return math.hypot(x / 40.0, (y + 4.0) / 54.0)


def hm(x, y):
    """The summit in metres: level round the fortress, falling away in steep forested slopes."""
    e = ellip(x, y)
    base = ZG * (1.0 - sst(1.0, 1.75, e))
    bumps = 1.4 * math.sin(x * 0.11 + 1.3) * math.sin(y * 0.09 + 0.4) * sst(1.05, 1.3, e)
    return max(0.0, base + bumps)


def H(xt, yt):
    rim = sst(0.0, 0.25, 1.48 - math.hypot(xt, yt))
    return hm(xt / S, yt / S + CY0) * S * rim


PATH = [(52.0, -62.0), (44.0, -44.0), (36.0, -30.0), (40.0, -14.0), (36.0, -4.0)]


def near_path(x, y):
    best = 99.0
    for (ax, ay), (bx, by) in zip(PATH, PATH[1:]):
        d = Vector((bx - ax, by - ay))
        t = max(0.0, min(1.0, Vector((x - ax, y - ay)).dot(d) / d.length_squared))
        best = min(best, (Vector((x, y)) - Vector((ax + d.x * t, ay + d.y * t))).length)
    return best


def pick(z, nz, x, y):
    mx, my = x / S, y / S + CY0
    if near_path(mx, my) < 2.2:
        return 1
    return 0


land = terrain('summit', H, [M['ctGrass'], M['ctPath']], pick, rings=150, segs=360)


# ------------------------------------------------------------------ the walls: a thick ring, battered, with its parapet
def ring_prism(bm, outer_lo, outer_hi, inner_hi, inner_lo, z0, z1, zi):
    """A wall ring: the outer face from outer_lo (z0) to outer_hi (z1), the top across to inner_hi, the
    inner face down to inner_lo (zi)."""
    n = len(outer_lo)
    ol = [bm.verts.new(P(x, y, z0)) for x, y in outer_lo]
    oh = [bm.verts.new(P(x, y, z1)) for x, y in outer_hi]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ol[i], ol[j], oh[j], oh[i]))
    m = len(inner_hi)
    ih = [bm.verts.new(P(x, y, z1)) for x, y in inner_hi]
    il = [bm.verts.new(P(x, y, zi)) for x, y in inner_lo]
    for i in range(m):
        j = (i + 1) % m
        bm.faces.new((ih[j], ih[i], il[i], il[j]))
    top = bmesh.new()
    return oh, ih


WALL = bmesh.new()
OUT_LO = offset(OUT, 2.4)
ring_prism(WALL, OUT_LO, OUT, INN, INN, ZG - 3.0, ZT, ZC)
finish('walls', WALL, M['ctStone'], smooth_sides=False)
# the roof's stone top between the outer and inner edges, the parapet round its edge
TOP = bmesh.new()
oh = [TOP.verts.new(P(x, y, ZT)) for x, y in OUT]
ih = [TOP.verts.new(P(x, y, ZT)) for x, y in INN]
CEN = Vector((0.0, 8.0))
for i in range(len(OUT)):
    j = (i + 1) % len(OUT)
    a = math.atan2(OUT[i][1] - CEN.y, OUT[i][0] - CEN.x)
    b = math.atan2(OUT[j][1] - CEN.y, OUT[j][0] - CEN.x)
    best_i = min(range(len(INN)), key=lambda k: abs(((math.atan2(INN[k][1] - CEN.y, INN[k][0] - CEN.x) - a + math.pi) % (2 * math.pi)) - math.pi))
    best_j = min(range(len(INN)), key=lambda k: abs(((math.atan2(INN[k][1] - CEN.y, INN[k][0] - CEN.x) - b + math.pi) % (2 * math.pi)) - math.pi))
    if best_i == best_j:
        TOP.faces.new((oh[i], oh[j], ih[best_i]))
    else:
        TOP.faces.new((oh[i], oh[j], ih[best_j], ih[best_i]))
finish('roofTop', TOP, M['ctTop'], smooth_sides=False)
PAR = bmesh.new()
OUT_IN = offset(OUT, -1.1)
n = len(OUT)
lo_o = [PAR.verts.new(P(x, y, ZT - 0.2)) for x, y in OUT]
hi_o = [PAR.verts.new(P(x, y, ZT + 1.5)) for x, y in OUT]
lo_i = [PAR.verts.new(P(x, y, ZT - 0.2)) for x, y in OUT_IN]
hi_i = [PAR.verts.new(P(x, y, ZT + 1.5)) for x, y in OUT_IN]
for i in range(n):
    j = (i + 1) % n
    PAR.faces.new((lo_o[i], lo_o[j], hi_o[j], hi_o[i]))
    PAR.faces.new((hi_o[i], hi_o[j], hi_i[j], hi_i[i]))
    PAR.faces.new((hi_i[i], hi_i[j], lo_i[j], lo_i[i]))
finish('parapet', PAR, M['ctMoss'], smooth_sides=False)
# a darker band of weathering and moss round the walls' feet
BAND = bmesh.new()
lo = [BAND.verts.new(P(x, y, ZG - 3.0)) for x, y in offset(OUT, 2.45)]
mid_poly = [(a[0] + (b[0] - a[0]) * 0.27, a[1] + (b[1] - a[1]) * 0.27) for a, b in zip(offset(OUT, 2.45), offset(OUT, 0.05))]
hi = [BAND.verts.new(P(x, y, ZG - 3.0 + (ZT - ZG + 3.0) * 0.27)) for x, y in mid_poly]
for i in range(n):
    j = (i + 1) % n
    BAND.faces.new((lo[i], lo[j], hi[j], hi[i]))
finish('mossBand', BAND, M['ctMoss'], smooth_sides=False)

# the gun ports, in rows along every face
PORTS = []
for i in range(n):
    j = (i + 1) % n
    a_lo, b_lo = Vector(OUT_LO[i]), Vector(OUT_LO[j])
    a_hi, b_hi = Vector(OUT[i]), Vector(OUT[j])
    e = b_hi - a_hi
    nrm = Vector((e.y, -e.x)).normalized()
    count = int(e.length / 4.6)
    for row, zz in enumerate((ZG + 7.0, ZG + 13.5, ZG + 20.0)):
        t = (zz - (ZG - 3.0)) / (ZT - ZG + 3.0)
        for k in range(count):
            u = (k + 0.5) / count
            if row == 0 and k % 2:
                continue
            lo = a_lo + (b_lo - a_lo) * u
            hi = a_hi + (b_hi - a_hi) * u
            p = lo + (hi - lo) * t + nrm * 0.08
            q = P(p.x, p.y, zz)
            PORTS.append((q.x, q.y, q.z, 1.1 * S, 1.3 * S, (nrm.x, nrm.y), 'rect'))
windows('gunPorts', M['shadow'], PORTS, depth=0.25 * S)
# the round bastion at the flank
BX, BY = 27.5, 17.0
lathe('bastion', M['ctStone'], [(r * S, z * S) for r, z in ((11.5, 0.0), (10.0, 23.0), (10.3, 23.2), (10.3, 24.6), (0.0, 24.6))], P(BX, BY, ZG - 3.0), segs=64)
lathe('bastionBand', M['ctMoss'], [(r * S, z * S) for r, z in ((11.55, 0.0), (11.1, 6.0), (0.0, 6.0))], P(BX, BY, ZG - 3.0), segs=64)
BPORTS = []
for k in range(14):
    a = -1.3 + 2.6 * k / 13
    for zz, rr in ((ZG + 7.0, 10.7), (ZG + 13.0, 10.4)):
        q = P(BX + (rr + 0.06) * math.cos(a), BY + (rr + 0.06) * math.sin(a), zz)
        BPORTS.append((q.x, q.y, q.z, 1.0 * S, 1.2 * S, (math.cos(a), math.sin(a)), 'rect'))
windows('bastionPorts', M['shadow'], BPORTS, depth=0.25 * S)

# ------------------------------------------------------------------ the courtyard: its floor, the governor's quarters, cannonballs
slab('courtyard', M['ctTop'], [(x * S, (y - CY0) * S) for x, y in INN], P(0, 0, ZC).z - 0.001, P(0, 0, ZC).z + 0.002)
RUIN = bmesh.new()


def wbox(bm, x0, y0, x1, y1, z0, z1):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


for (x0, y0, x1, y1, h) in ((-12.0, 10.0, 6.0, 10.8, 5.5), (-12.0, 20.0, 6.0, 20.8, 4.5), (-12.0, 10.0, -11.2, 20.8, 5.0), (5.2, 10.0, 6.0, 20.8, 5.5), (-3.4, 10.0, -2.6, 20.8, 3.5)):
    wbox(RUIN, x0, y0, x1, y1, ZC, ZC + h)
finish('quarters', RUIN, M['ctStone'], smooth_sides=False)
QW = []
for x in (-9.0, -6.0, 0.0, 3.0):
    q = P(x, 9.95, ZC + 2.6)
    QW.append((q.x, q.y, q.z, 1.4 * S, 2.6 * S, (0.0, -1.0), 'round'))
windows('quartersWindows', M['shadow'], QW, depth=0.2 * S)
BALLS = bmesh.new()
for (cx, cy) in ((10.0, -6.0), (12.0, 10.0), (-15.0, 0.0)):
    for lvl in range(4):
        m = 4 - lvl
        for i in range(m):
            for j in range(m):
                c = P(cx + (i - (m - 1) / 2) * 0.32, cy + (j - (m - 1) / 2) * 0.32, ZC + 0.16 + lvl * 0.23)
                bmesh.ops.create_icosphere(BALLS, subdivisions=1, radius=0.16 * S, matrix=Matrix.Translation(c))
finish('cannonballs', BALLS, M['ctIron'], smooth_all=True)

# the battery on the prow: cannon pointing out, the flag
for k, (x, y, a) in enumerate(((-2.5, -38.0, -1.75), (2.5, -38.0, -1.4), (-5.5, -30.0, -2.0), (5.5, -30.0, -1.15), (-9.0, -22.0, -2.2), (9.0, -22.0, -0.95))):
    m = Matrix.Translation(P(x, y, ZT + 1.0)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.42 * S, radius2=0.3 * S, depth=3.2 * S, matrix=m @ Matrix.Translation((0, 0, 0.8 * S)))
    finish(f'cannon{k}', bm, M['ctIron'], smooth_sides=True)
    box(f'carriage{k}', M['wood'], P(x, y, ZT + 0.45), (1.6 * S, 1.2 * S, 0.9 * S), rot_z=a, bevel=0.002)
cylinder('flagpole', M['white'], 0.12 * S, 9.0 * S, P(0.0, -26.0, ZT), segs=8)
box('flagBlue', M['ctBlue'], P(1.8, -26.0, ZT + 8.0), (3.4 * S, 0.06 * S, 1.0 * S), bevel=0)
box('flagRed', M['ctRed'], P(1.8, -26.0, ZT + 7.0), (3.4 * S, 0.06 * S, 1.0 * S), bevel=0)

# ------------------------------------------------------------------ the forest down the slopes, people
DARKF, LIGHTF = [], []
pts = scatter_on(land, 20000, (-1.5, 1.5, -1.5, 1.5), lambda p, m: m == 0, seed=11)
for p in pts:
    x, y = p.x / S, p.y / S + CY0
    e = ellip(x, y)
    if e < 1.1 or rad(x, y) > RC - 2.5 or near_path(x, y) < 3.2:
        continue
    r = rng.uniform(1.6, 2.5)
    (DARKF if rng.random() < 0.6 else LIGHTF).append(((p.x, p.y, p.z + r * 0.7 * S), r * S, 0.75))
    if len(DARKF) + len(LIGHTF) > 2200:
        break
blob_cloud('forest', M['ctForest'], DARKF)
blob_cloud('forest2', M['ctForest2'], LIGHTF)
SC = 1.75 * S / 0.075 * 1.5
k = 0
for _ in range(400):
    zone = rng.random()
    if zone < 0.45:
        i = rng.randrange(len(PATH) - 1)
        t = rng.random()
        x = PATH[i][0] + (PATH[i + 1][0] - PATH[i][0]) * t + rng.uniform(-1.0, 1.0)
        y = PATH[i][1] + (PATH[i + 1][1] - PATH[i][1]) * t + rng.uniform(-1.0, 1.0)
        z = hm(x, y)
    elif zone < 0.7:
        x, y, z = rng.uniform(-6.0, 6.0), rng.uniform(-36.0, -16.0), ZT
    elif zone < 0.85:
        x, y, z = rng.uniform(-15.0, 14.0), rng.uniform(-10.0, 6.0), ZC
    else:
        x, y = rng.uniform(26.0, 40.0), rng.uniform(-10.0, 4.0)
        if Vector((x - BX, y - BY)).length < 12.5 or ellip(x, y) > 1.02:
            continue
        z = hm(x, y)
    if rad(x, y) > RC - 3.0:
        continue
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)
    k += 1
    if k >= 26:
        break

R = Matrix.Rotation(math.radians(-24.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('citadelle')
