# The Salar de Uyuni in the high-quality look (hq.py, parts.py), laid out in metres: a piece of the salt flat
# with Isla Incahuasi drawn far smaller and lower than it is. The white salt crust cracked into hexagons,
# each with its raised ridge of salt, some cells a shade greyer or browner than the rest, crossed by the
# 4x4s' tyre tracks; a sheet of rainwater over the crust, mirroring the sky's clouds and what stands in it,
# the ridges just breaking its surface; the low hump of Incahuasi, its dark rock crusted pale with fossil
# coral, its trail, its boulders and its giant columnar cacti, ribbed, some branching into arms; the rows of
# salt cones raked up by the salt workers; two 4x4s with their roof racks loaded under tarpaulins; visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P salar-de-uyuni.py -- salar-de-uyuni-1024.png 1024 salar-de-uyuni.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
PL = Plan(0.05)
S = PL.S
rng = random.Random(1123956)

SP = 2.6                          # the salt cells' spacing
RH, RW = 0.2, 0.34                # their ridges' height and half-width
IX, IY, RX, RY, IH = 4.0, 10.0, 14.0, 10.0, 5.2    # Incahuasi: its middle, its half-length and half-width, its height
MX, MY, MR = -11.0, -8.0, 8.5     # the sheet of water: its middle and its radius
CONES = (11.5, -15.5)             # the salt cones' rows

M['suSalt'] = material('suSalt', '#eeece6', 0.8, vary='#e6e3dc', vary_scale=40, bump=0.3, bump_scale=900)
M['suRidge'] = material('suRidge', '#fbfaf6', 0.75, vary='#f2f0ea', vary_scale=60, bump=0.5, bump_scale=900)
M['suTint'] = material('suTint', '#e2ddd1', 0.8, vary='#dbd5c8', vary_scale=40, bump=0.3, bump_scale=900)
M['suWet'] = material('suWet', '#c3ccd1', 0.35, vary='#ccd4d8', vary_scale=30, bump=0.2, bump_scale=900)
M['suTrack'] = material('suTrack', '#d2cdc2', 0.85, vary='#c9c4b8', vary_scale=60, bump=0.3, bump_scale=900)
M['suRock'] = material('suRock', '#7a6a5c', 0.9, vary='#665849', vary_scale=40, bump=1.0, bump_scale=260)
M['suCoral'] = material('suCoral', '#c4b9a6', 0.9, vary='#b3a894', vary_scale=18, bump=0.9, bump_scale=220)
M['suSoil'] = material('suSoil', '#a8987e', 0.95, vary='#9a8a71', vary_scale=20, bump=0.6, bump_scale=300)
M['suPath'] = material('suPath', '#c9bea8', 0.95, vary='#beb39c', vary_scale=20, bump=0.4, bump_scale=300)
M['suSide1'] = material('suSide1', '#e4e0d8', 0.9, vary='#d9d5cc', vary_scale=20, bump=0.4, bump_scale=300)
M['suSide2'] = material('suSide2', '#a59c8e', 0.95, vary='#988f82', vary_scale=20, bump=0.4, bump_scale=300)
M['suCactus'] = cavity(material('suCactus', '#6d8752', 0.75, vary='#7b955c', vary_scale=30, bump=0.4, bump_scale=200), 0.02, 0.5)
M['suSpines'] = material('suSpines', '#d8cfae', 0.9)
M['suConeSalt'] = cavity(material('suConeSalt', '#e6e2d8', 0.9, vary='#d6d1c5', vary_scale=60, bump=1.0, bump_scale=400), 0.03, 0.55)
M['suWhiteCar'] = material('suWhiteCar', '#eceeee', 0.3, coat=0.5)
M['suSilverCar'] = material('suSilverCar', '#a9aeb2', 0.3, metallic=0.5, coat=0.5)
M['suGlass'] = material('suGlass', '#2b3640', 0.1, coat=0.8)
M['suTyre'] = material('suTyre', '#33312e', 0.85)
M['suRack'] = material('suRack', '#4a4a48', 0.5, metallic=0.6)
M['suTarpBlue'] = material('suTarpBlue', '#2f63a3', 0.7)
M['suTarpYellow'] = material('suTarpYellow', '#e2b93a', 0.7)
M['suLamp'] = material('suLamp', '#f2efe2', 0.2)


def mirror_material(name):
    """The rainwater: a still mirror of the sky, its clouds blotted white across it."""
    mat = material(name, '#8fb8dc', 0.03, metallic=0.65, coat=1.0)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    coord = n.new('ShaderNodeTexCoord')
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 3.5
    tex.inputs['Detail'].default_value = 5.0
    l.new(coord.outputs['Object'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.5, lin('#7fb0dc')
    els[1].position, els[1].color = 0.68, lin('#eef3f7')
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    return mat


M['suMirror'] = mirror_material('suMirror')

# ------------------------------------------------------------------ the salt cells
CELLS = {}
for j in range(-16, 17):
    for i in range(-16, 17):
        CELLS[(i, j)] = ((i + 0.5 * (j % 2)) * SP + rng.uniform(-0.27, 0.27) * SP, j * SP * 0.866 + rng.uniform(-0.27, 0.27) * SP, rng.random())


def cell(x, y):
    """The nearest cell's shade (0 to 1) and how far the point is from that cell's edge."""
    j0 = round(y / (SP * 0.866))
    near = []
    for j in (j0 - 1, j0, j0 + 1):
        i0 = round(x / SP - 0.5 * (j % 2))
        for i in (i0 - 1, i0, i0 + 1):
            cx, cy, shade = CELLS.get((i, j), (1e6, 1e6, 0.5))
            near.append(((x - cx) ** 2 + (y - cy) ** 2, cx, cy, shade))
    near.sort()
    (d1, x1, y1, shade), (d2, x2, y2, _) = near[0], near[1]
    return shade, (d2 - d1) / (2 * math.hypot(x2 - x1, y2 - y1))


def mirror_r(t):
    return MR * (1 + 0.15 * math.sin(2 * t + 0.3) + 0.08 * math.sin(3 * t + 1.1) + 0.05 * math.sin(5 * t))


def wet(x, y):
    """1 under the sheet of water, 0 away from it."""
    r = math.hypot(x - MX, y - MY)
    return 1.0 - sst(-1.2, 1.2, r - mirror_r(math.atan2(y - MY, x - MX)))


def island(x, y):
    """Incahuasi's height over the salt."""
    t = math.atan2(y - IY, x - IX)
    rho = math.hypot((x - IX) / RX, (y - IY) / RY) * (1 + 0.12 * math.sin(3 * t + 0.8) + 0.07 * math.sin(5 * t + 2.0))
    if rho >= 1.0:
        return 0.0
    knobs = 0.9 * noise.noise(Vector((x * 0.22, y * 0.22, 0.4))) + 0.4 * noise.noise(Vector((x * 0.6, y * 0.6, 3.1)))
    return IH * (1 - rho * rho) ** 1.3 * (1 + 0.35 * knobs) + 0.5 * sst(1.0, 0.75, rho) * knobs


def segment_d(x, y, a, b):
    """Distance from (x, y) to the segment a-b."""
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(x - ax - t * dx, y - ay - t * dy)


def line_d(x, y, pts):
    return min(segment_d(x, y, a, b) for a, b in zip(pts, pts[1:]))


CAR1 = (-8.5, -6.0, math.radians(205))
CAR2 = (12.0, -6.5, math.radians(150))
TRACKS = [[(-29.0, 4.0), (-22.0, 1.0), (-15.0, -2.5), (-8.5, -6.0)], [(27.0, 10.0), (20.0, 2.0), (12.0, -6.5)],
          [(12.0, -6.5), (3.0, -12.0), (-1.0, -20.0), (-3.0, -29.0)], [(-22.0, 1.0), (-14.0, 3.5), (-5.0, 2.0), (3.0, -2.0), (12.0, -6.5)]]
TRAIL = [(IX - 6.0, IY - 9.5), (IX - 4.0, IY - 6.5), (IX - 1.0, IY - 5.0), (IX + 1.0, IY - 2.0), (IX - 1.5, IY + 0.5), (IX + 0.5, IY + 3.0)]


def track(x, y):
    """How far a point is from the nearest tyre's rut (the tracks run in pairs 1.6 m apart)."""
    return min(abs(line_d(x, y, pts) - 0.8) for pts in TRACKS)


def height(x, y):
    hi = island(x, y)
    shade, e = cell(x, y)
    w = wet(x, y)
    edge = sst(PL.reach - 0.4, PL.reach - 1.4, math.hypot(x, y))                # the ridges die away at the rim, so its edge stays clean
    ridge = RH * max(0.0, 1.0 - e / RW) ** 1.5 * (1.0 - 0.65 * w) * (1.0 - 0.6 * sst(0.5, 0.15, track(x, y))) * edge
    return max(hi, ridge + 0.03 * (shade - 0.5) - 0.05 * w)


def pick(z, nz, x, y):
    mx, my = x / S, y / S
    hi = island(mx, my)
    if hi > 0.15:
        if line_d(mx, my, TRAIL) < 0.8:
            return 8
        if noise.noise(Vector((mx * 1.1, my * 1.1, 7.0))) + 0.4 * noise.noise(Vector((mx * 3.0, my * 3.0, 2.0))) > 0.22:
            return 6
        return 5 if nz < 0.86 else 7
    if wet(mx, my) > 0.5:
        return 3
    if track(mx, my) < 0.17:
        return 4
    shade, e = cell(mx, my)
    if e < RW * 0.55:
        return 1
    return 2 if shade < 0.2 else 0


def side(z, x, y):
    return 9 if z > -0.3 * S or int(z / S / 0.9) % 2 else 10


ground_tile(lambda x, y: height(x / S, y / S) * S, [M['suSalt'], M['suRidge'], M['suTint'], M['suWet'], M['suTrack'], M['suRock'], M['suCoral'], M['suSoil'],
                                                    M['suPath'], M['suSide1'], M['suSide2']], pick, rings=340, segs=1200, side=side, side_rows=10)
K = Kit(PL)

# ------------------------------------------------------------------ the sheet of rainwater
bm = bmesh.new()
ring = [bm.verts.new(PL.p(MX + mirror_r(2 * math.pi * k / 120) * math.cos(2 * math.pi * k / 120),
                          MY + mirror_r(2 * math.pi * k / 120) * math.sin(2 * math.pi * k / 120), 0.035)) for k in range(120)]
bm.faces.new(ring)
bmesh.ops.triangulate(bm, faces=bm.faces[:])
finish('suWater', bm, M['suMirror'], smooth_sides=False)


# ------------------------------------------------------------------ the giant cacti on Incahuasi
def ribbed(bm, p0, p1, r, ribs=9, rows=6, cap=True):
    """A ribbed column from p0 to p1 (metres), r thick, its top rounded."""
    p0, p1 = Vector(p0), Vector(p1)
    ax = (p1 - p0).normalized()
    u = ax.orthogonal().normalized()
    v = ax.cross(u)
    n = ribs * 2
    rings = []
    for i in range(rows + 1):
        f = i / rows
        c = p0 + (p1 - p0) * f
        rings.append([bm.verts.new(PL.p(*(c + (u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) * r * (1.0 - 0.14 * (k % 2)))))
                      for k in range(n)])
    if cap:
        for i, (lift, shrink) in enumerate(((0.35, 0.8), (0.6, 0.45))):
            c = p1 + ax * r * lift
            rings.append([bm.verts.new(PL.p(*(c + (u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) * r * shrink * (1.0 - 0.14 * (k % 2)))))
                          for k in range(n)])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(rings[-1])
    return p1 + ax * r * 0.6


CACTUS = bmesh.new()
TOPS = []
placed = 0
while placed < 46:
    x, y = IX + rng.uniform(-RX, RX), IY + rng.uniform(-RY, RY)
    hi = island(x, y)
    if hi < 1.0 or line_d(x, y, TRAIL) < 1.6:
        continue
    h, r = rng.uniform(2.5, 7.5), rng.uniform(0.27, 0.4)
    z = hi - 0.2
    TOPS.append(ribbed(CACTUS, (x, y, z), (x + rng.uniform(-0.2, 0.2), y + rng.uniform(-0.2, 0.2), z + h), r))
    for k in range(rng.randint(0, 4) if h > 4.5 else 0):
        a = rng.uniform(0, 2 * math.pi)
        za = z + h * rng.uniform(0.35, 0.65)
        out = rng.uniform(0.6, 1.0)
        ex, ey = x + out * math.cos(a), y + out * math.sin(a)
        ribbed(CACTUS, (x, y, za), (ex, ey, za + 0.25), r * 0.75, rows=2, cap=False)
        TOPS.append(ribbed(CACTUS, (ex, ey, za + 0.1), (ex, ey, za + rng.uniform(1.2, 2.6)), r * 0.75, rows=4))
    placed += 1
finish('suCacti', CACTUS, M['suCactus'], smooth_sides=True)
blob_cloud('suCactusTops', M['suSpines'], [(PL.p(*p), 0.16 * S, 0.6) for p in TOPS], subdivisions=1)

ROCKS = []
for k in range(18):
    a, e = rng.uniform(0, 2 * math.pi), rng.uniform(0.55, 1.0)
    x, y = IX + RX * e * math.cos(a), IY + RY * e * math.sin(a)
    r = rng.uniform(0.4, 1.1)
    ROCKS.append((PL.p(x, y, island(x, y) + r * 0.1), r * S, 0.5))
blob_cloud('suBoulders', M['suRock'], ROCKS, subdivisions=2)

# ------------------------------------------------------------------ the salt cones
CONE = bmesh.new()
ANGLES16 = [2 * math.pi * q / 16 for q in range(16)]
ca, sa = math.cos(0.35), math.sin(0.35)
for row in range(4):
    for k in range(7):
        u, v = (k - 3.0) * 2.3 + rng.uniform(-0.2, 0.2), (row - 1.5) * 2.5 + rng.uniform(-0.2, 0.2)
        cx, cy = CONES[0] + ca * u - sa * v, CONES[1] + sa * u + ca * v
        r, h = rng.uniform(0.75, 0.9), rng.uniform(1.2, 1.55)
        rings = []
        for i in range(6):
            rr = r * (1 - i / 6) ** 0.85
            rings.append([CONE.verts.new(PL.p(cx + rr * (1 + 0.07 * math.sin(3 * a_ + row + k)) * math.cos(a_), cy + rr * (1 + 0.07 * math.sin(3 * a_ + row + k)) * math.sin(a_),
                                              h * i / 6 - 0.05)) for a_ in ANGLES16])
        apex = CONE.verts.new(PL.p(cx, cy, h + 0.02))
        for a_ring, b_ring in zip(rings, rings[1:]):
            for q in range(16):
                CONE.faces.new((a_ring[q], a_ring[(q + 1) % 16], b_ring[(q + 1) % 16], b_ring[q]))
        for q in range(16):
            CONE.faces.new((rings[-1][q], rings[-1][(q + 1) % 16], apex))
finish('suSaltCones', CONE, M['suConeSalt'], smooth_sides=True)


# ------------------------------------------------------------------ the 4x4s
def land_cruiser(name, x, y, a, paint, tarp):
    """A 4x4: its body and cab, the windows round it, its wheels, bumpers and lamps, and the roof rack
    loaded with bags under a tarpaulin."""
    c, s_ = math.cos(a), math.sin(a)

    def at(u, v):
        return x + c * u - s_ * v, y + s_ * u + c * v

    K.turned_box(paint, x, y, 4.9, 1.9, 0.42, 1.3, a)
    K.turned_box(paint, *at(-0.45, 0.0), 3.3, 1.78, 1.3, 1.98, a)
    K.turned_box('bumper', *at(2.5, 0.0), 0.18, 1.9, 0.38, 0.62, a)
    K.turned_box('bumper', *at(-2.5, 0.0), 0.18, 1.9, 0.38, 0.62, a)
    for sv in (-1, 1):
        nx, ny = -s_ * sv, c * sv
        for u in (-1.5, -0.45, 0.6):
            K.opening('glass', *at(u, sv * 0.89), 1.42, 0.86, 0.46, nx, ny, 'rect', 0.06)
        K.opening('lamp', *at(2.45, sv * 0.62), 0.92, 0.32, 0.18, c, s_, 'rect', 0.1)
        for u in (-1.55, 1.5):
            wx, wy = at(u, sv * 0.82)
            cylinder(f'{name}Wheel{u}{sv}', M['suTyre'], 0.4 * S, 0.3 * S, (0, 0, 0), segs=20,
                     matrix=Matrix.Translation(PL.p(wx, wy, 0.4)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Translation((0, 0, -0.15 * S)))
    K.opening('glass', *at(1.18, 0.0), 1.42, 1.6, 0.5, c, s_, 'rect', 0.06)
    K.opening('glass', *at(-2.08, 0.0), 1.42, 1.5, 0.45, -c, -s_, 'rect', 0.06)
    K.turned_box('rack', *at(-0.45, 0.0), 3.1, 1.7, 1.98, 2.06, a)
    K.turned_box(tarp, *at(-0.55, 0.0), 2.6, 1.45, 2.06, 2.5, a)
    K.blob(tarp, *at(-0.55, 0.0), 2.4, 0.75, 0.45)


land_cruiser('suCar1', *CAR1, 'white', 'tarpBlue')
land_cruiser('suCar2', *CAR2, 'silver', 'tarpYellow')

# ------------------------------------------------------------------ visitors
spots = [(-5.0, -8.5, 0.0), (-6.5, -10.5, 0.0), (-9.5, -10.0, 0.0), (-12.5, -6.0, 0.0), (-14.0, -10.0, 0.0), (9.0, -9.0, 0.0), (8.5, -10.0, 0.0),
         (14.5, -4.0, 0.0), (16.5, -8.0, 0.0)]
for x, y in TRAIL[1:5]:
    spots.append((x + 0.4, y, island(x + 0.4, y)))
K.people(spots, PL.people_scale(), seed=1123956)
K.build({'white': M['suWhiteCar'], 'silver': M['suSilverCar'], 'bumper': M['suRack'], 'glass': M['suGlass'], 'lamp': M['suLamp'], 'rack': M['suRack'],
         'tarpBlue': M['suTarpBlue'], 'tarpYellow': M['suTarpYellow']})
render('salar-de-uyuni')
