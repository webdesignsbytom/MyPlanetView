# Göbekli Tepe in the high-quality look (hq.py), laid out in metres (the enclosures drawn close together
# and the tell lower than it is): the world's oldest known temples dug out of their hill by Şanlıurfa,
# four round enclosures of dry-stone walls set with T-shaped limestone pillars, the two great pillars in
# the middle of each carved as figures, their arms, hands, belts and fox-pelt loincloths in relief,
# foxes, boars, snakes, cranes and the vulture stone's vulture and scorpion on the pillars round them,
# the benches along the walls, one middle pillar broken and its top lying by it; the later rectangular
# rooms with their small pillars, still being dug; the dig's cut faces in layers of fill, sandbags at
# their feet, the visitors' boardwalk round the rim on its posts, the steel arches of the great shelter
# and the back of its white roof (the front left off to see in); the unfinished pillar in the quarry,
# the wishing tree on the hilltop with its rags, the dry grass and limestone of the Germuş hills.
# Run: blender -b --factory-startup -P gobekli-tepe.py -- gobekli-tepe-1024.png 1024 gobekli-tepe.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import wood_material

setup(base=False)
rng = random.Random(9600)
S = 0.042
TURN = math.radians(-12.0)
BASE = 0.4                                            # the enclosures' floor over the turf, in metres
CUT = 2.4                                             # how steeply the dig's sides rise (metres up per metre out)

M['gtGrass'] = material('gobekliGrass', '#bba868', 0.9, vary='#a99656', vary_scale=9, bump=0.4, bump_scale=260)
M['gtSoil'] = material('gobekliSoil', '#a9865d', 0.9, vary='#9b7a52', vary_scale=12, bump=0.3, bump_scale=200)
M['gtStrata'] = layered('gobekliFill', ['#9a7754', '#b08f68', '#86684a', '#bc9d77', '#957451', '#a78763'], scale=22.0, distortion=0.7,
                        rough=0.9, bump=0.5, bump_scale=120, axis='Z', detail=2.0)
M['gtFloor'] = material('gobekliBedrock', '#b8a785', 0.85, vary='#ab9a79', vary_scale=14, bump=0.35, bump_scale=160)
M['gtOutcrop'] = material('germusLimestone', '#cbc2ab', 0.85, vary='#bdb39a', vary_scale=10, bump=0.6, bump_scale=120)
M['tStone'] = cavity(material('tPillar', '#c7b898', 0.75, vary='#baab8a', vary_scale=18, bump=0.4, bump_scale=220), 0.02, 0.45)
M['tRelief'] = material('tPillarRelief', '#e6dbc0', 0.7, vary='#ddd1b5', vary_scale=18, bump=0.3, bump_scale=220)
M['gtWall'] = cavity(masonry('gobekliWall', '#c4b391', '#6a5b45', scale=1 / (0.32 * S), rough=0.9, vary='#b09e7c'), 0.015, 0.6)
M['shSteel'] = material('shelterSteel', '#c3c7ca', 0.35, metallic=0.5)
M['membrane'] = material('shelterMembrane', '#f5f3ee', 0.55, vary='#ecebe6', vary_scale=4)
M['deck'] = wood_material('boardwalk', '#a27c55', '#7a5a3c')
M['railG'] = material('boardwalkRail', '#3b3d40', 0.45, metallic=0.4)
M['sandbag'] = material('sandbags', '#d6ccb4', 0.9, vary='#d3cab3', vary_scale=60, bump=0.4, bump_scale=300)
M['groove'] = material('quarryGroove', '#7d7260', 0.9)
M['footing'] = material('concreteFooting', '#b8b5ae', 0.8)
M['ragRed'] = material('ragRed', '#c23a33', 0.7)
M['ragBlue'] = material('ragBlue', '#3c69a8', 0.7)
M['tuft'] = material('dryTufts', '#ad9f5c', 0.9, vary='#a29453', vary_scale=40)
M['barrow'] = material('barrowGreen', '#3f7a4a', 0.5)
M['bucket'] = material('bucketBlack', '#2b2b2d', 0.6)


def P(x, y, z):
    return Vector((x * S, y * S, G + (BASE + z) * S))


def Z(z):
    return G + (BASE + z) * S


def xy(x, y):
    return (x * S, y * S)


def cube(bm, x, y, z, sx, sy, sz, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


def seg_box(bm, a, b, z0, z1, w):
    """A beam from (x, y) point a to b, w across, from z0 to z1."""
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    m = Matrix.Translation(P((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (z0 + z1) / 2)) @ Matrix.Rotation(ang, 4, 'Z')
    bmesh.ops.create_cube(bm, size=1.0, matrix=m @ Matrix.Diagonal((length * S, w * S, (z1 - z0) * S, 1)))


def beam(bm, a, b, t):
    """A square bar t thick from point a to point b, both (x, y, z) in metres."""
    va, vb = Vector(a), Vector(b)
    d = vb - va
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    m = Matrix.Translation(P(*((va + vb) / 2))) @ rot @ Matrix.Diagonal((t * S, t * S, d.length * S, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lattice(i, j):
    v = math.sin(i * 127.1 + j * 311.7) * 43758.5453
    return v - math.floor(v)


def vnoise(x, y):
    """Smooth value noise in -1..1."""
    i, j = math.floor(x), math.floor(y)
    fx, fy = x - i, y - j
    sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = lattice(i, j) + (lattice(i + 1, j) - lattice(i, j)) * sx
    b = lattice(i, j + 1) + (lattice(i + 1, j + 1) - lattice(i, j + 1)) * sx
    return 2.0 * (a + (b - a) * sy) - 1.0


def smin(a, b, k):
    """The lower of a and b, the corner between them rounded over about k."""
    m = min(a, b)
    return m - k * math.log(math.exp((m - a) / k) + math.exp((m - b) / k))


def rect_d(x, y, cx, cy, w, d):
    """How far outside a rounded rectangle (negative inside)."""
    qx, qy = abs(x - cx) - w + 2.0, abs(y - cy) - d + 2.0
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - 2.0


# ------------------------------------------------------------------ the hill and the dig in it
DX, DY = 5.0, -8.0                                    # Enclosure D
CX, CY = -13.0, 2.0                                   # Enclosure C
BX, BY = 0.0, 12.5                                    # Enclosure B
AX, AY = -17.0, -16.0                                 # Enclosure A
LX, LY, LF = 20.0, 2.0, 2.2                           # the later rectangular rooms, and their floor
DIGS = [(DX, DY, 11.0, 11.0, 0.0), (CX, CY, 11.5, 11.5, 0.0), (BX, BY, 7.5, 6.0, 0.4), (AX, AY, 6.5, 6.5, 0.7),
        (LX, LY, 6.0, 5.5, LF)]                       # (middle, half width and depth, floor)
WALK = [(20.0, -25.0), (27.0, -14.0), (29.0, -1.0), (27.0, 11.0), (18.0, 21.0), (4.0, 24.5), (-10.0, 23.5), (-20.0, 17.5), (-27.0, 7.0)]
QX, QY = 9.0, -28.5                                   # the quarry's unfinished pillar
WISH = (-28.0, -6.0)                                  # the wishing tree


def nat(x, y):
    """The hill's surface before the dig, metres over the enclosures' floor: rising to the tell's top at the back."""
    tell = 2.6 * smooth(1.0 - math.hypot(x + 8.0, y - 22.0) / 42.0)
    return 0.7 + 4.6 * smooth((y + 24.0) / 52.0) + tell + 0.45 * vnoise(x / 9.0, y / 9.0) + 0.2 * vnoise(x / 3.0 + 4.0, y / 3.0)


def dug(x, y):
    return min(f + CUT * max(0.0, rect_d(x, y, cx, cy, w, d)) for cx, cy, w, d, f in DIGS)


def surface(x, y):
    return smin(nat(x, y), dug(x, y) + 0.08 * vnoise(x / 2.5, y / 2.5), 0.5)


def ground(xu, yu):
    """The hill's height over the base's top (ground_tile brings it down to the base's top inside the rim)."""
    return S * (BASE + surface(xu / S, yu / S))


def walk_d(x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(WALK, WALK[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def pick(z, nz, x, y):
    xm, ym = x / S, y / S
    if math.hypot(x, y) > 1.42:
        return 0                                      # the steppe's grass at the rim, which wraps over the edge
    if nz < 0.6:
        return 2 if dug(xm, ym) < nat(xm, ym) + 1.5 else 4
    if dug(xm, ym) < nat(xm, ym) - 0.4:
        return 3
    if walk_d(xm, ym) < 2.4 or vnoise(xm / 7.0 + 3.0, ym / 7.0) > 0.72:
        return 1
    if vnoise(xm / 4.0, ym / 4.0 + 9.0) > 0.68:
        return 4
    return 0


land = ground_tile(ground, [M['gtGrass'], M['gtSoil'], M['gtStrata'], M['gtFloor'], M['gtOutcrop']], pick,
                  side_as={1: 0, 2: 0, 3: 0, 4: 0})    # the hill and the base one piece, the steppe's grass wrapping over the edge
_bm = bmesh.new()
_bm.from_mesh(land.data)
from mathutils.bvhtree import BVHTree  # noqa: E402
LAND = BVHTree.FromBMesh(_bm)
_bm.free()


def land_nat(x, y):
    """The finished ground's height at (x, y), as nat() gives it (lower by the rim, where the tile comes down)."""
    hit = LAND.ray_cast(Vector((x * S, y * S, 3.0)), Vector((0, 0, -1)), 5.0)
    return nat(x, y) if hit[0] is None else (hit[0].z - G) / S - BASE


BEFORE = set(bpy.data.objects)
STONE, RELIEF, WALL, SAND = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()


# ------------------------------------------------------------------ the T-pillars and their carving
def frame(x, y, z, a):
    """A pillar's own axes: u along its broad side towards its narrow front, v across it, w up."""
    ca, sa = math.cos(a), math.sin(a)
    return lambda u, v, w: P(x + u * ca - v * sa, y + u * sa + v * ca, z + w)


def prism_uw(bm, f, poly, v0, v1):
    """A solid from an outline in a pillar's (u, w) plane, from v0 to v1 across."""
    add_prism(bm, [bm.verts.new(f(u, v0, w)) for u, w in poly], [bm.verts.new(f(u, v1, w)) for u, w in poly])


def prism_vw(bm, f, poly, u0, u1):
    """A solid from an outline in the (v, w) plane, from u0 to u1 along: on a pillar's narrow face."""
    add_prism(bm, [bm.verts.new(f(u0, v, w)) for v, w in poly], [bm.verts.new(f(u1, v, w)) for v, w in poly])


def band(p0, p1, width):
    """A strip from p0 to p1, `width` across."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    k = width / 2 / math.hypot(dx, dy)
    return [(p0[0] - dy * k, p0[1] + dx * k), (p1[0] - dy * k, p1[1] + dx * k), (p1[0] + dy * k, p1[1] - dx * k), (p0[0] + dy * k, p0[1] - dx * k)]


FOX = [(0.50, 0.38), (0.40, 0.33), (0.30, 0.30), (0.28, 0.0), (0.22, 0.0), (0.20, 0.22), (-0.14, 0.22), (-0.16, 0.0), (-0.22, 0.0), (-0.26, 0.30),
       (-0.40, 0.24), (-0.58, 0.26), (-0.42, 0.34), (-0.24, 0.40), (0.20, 0.42), (0.30, 0.50), (0.34, 0.58), (0.38, 0.46), (0.44, 0.43)]
BOAR = [(0.50, 0.30), (0.46, 0.22), (0.38, 0.18), (0.30, 0.16), (0.30, 0.0), (0.22, 0.0), (0.18, 0.14), (-0.20, 0.14), (-0.22, 0.0), (-0.30, 0.0),
        (-0.38, 0.22), (-0.46, 0.30), (-0.42, 0.34), (-0.34, 0.42), (-0.10, 0.52), (0.08, 0.56), (0.24, 0.50), (0.30, 0.56), (0.34, 0.46), (0.44, 0.38)]
BULL = [(0.50, 0.36), (0.44, 0.28), (0.32, 0.26), (0.30, 0.0), (0.24, 0.0), (0.20, 0.20), (-0.20, 0.20), (-0.22, 0.0), (-0.28, 0.0), (-0.34, 0.30),
        (-0.46, 0.24), (-0.44, 0.30), (-0.32, 0.44), (0.18, 0.50), (0.30, 0.48), (0.30, 0.60), (0.36, 0.62), (0.34, 0.50), (0.44, 0.46)]
CRANE = [(0.34, 0.66), (0.24, 0.70), (0.20, 0.66), (0.14, 0.48), (0.16, 0.36), (0.06, 0.26), (0.04, 0.0), (0.01, 0.0), (0.01, 0.25), (-0.03, 0.25),
         (-0.03, 0.0), (-0.06, 0.0), (-0.06, 0.25), (-0.20, 0.28), (-0.30, 0.32), (-0.16, 0.42), (0.04, 0.44), (0.10, 0.50), (0.16, 0.66), (0.22, 0.74)]
VULTURE = [(-0.05, 0.58), (0.05, 0.58), (0.07, 0.50), (0.40, 0.56), (0.52, 0.48), (0.36, 0.44), (0.46, 0.38), (0.28, 0.36), (0.10, 0.34), (0.12, 0.10),
           (0.20, 0.0), (-0.20, 0.0), (-0.12, 0.10), (-0.10, 0.34), (-0.28, 0.36), (-0.46, 0.38), (-0.36, 0.44), (-0.52, 0.48), (-0.40, 0.56), (-0.07, 0.50)]
SCORPION = [(-0.14, 0.0), (-0.10, 0.06), (-0.05, 0.04), (-0.05, 0.10), (-0.07, 0.30), (-0.04, 0.42), (0.0, 0.50), (0.06, 0.54), (0.10, 0.50), (0.06, 0.48),
            (0.03, 0.42), (0.05, 0.30), (0.05, 0.10), (0.05, 0.04), (0.10, 0.06), (0.14, 0.0), (0.08, -0.04), (0.0, 0.0), (-0.08, -0.04)]
DISC = [(0.1 * math.cos(2 * math.pi * k / 10), 0.1 * math.sin(2 * math.pi * k / 10)) for k in range(10)]


def snake(length, waves=3.5, amp=0.1, width=0.07):
    """A snake going down a face: a wavy strip, its head at the top."""
    pts = [(amp * math.sin(waves * 2 * math.pi * k / 30), length * (1 - k / 30)) for k in range(31)]
    left = [(u - width / 2, w) for u, w in pts]
    right = [(u + width / 2, w) for u, w in reversed(pts)]
    head = [(pts[0][0] + 0.06, length + 0.02), (pts[0][0], length + 0.1), (pts[0][0] - 0.06, length + 0.02)]
    return right + head + left


SNAKE = snake(1.4)


class Pillar:
    """A T-shaped pillar: its shaft W wide under the head (a little less at the foot), T thick, its head
    overhanging the narrow front (+u, the face that looks into the enclosure) and a little the back."""
    def __init__(self, x, y, z, a, H, W, T, head=0.8):
        self.f, self.H, self.W, self.T, self.hs = frame(x, y, z, a), H, W, T, H - head
        prism_uw(STONE, self.f, [(-0.44 * W, -0.4), (0.44 * W, -0.4), (W / 2, self.hs), (-W / 2, self.hs)], -T / 2, T / 2)
        fo, bo = 0.32 * W, 0.12 * W
        prism_uw(STONE, self.f, [(-W / 2 - bo, self.hs), (W / 2 + fo, self.hs), (W / 2 + fo, H - 0.06), (W / 2 + fo - 0.08, H),
                                 (-W / 2 - bo + 0.05, H), (-W / 2 - bo, H - 0.05)], -T / 2 - 0.03, T / 2 + 0.03)

    def half(self, w):
        """Half the shaft's width at height w."""
        return self.W * (0.44 + 0.06 * (w + 0.4) / (self.hs + 0.4))

    def carve(self, side, poly, u0, w0, s=1.0, flip=False, d=0.07):
        """A low relief on a broad face (side -1 or 1): an outline in (u, w), scaled by s, mirrored when
        flip, moved to (u0, w0)."""
        m = -s if flip else s
        v0 = side * (self.T / 2 - 0.01)
        prism_uw(RELIEF, self.f, [(u0 + m * u, w0 + s * w) for u, w in poly], v0, v0 + side * (d + 0.01))

    def figure(self, pelt=True, neck=True):
        """The great middle pillars as figures: arms down the sides, the hands meeting on the front over a
        belt with a buckle, a fox pelt hanging from it; a pendant at the neck."""
        hs, d = self.hs, 0.07
        b = 0.42 * hs
        back, elbow, wrist = -self.half(hs - 0.3) + 0.13, (-self.half(b + 0.6) + 0.2, b + 0.55), (self.half(b + 0.32) - 0.02, b + 0.32)
        for side in (-1, 1):
            self.carve(side, band((back, hs - 0.15), elbow, 0.16), 0.0, 0.0)
            self.carve(side, band(elbow, wrist, 0.15), 0.0, 0.0, d=d + 0.006)
            for k in range(5):
                w = b + 0.2 + 0.045 * k
                uf = self.half(w)
                prism_vw(RELIEF, self.f, [(side * 0.03, w), (side * (self.T / 2 + 0.005), w), (side * (self.T / 2 + 0.005), w + 0.03),
                                          (side * 0.03, w + 0.03)], uf - 0.01, uf + d)
        hb = self.half(b + 0.07)
        prism_uw(RELIEF, self.f, [(-hb - d, b), (hb + d, b), (hb + d, b + 0.14), (-hb - d, b + 0.14)], -self.T / 2 - d, self.T / 2 + d)
        prism_vw(RELIEF, self.f, [(-0.07, b - 0.01), (0.07, b - 0.01), (0.07, b + 0.15), (-0.07, b + 0.15)], hb + d - 0.01, hb + d + 0.03)
        if pelt:
            lo = b - 0.85
            prism_vw(RELIEF, self.f, [(-0.1, b), (0.1, b), (0.13, b - 0.35), (0.06, b - 0.62), (0.0, lo), (-0.06, b - 0.62), (-0.13, b - 0.35)],
                     self.half(lo) - 0.01, self.half(b) + d)
        if neck:
            w = hs - 0.3
            prism_vw(RELIEF, self.f, [(v, w + dw) for v, dw in DISC], self.half(w) - 0.01, self.half(w) + d)
            prism_vw(RELIEF, self.f, [(-0.09, w + 0.13), (0.09, w + 0.13), (0.09, w + 0.16), (-0.09, w + 0.16)], self.half(w) - 0.01, self.half(w) + d)


def ring_wall(bm, cx, cy, r_in, thick, z0, top, sx=1.0, sy=1.0, a0=0.0, a1=2 * math.pi, steps=90, seed=0.0):
    """A dry-stone wall round an oval from angle a0 to a1, its top about `top` over z0, uneven."""
    n = max(2, round(steps * (a1 - a0) / (2 * math.pi)))
    rows = []
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n
        c, s_ = math.cos(a), math.sin(a)
        h = top + 0.35 * vnoise(2.5 * c + seed, 2.5 * s_ + seed)
        ri, ro = r_in, r_in + thick
        rows.append([bm.verts.new(P(cx + sx * ri * c, cy + sy * ri * s_, z0)), bm.verts.new(P(cx + sx * ro * c, cy + sy * ro * s_, z0)),
                     bm.verts.new(P(cx + sx * ro * c, cy + sy * ro * s_, z0 + h)), bm.verts.new(P(cx + sx * ri * c, cy + sy * ri * s_, z0 + h - 0.12))])
    for ra, rb in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((ra[i], ra[j], rb[j], rb[i]))
    if a1 - a0 < 2 * math.pi - 1e-6:
        bm.faces.new(rows[0])
        bm.faces.new(list(reversed(rows[-1])))


def ring_pillars(cx, cy, r, n, H, W, T, floor, sx=1.0, sy=1.0, phase=0.0, skip=()):
    """Pillars set radially round an oval, their fronts looking in; returns them by number."""
    out = {}
    for k in range(n):
        if k in skip:
            continue
        a = phase + 2 * math.pi * k / n
        h = H + 0.35 * vnoise(k * 1.7, cx)
        out[k] = Pillar(cx + sx * r * math.cos(a), cy + sy * r * math.sin(a), floor, math.atan2(sy * math.sin(a), sx * math.cos(a)) + math.pi, h, W, T)
    return out


# Enclosure D, the best kept: twelve pillars in its wall and a bench, the two great figures in the middle
ring_wall(WALL, DX, DY, 8.6, 1.3, -0.3, 2.4, seed=1.0)
ring_wall(WALL, DX, DY, 8.0, 0.65, -0.3, 0.85, seed=4.0)
pd = ring_pillars(DX, DY, 8.8, 12, 3.6, 1.15, 0.34, 0.0, phase=math.radians(15.0))
for k, (side, kind, u0, w0, s, flip) in {
        0: (1, FOX, -0.05, 1.3, 0.9, False), 1: (1, BOAR, 0.0, 1.0, 0.85, True), 2: (-1, SNAKE, 0.0, 0.6, 1.0, False),
        3: (-1, CRANE, 0.0, 1.0, 1.1, False), 5: (1, FOX, 0.0, 0.9, 0.85, True), 6: (-1, BOAR, 0.0, 1.2, 0.85, False),
        8: (1, SNAKE, 0.05, 0.5, 1.0, False), 9: (-1, FOX, 0.0, 1.1, 0.85, False), 10: (1, CRANE, 0.0, 0.9, 1.0, True), 11: (-1, BULL, 0.0, 1.0, 0.85, False)}.items():
    pd[k].carve(side, kind, u0, w0, s, flip)
VS = pd[4]                                            # the vulture stone
for side in (-1, 1):
    VS.carve(side, VULTURE, -0.05, 1.55, 1.0)
    VS.carve(side, DISC, 0.28, 2.32, 1.0)
    VS.carve(side, SCORPION, 0.0, 0.55, 1.3)
    VS.carve(side, CRANE, -0.3, 2.45, 0.55, flip=True)
for dx, h in ((-1.8, 6.0), (1.8, 5.9)):
    Pillar(DX + dx, DY, 0.0, 0.0, h, 1.6, 0.42, head=1.0).figure()

# Enclosure C: two walls one inside the other, its pillars in the inner one; one great pillar standing,
# the other broken off and its top lying by it
ring_wall(WALL, CX, CY, 6.9, 1.2, -0.3, 2.2, seed=7.0)
ring_wall(WALL, CX, CY, 9.6, 1.1, -0.3, 1.9, seed=9.0, a0=math.radians(-40.0), a1=math.radians(250.0))
pc = ring_pillars(CX, CY, 7.1, 10, 3.2, 1.05, 0.32, 0.0, phase=math.radians(5.0), skip=(7,))
for k, (side, kind, u0, w0, s, flip) in {0: (1, BOAR, 0.0, 1.0, 0.85, True), 2: (-1, FOX, 0.0, 1.0, 0.8, False), 4: (1, SNAKE, 0.0, 0.5, 0.9, False),
                                         5: (-1, BOAR, 0.0, 0.9, 0.8, False), 8: (-1, CRANE, 0.0, 0.8, 1.0, False), 9: (1, FOX, 0.0, 0.9, 0.8, True)}.items():
    pc[k].carve(side, kind, u0, w0, s, flip)
Pillar(CX - 1.4, CY, 0.0, 0.0, 5.0, 1.35, 0.38, head=0.9).figure(neck=False)
stump = frame(CX + 1.4, CY, 0.0, 0.0)
prism_uw(STONE, stump, [(-0.6, -0.4), (0.6, -0.4), (0.63, 1.9), (0.2, 2.25), (-0.15, 2.05), (-0.63, 2.15)], -0.19, 0.19)
cube(STONE, CX + 3.2, CY - 2.6, 0.22, 2.1, 0.75, 0.45, rot=0.5)        # the broken top, its head, on its side
cube(STONE, CX + 4.0, CY - 3.4, 0.4, 0.9, 1.1, 0.8, rot=0.5)
cube(STONE, CX + 2.0, CY - 3.6, 0.18, 1.2, 0.6, 0.36, rot=-0.3)
# a pillar with a beast carved in the round climbing down its front
BEAST_PIL = pc[3]
BEAST = []
for u, w, r, sq in ((0.12, 2.0, 0.17, 1.4), (0.14, 1.7, 0.2, 1.2), (0.16, 2.35, 0.14, 0.9), (0.2, 1.42, 0.09, 1.0), (0.2, 2.15, 0.08, 1.0)):
    q = BEAST_PIL.f(BEAST_PIL.half(w) + u, 0.0, w)
    BEAST.append((q.to_tuple(), r * S, sq))
blob_cloud('pillarBeast', M['tRelief'], BEAST, subdivisions=2)

# Enclosure B, smaller, an oval; two plainer middle pillars, a fox on one
ring_wall(WALL, BX, BY, 5.0, 1.1, 0.1, 2.0, sx=1.15, sy=0.9, seed=12.0)
pb = ring_pillars(BX, BY, 5.2, 7, 2.8, 0.95, 0.3, 0.4, sx=1.15, sy=0.9, phase=math.radians(-60.0))
pb[1].carve(1, SNAKE, 0.0, 0.4, 0.8)
pb[5].carve(-1, BOAR, 0.0, 0.8, 0.7)
for k, dx in enumerate((-1.0, 1.0)):
    pm = Pillar(BX + dx, BY, 0.4, 0.0, 3.5, 1.0, 0.32, head=0.75)
    pm.carve(1 - 2 * k, FOX, 0.0, 1.0, 0.9, flip=k == 1)

# Enclosure A, an oval nearly a rectangle; its two middle pillars, one netted with snakes, one with a
# bull, a fox and a crane
ring_wall(WALL, AX, AY, 4.0, 1.0, 0.4, 1.7, sx=1.25, sy=1.0, seed=15.0)
ring_pillars(AX, AY, 4.2, 6, 2.6, 0.9, 0.28, 0.7, sx=1.25, sy=1.0, phase=math.radians(30.0))
p1 = Pillar(AX - 0.9, AY, 0.7, 0.0, 3.3, 1.0, 0.32, head=0.75)
p2 = Pillar(AX + 0.9, AY, 0.7, 0.0, 3.2, 1.0, 0.32, head=0.75)
for side in (-1, 1):
    for du in (-0.28, 0.0, 0.28):
        p1.carve(side, snake(1.6, waves=2.5, amp=0.06, width=0.06), du, 0.3, 1.0)
    p2.carve(side, BULL, 0.0, 1.45, 0.75)
    p2.carve(side, FOX, 0.0, 0.85, 0.7, flip=True)
    p2.carve(side, CRANE, 0.0, 0.0, 0.85)

# the later rooms higher up: rectangular, their walls low, small pillars in them
for (ax, ay), (bx, by) in (((-4.5, -3.5), (4.5, -3.5)), ((-4.5, 3.5), (4.5, 3.5)), ((-4.5, -3.5), (-4.5, 3.5)), ((0.0, -3.5), (0.0, 3.5)),
                           ((4.5, -3.5), (4.5, 0.0)), ((0.0, 0.3), (4.5, 0.3))):
    seg_box(WALL, (LX + ax, LY + ay), (LX + bx, LY + by), LF - 0.3, LF + 1.1 + 0.2 * vnoise(ax, by), 0.7)
for x, y, a in ((-2.4, 0.0, 0.0), (2.4, -1.7, math.pi), (2.4, 1.9, math.pi)):
    Pillar(LX + x, LY + y, LF, a, 1.7, 0.5, 0.2, head=0.4)
finish('pillars', STONE, M['tStone'], smooth_sides=False)
finish('reliefs', RELIEF, M['tRelief'], smooth_sides=False)
finish('walls', WALL, M['gtWall'], smooth_sides=False)

# ------------------------------------------------------------------ sandbags along the feet of the cut faces
BAGS = []
for (x0, y0), (x1, y1), z in (((BX - 5.5, BY + 5.6), (BX + 5.0, BY + 5.6), 0.4), ((LX - 4.0, LY + 5.0), (LX + 5.0, LY + 5.0), LF),
                              ((CX - 11.0, CY - 6.0), (CX - 11.0, CY + 7.0), 0.0), ((AX - 5.5, AY - 6.0), (AX + 4.5, AY - 6.0), 0.7)):
    n = round(math.hypot(x1 - x0, y1 - y0) / 0.62)
    for row in range(2):
        for j in range(n - row):
            t = (j + 0.5 + 0.5 * row) / n
            BAGS.append((P(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z + 0.17 + 0.3 * row).to_tuple(), 0.34 * S, 0.5))
blob_cloud('sandbags', M['sandbag'], BAGS, subdivisions=2)

# ------------------------------------------------------------------ the visitors' boardwalk round the rim
DECK, RAIL = bmesh.new(), bmesh.new()
PATH = []
for (ax, ay), (bx, by) in zip(WALK, WALK[1:]):
    n = max(1, round(math.hypot(bx - ax, by - ay) / 0.9))
    PATH += [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n) for k in range(n)]
PATH.append(WALK[-1])
DZ = [nat(x, y) + 0.6 for x, y in PATH]
DZ = [sum(DZ[max(0, i - 3):i + 4]) / len(DZ[max(0, i - 3):i + 4]) for i in range(len(DZ))]
rows = []
for i, (x, y) in enumerate(PATH):
    ax, ay = PATH[max(0, i - 1)]
    bx, by = PATH[min(len(PATH) - 1, i + 1)]
    L = math.hypot(bx - ax, by - ay)
    nx, ny = -(by - ay) / L, (bx - ax) / L
    rows.append([DECK.verts.new(P(x + nx * 1.15, y + ny * 1.15, DZ[i])), DECK.verts.new(P(x - nx * 1.15, y - ny * 1.15, DZ[i])),
                 DECK.verts.new(P(x - nx * 1.15, y - ny * 1.15, DZ[i] - 0.18)), DECK.verts.new(P(x + nx * 1.15, y + ny * 1.15, DZ[i] - 0.18))])
    if i % 3 == 0:
        for s_ in (1, -1):
            px, py = x + s_ * nx * 0.9, y + s_ * ny * 0.9
            beam(RAIL, (px, py, surface(px, py) - 0.3), (px, py, DZ[i] - 0.18), 0.16)
    if i % 2 == 0:
        for s_ in (1, -1):
            px, py = x + s_ * nx * 1.08, y + s_ * ny * 1.08
            beam(RAIL, (px, py, DZ[i]), (px, py, DZ[i] + 1.05), 0.07)
for ra, rb in zip(rows, rows[1:]):
    for i in range(4):
        j = (i + 1) % 4
        DECK.faces.new((ra[i], ra[j], rb[j], rb[i]))
DECK.faces.new(rows[0])
DECK.faces.new(list(reversed(rows[-1])))
finish('boardwalk', DECK, M['deck'], smooth_sides=False)
finish('boardwalkPosts', RAIL, M['railG'], smooth_sides=False)
for s_ in (1, -1):
    for h in (1.05, 0.55):
        pts = []
        for i, (x, y) in enumerate(PATH):
            ax, ay = PATH[max(0, i - 1)]
            bx, by = PATH[min(len(PATH) - 1, i + 1)]
            L = math.hypot(bx - ax, by - ay)
            pts.append(P(x - s_ * (by - ay) / L * 1.08, y + s_ * (bx - ax) / L * 1.08, DZ[i] + h).to_tuple())
        tube(f'rail{s_}{h}', M['railG'], pts, 0.035 * S)

# ------------------------------------------------------------------ the great shelter: its arches, the back of its roof
ARCH_Y = (3.0, 15.0)
XL, XR = -26.0, 25.5
STEEL, ROOF, FOOT = bmesh.new(), bmesh.new(), bmesh.new()


def arch_z(x, y):
    """The arches' top chord over the ground: rising from a foot at each end to about 12 metres."""
    t = (x - XL) / (XR - XL)
    zl, zr = nat(XL, y), nat(XR, y)
    return zl + (zr - zl) * t + (12.5 - (zl + zr) / 2) * math.sin(math.pi * t) ** 0.8


for y in ARCH_Y:
    xs = [XL + (XR - XL) * k / 40 for k in range(41)]
    top = [(x, y, arch_z(x, y)) for x in xs]
    low = [(x, y, arch_z(x, y) - 1.0 * math.sin(math.pi * k / 40) ** 0.5) for k, x in enumerate(xs)]
    for k in range(40):
        beam(STEEL, top[k], top[k + 1], 0.32)
        beam(STEEL, low[k], low[k + 1], 0.24)
        beam(STEEL, top[k], low[k + 1], 0.12)
    for x in (XL, XR):
        cube(FOOT, x, y, nat(x, y) - 0.4, 1.6, 1.6, 1.2)
for x in (XL + 6.0, XR - 6.0):                        # the purlins between the arches
    beam(STEEL, (x, ARCH_Y[0], arch_z(x, ARCH_Y[0])), (x, ARCH_Y[1], arch_z(x, ARCH_Y[1])), 0.2)
finish('shelterSteel', STEEL, M['shSteel'], smooth_sides=False)
finish('shelterFootings', FOOT, M['footing'], smooth_sides=False)
NU, NV = 48, 12
grid = []
for i in range(NU + 1):
    t = 0.07 + 0.86 * i / NU
    x = XL + (XR - XL) * t
    col = []
    for j in range(NV + 1):
        y = ARCH_Y[0] + (ARCH_Y[1] + 2.0 - ARCH_Y[0]) * j / NV
        yb = min(y, ARCH_Y[1])
        sag = 0.8 * math.sin(math.pi * (yb - ARCH_Y[0]) / (ARCH_Y[1] - ARCH_Y[0]))
        col.append(ROOF.verts.new(P(x, y, arch_z(x, yb) + 0.3 - sag - 0.25 * (y - yb))))
    grid.append(col)
for i in range(NU):
    for j in range(NV):
        ROOF.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
roof = finish('shelterRoof', ROOF, M['membrane'], smooth_all=True)
roof.modifiers.new('thick', 'SOLIDIFY').thickness = 0.15 * S

# ------------------------------------------------------------------ the quarry's unfinished pillar, cut round in the bedrock
qz = nat(QX, QY)
slab('quarryBed', M['gtOutcrop'], [xy(QX + x, QY + y) for x, y in ((-5.2, -2.2), (-2.0, -2.8), (4.0, -2.5), (5.4, -0.6), (4.8, 2.2), (0.5, 2.8), (-4.6, 2.2),
                                                                      (-5.8, 0.2))], Z(qz - 1.0), Z(qz + 0.25))
T_OUT = [(-3.6, -0.75), (2.2, -0.75), (2.2, -1.2), (3.6, -1.2), (3.6, 1.2), (2.2, 1.2), (2.2, 0.75), (-3.6, 0.75)]
T_GROOVE = [(-3.95, -1.1), (1.85, -1.1), (1.85, -1.55), (3.95, -1.55), (3.95, 1.55), (1.85, 1.55), (1.85, 1.1), (-3.95, 1.1)]
slab('quarryGroove', M['groove'], [xy(QX + x, QY + y) for x, y in T_GROOVE], Z(qz), Z(qz + 0.27))
slab('quarryPillar', M['tStone'], [xy(QX + x, QY + y) for x, y in T_OUT], Z(qz), Z(qz + 0.31))

# ------------------------------------------------------------------ the wishing tree on the hilltop, a few others, the hill's stones and tufts
wz = nat(*WISH)
tree('wishingTree', *xy(*WISH), h=7.5 * S, r=3.6 * S, z=Z(wz - 0.2))
RAGS_R, RAGS_B, RAGS_W = [], [], []
for k in range(40):
    a, rr = rng.uniform(0, 2 * math.pi), rng.uniform(1.6, 3.2)
    q = P(WISH[0] + rr * math.cos(a), WISH[1] + rr * math.sin(a), wz + rng.uniform(3.2, 5.4))
    (RAGS_R, RAGS_B, RAGS_W)[k % 3].append((q.to_tuple(), 0.3 * S, 1.8))
blob_cloud('ragsRed', M['ragRed'], RAGS_R, subdivisions=1)
blob_cloud('ragsBlue', M['ragBlue'], RAGS_B, subdivisions=1)
blob_cloud('ragsWhite', M['white'], RAGS_W, subdivisions=1)
for k, (x, y, h) in enumerate(((31.0, -8.0, 4.0), (-30.0, 6.0, 3.8))):
    tree(f'pistachio{k}', *xy(x, y), h=h * S, r=2.2 * S, mat='leafDark', z=Z(land_nat(x, y) - 0.2))
STONES = [((p.x, p.y, p.z + 0.1 * S), rng.uniform(0.35, 0.9) * S, 0.55)
          for p in scatter_on(land, 2500, (-1.5, 1.5, -1.5, 1.5), lambda p, m: m == 4 and p.length < 1.46, seed=3)]
blob_cloud('limestones', M['gtOutcrop'], STONES, subdivisions=1)
TUFTS = [((p.x, p.y, p.z), rng.uniform(0.18, 0.32) * S, 0.6) for p in scatter_on(land, 3500, (-1.5, 1.5, -1.5, 1.5), lambda p, m: m == 0 and p.length < 1.47, seed=11)]
blob_cloud('tufts', M['tuft'], TUFTS, subdivisions=1)

# ------------------------------------------------------------------ the dig's tools in the rooms, the archaeologists, the visitors
TOOLS = bmesh.new()
cube(TOOLS, LX - 2.0, LY + 2.2, LF + 0.35, 1.3, 0.7, 0.35, rot=0.4)
finish('barrow', TOOLS, M['barrow'], smooth_sides=False)
for k, (x, y) in enumerate(((-3.4, 2.0), (-2.8, 2.6), (3.6, -2.4))):
    cylinder(f'bucket{k}', M['bucket'], 0.2 * S, 0.35 * S, P(LX + x, LY + y, LF), segs=12, r2=0.17 * S)
for k, (x, y, a, shirt) in enumerate(((-1.4, 1.4, 1.0, 'white'), (3.0, -1.0, 2.5, 'yellow'))):
    person(f'digger{k}', *xy(LX + x, LY + y), a, shirt, scale=1.2, z=Z(LF))
for k, i in enumerate((10, 24, 27, 44, 52, 64, 67, 84)):
    x, y = PATH[i]
    person(f'visitor{k}', *xy(x, y), rng.random() * 6, ('red', 'blue', 'green', 'denim', 'white', 'yellow')[k % 6], scale=1.2, z=Z(DZ[i]) + 0.0005)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
land.matrix_world = R @ land.matrix_world
render('gobekli-tepe')
