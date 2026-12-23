# El Vizcaíno Whale Sanctuary, Baja California Sur, Mexico, in the high-quality look (hq.py, parts.py, scenery.py),
# laid out in metres and kept low: Laguna San Ignacio in the calving season as a museum model. Grey whales fill the
# shallow green-blue lagoon: a mother surfaces beside a panga of visitors with her calf at her side, her heart-shaped
# blow hanging over her; another whale spy-hops, head straight up out of the water, and a third dives with its flukes
# raised. A second panga waits off the mangroves. On the desert shore behind, the whale-watching camp: palapas of palm
# thatch on their posts, dome tents, pangas drawn up on the beach; mangroves fringe the water at the left and the
# desert behind is scrub and tall cardón cacti on pale dunes.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P el-vizcaino-whale-sanctuary.py -- el-vizcaino-whale-sanctuary-1024.png 1024 el-vizcaino-whale-sanctuary.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery as sc
import hq
from mathutils import Quaternion

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.05, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(2068)
LEVEL = -0.02                                       # the lagoon's surface, tile units above G
ZW = LEVEL / S                                      # the same in metres
WATER_COLOUR = '#3d8e95'


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def shore(x):
    """The waterline's y at x, metres: the lagoon's bay bites into the desert, the land curving forward at both sides."""
    return 7.0 + 3.0 * math.sin(x / 8.0 + 0.6) + 9.0 * smooth((abs(x) - 15.0) / 11.0)


def dunes(x, y):
    """The desert behind, metres: low pale dunes, down to the turf at the rim."""
    d = math.hypot(x, y)
    return (1.1 + 0.5 * math.sin(x / 6.0) * math.sin(y / 4.5 + 1.0)) * smooth((PL.reach - 3.0 - d) / 7.0)


class Lagoon:
    """The lagoon: its floor shelving from the beach, level water over it to the base's edge in a flat matte cut, the
    beach's sand along the waterline."""
    order = 1

    def __init__(self, land_):
        self.i_side = land_.mat(material('vzWaterSide', sc._shade(WATER_COLOUR, 0.85), 0.75))
        self.i_bed = land_.mat(material('vzBed', '#8a8468', 0.9, vary='#7e785e', vary_scale=30.0))
        self.i_sand = land_.mat(material('vzBeach', '#e0d2ae', 0.92, vary='#d6c6a0', vary_scale=40.0, bump=0.25, bump_scale=420.0))

    def shape(self, x, y, z):
        X, Y = x / S, y / S
        t = Y - shore(X)
        if t > 8.0:
            return z
        if t < 0.0:
            return (ZW - 0.25 - 1.2 * smooth(-t / 10.0)) * S
        return (ZW + 0.12 + (z / S - ZW - 0.12) * smooth((t - 1.0) / 7.0)) * S

    def pick(self, z, nzv, x, y):
        t = y / S - shore(x / S)
        rim = math.hypot(x, y) > sc.RIM_IN                 # at the rim only the water's or the desert's own colour
        if z < LEVEL + (0.004 if rim else 0.002):
            return self.i_side if rim else self.i_bed
        if t < 3.5 and not rim:
            return self.i_sand
        return None

    def clear(self, x, y, r):
        return y / S - shore(x / S) > 2.5 + r / S

    def dress(self):
        """The water, level from under the beach to the base's edge, and its section there down to the wood."""
        r_edge, nr, ns = PLINTH_R - 0.005, 220, 720
        bottom = -hq.TURF + 0.002
        mat = material('vzWater', WATER_COLOUR, 0.1, vary=sc._shade(WATER_COLOUR, 1.12), vary_scale=7.0, bump=0.04, bump_scale=40.0, coat=0.5)
        cut = sc._water_cut('vzWaterCut', WATER_COLOUR, LEVEL, bottom)
        V, F, idx, vid = [], [], [], {}

        def vert(i, j):
            key = (i, j % ns) if i else (0, 0)
            if key not in vid:
                r, a = r_edge * i / nr, 2 * math.pi * key[1] / ns
                vid[key] = len(V)
                V.append((r * math.cos(a), r * math.sin(a), G + LEVEL))
            return vid[key]
        edge = []
        for i in range(nr):
            r = r_edge * (i + 0.5) / nr
            for j in range(ns):
                a = 2 * math.pi * (j + 0.5) / ns
                if (r * math.sin(a)) / S - shore((r * math.cos(a)) / S) > 1.2:
                    continue
                F.append((vert(0, 0), vert(1, j), vert(1, j + 1)) if i == 0 else (vert(i, j), vert(i + 1, j), vert(i + 1, j + 1), vert(i, j + 1)))
                idx.append(0)
                if i == nr - 1:
                    edge.append(j)
        for j in edge:
            a0, a1 = 2 * math.pi * j / ns, 2 * math.pi * (j + 1) / ns
            b0 = len(V)
            V += [(r_edge * math.cos(a0), r_edge * math.sin(a0), G + bottom), (r_edge * math.cos(a1), r_edge * math.sin(a1), G + bottom)]
            F.append((vert(nr, j), b0, b0 + 1, vert(nr, j + 1)))
            idx.append(1)
        sc._mesh('lagoon', V, F, [mat, cut], idx, smooth=False)


land = Land(base=lambda x, y: dunes(x / S, y / S) * S, grass=('#cdbb8c', '#c4b183'), earth='#b59e72')
land.add(Lagoon(land))
land.build()
K = Kit(PL)


def gz(x, y, r=0.0):
    return land.ground(x * S, y * S, r * S) / S


# ------------------------------------------------------------------ materials
WHALE = material('vzWhale', '#5f6668', 0.55, vary='#585f61', vary_scale=200, bump=0.3, bump_scale=600, coat=0.3)
BLOW = material('vzBlow', '#f3f6f6', 0.9)
BLOW.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.45
HULL = material('vzHull', '#ebe9e3', 0.4, coat=0.3)
BAND = material('vzHullBand', '#3d74a0', 0.4, coat=0.3)
MOTOR = material('vzMotor', '#2a2c2f', 0.5)
THATCH = cavity(material('vzThatch', '#c2a56a', 0.95, vary='#b3955e', vary_scale=200, bump=0.8, bump_scale=900), 0.02, 0.5)
POST = material('vzPost', '#7a6248', 0.85, vary='#6e573f', vary_scale=60)
TENTS = [material('vzTentGreen', '#5f8a5a', 0.7), material('vzTentSand', '#d8c48e', 0.7), material('vzTentBlue', '#4f78a0', 0.7)]
CACTUS = material('vzCardon', '#6f8a5a', 0.75, vary='#66804f', vary_scale=120, bump=0.3, bump_scale=400)
BODIES = {}


def ball(mat, x, y, z, r, size=(1.0, 1.0, 1.0), yaw=0.0, pitch=0.0):
    BODIES.setdefault(mat, []).append((PL.p(x, y, z), r * S, size, Quaternion((0.0, 0.0, 1.0), yaw) @ Quaternion((0.0, 1.0, 0.0), pitch)))


def local(x0, y0, a, u, v):
    return x0 + u * math.cos(a) - v * math.sin(a), y0 + u * math.sin(a) + v * math.cos(a)


# ------------------------------------------------------------------ the grey whales
PROFILE = [(-0.42, 0.3), (-0.32, 0.5), (-0.2, 0.72), (-0.07, 0.9), (0.06, 1.0), (0.18, 0.95), (0.3, 0.8), (0.41, 0.58)]


def whale(x0, y0, a, length, top, rise=0.0):
    """A grey whale `length` long lying along the surface: its back `top` metres above the water at the middle,
    falling away towards the tail; the head (`rise` lifts it) narrow and arched; the knuckles along the tail stock;
    the rest of it under the water."""
    rm = 0.11 * length
    for u, k in PROFILE:
        r = rm * k
        lift = rise * smooth((u - 0.1) / 0.3)
        zc = ZW + top - r - 0.9 * abs(u) ** 1.6 * length * 0.25 + lift
        size = (1.25, 0.9, 0.75) if u > 0.35 else (1.2, 1.0, 0.85)
        ball(WHALE, *local(x0, y0, a, u * length, 0.0), zc, r, size, a)
    for k in range(5):
        u = -0.12 - 0.06 * k
        ball(WHALE, *local(x0, y0, a, u * length, 0.0), ZW + top - 0.225 * abs(u) ** 1.6 * length - 0.05, 0.18 * rm, (1.0, 1.0, 0.7), a)


def spyhop(x0, y0, a, length, out):
    """A grey whale spy-hopping: its head held straight up `out` metres out of the water, the narrow rostrum at the top,
    the throat grooves' bulge below, the flippers just at the surface."""
    rm = 0.11 * length
    for k in range(7):
        z = ZW + out - 0.6 - 1.2 * k
        r = rm * min(1.0, 0.45 + 0.13 * k)
        ball(WHALE, x0, y0, z, r, (0.9, 0.75, 1.3), a)
    for v in (-1.0, 1.0):
        ball(WHALE, *local(x0, y0, a, 0.3, v * 1.6), ZW + 0.1, 0.5, (0.5, 1.8, 0.25), a + 0.4 * v)


def flukes(x0, y0, a, span):
    """A grey whale diving: its tail stock arched out of the water and the broad flukes raised above it, notched in
    the middle, water running off them."""
    for k in range(6):
        t = k / 5.0
        ball(WHALE, *local(x0, y0, a, -1.6 * t, 0.0), ZW - 0.4 + 2.6 * t, 0.75 - 0.35 * t, (1.4, 0.8, 1.0), a, -0.6)
    for v in (-1.0, 1.0):
        ball(WHALE, *local(x0, y0, a, -2.2, v * 0.48 * span), ZW + 2.9 + 0.15 * span, 0.42 * span, (0.55, 1.15, 0.14), a + 0.35 * v, -0.7)


def blow(x0, y0, h):
    """The heart-shaped blow: two plumes of mist rising and spreading apart."""
    for v in (-1.0, 1.0):
        for k in range(8):
            t = k / 7.0
            ball(BLOW, x0 + v * (0.15 + 0.75 * t), y0 + rng.uniform(-0.2, 0.2), ZW + 0.9 + h * t, 0.2 + 0.38 * t, (1.0, 1.0, 1.1))


WHALES = [(-4.0, -5.0, math.radians(18.0), 14.0, 1.0, 1.1), (-0.8, -9.6, math.radians(14.0), 6.0, 0.6, 0.5), (5.5, -19.0, math.radians(-20.0), 13.0, 0.8, 0.6),
          (-9.0, -19.5, math.radians(160.0), 12.0, 0.9, 0.9), (-6.5, -23.5, math.radians(165.0), 5.5, 0.55, 0.4)]
for wx, wy, wa, wl, top, rise in WHALES:
    whale(wx, wy, wa, wl, top, rise)
blow(*local(-4.0, -5.0, math.radians(18.0), 0.22 * 14.0, 0.0), 2.6)
blow(*local(5.5, -19.0, math.radians(-20.0), 0.22 * 13.0, 0.0), 2.2)
blow(*local(-9.0, -19.5, math.radians(160.0), 0.22 * 12.0, 0.0), 2.4)
spyhop(-16.0, -12.0, math.radians(30.0), 13.0, 5.5)
flukes(15.0, -12.0, math.radians(200.0), 4.4)


# ------------------------------------------------------------------ the pangas
def panga(x, y, a, z0):
    """A panga drawn 1.3 times its size like the people: a long open fibreglass boat, white with a blue band, its
    bow raised, an outboard motor on the stern."""
    ca, sa = math.cos(a), math.sin(a)

    def at(u, v, z):
        return PL.p(x + 1.3 * (u * ca - v * sa), y + 1.3 * (u * sa + v * ca), z0 + 1.3 * z)
    rings = []
    for i in range(15):
        s_ = i / 14
        w = 0.95 * (1.0 - s_ ** 2.4) + 0.04
        zg = 0.55 + 0.35 * s_ ** 3
        outer = [(-w * math.cos(math.pi * k / 6), zg - 0.75 * math.sin(math.pi * k / 6) ** 0.7) for k in range(7)]
        inner = [(-0.9 * w * math.cos(math.pi * k / 6), zg - 0.62 * math.sin(math.pi * k / 6) ** 0.7) for k in range(6, -1, -1)]
        rings.append([at((s_ - 0.45) * 7.0, v, z) for v, z in outer + inner])
    loft(f'panga{int(x)}_{int(y)}', HULL, rings, cap=True, smooth=False)
    for v in (-1.0, 1.0):
        tube(f'pangaBand{int(x)}_{int(y)}_{v}', BAND, [at(-3.1, 0.97 * v, 0.42), at(0.6, 0.92 * v, 0.45), at(3.3, 0.3 * v, 0.75)], 0.06 * S)
    tube(f'pangaMotor{int(x)}_{int(y)}', MOTOR, [at(-3.3, 0.0, -0.3), at(-3.3, 0.0, 1.0)], 0.2 * S)

    def seat(u, v):
        return x + 1.3 * (u * ca - v * sa), y + 1.3 * (u * sa + v * ca)
    return seat


SPOTS = []
for (px, py, pa, n) in ((6.5, -8.0, math.radians(150.0), 6), (-12.0, 0.5, math.radians(100.0), 5), (13.0, -19.0, math.radians(30.0), 5)):
    seat = panga(px, py, pa, ZW - 0.15)
    for k in range(n):
        SPOTS.append(seat(-1.9 + 4.2 * (k // 2) / max(1, (n - 1) // 2), 0.45 if k % 2 else -0.45) + (ZW - 0.6,))
    SPOTS.append(seat(-2.9, 0.0) + (ZW - 0.1,))
for px, pa in ((11.5, 8.0), (16.5, 185.0)):
    sy = shore(px) + 1.6
    panga(px, sy, math.radians(pa), gz(px, sy, 2.0) + 0.35)
    land.occupy(px * S, (sy + 1.0) * S, 5.0 * S)


# ------------------------------------------------------------------ the camp on the shore: palapas, tents
def palapa(x, y, a):
    """A palapa: four posts and a hipped roof of palm thatch, low and deep."""
    z0 = gz(x, y, 3.0)
    for u, v in ((-1.8, -1.8), (1.8, -1.8), (1.8, 1.8), (-1.8, 1.8)):
        px, py = local(x, y, a, u, v)
        tube(f'palapaPost{int(x)}_{u}_{v}', POST, [PL.p(px, py, z0 - 0.3), PL.p(px, py, z0 + 2.4)], 0.12 * S)
    lathe(f'palapaRoof{int(x)}', THATCH, [(r * S, h * S) for r, h in ((3.2, 0.0), (3.0, 0.3), (2.3, 0.9), (1.25, 1.5), (0.35, 1.9), (0.0, 2.0))],
          (0.0, 0.0, 0.0), segs=4, matrix=Matrix.Translation(PL.p(x, y, z0 + 2.3)) @ Matrix.Rotation(a + math.pi / 4, 4, 'Z'))
    land.occupy(x * S, y * S, 4.0 * S)
    return z0


def tent(x, y, mat):
    """A dome tent."""
    z0 = gz(x, y, 1.4)
    lathe(f'tent{int(x)}_{int(y)}', mat, [(r * S, h * S) for r, h in ((1.4, 0.0), (1.35, 0.4), (1.1, 0.9), (0.6, 1.25), (0.0, 1.35))],
          PL.p(x, y, z0 - 0.05), segs=6, smooth=True, sx=1.25)
    land.occupy(x * S, y * S, 1.8 * S)


CAMP = []
for k, (x, dy) in enumerate(((7.5, 5.0), (13.0, 5.0), (18.5, 5.5))):
    y = shore(x) + dy
    CAMP.append((x, y, palapa(x, y, math.radians(10.0 * k))))
for k, (x, dy) in enumerate(((1.5, 8.0), (4.5, 10.0), (16.0, 10.0), (10.0, 10.5))):
    tent(x, shore(x) + dy, TENTS[k % 3])
for x, y, z in CAMP:
    SPOTS += [(x - 0.8, y - 0.6, z), (x + 0.9, y + 0.4, z)]
SPOTS += [(12.0, shore(12.0) + 1.5, gz(12.0, shore(12.0) + 1.5)), (20.5, shore(20.5) + 1.8, gz(20.5, shore(20.5) + 1.8))]

# ------------------------------------------------------------------ cardón cacti, desert scrub, mangroves along the left shore
for k in range(9):
    x, y = rng.uniform(-24.0, 24.0), rng.uniform(8.0, 28.0)
    while not (y - shore(x) > 5.0 and PL.r(x, y) < PL.reach - 4.0 and land.clear(x * S, y * S, 1.5 * S)):
        x, y = rng.uniform(-24.0, 24.0), rng.uniform(8.0, 28.0)
    z0 = gz(x, y, 0.6)
    h = rng.uniform(5.5, 8.0)
    tube(f'cardon{k}', CACTUS, [PL.p(x, y, z0 - 0.3), PL.p(x, y, z0 + h)], 0.42 * S)
    for j in range(rng.randint(2, 4)):
        a = rng.uniform(0.0, 2 * math.pi) + j
        zb = z0 + rng.uniform(1.6, 3.2)
        out = rng.uniform(0.9, 1.5)
        top = zb + rng.uniform(1.6, h - (zb - z0) - 0.6)
        ex, ey = x + out * math.cos(a), y + out * math.sin(a)
        tube(f'cardonArm{k}_{j}', CACTUS, [PL.p(x, y, zb), PL.p(x + 0.6 * out * math.cos(a), y + 0.6 * out * math.sin(a), zb + 0.2),
                                           PL.p(ex, ey, zb + 0.9), PL.p(ex, ey, top)], 0.3 * S)
    land.occupy(x * S, y * S, 1.6 * S)


def mangrove_belt(x, y):
    X, Y = x / S, y / S
    return min((5.0 - abs(Y - shore(X) - 3.0)) / 5.0, (-6.0 - X) / 10.0)


wood(land, mangrove_belt, kind='broadleaf', size=0.06, cap=60, seed=71, colours=('#2f5e34', '#386a3a', '#2a5530'), edge=0.2, trunks=False)
grass_drifts(land, lambda x, y: (y / S - shore(x / S) - 6.0) / 8.0, size=0.04, cap=260, seed=72, colours=('#8b8b5c', '#9d966c', '#7b8357'))

K.people(SPOTS, PL.people_scale(1.5), seed=2068)
for mat_, els in BODIES.items():
    mb = bpy.data.metaballs.new(f'{mat_.name}Body')
    mb.resolution = mb.render_resolution = 0.0016
    for c, r, size, q in els:
        el = mb.elements.new(type='ELLIPSOID')
        el.co = c
        el.radius = 1.6 * r
        el.size_x, el.size_y, el.size_z = size
        el.rotation = q
    mb.materials.append(mat_)
    bpy.context.collection.objects.link(bpy.data.objects.new(f'{mat_.name}Body', mb))

R_TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # the lagoon and its whales to the camera, the camp behind
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('el-vizcaino-whale-sanctuary')
