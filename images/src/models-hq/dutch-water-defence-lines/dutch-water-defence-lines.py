# The Dutch Water Defence Lines, the Netherlands, in the high-quality look (hq.py, parts.py, scenery.py), laid out in
# metres and kept low: a fort of the New Dutch Waterline as a museum model, after Fort bij Vechten and the tower forts
# of the line. A five-sided island in its wide wet moat, ringed by a grassed earth rampart with trees along its back,
# cut at the front for the gate: a brick gatehouse with its arch and a wooden bridge over the moat. In the middle of the
# parade ground stands the round brick tower fort, its gun ports in two tiers under a white cornice and its roof under
# earth and grass; the bomb-proof barracks lie under the rampart at the back left. Outside, the polder that would be
# flooded in war: green meadows cut by ditches, a thatched polder mill draining them, cows grazing, pollard willows, a
# lane to the bridge, woods behind. Visitors cross the bridge, walk the rampart and stand at the tower.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P dutch-water-defence-lines.py -- dutch-water-defence-lines-1024.png 1024 dutch-water-defence-lines.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import Quaternion

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.019, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(5959)
R = 36.0                                            # the fort island's apothem, metres
TOWER = (0.0, 4.0, 11.0)                            # the tower fort: its middle and radius
LEVEL_M = -0.45                                     # the water's surface, metres
BED = -1.6                                          # the moat's floor
MILL = (54.0, -36.0)
DITCHES = [((31.0, -31.0), (47.0, -47.0)), ((48.0, 4.0), (72.0, 8.0)), ((-36.0, -34.0), (-57.0, -46.0))]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def to_line(p0, p1, x, y):
    (ax, ay), (bx, by) = p0, p1
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-9)))
    return math.hypot(x - ax - t * dx, y - ay - t * dy)


def outline(th):
    """The island's edge, metres from the middle at the angle th: a pentagon with one face to the front, its corners
    drawn a little round."""
    k = (th + math.pi / 2 + math.pi / 5) % (2 * math.pi / 5) - math.pi / 5
    return R / math.cos(0.92 * k)


def edge(x, y):
    """Metres out from the island's edge (negative inside it), along the radius."""
    return math.hypot(x, y) - outline(math.atan2(y, x))


def fort_z(x, y):
    """The ground before the water, metres: the meadow's faint swell, the island 0.8 m above it, and the main rampart
    4.5 m high round its edge, flat on top, its grassed slopes gentle, cut through at the front for the gate."""
    e = edge(x, y)
    z = 0.08 * (math.sin(x / 9.0) * math.sin(y / 11.0)) + 0.8 * smooth((0.5 - e) / 1.0)
    bank = 4.5 * smooth((7.5 - abs(e + 9.0)) / 4.5)
    cut = 1.0 - (1.0 - smooth((abs(x) - 3.5) / 1.5)) * smooth((-y - 18.0) / 3.0)
    return z + bank * cut


class Water:
    """The moat round the island and the polder's ditches: their banks dropping to a muddy floor under level water,
    kept clear of trees and grass, the water laid at the end."""
    order = 1

    def __init__(self, land_):
        self.bed = land_.mat(material('dwBed', '#5a5040', 0.9, vary='#4c4436', vary_scale=30.0))
        self.water = material('dwWater', '#4a7a78', 0.1, vary='#548684', vary_scale=7.0, bump=0.04, bump_scale=40.0, coat=0.5)

    def wet(self, x, y):
        """How far towards the moat's floor and a ditch's floor the ground here drops, each 0 to 1."""
        e = edge(x, y)
        moat = min(smooth((e + 1.5) / 3.0), smooth((17.0 - e) / 2.5))
        ditch = max(smooth((2.0 - to_line(a, b, x, y)) / 0.8) for a, b in DITCHES)
        return moat, ditch

    def shape(self, x, y, z):
        moat, ditch = self.wet(x / S, y / S)
        zm = z / S
        return min(zm + (BED - zm) * moat, zm + (-1.0 - zm) * ditch) * S

    def pick(self, z, nzv, x, y):
        if z / S < LEVEL_M + 0.05 and math.hypot(x, y) < PLINTH_R - 0.05:
            return self.bed
        return None

    def clear(self, x, y, r):
        e = edge(x / S, y / S)
        rm = r / S
        return (e < -1.5 - rm or e > 18.5 + rm) and all(to_line(a, b, x / S, y / S) > 2.6 + rm for a, b in DITCHES)

    def dress(self):
        """The water: the moat's ring level from under the island's bank to under the outer one, and each ditch's water
        round-ended like its banks, a hair lower where it meets the moat."""
        bm = bmesh.new()
        ns = 400
        rings = []
        for out in (-0.3, 16.5):
            rings.append([bm.verts.new(PL.p((outline(2 * math.pi * j / ns) + out) * math.cos(2 * math.pi * j / ns),
                                             (outline(2 * math.pi * j / ns) + out) * math.sin(2 * math.pi * j / ns), LEVEL_M)) for j in range(ns)])
        for j in range(ns):
            bm.faces.new((rings[0][j], rings[1][j], rings[1][(j + 1) % ns], rings[0][(j + 1) % ns]))
        for (ax, ay), (bx, by) in DITCHES:
            L = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / L, (by - ay) / L
            z = LEVEL_M - 0.03
            head = math.atan2(uy, ux)
            turns = [math.pi * k / 10 for k in range(11)]
            ring = [(bx + 1.7 * math.cos(head - math.pi / 2 + t), by + 1.7 * math.sin(head - math.pi / 2 + t)) for t in turns]
            ring += [(ax + 1.7 * math.cos(head + math.pi / 2 + t), ay + 1.7 * math.sin(head + math.pi / 2 + t)) for t in turns]
            bm.faces.new([bm.verts.new(PL.p(px, py, z)) for px, py in ring])
        finish('water', bm, self.water)


land = Land(base=lambda x, y: fort_z(x / S, y / S) * S, grass=('#6ea040', '#78aa46'))
land.add(Water(land))
land.build()
K = Kit(PL)


def gz(x, y, r=0.0):
    """The ground's height in metres under (x, y) metres, the lowest under a footprint of radius r metres."""
    return land.ground(x * S, y * S, r * S) / S


def keep(x, y, r):
    land.occupy(x * S, y * S, r * S)


# ------------------------------------------------------------------ materials
BRICK = cavity(material('dwBrick', '#8c5c42', 0.9, vary='#80533b', vary_scale=120, bump=0.4, bump_scale=900), 0.02, 0.5)
STONE = material('dwStone', '#e6e1d4', 0.7, vary='#dcd6c8', vary_scale=60)
SLOT = material('dwSlot', '#2a2622', 0.8)
TURF = material('dwTurf', '#6ea040', 0.92, vary='#78aa46', vary_scale=5.0, bump=0.15, bump_scale=320.0)
TIMBER = cavity(material('dwTimber', '#6f5a44', 0.85, vary='#63503c', vary_scale=60, bump=0.3, bump_scale=400), 0.02, 0.5)
PAVING = material('dwPaving', '#9a8a78', 0.9, vary='#8e7f6e', vary_scale=200, bump=0.3, bump_scale=900)
THATCH = cavity(material('dwThatch', '#6e6352', 0.95, vary='#625847', vary_scale=200, bump=0.8, bump_scale=900), 0.02, 0.5)
CAP = material('dwCap', '#3d4a3a', 0.7, vary='#36423a', vary_scale=80)
SAIL = material('dwSail', '#e4ddcd', 0.7)
COWS = [material('dwCowBlack', '#2b2927', 0.8), material('dwCowBrown', '#6b4c35', 0.8, vary='#604430', vary_scale=200)]
WILLOW = material('dwWillow', '#8fa86a', 0.85, vary='#839c60', vary_scale=40, bump=0.4, bump_scale=120)
WILLOW_BARK = material('dwWillowBark', '#5e5446', 0.85)
BODIES = {}
SHAPES = {}


def part(mat):
    return SHAPES.setdefault(mat, bmesh.new())


def beam(bm, p0, p1, t):
    """A square beam t metres thick from p0 to p1 (metres), into the bmesh bm."""
    a, b = PL.p(*p0), PL.p(*p1)
    d = b - a
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((a + b) / 2) @ rot @ Matrix.Diagonal(Vector((t * S, t * S, d.length, 1.0))))


# ------------------------------------------------------------------ the tower fort in the parade ground
TX, TY, TR = TOWER
tz = gz(TX, TY, TR)
lathe('tower', BRICK, [(TR * S, 0.0), (TR * S, (11.0 - tz) * S)], PL.p(TX, TY, tz - 0.4), segs=72)
lathe('towerCornice', STONE, [((TR + 0.35) * S, 0.0), ((TR + 0.35) * S, 0.6 * S)], PL.p(TX, TY, 10.2), segs=72)
lathe('towerPlinth', STONE, [((TR + 0.25) * S, 0.0), ((TR + 0.25) * S, (1.4 - tz) * S)], PL.p(TX, TY, tz - 0.3), segs=72)
lathe('towerRoof', TURF, [(r * S, h * S) for r, h in ((TR + 0.1, 0.0), (TR - 0.6, 0.8), (TR - 3.0, 1.8), (TR - 7.0, 2.4), (0.0, 2.6))],
      PL.p(TX, TY, 10.75), segs=72, smooth=True)
for j in range(20):
    a = 2 * math.pi * (j + 0.5) / 20
    for z0, z1 in ((3.8, 5.3), (7.0, 8.4)):
        K.turned_box('slot', TX + TR * math.cos(a), TY + TR * math.sin(a), 0.5, 0.85, z0, z1, a)
K.turned_box('stone', TX, TY - TR, 0.4, 3.4, tz, 4.8, -math.pi / 2)
K.turned_box('slot', TX, TY - TR, 0.6, 2.4, tz, 4.2, -math.pi / 2)
for vx, vy in ((-3.0, 5.0), (4.0, 7.0), (2.0, 1.5)):
    K.box('brick', TX + vx - 0.5, TY + vy - 0.5, TX + vx + 0.5, TY + vy + 0.5, 12.0, 14.2)
    K.box('stone', TX + vx - 0.65, TY + vy - 0.65, TX + vx + 0.65, TY + vy + 0.65, 14.2, 14.45)
keep(TX, TY, TR + 1.0)

# ------------------------------------------------------------------ the gatehouse at the front, the bridge over the moat, the lane
GY = -(R + 0.5)                                     # the gatehouse's front
K.box('brick', -6.0, GY, 6.0, GY + 5.0, -0.8, 6.5)
K.box('stone', -6.3, GY - 0.25, 6.3, GY + 5.25, 6.2, 6.75)
K.box('stone', -2.4, GY - 0.12, 2.4, GY + 0.5, -0.2, 5.1)
K.box('slot', -1.6, GY - 0.22, 1.6, GY + 5.2, 0.85, 4.4)
for gx in (-4.2, 4.2):
    K.box('slot', gx - 0.5, GY - 0.12, gx + 0.5, GY + 0.5, 2.6, 4.0)
keep(0.0, GY + 2.5, 7.0)
BRIDGE = bmesh.new()
y_out = -(R + 17.5)
K.box('timber', -1.8, y_out, 1.8, GY - 0.05, 0.75, 1.0)
for k in range(8):
    y = GY - 0.3 - (GY - 0.3 - y_out) * k / 7
    for x in (-1.65, 1.65):
        beam(BRIDGE, (x, y, 1.0), (x, y, 2.0), 0.14)
        if 0 < k < 7 and x > 0:
            beam(BRIDGE, (-1.4, y, BED), (-1.4, y, 0.8), 0.25)
            beam(BRIDGE, (1.4, y, BED), (1.4, y, 0.8), 0.25)
for x in (-1.65, 1.65):
    beam(BRIDGE, (x, GY - 0.3, 1.95), (x, y_out, 1.95), 0.1)
    beam(BRIDGE, (x, GY - 0.3, 1.45), (x, y_out, 1.45), 0.07)
finish('bridge', BRIDGE, TIMBER)
for k in range(6):
    keep(0.0, GY - 3.0 * k, 2.5)
LANE_END = -(PL.reach - 1.0)
K.box('paving', -1.9, LANE_END, 1.9, y_out + 0.2, -0.4, 0.14)
for k in range(10):
    keep(0.0, y_out + (LANE_END - y_out) * k / 9, 2.4)

# ------------------------------------------------------------------ the bomb-proof barracks under the rampart at the back left
PHI = math.radians(126.0)
NX, NY = math.cos(PHI), math.sin(PHI)
BXC, BYC = (R - 17.0) * NX, (R - 17.0) * NY
BA = PHI + math.pi / 2
K.turned_box('brick', BXC, BYC, 30.0, 6.0, 0.4, 4.4, BA)
K.turned_box('stone', BXC - 3.15 * NX, BYC - 3.15 * NY, 30.4, 0.3, 4.1, 4.6, BA)
K.turned_box('turf', BXC + NX, BYC + NY, 30.0, 8.5, 4.4, 5.25, BA)
for k in range(11):
    u = -13.5 + 27.0 * k / 10
    cx, cy = BXC - 3.05 * NX + u * math.cos(BA), BYC - 3.05 * NY + u * math.sin(BA)
    K.turned_box('slot', cx, cy, 1.2, 0.3, 0.9, 3.4 if k % 2 else 2.6, BA)
keep(BXC, BYC, 16.0)


# ------------------------------------------------------------------ the polder mill
def windmill(X, Y):
    """A Dutch polder mill: its brick foot and door, the octagonal thatched body tapering up, the cap stretched
    front to back, four lattice sails facing the front, and the tail pole down to its winding wheel."""
    z0 = gz(X, Y, 4.6)
    lathe('millFoot', BRICK, [(4.6 * S, 0.0), (4.6 * S, 2.6 * S)], PL.p(X, Y, z0 - 0.4), segs=8)
    lathe('millBody', THATCH, [(r * S, h * S) for r, h in ((4.3, 0.0), (4.0, 3.0), (3.5, 6.5), (2.9, 9.5), (2.6, 11.2))], PL.p(X, Y, z0 + 2.2), segs=8)
    zt = z0 + 13.4
    lathe('millCap', CAP, [(r * S, h * S) for r, h in ((2.9, 0.0), (2.9, 0.7), (2.5, 1.7), (1.5, 2.5), (0.0, 2.8))], PL.p(X, Y, zt), segs=16, smooth=True,
          sx=0.85, sy=1.25)
    K.box('slot', X - 0.7, Y - 4.75, X + 0.7, Y - 4.4, z0, z0 + 2.2)
    hub = (X, Y - 3.7, zt + 1.0)
    bm = bmesh.new()
    beam(bm, (X, Y + 1.0, zt + 1.2), hub, 0.6)
    for j in range(4):
        phi = math.radians(22.0 + 90.0 * j)
        dx, dz, sx, sz = math.cos(phi), math.sin(phi), -math.sin(phi), math.cos(phi)

        def at(r, s):
            return hub[0] + r * dx + s * sx, hub[1] - 0.2, hub[2] + r * dz + s * sz
        beam(bm, at(0.0, 0.0), at(11.0, 0.0), 0.32)
        beam(bm, at(2.4, 0.25), at(11.0, 0.25), 0.12)
        beam(bm, at(2.4, 2.0), at(11.0, 2.0), 0.12)
        for i in range(9):
            r = 2.4 + 8.6 * i / 8
            beam(bm, at(r, 0.0), at(r, 2.0), 0.1)
    finish('millSails', bm, SAIL)
    tail = bmesh.new()
    beam(tail, (X, Y + 2.6, zt + 0.6), (X, Y + 9.5, z0 + 1.2), 0.3)
    beam(tail, (X - 1.2, Y + 2.2, zt - 0.6), (X, Y + 7.0, z0 + 4.4), 0.18)
    beam(tail, (X + 1.2, Y + 2.2, zt - 0.6), (X, Y + 7.0, z0 + 4.4), 0.18)
    finish('millTail', tail, TIMBER)
    tube('millWheel', TIMBER, [PL.p(X + 1.1 * math.cos(2 * math.pi * k / 12), Y + 9.7, z0 + 1.3 + 1.1 * math.sin(2 * math.pi * k / 12)) for k in range(13)],
         0.06 * S)


windmill(*MILL)
keep(MILL[0], MILL[1] + 2.0, 8.0)


# ------------------------------------------------------------------ cows in the polder, pollard willows along the left ditch
def cow(x0, y0, a, graze, mat):
    """A cow drawn 1.5 times its size: the deep body, the head down to graze or up, short legs."""
    s = 1.5
    z0 = gz(x0, y0)
    ca, sa = math.cos(a), math.sin(a)

    def b(u, v, w, r, size=(1.0, 1.0, 1.0), pitch=0.0):
        BODIES.setdefault(mat, []).append((PL.p(x0 + s * (u * ca - v * sa), y0 + s * (u * sa + v * ca), z0 + w * s), r * s * S, size,
                                           Quaternion((0.0, 0.0, 1.0), a) @ Quaternion((0.0, 1.0, 0.0), pitch)))
    b(0.0, 0.0, 1.05, 0.48, (1.6, 0.85, 0.9))
    b(0.95, 0.0, 1.15 - 0.6 * graze, 0.24, (1.5, 0.8, 0.85), 0.2 + 0.8 * graze)
    for u in (0.55, -0.55):
        for v in (-0.22, 0.22):
            b(u, v, 0.4, 0.12, (1.0, 1.0, 3.2))
    b(-0.85, 0.0, 0.8, 0.05, (1.0, 1.0, 4.0))


HERD = []
while len(HERD) < 15:
    x, y = (rng.uniform(36.0, 70.0), rng.uniform(-40.0, 24.0)) if len(HERD) < 8 else (rng.uniform(-34.0, 28.0), rng.uniform(-76.0, -56.0))
    if PL.r(x, y) < PL.reach - 5.0 and land.clear(x * S, y * S, 2.5 * S) and all(math.hypot(x - hx, y - hy) > 4.5 for hx, hy in HERD):
        HERD.append((x, y))
        keep(x, y, 2.6)
for k, (x, y) in enumerate(HERD):
    cow(x, y, rng.uniform(0.0, 2 * math.pi), 1.0 if k % 3 else 0.0, COWS[k % 2])
BLOBS = []
(ax, ay), (bx, by) = DITCHES[2]
for k in range(7):
    t = 0.08 + 0.84 * k / 6
    x, y = ax + (bx - ax) * t + 2.9, ay + (by - ay) * t - 2.0
    z = gz(x, y, 0.6)
    h = rng.uniform(2.6, 3.2)
    tube(f'willowTrunk{k}', WILLOW_BARK, [PL.p(x, y, z - 0.3), PL.p(x, y, z + h)], 0.32 * S)
    for j in range(5):
        a = 2 * math.pi * j / 5 + rng.uniform(-0.3, 0.3)
        BLOBS.append((PL.p(x + 0.8 * math.cos(a), y + 0.8 * math.sin(a), z + h + 0.6 + rng.uniform(-0.2, 0.3)), rng.uniform(1.0, 1.3) * S, 0.8))
    BLOBS.append((PL.p(x, y, z + h + 1.2), 1.3 * S, 0.8))
    keep(x, y, 2.4)
blob_cloud('willows', WILLOW, BLOBS, subdivisions=2)

# ------------------------------------------------------------------ the woods behind, trees on the rampart's back, grass in the meadows


def behind(x, y):
    X, Y = x / S, y / S
    return min((edge(X, Y) - 21.0) / 12.0, (Y + 8.0) / 20.0)


def rampart_back(x, y):
    X, Y = x / S, y / S
    return min((3.0 - abs(edge(X, Y) + 9.0)) / 3.0, (Y - 10.0) / 12.0)


wood(land, behind, kind='broadleaf', size=0.08, cap=90, seed=31)
wood(land, (-1.2, -0.62, 0.2), kind='broadleaf', size=0.07, cap=12, seed=32)
wood(land, rampart_back, kind='broadleaf', size=0.05, cap=40, seed=33, gaps=0.1, edge=0.15)
grass_drifts(land, lambda x, y: (edge(x / S, y / S) - 19.0) / 10.0, size=0.024, cap=160, seed=34)

# ------------------------------------------------------------------ visitors
SPOTS = [(-0.6, GY - 4.0, 1.0), (0.7, GY - 8.5, 1.0), (-0.4, GY - 12.5, 1.0), (1.0, y_out - 3.0, 0.14), (-1.0, y_out - 6.0, 0.14),
         (-1.4, GY + 6.0, gz(-1.4, GY + 6.0)), (1.6, GY + 8.0, gz(1.6, GY + 8.0)), (TX - 1.6, TY - TR - 2.2, tz), (TX + 1.2, TY - TR - 3.0, tz),
         (TX + 4.0, TY - TR - 5.5, gz(TX + 4.0, TY - TR - 5.5)), (MILL[0] - 3.0, MILL[1] - 6.5, gz(MILL[0] - 3.0, MILL[1] - 6.5))]
for k in range(5):
    th = math.radians(-148.0 + 9.0 * k)
    rr = outline(th) - 9.0
    x, y = rr * math.cos(th), rr * math.sin(th)
    SPOTS.append((x, y, gz(x, y)))
K.people(SPOTS, PL.people_scale(1.5), seed=5959)

K.build({'brick': BRICK, 'stone': STONE, 'slot': SLOT, 'turf': TURF, 'timber': TIMBER, 'paving': PAVING})
for mat_, els in BODIES.items():
    mb = bpy.data.metaballs.new(f'{mat_.name}Body')
    mb.resolution = mb.render_resolution = 0.0012
    for c, r, size, q in els:
        el = mb.elements.new(type='ELLIPSOID')
        el.co = c
        el.radius = 1.6 * r
        el.size_x, el.size_y, el.size_z = size
        el.rotation = q
    mb.materials.append(mat_)
    bpy.context.collection.objects.link(bpy.data.objects.new(f'{mat_.name}Body', mb))
for mat_, bm_ in SHAPES.items():
    finish(f'{mat_.name}Shape', bm_, mat_, smooth_all=True)

R_TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # the gate and its bridge to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('dutch-water-defence-lines')
