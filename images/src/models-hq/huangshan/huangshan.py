# Huangshan, the Yellow Mountains, in the high-quality look (hq.py, parts.py), laid out in metres, cut like
# a museum model: a close cluster of granite pinnacles, each a bundle of rounded columns split by vertical
# joints and stepped by cross joints, standing out of a sea of cloud that fills the valleys between them;
# twisted Huangshan pines with flat, layered crowns cling to their ledges and tops, and on the front
# pinnacle the Welcoming Guest Pine reaches out its long arm. Up a granite ridge from the clouds climbs a
# stone stairway between railings of stone posts, visitors on its steps, to a pavilion on its platform at
# the front pinnacle's shoulder. The forested slopes round the edge rise out of the cloud and are cut at
# the rim.
# Run: blender -b --factory-startup -P huangshan.py -- huangshan-1024.png 1024 huangshan.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
rng = random.Random(3417)
PL = Plan(0.02, origin=(0.0, 0.0))
S = PL.S
CLOUD = 11.0                                                           # the cloud sea's middle height


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def nz(a, b, c):
    return noise.noise(Vector((a, b, c)))


# ------------------------------------------------------------------ materials
def streaked(mat, dark):
    """Rain and lichen streaks down a rock face: broad, irregular, darker runs."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    bsdf = n['Principled BSDF']
    stretch = n.new('ShaderNodeVectorMath')
    stretch.operation = 'MULTIPLY'
    stretch.inputs[1].default_value = (1.0 / (2.0 * S), 1.0 / (2.0 * S), 1.0 / (18.0 * S))
    l.new(coord.outputs['Object'], stretch.inputs[0])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0
    tex.inputs['Detail'].default_value = 3.0
    l.new(stretch.outputs['Vector'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.55, (1.0, 1.0, 1.0, 1.0)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.72, lin(dark)
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    mx = n.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    mx.blend_type = 'MULTIPLY'
    mx.inputs['Factor'].default_value = 1.0
    l.new(bsdf.inputs['Base Color'].links[0].from_socket, mx.inputs['A'])
    l.new(ramp.outputs['Color'], mx.inputs['B'])
    l.new(mx.outputs['Result'], bsdf.inputs['Base Color'])
    return mat


M['hsGranite'] = cavity(streaked(material('hsGranite', '#b4ac9d', 0.85, vary='#a0988a', vary_scale=1.0 / (4.0 * S), bump=0.7, bump_scale=1.0 / (0.3 * S)),
                                 '#cfcac0'), 0.06, 0.6)
M['hsGranite2'] = cavity(streaked(material('hsGranite2', '#a39b8c', 0.85, vary='#908879', vary_scale=1.0 / (4.0 * S), bump=0.7, bump_scale=1.0 / (0.3 * S)),
                                  '#cfcac0'), 0.06, 0.6)
M['hsFloor'] = material('hsFloor', '#3e5a34', 0.9, vary='#344d2c', vary_scale=1.0 / (3.0 * S), bump=0.4, bump_scale=1.0 / (0.4 * S))
M['hsCutRock'] = cavity(material('hsCutRock', '#9d9587', 0.9, vary='#8d8577', vary_scale=1.0 / (3.0 * S), bump=0.6, bump_scale=1.0 / (0.5 * S)), 0.05, 0.7)
M['hsCutRock2'] = cavity(material('hsCutRock2', '#aca496', 0.9, vary='#9c9486', vary_scale=1.0 / (3.0 * S), bump=0.6, bump_scale=1.0 / (0.5 * S)), 0.05, 0.7)
M['hsCutSoil'] = material('hsCutSoil', '#5d4b39', 0.95, vary='#4f3f31', vary_scale=1.0 / (1.0 * S), bump=0.4, bump_scale=1.0 / (0.3 * S))
M['hsCloud'] = material('hsCloud', '#f5f7f9', 1.0, vary='#e6ebf0', vary_scale=1.0 / (10.0 * S), sss=0.15)
M['hsPine'] = material('hsPine', '#2f5532', 0.85, vary='#28492b', vary_scale=1.0 / (1.5 * S), bump=0.5, bump_scale=1.0 / (0.2 * S))
M['hsLeaf'] = material('hsLeaf', '#43683a', 0.85, vary='#3a5c33', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.3 * S))
M['hsTrunk'] = material('hsTrunk', '#5a4b3e', 0.9, vary='#4c3f34', vary_scale=1.0 / (0.5 * S))
M['hsStep'] = cavity(material('hsStep', '#c2bbae', 0.85, vary='#b2ab9e', vary_scale=1.0 / (0.6 * S), bump=0.4, bump_scale=1.0 / (0.05 * S)), 0.03, 0.7)
M['hsPost'] = material('hsPost', '#d3cdc2', 0.8)
M['hsWood'] = material('hsWood', '#4b3a2c', 0.75)
M['hsRoof'] = material('hsRoof', '#4d5357', 0.6, vary='#454a4e', vary_scale=1.0 / (0.5 * S))


# ------------------------------------------------------------------ the ground: the valleys under the cloud, the forested slopes round the edge
def g(x, y):
    r = math.hypot(x, y)
    return 3.0 + 13.0 * smooth((r - 44.0) / 26.0) + 3.0 * nz(x * 0.05, y * 0.05, 1.0) + 1.0 * nz(x * 0.2, y * 0.2, 1.5)


KINDS = ['floor', 'rock', 'rock2', 'cutRock', 'cutRock2', 'cutSoil']
MATS = [M['hsFloor'], M['hsGranite'], M['hsGranite2'], M['hsCutRock'], M['hsCutRock2'], M['hsCutSoil']]


def pick(z, nzv, x, y):
    if nzv > 0.7:
        return KINDS.index('floor')
    return KINDS.index('rock2' if nz(x / S * 0.06, y / S * 0.06, 2.0) > 0.1 else 'rock')


def rim_side(z, x, y):
    """The tile's side: soil under the forest, then granite in uneven beds."""
    mx, my = x / S, y / S
    zm = z / S
    a = math.atan2(my, mx)
    c, s = math.cos(a), math.sin(a)
    if g(mx, my) - zm < 1.3 + 0.5 * nz(c * 6.0, s * 6.0, 6.0):
        return KINDS.index('cutSoil')
    return KINDS.index('cutRock2' if math.floor((zm + 2.0 * nz(c * 3.0, s * 3.0, 6.5) + 1.0 * nz(c * 9.0, s * 9.0, 6.7)) / 4.5) % 2 else 'cutRock')


ground_tile(lambda x, y: g(x / S, y / S) * S, MATS, pick, rings=340, segs=1100, side=rim_side, side_rows=24)
K = Kit(PL)


# ------------------------------------------------------------------ the pinnacles: bundles of granite columns split by joints, rounded at the top
PINNACLES = [  # (x, y, radius, height above the valley, lean x, lean y)
    (-4.0, 14.0, 11.0, 78.0, 1.5, 0.0), (14.0, 9.0, 9.0, 66.0, 2.0, 1.0), (-20.0, 6.0, 9.0, 60.0, -2.0, 0.0), (4.0, -4.0, 7.5, 46.0, 0.0, -1.0),
    (-15.0, -13.0, 6.0, 38.0, -1.0, -1.0), (22.0, -9.0, 7.0, 50.0, 2.0, -1.0), (31.0, 13.0, 6.5, 46.0, 2.0, 0.0), (-33.0, 18.0, 7.0, 48.0, -2.0, 1.0),
    (10.0, 29.0, 8.0, 60.0, 0.0, 2.0), (-13.0, 31.0, 7.0, 54.0, -1.0, 2.0), (33.0, -24.0, 5.5, 30.0, 1.0, -1.0), (-31.0, -5.0, 5.5, 36.0, -1.0, 0.0),
    (-48.0, 2.0, 6.0, 36.0, -1.5, 0.0), (46.0, 4.0, 6.0, 40.0, 1.5, 0.0), (1.0, 47.0, 8.0, 52.0, 0.0, 1.5), (-27.0, 44.0, 6.0, 44.0, -1.0, 1.0),
    (28.0, 40.0, 7.0, 46.0, 1.0, 1.0), (-41.0, -28.0, 5.0, 26.0, -1.0, -1.0), (41.0, -33.0, 4.5, 22.0, 1.0, -1.0)]
COLUMNS = []                                                           # each column: its centre, foot, height, radius and joints, for its surface


def column_r(c, th, z):
    """How far out a column's face is at angle th, height z: tapering, domed at the top, rough, cut
    by vertical joints and notched by cross joints."""
    cx, cy, z0, H, R, joints, cross, seed, lx, ly = c
    f = (z - z0) / H
    r = R * (1.0 - 0.3 * f ** 1.4)
    zd = 0.84
    if f > zd:
        q = (f - zd) / (1.0 - zd)
        r *= math.sqrt(max(0.0, 1.0 - q * q))
    r *= 1.0 + 0.13 * nz(math.cos(th) * 1.4 + seed, math.sin(th) * 1.4, z * 0.04) + 0.05 * nz(math.cos(th) * 4.0 + seed, math.sin(th) * 4.0, z * 0.12)
    for ja, jd, jw in joints:
        dth = math.atan2(math.sin(th - ja), math.cos(th - ja))
        r -= R * jd * math.exp(-(dth / jw) ** 2)
    for zs in cross:
        r -= R * 0.06 * math.exp(-((z - zs) / 0.9) ** 2)
    return max(0.0, r)


def column(name, cx, cy, R, H, lean, mat):
    z0 = g(cx, cy) - 3.0
    joints = [(rng.uniform(0.0, 2 * math.pi), rng.uniform(0.08, 0.2), rng.uniform(0.07, 0.15)) for _ in range(rng.randint(4, 7))]
    cross = [rng.uniform(z0 + 18.0, z0 + 0.8 * H) for _ in range(rng.randint(2, 4))]
    c = (cx, cy, z0, H, R, joints, cross, rng.uniform(0.0, 50.0), lean[0], lean[1])
    COLUMNS.append(c)
    NT = 44
    nzr = int(H / 1.1)
    bm = bmesh.new()
    rows = []
    for i in range(nzr):
        f = 0.995 * i / (nzr - 1)
        z = z0 + H * f
        ox, oy = lean[0] * f * f, lean[1] * f * f
        rows.append([bm.verts.new(PL.p(cx + ox + column_r(c, th, z) * math.cos(th), cy + oy + column_r(c, th, z) * math.sin(th), z))
                     for th in (2 * math.pi * k / NT for k in range(NT))])
    for a, b in zip(rows, rows[1:]):
        for k in range(NT):
            bm.faces.new((a[k], a[(k + 1) % NT], b[(k + 1) % NT], b[k]))
    tip = bm.verts.new(PL.p(cx + lean[0], cy + lean[1], z0 + H))
    for k in range(NT):
        bm.faces.new((rows[-1][k], rows[-1][(k + 1) % NT], tip))
    finish(name, bm, mat, smooth_all=True)


for k, (x, y, R, H, lx, ly) in enumerate(PINNACLES):                   # each a main column with one or two smaller beside it
    mat = M['hsGranite' if k % 2 else 'hsGranite2']
    column(f'pinnacle{k}', x, y, R, H, (lx, ly), mat)
    for j in range(rng.randint(0, 2)):
        a = rng.uniform(0.0, 2 * math.pi)
        d = R * rng.uniform(0.6, 0.85)
        column(f'pinnacle{k}_{j}', x + d * math.cos(a), y + d * math.sin(a), R * rng.uniform(0.45, 0.65), H * rng.uniform(0.55, 0.85), (lx * 0.5, ly * 0.5), mat)


def surface_point(c, th, z, inset=0.3):
    """A point on a column's face at angle th and height z, a little in from it."""
    cx, cy, z0, H, R, joints, cross, seed, lx, ly = c
    f = (z - z0) / H
    r = column_r(c, th, z) - inset
    return cx + lx * f * f + r * math.cos(th), cy + ly * f * f + r * math.sin(th)


# ------------------------------------------------------------------ the stone stairway up the ridge, its railings, the pavilion on its platform
RIDGE = [(-38.0, -20.0, 9.0), (-29.0, -16.0, 16.0), (-19.0, -12.0, 24.0), (-9.0, -8.5, 31.0), (-1.5, -6.5, 36.0), (2.0, -5.5, 37.0)]


def ridge_at(u):
    """A point on the ridge's crest, u from 0 (in the clouds) to 1 (at the pinnacle), and the way it runs."""
    n = len(RIDGE) - 1
    i = min(n - 1, int(u * n))
    f = u * n - i
    p0, p1 = RIDGE[max(0, i - 1)], RIDGE[i]
    p2, p3 = RIDGE[i + 1], RIDGE[min(n, i + 2)]
    pt = [0.5 * (2 * p1[k] + (-p0[k] + p2[k]) * f + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * f * f + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * f ** 3)
          for k in range(3)]
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    dl = math.hypot(dx, dy)
    return pt, (dx / dl, dy / dl)


def ridge():
    """The granite fin the stairway climbs: its crest flat for the path, its flanks falling into the cloud."""
    N = 90
    bm = bmesh.new()
    rows = []
    for i in range(N + 1):
        u = i / N
        (x, y, zc), (tx, ty) = ridge_at(u)
        nx, ny = -ty, tx
        prof = [(-12.0, -2.0), (-6.0, zc * 0.45), (-3.2, zc - 2.0), (-2.4, zc - 0.4), (-1.6, zc - 0.1), (1.6, zc - 0.1), (2.4, zc - 0.4), (3.2, zc - 2.0),
                (6.0, zc * 0.45), (12.0, -2.0)]
        row = []
        for j, (v, z) in enumerate(prof):
            wob = 0.0 if 3 <= j <= 6 else 1.2 * nz(u * 9.0, j * 0.7, 2.5)
            row.append(bm.verts.new(PL.p(x + nx * (v + wob), y + ny * (v + wob), z)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for j in range(len(a) - 1):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    finish('ridge', bm, M['hsGranite'], smooth_all=True)


ridge()
RAIL_PTS = {-1.0: [], 1.0: []}
STAIR = []
step_u, last = 0.0, None
while step_u < 0.97:
    (x, y, zc), (tx, ty) = ridge_at(step_u)
    top = math.floor(zc / 0.3) * 0.3
    if top != last:                                                    # a step wherever the crest climbs another riser
        a = math.atan2(ty, tx)
        K.turned_box('step', x, y, 0.9, 2.6, top - 0.8, top, a)
        STAIR.append((x, y, top))
        last = top
    step_u += 0.004
u = 0.02
while u < 0.97:                                                        # the railings: stone posts, two stone rails
    (x, y, zc), (tx, ty) = ridge_at(u)
    for side in (-1.0, 1.0):
        px, py = x - ty * side * 1.3, y + tx * side * 1.3
        K.turned_box('post', px, py, 0.22, 0.22, zc - 0.3, zc + 1.05, math.atan2(ty, tx))
        RAIL_PTS[side].append((px, py, zc))
    u += 0.025
for side, pts in RAIL_PTS.items():
    for h in (0.55, 1.0):
        tube(f'rail{side:+.0f}{h}', M['hsPost'], [PL.p(px, py, zc + h) for px, py, zc in pts], 0.07 * S)
(PX, PY, PZ), (TX, TY) = ridge_at(1.0)
PA = math.atan2(TY, TX)
K.turned_box('step', PX, PY, 8.0, 8.0, PZ - 2.5, PZ + 0.3, PA)        # the pavilion's platform
for su, sv in ((-2.2, -2.2), (2.2, -2.2), (2.2, 2.2), (-2.2, 2.2)):   # and the pavilion: four posts under a curving pyramid roof
    cx, cy = PX + math.cos(PA) * su - math.sin(PA) * sv, PY + math.sin(PA) * su + math.cos(PA) * sv
    cylinder(f'pavilionPost{su}{sv}', M['hsWood'], 0.16 * S, 3.0 * S, PL.p(cx, cy, PZ + 0.3), segs=10)
K.east_roof('pavilionRoof', M['hsRoof'], PX, PY, PZ + 3.3, 6.0, 6.0, 0.0, 2.2, 0.6, rolls=False)
for k in range(12):                                                    # a stone balustrade round the platform's open sides
    t = -3.8 + 7.6 * k / 11
    for su, sv in ((t, -3.8), (3.8, t)):
        cx, cy = PX + math.cos(PA) * su - math.sin(PA) * sv, PY + math.sin(PA) * su + math.cos(PA) * sv
        K.turned_box('post', cx, cy, 0.22, 0.22, PZ + 0.3, PZ + 1.2, PA)
K.build({'step': M['hsStep'], 'post': M['hsPost']})


# ------------------------------------------------------------------ the pines: crooked trunks from the cracks, flat layered crowns; the Welcoming Guest Pine
PADS = []


def pine(name, x, y, z, out, size, arm=0.0):
    """A Huangshan pine: its trunk growing out from the rock and turning up, branches spreading level
    from it, each ending in a flat pad of needles, the broadest at the top; with `arm`, one long bough
    reaching out sideways along the rock."""
    ox, oy = out
    pts = [(x - 0.4 * ox, y - 0.4 * oy, z - 0.3), (x + 0.25 * size * ox, y + 0.25 * size * oy, z + 0.12 * size),
           (x + 0.42 * size * ox, y + 0.42 * size * oy, z + 0.42 * size), (x + 0.38 * size * ox, y + 0.38 * size * oy, z + 0.72 * size)]
    tube(name, M['hsTrunk'], [PL.p(*p) for p in pts], 0.055 * size * S)
    tx, ty, tz = pts[-1]
    PADS.append((PL.p(tx, ty, tz + 0.05 * size), 0.42 * size * S, 0.26))
    PADS.append((PL.p(tx + 0.15 * size * ox, ty + 0.15 * size * oy, tz - 0.02 * size), 0.3 * size * S, 0.26))
    for k in range(rng.randint(2, 4)):                                 # level branches lower down
        bx, by, bz = pts[2] if k % 2 else pts[3]
        bz -= rng.uniform(0.05, 0.22) * size
        a = math.atan2(oy, ox) + rng.uniform(-1.3, 1.3)
        reach = rng.uniform(0.3, 0.5) * size
        ex, ey = bx + reach * math.cos(a), by + reach * math.sin(a)
        tube(f'{name}Bough{k}', M['hsTrunk'], [PL.p(bx, by, bz), PL.p(ex, ey, bz + 0.04 * size)], 0.025 * size * S)
        PADS.append((PL.p(ex, ey, bz + 0.07 * size), rng.uniform(0.2, 0.3) * size * S, 0.28))
    if arm:                                                            # the long bough across the rock face
        a = math.atan2(oy, ox) + arm
        bx, by, bz = pts[1]
        prev = (bx, by, bz)
        for k in range(1, 6):
            px, py = bx + 0.22 * k * size * math.cos(a) + 0.08 * k * size * ox, by + 0.22 * k * size * math.sin(a) + 0.08 * k * size * oy
            pz = bz + 0.05 * k * size
            tube(f'{name}Arm{k}', M['hsTrunk'], [PL.p(*prev), PL.p(px, py, pz)], (0.045 - 0.006 * k) * size * S)
            PADS.append((PL.p(px, py, pz + 0.06 * size), (0.24 - 0.015 * k) * size * S, 0.26))
            prev = (px, py, pz)


TOWARDS = math.atan2(-0.848, -0.53)                                    # facing the camera
count = 0
for k, c in enumerate(COLUMNS):
    cx, cy, z0, H, R, joints, cross, seed, lx, ly = c
    for j in range(rng.randint(1, 3) if R > 5.0 else rng.randint(0, 1)):
        th = TOWARDS + rng.uniform(-1.4, 1.4)
        z = z0 + H * (rng.uniform(0.45, 0.8) if j else rng.uniform(0.86, 0.93))
        if z < CLOUD + 6.0:
            continue
        x, y = surface_point(c, th, z)
        if PL.r(x, y) > PL.reach - 6.0:
            continue
        pine(f'pine{k}_{j}', x, y, z, (math.cos(th), math.sin(th)), rng.uniform(6.0, 9.5))
        count += 1
GUEST = COLUMNS[[round(p[0], 3) for p in COLUMNS].index(4.0)]           # the front pinnacle
gx, gy = surface_point(GUEST, TOWARDS + 0.6, GUEST[2] + GUEST[3] * 0.72)
pine('guestPine', gx, gy, GUEST[2] + GUEST[3] * 0.72, (math.cos(TOWARDS + 0.6), math.sin(TOWARDS + 0.6)), 11.0, arm=1.2)
blob_cloud('pinePads', M['hsPine'], PADS, subdivisions=2)


# ------------------------------------------------------------------ the forest on the slopes round the edge, and the sea of cloud in the valleys
def inside_column(x, y, z, margin):
    for cx, cy, z0, H, R, joints, cross, seed, lx, ly in COLUMNS:
        if z0 < z < z0 + H and math.hypot(x - cx, y - cy) < R + margin:
            return True
    return False


LEAVES = []
for _ in range(9000):
    if len(LEAVES) >= 700:
        break
    x, y = rng.uniform(-74.0, 74.0), rng.uniform(-74.0, 74.0)
    z = g(x, y)
    r = rng.uniform(2.2, 3.6)
    if PL.r(x, y) + r > PL.reach - 0.8 or z < CLOUD + 1.0 or inside_column(x, y, z, r):
        continue
    LEAVES.append((PL.p(x, y, z + 2.2 * r), r * S, 0.9))
    LEAVES.append((PL.p(x + 0.4 * r, y - 0.3 * r, z + 1.5 * r), 0.7 * r * S, 0.85))
blob_cloud('slopeForest', M['hsLeaf'], LEAVES, subdivisions=2)
PUFFS = []
for _ in range(20000):
    if len(PUFFS) >= 520:
        break
    x, y = rng.uniform(-70.0, 70.0), rng.uniform(-70.0, 70.0)
    r = rng.uniform(4.0, 8.0)
    if PL.r(x, y) + r > PL.reach - 1.5 or g(x, y) > CLOUD + 2.0:
        continue
    z = CLOUD + 2.5 * nz(x * 0.04, y * 0.04, 9.0) + rng.uniform(-1.0, 1.5)
    PUFFS.append((PL.p(x, y, z), r * S, rng.uniform(0.38, 0.55)))
blob_cloud('cloudSea', M['hsCloud'], PUFFS, subdivisions=3)


# ------------------------------------------------------------------ visitors on the stairway and at the pavilion
SPOTS = [STAIR[k] for k in range(len(STAIR) // 6, len(STAIR) - 4, max(1, len(STAIR) // 9))]
for su, sv in ((-1.0, -2.8), (1.5, -3.0), (2.8, 1.2)):
    SPOTS.append((PX + math.cos(PA) * su - math.sin(PA) * sv, PY + math.sin(PA) * su + math.cos(PA) * sv, PZ + 0.3))
K.people(SPOTS, PL.people_scale(1.0), seed=3417)
render('huangshan')
