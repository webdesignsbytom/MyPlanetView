# Huangshan, the Yellow Mountains, in the high-quality look (hq.py, parts.py), laid out in metres, cut like
# a museum model: a close cluster of granite pinnacles, each a massif of faceted blocks split by deep
# vertical fissures and stepped by cross joints, their crowns rough and rounded, standing out of a sea of cloud that fills the valleys between them,
# the forest showing through where it thins. Twisted Huangshan pines with flat, layered crowns cling to
# the pinnacles' ledges and shoulders, and on the front pinnacle the Welcoming Guest Pine reaches out its
# long arm over the path. Up a granite ridge out of the cloud climbs a stone stairway between railings,
# visitors on its steps, to a pavilion on its platform at the front pinnacle's foot. Round the edge the
# forested ground rises a little out of the cloud and is cut low at the rim.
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
CLOUD = 12.0                                                           # the cloud sea's middle height


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def nz(a, b, c):
    return noise.noise(Vector((a, b, c)))


def xy(s, d):
    """A point (or a direction) s to the right on the picture and d back from the camera, in plan."""
    return s * 0.848 + d * 0.53, -s * 0.53 + d * 0.848


# ------------------------------------------------------------------ materials
def streaked(mat, dark):
    """Rain and lichen streaks down a rock face: broad, irregular, darker runs."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    bsdf = n['Principled BSDF']
    stretch = n.new('ShaderNodeVectorMath')
    stretch.operation = 'MULTIPLY'
    stretch.inputs[1].default_value = (1.0 / (2.0 * S), 1.0 / (2.0 * S), 1.0 / (16.0 * S))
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


M['hsGranite'] = cavity(streaked(material('hsGranite', '#aaa497', 0.85, vary='#979184', vary_scale=1.0 / (4.0 * S), bump=0.7, bump_scale=1.0 / (0.4 * S)),
                                 '#9d978c'), 0.08, 0.5)
M['hsGranite2'] = cavity(streaked(material('hsGranite2', '#9f998c', 0.85, vary='#8d877b', vary_scale=1.0 / (4.0 * S), bump=0.7, bump_scale=1.0 / (0.4 * S)),
                                  '#9d978c'), 0.08, 0.5)
M['hsFloor'] = material('hsFloor', '#3e5a34', 0.9, vary='#344d2c', vary_scale=1.0 / (3.0 * S), bump=0.4, bump_scale=1.0 / (0.4 * S))
M['hsCutRock'] = cavity(material('hsCutRock', '#6f685e', 0.9, vary='#635c53', vary_scale=1.0 / (3.0 * S), bump=0.6, bump_scale=1.0 / (0.5 * S)), 0.05, 0.7)
M['hsCutRock2'] = cavity(material('hsCutRock2', '#7b7468', 0.9, vary='#6e675c', vary_scale=1.0 / (3.0 * S), bump=0.6, bump_scale=1.0 / (0.5 * S)), 0.05, 0.7)
M['hsCutSoil'] = material('hsCutSoil', '#5d4b39', 0.95, vary='#4f3f31', vary_scale=1.0 / (1.0 * S), bump=0.4, bump_scale=1.0 / (0.3 * S))
M['hsCloud'] = material('hsCloud', '#f4f6f8', 1.0, vary='#e3e8ee', vary_scale=1.0 / (12.0 * S), sss=0.15)
M['hsPine'] = material('hsPine', '#2f5532', 0.85, vary='#28492b', vary_scale=1.0 / (1.5 * S), bump=0.5, bump_scale=1.0 / (0.2 * S))
M['hsLeaf'] = material('hsLeaf', '#46693a', 0.85, vary='#3c5d33', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.3 * S))
M['hsTrunk'] = material('hsTrunk', '#5a4b3e', 0.9, vary='#4c3f34', vary_scale=1.0 / (0.5 * S))
M['hsStep'] = cavity(material('hsStep', '#c8c1b4', 0.85, vary='#b8b1a4', vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.1 * S)), 0.03, 0.7)
M['hsPost'] = material('hsPost', '#dcd7cd', 0.8)
M['hsWood'] = material('hsWood', '#4b3a2c', 0.75)
M['hsRoof'] = material('hsRoof', '#4d5357', 0.6, vary='#454a4e', vary_scale=1.0 / (0.5 * S))


# ------------------------------------------------------------------ the ground: the valleys under the cloud, rising a little to the rim; the ridge the stairway climbs
RIDGE = [(*xy(s, d), z) for s, d, z in ((-60.0, -38.0, 5.0), (-48.0, -40.0, 9.5), (-37.0, -39.0, 13.5), (-26.0, -36.5, 17.5), (-15.0, -33.5, 21.5),
                                        (-6.0, -31.0, 24.5))]


def floor(x, y):
    r = math.hypot(x, y)
    return 2.5 + 2.0 * smooth((r - 50.0) / 22.0) + 1.5 * nz(x * 0.05, y * 0.05, 1.0) + 0.6 * nz(x * 0.2, y * 0.2, 1.5)


def crest(x, y):
    """The ridge's crest nearest (x, y): how far off it, and its height there."""
    best = (1e9, 0.0)
    for (x0, y0, z0), (x1, y1, z1) in zip(RIDGE, RIDGE[1:]):
        dx, dy = x1 - x0, y1 - y0
        f = min(1.0, max(0.0, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)))
        dist = math.hypot(x - x0 - f * dx, y - y0 - f * dy)
        if dist < best[0]:
            best = (dist, z0 + f * (z1 - z0))
    return best


def ridge(x, y):
    """The granite ridge: a flat crest for the path, broadening under the pavilion's terrace at its top,
    its flanks falling steeply and craggily into the cloud."""
    dist, zc = crest(x, y)
    flat = 1.8 + 3.2 * smooth((10.0 - math.hypot(x - RIDGE[-1][0], y - RIDGE[-1][1])) / 5.0)
    crag = 2.2 * nz(x * 0.16, y * 0.16, 2.5) + 0.8 * nz(x * 0.5, y * 0.5, 2.7)
    return zc - 0.5 - 2.3 * max(0.0, dist - flat) + crag * smooth((dist - flat - 0.7) / 2.0)


def g(x, y):
    return max(floor(x, y), ridge(x, y))


KINDS = ['floor', 'rock', 'rock2', 'cutRock', 'cutRock2', 'cutSoil']
MATS = [M['hsFloor'], M['hsGranite'], M['hsGranite2'], M['hsCutRock'], M['hsCutRock2'], M['hsCutSoil']]


def pick(z, nzv, x, y):
    mx, my = x / S, y / S
    if z / S > floor(mx, my) + 0.6 or nzv < 0.7:
        return KINDS.index('rock2' if nz(mx * 0.08, my * 0.08, 2.0) > 0.1 else 'rock')
    return KINDS.index('floor')


def rim_side(z, x, y):
    """The tile's side: soil under the forest, then granite in uneven beds."""
    mx, my = x / S, y / S
    zm = z / S
    a = math.atan2(my, mx)
    c, s = math.cos(a), math.sin(a)
    if g(mx, my) - zm < 2.0 + 0.5 * nz(c * 6.0, s * 6.0, 6.0) and ridge(mx, my) < floor(mx, my):
        return KINDS.index('cutSoil')
    return KINDS.index('cutRock2' if math.floor((zm + 2.0 * nz(c * 3.0, s * 3.0, 6.5) + 1.0 * nz(c * 9.0, s * 9.0, 6.7)) / 3.5) % 2 else 'cutRock')


ground_tile(lambda x, y: g(x / S, y / S) * S, MATS, pick, rings=340, segs=1100, side=rim_side, side_rows=24)
K = Kit(PL)


# ------------------------------------------------------------------ the pinnacles: bundles of granite columns split by joints, rounded at the top
PINNACLES = [  # across, back, radius, height, lean across, lean back; the first is the front pinnacle with the Welcoming Guest Pine
    (10.0, -27.0, 7.0, 40.0, 0.0, 0.0), (42.0, -38.0, 6.0, 30.0, 1.5, -1.0), (60.0, -14.0, 6.5, 38.0, 2.0, 0.0), (-62.0, -8.0, 6.0, 34.0, -2.0, 0.0),
    (26.0, -8.0, 7.0, 46.0, 1.0, 0.0), (-28.0, -8.0, 7.5, 44.0, -1.0, 0.0), (0.0, 5.0, 8.0, 52.0, 0.0, 0.0), (-48.0, 18.0, 7.0, 50.0, -1.5, 0.5),
    (45.0, 20.0, 7.5, 54.0, 1.5, 0.5), (-20.0, 26.0, 9.0, 64.0, -1.0, 1.0), (18.0, 30.0, 9.0, 66.0, 1.0, 1.0), (0.0, 48.0, 10.0, 74.0, 0.0, 1.5),
    (-40.0, 45.0, 7.0, 56.0, -1.0, 1.0), (38.0, 48.0, 7.0, 58.0, 1.0, 1.0), (-55.0, 32.0, 5.5, 40.0, -1.5, 0.5), (54.0, 33.0, 5.5, 42.0, 1.5, 0.5),
    (-18.0, 58.0, 6.5, 52.0, -0.5, 1.0), (20.0, 60.0, 6.5, 50.0, 0.5, 1.0)]
COLUMNS = []


def polygon_r(poly, th):
    """How far out a star-shaped polygon of (angle, radius) corners reaches at angle th."""
    th %= 2 * math.pi
    for (a0, r0), (a1, r1) in zip(poly, poly[1:] + [(poly[0][0] + 2 * math.pi, poly[0][1])]):
        if a0 <= th < a1 or a0 <= th + 2 * math.pi < a1:
            ax, ay = r0 * math.cos(a0), r0 * math.sin(a0)
            ex, ey = r1 * math.cos(a1) - ax, r1 * math.sin(a1) - ay
            return (ax * ey - ay * ex) / (math.cos(th) * ey - math.sin(th) * ex)
    return poly[0][1]


class Column:
    """A block of granite: a faceted section turning a little as it rises and tapering, stepped in at its
    cross joints, cut by deep vertical fissures, its crown rough and rounded, tilted a little."""

    def __init__(self, x, y, R, H, lean):
        self.x, self.y, self.R, self.H = x, y, R, H
        self.z0 = g(x, y) - 3.0
        self.lx, self.ly = lean
        n = rng.randint(5, 7)
        start = rng.uniform(0.0, 2 * math.pi)
        self.poly = sorted(((start + 2 * math.pi * (i + rng.uniform(-0.25, 0.25)) / n) % (2 * math.pi), rng.uniform(0.72, 1.0)) for i in range(n))
        self.twist = rng.uniform(-0.35, 0.35)
        self.fissures = [(corner[0], rng.uniform(0.1, 0.2)) for corner in self.poly if rng.random() < 0.6]
        self.fissures += [(rng.uniform(0.0, 2 * math.pi), rng.uniform(0.08, 0.16)) for _ in range(rng.randint(1, 3))]
        self.cross = sorted(rng.uniform(self.z0 + 0.3 * H, self.z0 + 0.82 * H) for _ in range(rng.randint(2, 4)))
        self.tilt = (rng.uniform(-0.07, 0.07), rng.uniform(-0.07, 0.07))
        self.seed = rng.uniform(0.0, 50.0)

    def radius(self, th, z):
        R = self.R
        f = (z - self.z0) / self.H
        c, s = math.cos(th), math.sin(th)
        r = R * (0.85 * polygon_r(self.poly, th - self.twist * f) + 0.13) * (1.0 - 0.22 * f ** 1.5)
        for zs in self.cross:                                          # each cross joint steps the block in a little above it, with a notch
            r *= 1.0 - 0.05 * smooth((z - zs) / 0.6)
            r -= R * 0.07 * math.exp(-((z - zs) / 0.7) ** 2)
        crown = 0.86 + self.tilt[0] * c + self.tilt[1] * s + 0.03 * nz(c * 2.0 + self.seed, s * 2.0, 4.0)
        if f > crown:
            q = (f - crown) / (1.0 - crown)
            r *= math.sqrt(max(0.0, 1.0 - q * q))
        r *= 1.0 + 0.08 * nz(c * 1.5 + self.seed, s * 1.5, z * 0.05) + 0.04 * nz(c * 5.0 + self.seed, s * 5.0, z * 0.15)
        for fa, fd in self.fissures:
            dth = math.atan2(math.sin(th - self.twist * f - fa), math.cos(th - self.twist * f - fa))
            r -= R * fd * math.exp(-(dth / 0.06) ** 2)
        return max(0.0, r)

    def at(self, th, z, inset=0.3):
        """A point on the face at angle th and height z, a little in from it."""
        f = (z - self.z0) / self.H
        r = self.radius(th, z) - inset
        return self.x + self.lx * f * f + r * math.cos(th), self.y + self.ly * f * f + r * math.sin(th)

    def holds(self, x, y, z, margin):
        return self.z0 < z < self.z0 + self.H and math.hypot(x - self.x, y - self.y) < self.R + margin


def column(name, x, y, R, H, lean, mat):
    c = Column(x, y, R, H, lean)
    COLUMNS.append(c)
    NT = 96
    nzr = int(H / 0.9)
    bm = bmesh.new()
    rows = []
    for i in range(nzr):
        z = c.z0 + H * 0.995 * i / (nzr - 1)
        rows.append([bm.verts.new(PL.p(*c.at(2 * math.pi * k / NT, z, 0.0), z)) for k in range(NT)])
    for a, b in zip(rows, rows[1:]):
        for k in range(NT):
            bm.faces.new((a[k], a[(k + 1) % NT], b[(k + 1) % NT], b[k]))
    tip = bm.verts.new(PL.p(x + lean[0], y + lean[1], c.z0 + H))
    for k in range(NT):
        bm.faces.new((rows[-1][k], rows[-1][(k + 1) % NT], tip))
    finish(name, bm, mat, smooth_all=True)


AWAY = math.atan2(-5.1, 15.7)                                          # from the front pinnacle, away from the platform
for k, (s, d, R, H, ls, ld) in enumerate(PINNACLES):                   # each a massif: its main block, with smaller blocks packed round it
    mat = M['hsGranite' if k % 2 else 'hsGranite2']
    x, y = xy(s, d)
    lean = xy(ls, ld)
    column(f'pinnacle{k}', x, y, R, H, lean, mat)
    for j in range(rng.randint(2, 4)):
        a = AWAY + rng.uniform(-1.1, 1.1) if k == 0 else rng.uniform(0.0, 2 * math.pi)
        dd, Rj = R * rng.uniform(0.55, 0.85), R * rng.uniform(0.4, 0.65)
        jx, jy = x + dd * math.cos(a), y + dd * math.sin(a)
        if PL.r(jx, jy) + 1.3 * Rj < PL.reach - 1.5:
            column(f'pinnacle{k}_{j}', jx, jy, Rj, H * rng.uniform(0.5, 0.92), (lean[0] * 0.5, lean[1] * 0.5), mat)


def inside_column(x, y, z, margin):
    return any(c.holds(x, y, z, margin) for c in COLUMNS)


# ------------------------------------------------------------------ the stone stairway up the ridge, its railings, the pavilion on its platform
LENGTHS = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(RIDGE, RIDGE[1:])]


def along(dist):
    """The crest dist metres up the path from its foot, and the way it runs."""
    for (x0, y0, z0), (x1, y1, z1), L in zip(RIDGE, RIDGE[1:], LENGTHS):
        if dist <= L:
            f = dist / L
            return (x0 + f * (x1 - x0), y0 + f * (y1 - y0), z0 + f * (z1 - z0)), ((x1 - x0) / L, (y1 - y0) / L)
        dist -= L
    a, b = RIDGE[-2], RIDGE[-1]
    return b, ((b[0] - a[0]) / LENGTHS[-1], (b[1] - a[1]) / LENGTHS[-1])


TOTAL = sum(LENGTHS) - 4.5                                             # the path stops at the platform's edge
STAIR = []
step, last = 0.0, None
while step < TOTAL:
    (x, y, zc), (tx, ty) = along(step)
    top = math.floor(zc / 0.3) * 0.3
    if top != last and top > floor(x, y):                              # a step wherever the crest climbs another riser
        K.turned_box('step', x, y, 1.0, 2.6, top - 0.8, top, math.atan2(ty, tx))
        STAIR.append((x, y, top))
        last = top
    step += 0.2
RAIL_PTS = {-1.0: [], 1.0: []}
step = 2.0
while step < TOTAL:                                                    # the railings: stone posts, two stone rails
    (x, y, zc), (tx, ty) = along(step)
    if zc > floor(x, y) + 1.0:
        for side in (-1.0, 1.0):
            px, py = x - ty * side * 1.45, y + tx * side * 1.45
            K.turned_box('post', px, py, 0.3, 0.3, zc - 0.5, zc + 1.0, math.atan2(ty, tx))
            RAIL_PTS[side].append((px, py, zc))
    step += 2.5
for side, pts in RAIL_PTS.items():
    for h in (0.5, 0.95):
        tube(f'rail{side:+.0f}{h}', M['hsPost'], [PL.p(px, py, zc + h) for px, py, zc in pts], 0.09 * S)
PX, PY, PZ = RIDGE[-1]
K.turned_box('step', PX, PY, 8.0, 8.0, PZ - 3.5, PZ + 0.3, 0.0)        # the pavilion's platform, a stone terrace on the ridge's top
for u, v in ((-2.4, -2.4), (2.4, -2.4), (2.4, 2.4), (-2.4, 2.4)):     # and the pavilion: four dark posts under a pyramid roof of grey tiles
    cylinder(f'pavilionPost{u}{v}', M['hsWood'], 0.18 * S, 3.0 * S, PL.p(PX + u, PY + v, PZ + 0.3), segs=10)
K.east_roof('pavilionRoof', M['hsRoof'], PX, PY, PZ + 3.3, 6.4, 6.4, 0.0, 2.4, 0.6)
for k in range(9):                                                     # a stone balustrade round the platform's open sides
    t = -3.7 + 7.4 * k / 8
    for u, v in ((t, -3.7), (3.7, t), (t, 3.7)):
        K.turned_box('post', PX + u, PY + v, 0.3, 0.3, PZ + 0.3, PZ + 1.2, 0.0)
K.build({'step': M['hsStep'], 'post': M['hsPost']})


# ------------------------------------------------------------------ the pines: crooked trunks from the cracks, flat layered crowns; the Welcoming Guest Pine
PADS = []


def pine(name, x, y, z, a, size, arm=0.0):
    """A Huangshan pine growing out towards a: its trunk leaving the rock and turning up, branches
    spreading level from it, each ending in a flat pad of needles, the broadest at the top; with `arm`,
    one long bough reaching out sideways, turned by arm from a."""
    ox, oy = math.cos(a), math.sin(a)
    pts = [(x - 0.4 * ox, y - 0.4 * oy, z - 0.3), (x + 0.25 * size * ox, y + 0.25 * size * oy, z + 0.12 * size),
           (x + 0.42 * size * ox, y + 0.42 * size * oy, z + 0.42 * size), (x + 0.38 * size * ox, y + 0.38 * size * oy, z + 0.72 * size)]
    tube(name, M['hsTrunk'], [PL.p(*p) for p in pts], 0.055 * size * S)
    tx, ty, tz = pts[-1]
    PADS.append((PL.p(tx, ty, tz + 0.05 * size), 0.42 * size * S, 0.26))
    PADS.append((PL.p(tx + 0.15 * size * ox, ty + 0.15 * size * oy, tz - 0.02 * size), 0.3 * size * S, 0.26))
    for k in range(rng.randint(2, 4)):                                 # level branches lower down
        bx, by, bz = pts[2] if k % 2 else pts[3]
        bz -= rng.uniform(0.05, 0.22) * size
        b = a + rng.uniform(-1.3, 1.3)
        reach = rng.uniform(0.3, 0.5) * size
        ex, ey = bx + reach * math.cos(b), by + reach * math.sin(b)
        tube(f'{name}Bough{k}', M['hsTrunk'], [PL.p(bx, by, bz), PL.p(ex, ey, bz + 0.04 * size)], 0.025 * size * S)
        PADS.append((PL.p(ex, ey, bz + 0.07 * size), rng.uniform(0.2, 0.3) * size * S, 0.28))
    if arm:                                                            # the long bough reaching out
        b = a + arm
        bx, by, bz = pts[1]
        prev = (bx, by, bz)
        for k in range(1, 6):
            px, py = bx + 0.22 * k * size * math.cos(b) + 0.04 * k * size * ox, by + 0.22 * k * size * math.sin(b) + 0.04 * k * size * oy
            pz = bz + 0.03 * k * size
            tube(f'{name}Arm{k}', M['hsTrunk'], [PL.p(*prev), PL.p(px, py, pz)], (0.045 - 0.006 * k) * size * S)
            PADS.append((PL.p(px, py, pz + 0.06 * size), (0.24 - 0.015 * k) * size * S, 0.26))
            prev = (px, py, pz)


TOWARDS = math.atan2(-0.848, -0.53)                                    # facing the camera
for k, c in enumerate(COLUMNS[1:], 1):
    for j in range(rng.randint(1, 3) if c.R > 5.0 else rng.randint(0, 1)):
        th = TOWARDS + rng.uniform(-1.4, 1.4)
        z = c.z0 + c.H * (rng.uniform(0.45, 0.8) if j else rng.uniform(0.86, 0.93))
        x, y = c.at(th, z)
        if z > CLOUD + 6.0 and PL.r(x, y) < PL.reach - 10.0:
            pine(f'pine{k}_{j}', x, y, z, th, rng.uniform(6.0, 9.5))
GUEST = COLUMNS[0]                                                     # the front pinnacle: the Welcoming Guest Pine, reaching over the path
GA, GZ = TOWARDS - 0.75, PZ + 4.0
pine('guestPine', *GUEST.at(GA, GZ), GZ, GA, 11.0, arm=-0.75)
GZ2 = GUEST.z0 + 0.9 * GUEST.H
pine('guestPine2', *GUEST.at(TOWARDS + 0.5, GZ2), GZ2, TOWARDS + 0.5, 8.0)
for k, dist in enumerate((31.0, 38.0, 47.0, 55.0)):                    # and a few on the ridge's shoulders beside the path, above the cloud
    p, (tx, ty) = along(dist)
    side = 1.0 if k % 2 else -1.0
    px, py = p[0] - ty * side * 3.2, p[1] + tx * side * 3.2
    pine(f'ridgePine{k}', px, py, g(px, py), math.atan2(tx * side, -ty * side), rng.uniform(5.0, 7.0))
blob_cloud('pinePads', M['hsPine'], PADS, subdivisions=2)


# ------------------------------------------------------------------ the forest on the ground, and the sea of cloud in the valleys
BAND = PL.reach - 9.0                                                  # the cloud's bank stands here; in front of it, the forest round the rim
LEAVES = []
for _ in range(12000):
    if len(LEAVES) >= 800:
        break
    a, rr = rng.uniform(0.0, 2 * math.pi), rng.uniform(BAND - 2.0, PL.reach - 1.0)
    x, y = rr * math.cos(a), rr * math.sin(a)
    z = floor(x, y)
    r = rng.uniform(1.6, 2.6)
    if PL.r(x, y) + r > PL.reach - 0.8 or ridge(x, y) > z - 2.0:
        continue
    LEAVES.append((PL.p(x, y, z + 1.8 * r), r * S, 0.9))
    LEAVES.append((PL.p(x + 0.4 * r, y - 0.3 * r, z + 1.2 * r), 0.7 * r * S, 0.85))
blob_cloud('forest', M['hsLeaf'], LEAVES, subdivisions=2)
PUFFS = []
for _ in range(30000):                                                 # the cloud's deck, filling the valleys between the pinnacles
    if len(PUFFS) >= 420:
        break
    x, y = rng.uniform(-70.0, 70.0), rng.uniform(-70.0, 70.0)
    r = rng.uniform(4.0, 8.0)
    z = CLOUD + 2.0 * nz(x * 0.04, y * 0.04, 9.0) + rng.uniform(-1.0, 1.5)
    if PL.r(x, y) + r > BAND or inside_column(x, y, z, 0.3 * r):
        continue
    dist, zc = crest(x, y)
    if dist < 0.7 * r + 2.0 and zc > z - 3.0:                          # the path stays clear: the cloud laps at the ridge's flanks
        continue
    PUFFS.append((PL.p(x, y, z), r * S, rng.uniform(0.38, 0.55)))
for k in range(110):                                                   # and its bank: rounder puffs along its edge, resting on the ground
    a = 2 * math.pi * (k + rng.uniform(-0.3, 0.3)) / 110
    r = rng.uniform(4.0, 6.5)
    x, y = (BAND - r) * math.cos(a), (BAND - r) * math.sin(a)
    z = floor(x, y) + 0.5 * r
    if crest(x, y)[0] < r + 3.0 or inside_column(x, y, z, 0.3 * r):
        continue
    PUFFS.append((PL.p(x, y, z), r * S, rng.uniform(0.75, 0.95)))
blob_cloud('cloudSea', M['hsCloud'], PUFFS, subdivisions=3)


# ------------------------------------------------------------------ visitors on the stairway and at the pavilion
SPOTS = [STAIR[k] for k in range(len(STAIR) // 5, len(STAIR) - 3, max(1, len(STAIR) // 9))]
SPOTS += [(PX + u, PY + v, PZ + 0.3) for u, v in ((-1.2, -2.9), (1.4, -3.0), (2.9, 1.0))]
K.people(SPOTS, PL.people_scale(1.0), seed=3417)
render('huangshan')
