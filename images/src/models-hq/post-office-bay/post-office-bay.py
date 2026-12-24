# Post Office Bay on Floreana, in the Galápagos, in the high-quality look (hq.py), laid out in metres: the
# whalers' barrel post box at the middle of the beach, its staves and iron hoops on a weathered post under
# a little plank roof, a heap of carved and painted wooden signboards piled round its foot, boards leaning
# on it and signs nailed to posts standing out of it; the pale sand running down to the sea on the left,
# lace of surf along the waterline, black lava rock at the water's edge with marine iguanas sprawled on it,
# a giant tortoise plodding up the beach, a sea lion lying on the sand, a driftwood log, and behind, a stand
# of prickly-pear cactus trees on their ringed red trunks, their pads in chains, yellow flowers at their tips.
# Every board, stave, scute and pad is modelled, its depth drawn larger than life so it reads at the map's size.
# Run: blender -b --factory-startup -P post-office-bay.py -- post-office-bay-1024.png 1024 post-office-bay.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from mathutils import noise
from mathutils.bvhtree import BVHTree

setup(base=False)
S = 0.24                       # metres to the tile's units
REACH = (PLINTH_R - 0.006) / S
W = Matrix.Translation((0.0, 0.0, G)) @ Matrix.Scale(S, 4)     # a point in metres onto the tile
rng = random.Random(1793)
CAM = Vector((-0.53, -0.848, 0.0))


def tex(name, base, rough, vary, size, bump=0.08, grain=0.05, **kw):
    return material(name, base, rough, vary=vary, vary_scale=1.0 / (size * S), bump=bump, bump_scale=1.0 / (grain * S), **kw)


SEAM = material('pbSea', '#2c8ba3', 0.06, vary='#3aa0b2', vary_scale=4, coat=0.6, bump=0.06, bump_scale=40)
WET = tex('pbWetSand', '#cdb991', 0.55, '#c3ae86', 1.2, bump=0.1, grain=0.08)
SAND = tex('pbSand', '#e9d7ae', 0.95, '#dfcb9f', 1.5, bump=0.25, grain=0.06)
FOAM = tex('pbFoam', '#f5f7f3', 0.6, '#e9efee', 0.4, bump=0.3, grain=0.05)
LAVA = tex('pbLava', '#2b2825', 0.92, '#3a342e', 0.5, bump=0.9, grain=0.03)
BARK = tex('pbBark', '#8c5a3e', 0.85, '#7a4c33', 0.3, bump=0.4, grain=0.04)
PAD = tex('pbPad', '#6f9a45', 0.6, '#81aa53', 0.5, bump=0.15, grain=0.04)
FLOWER = material('pbFlower', '#f0c93a', 0.5)
SHELL = tex('pbShell', '#3a342c', 0.75, '#332e27', 0.4)
SCUTE = tex('pbScute', '#5d5546', 0.7, '#4e4739', 0.3, bump=0.3, grain=0.02)
SKIN = tex('pbSkin', '#6e685c', 0.85, '#615b50', 0.2, bump=0.5, grain=0.015)
LION = tex('pbSeaLion', '#75624f', 0.55, '#86725c', 0.6, bump=0.05, grain=0.05)
IGUANA = tex('pbIguana', '#3b3633', 0.62, '#5a3a31', 0.3, bump=0.6, grain=0.012)
SALT = material('pbSalt', '#cfc9bb', 0.9)
DARK = material('pbDark', '#1d1a17', 0.35)
DRIFT = tex('pbDrift', '#b8ad9a', 0.85, '#a89c88', 0.5, bump=0.3, grain=0.03)
IRON = material('pbIron', '#3a3733', 0.55, vary='#2f2c29', vary_scale=40, metallic=0.4)
STAVE = [tex('pbStaveA', '#8a6440', 0.8, '#7c5a39', 0.4, bump=0.2, grain=0.02), tex('pbStaveB', '#7a5636', 0.8, '#6d4d30', 0.4, bump=0.2, grain=0.02)]
CORE = material('pbBarrelCore', '#241b14', 0.9)
ROOF = tex('pbRoof', '#6a5136', 0.85, '#5c4630', 0.4, bump=0.25, grain=0.02)
POST = tex('pbPost', '#8f8474', 0.9, '#7f7464', 0.3, bump=0.35, grain=0.02)
WOODS = {
    'grey': tex('pbWoodGrey', '#9c9282', 0.9, '#8c8272', 0.4, bump=0.3, grain=0.02),
    'brown': tex('pbWoodBrown', '#7e6a54', 0.85, '#6f5c48', 0.4, bump=0.3, grain=0.02),
    'dark': tex('pbWoodDark', '#5a4635', 0.85, '#4d3c2e', 0.4, bump=0.3, grain=0.02),
    'pale': tex('pbWoodPale', '#c2b59e', 0.9, '#b3a68f', 0.4, bump=0.3, grain=0.02),
    'blue': tex('pbBoardBlue', '#2e6096', 0.7, '#2a578a', 0.4, bump=0.15, grain=0.02),
    'red': tex('pbBoardRed', '#a83a2f', 0.7, '#9a342a', 0.4, bump=0.15, grain=0.02),
    'white': tex('pbBoardWhite', '#e8e2d4', 0.75, '#ddd6c6', 0.4, bump=0.15, grain=0.02),
    'yellow': tex('pbBoardYellow', '#dcae3e', 0.7, '#cfa238', 0.4, bump=0.15, grain=0.02),
    'green': tex('pbBoardGreen', '#3b7a4b', 0.7, '#346d43', 0.4, bump=0.15, grain=0.02),
}
INK = {'black': material('pbInkBlack', '#211d1a', 0.6), 'white': material('pbInkWhite', '#f3efe4', 0.6), 'yellow': material('pbInkYellow', '#f0c845', 0.5)}
INK_ON = {'grey': 'black', 'brown': 'yellow', 'dark': 'yellow', 'pale': 'black', 'blue': 'white', 'red': 'yellow', 'white': 'black', 'yellow': 'black', 'green': 'white'}

# ------------------------------------------------------------------ the ground: the sea on the left, the beach rising from it
SEA_Z = -0.3


def shore(Y):
    return -3.0 + 0.4 * math.sin(Y / 1.6 + 0.6) + 0.15 * math.sin(Y * 2.1)


def ground(X, Y):
    d = X - shore(Y)
    if d < 0.0:
        return SEA_Z
    return SEA_Z * (1.0 - sst(0.0, 1.8, d)) + 0.12 * sst(2.0, 7.0, d) + 0.03 * math.sin(X * 1.3) * math.sin(Y * 1.1) * sst(1.5, 3.0, d)


def pick(z, nz, x, y):
    X, Y = x / S, y / S
    d = X - shore(Y)
    if d < 0.02:
        return 0
    if d < 0.7:
        return 1
    return 2


ground_tile(lambda x, y: ground(x / S, y / S) * S, [SEAM, WET, SAND], pick, rings=300, segs=900)
SURF = []                      # BVH trees of what animals lie on, beside the ground


def surface(x, y):
    z = ground(x, y)
    for t in SURF:
        hit = t.ray_cast(Vector((x, y, 30.0)), Vector((0.0, 0.0, -1.0)))
        if hit[0] is not None:
            z = max(z, hit[0].z)
    return z


# ------------------------------------------------------------------ helpers
def rings_into(bm, rings, cap=True):
    vs = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))
    if cap:
        bm.faces.new(list(reversed(vs[0])))
        bm.faces.new(vs[-1])


def axes(xax, hint):
    """A rotation whose x axis is xax and whose z axis leans as near the hint as it can."""
    xax = Vector(xax).normalized()
    zax = Vector(hint) - xax * xax.dot(Vector(hint))
    if zax.length < 1e-6:
        zax = Vector((0.0, 0.0, 1.0)) - xax * xax.z
    zax.normalize()
    yax = zax.cross(xax)
    return Matrix((xax, yax, zax)).transposed().to_4x4()


def cube(bm, m, size):
    bmesh.ops.create_cube(bm, size=1.0, matrix=W @ m @ Matrix.Diagonal((*size, 1.0)))


def ellipsoid(bm, m, size, u=16, v=10):
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0, matrix=W @ m @ Matrix.Diagonal((*size, 1.0)))


BMS = {}


def bmfor(mat):
    return BMS.setdefault(mat.name, (bmesh.new(), mat))[0]


# ------------------------------------------------------------------ the lava rocks at the water's edge
def lava_rock(k, x, y, rx, ry, h, yaw):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
    off = Vector((k * 13.1, k * 7.7, k * 3.3))
    for v in bm.verts:
        p = v.co.copy()
        f = 1.0 + 0.3 * noise.noise(p * 1.2 + off) + 0.12 * noise.noise(p * 3.0 + off) + 0.05 * noise.noise(p * 7.0 + off)
        q = Vector((p.x * rx * f, p.y * ry * f, max(p.z, -0.3) * h * f))
        v.co = Matrix.Rotation(yaw, 3, 'Z') @ q + Vector((x, y, ground(x, y) - 0.12))
    SURF.append(BVHTree.FromBMesh(bm))
    bmesh.ops.transform(bm, matrix=W, verts=bm.verts)
    finish(f'pbLava{k}', bm, LAVA, smooth_sides=False)


ROCKS = [(-3.1, -1.6, 0.95, 0.75, 0.6, 0.4), (-2.5, -2.5, 0.5, 0.45, 0.35, 1.1), (-3.6, -0.5, 0.55, 0.5, 0.3, 2.0), (-2.8, 2.2, 1.0, 0.8, 0.65, -0.5),
         (-3.4, 3.2, 0.6, 0.5, 0.4, 0.9), (-4.1, 1.0, 0.45, 0.4, 0.22, 0.2), (-2.1, -0.5, 0.25, 0.22, 0.14, 0.0), (-4.0, -2.4, 0.4, 0.35, 0.2, 1.3),
         (3.3, -1.3, 0.35, 0.3, 0.2, 0.8), (-1.9, 3.0, 0.28, 0.24, 0.15, 2.2)]
for k, (x, y, rx, ry, h, a) in enumerate(ROCKS):
    lava_rock(k, x, y, rx, ry, h, a)

# ------------------------------------------------------------------ the surf along the waterline
foam = bmesh.new()


def foam_run(Y0, Y1, back, front, thick):
    n = max(2, int((Y1 - Y0) / 0.2))
    top, bot = [], []
    for i in range(n + 1):
        Y = Y0 + (Y1 - Y0) * i / n
        X = shore(Y)
        wob = 0.12 * noise.noise(Vector((Y * 1.7, 3.1, 0.0)))
        taper = max(0.0, math.sin(math.pi * i / n)) ** 0.5
        wd = max(0.12, (back + front) * taper + wob * taper)
        b = X + front
        a = b - wd
        ins = wd / 4
        top.append([(a, Y, SEA_Z + 0.01), (a + ins, Y, SEA_Z + thick * max(0.3, taper)), (b - ins, Y, SEA_Z + thick * max(0.3, taper)), (b, Y, SEA_Z + 0.01)])
    rings_into(foam, [[W @ Vector(p) for p in r] for r in top])


Y = -6.0
while Y < 6.0:
    run = rng.uniform(1.6, 3.2)
    Y1 = Y + run
    if all(math.hypot(shore(t), t) < REACH - 0.6 for t in (Y, Y1)):
        foam_run(Y, Y1, rng.uniform(0.14, 0.24), 0.04, 0.035)
    Y = Y1 + rng.uniform(0.15, 0.4)
finish('pbFoam', foam, FOAM, smooth_all=True)

# ------------------------------------------------------------------ the barrel post box
HX, HY = 0.35, 0.35
HZ = ground(HX, HY)
H0 = Vector((HX, HY, HZ))
FACE = math.atan2(CAM.y, CAM.x)                 # the side towards the camera
HS = 1.15                                        # the post box drawn larger than life, to stand out of its heap
W_BEACH = W
W = W @ Matrix.Translation(H0) @ Matrix.Scale(HS, 4) @ Matrix.Translation(-H0)
cube(bmfor(POST), Matrix.Translation(H0 + Vector((0.0, 0.0, 0.62))) @ Matrix.Rotation(FACE, 4, 'Z'), (0.26, 0.26, 1.9))
B0, BH = 1.56, 1.06                              # the barrel's foot and height above the beach


def barrel_r(t):
    return 0.37 + 0.07 * math.sin(math.pi * t)


cube(bmfor(POST), Matrix.Translation(H0 + Vector((0.0, 0.0, B0 - 0.05))) @ Matrix.Rotation(FACE, 4, 'Z'), (0.62, 0.62, 0.1))      # its seat on the post
N = 18
for k in range(N):                               # the staves, a groove between each
    a0, a1 = 2 * math.pi * k / N + 0.014, 2 * math.pi * (k + 1) / N - 0.014
    rs = []
    for i in range(9):
        t = i / 8
        r, z = barrel_r(t), B0 + BH * t
        am = (a0 + a1) / 2
        rs.append([H0 + Vector((math.cos(a) * rr, math.sin(a) * rr, z)) for a, rr in ((a0, r - 0.006), (am, r + 0.012), (a1, r - 0.006), (a1, r - 0.06), (a0, r - 0.06))])
    rings_into(bmfor(STAVE[k % 2]), [[W @ p for p in r] for r in rs])
lathe('pbBarrelCore', CORE, [((barrel_r(t) - 0.045) * S * HS, BH * t * S * HS) for t in (0.0, 0.25, 0.5, 0.75, 1.0)], W @ (H0 + Vector((0.0, 0.0, B0))), segs=36)
for t in (0.07, 0.27, 0.73, 0.93):               # the iron hoops, standing proud
    r, z = barrel_r(t) + 0.012, BH * t
    lathe(f'pbHoop{t}', IRON, [(r * S * HS, (z - 0.04) * S * HS), ((r + 0.035) * S * HS, (z - 0.04) * S * HS), ((r + 0.035) * S * HS, (z + 0.04) * S * HS), (r * S * HS, (z + 0.04) * S * HS)],
          W @ (H0 + Vector((0.0, 0.0, B0))), segs=48)
lid = Matrix.Translation(H0 + Vector((0.0, 0.0, B0 + BH - 0.02))) @ Matrix.Rotation(FACE + 0.3, 4, 'Z')
for i in range(4):                               # the lid, of planks cut round, with its handle
    yv = -0.27 + 0.18 * i
    cube(bmfor(STAVE[i % 2]), lid @ Matrix.Translation((0.0, yv, 0.0)), (2 * math.sqrt(0.36 ** 2 - (abs(yv) + 0.08) ** 2), 0.165, 0.05))
cube(bmfor(IRON), lid @ Matrix.Translation((0.0, 0.0, 0.06)), (0.3, 0.05, 0.05))
hatch = Matrix.Translation(H0 + Vector((math.cos(FACE) * 0.46, math.sin(FACE) * 0.46, B0 + 0.5))) @ Matrix.Rotation(FACE, 4, 'Z')
cube(bmfor(STAVE[1]), hatch, (0.06, 0.36, 0.3))                  # the hatch the mail goes through, its strap hinges and hasp
for dz in (-0.09, 0.09):
    cube(bmfor(IRON), hatch @ Matrix.Translation((0.035, -0.05, dz)), (0.02, 0.3, 0.035))
cube(bmfor(IRON), hatch @ Matrix.Translation((0.04, 0.15, 0.0)), (0.025, 0.04, 0.09))
# its little gabled roof of planks, on two gable boards standing on the lid
RY = FACE + math.pi / 2 + 0.3                    # the ridge's direction, across the view so its front slope shows
ROOFM = Matrix.Translation(H0 + Vector((0.0, 0.0, B0 + BH + 0.03))) @ Matrix.Rotation(RY, 4, 'Z')
SPAN, RISE, LEN, EAVE = 0.6, 0.42, 1.36, 0.3
for e in (-1, 1):
    bm = bmfor(ROOF)
    xg = e * 0.24
    zs = EAVE + RISE * (1 - 0.26 / SPAN)
    prof = [(-0.26, 0.0), (0.26, 0.0), (0.26, zs), (0.0, EAVE + RISE), (-0.26, zs)]
    rings_into(bm, [[W @ ROOFM @ Vector((xg + dx, u, z)) for u, z in prof] for dx in (-0.03, 0.03)])
ang = math.atan2(RISE, SPAN)
for s in (-1, 1):                                # each slope: planks down it, gaps between
    for i in range(6):
        v = (i + 0.5) / 6 * math.hypot(SPAN, RISE) * 1.08
        y_ = s * v * math.cos(ang)
        z_ = EAVE + RISE - v * math.sin(ang) + 0.04
        m = ROOFM @ Matrix.Translation((0.0, y_, z_)) @ Matrix.Rotation(-s * ang, 4, 'X')
        cube(bmfor(ROOF), m, (LEN + rng.uniform(-0.04, 0.04), 0.115, 0.04))
cube(bmfor(STAVE[1]), ROOFM @ Matrix.Translation((0.0, 0.0, EAVE + RISE + 0.07)), (LEN + 0.06, 0.12, 0.07))
W = W_BEACH


# ------------------------------------------------------------------ the signboards piled round it
def letters(m, L, Wd, T, ink):
    """Carved and painted names on a board's face, as raised strokes."""
    n = int((L - 0.1) / 0.17)
    rows = [0.0] if Wd < 0.3 else [0.075, -0.075]
    for v0 in rows:
        for i in range(n):
            u0 = -L / 2 + 0.11 + 0.17 * i
            for (a, b, c, d) in rng.sample(((0, 0, 0, 1), (1, 0, 1, 1), (0, 1, 1, 1), (0, 0.5, 1, 0.5), (0, 0, 1, 0), (0, 0, 1, 1), (0, 1, 1, 0)), rng.randint(2, 3)):
                p0 = Vector((u0 + a * 0.1 - 0.05, v0 + (b - 0.5) * 0.12, 0.0))
                p1 = Vector((u0 + c * 0.1 - 0.05, v0 + (d - 0.5) * 0.12, 0.0))
                mid, dv = (p0 + p1) / 2, p1 - p0
                cube(bmfor(INK[ink]), m @ Matrix.Translation((mid.x, mid.y, T / 2 + 0.01)) @ Matrix.Rotation(math.atan2(dv.y, dv.x), 4, 'Z'),
                     (dv.length + 0.035, 0.035, 0.03))


def board(c, xax, normal, L, Wd, T=0.045, kind=None, carve=True):
    kind = kind or rng.choice(('grey', 'grey', 'brown', 'brown', 'dark', 'pale', 'blue', 'red', 'white', 'yellow', 'green'))
    m = Matrix.Translation(c) @ axes(xax, normal)
    cube(bmfor(WOODS[kind]), m, (L, Wd, T))
    if carve and Wd >= 0.16 and rng.random() < 0.55:
        letters(m, L, Wd, T, INK_ON[kind])


def outward(th):
    return Vector((math.cos(th), math.sin(th), 0.0))


for i in range(6):                               # boards lying piled in layers
    for _ in range(18 - 2 * i):
        rho = rng.uniform(0.3, 1.6 - 0.22 * i)
        th = rng.uniform(0, 2 * math.pi)
        c = H0 + outward(th) * rho + Vector((0.0, 0.0, 0.04 + 0.13 * i + (1.6 - rho) * 0.05))
        yaw = rng.uniform(0, 2 * math.pi)
        xax = Vector((math.cos(yaw), math.sin(yaw), rng.uniform(-0.2, 0.2)))
        board(c, xax, Vector((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), 1.0)), rng.uniform(0.6, 1.1), rng.uniform(0.14, 0.26))
for _ in range(22):                              # boards leaning in on the heap
    th = rng.uniform(0, 2 * math.pi)
    r0, r1 = rng.uniform(1.15, 1.6), rng.uniform(0.35, 0.6)
    z1 = rng.uniform(0.9, 1.35)
    th1 = th + rng.uniform(-0.25, 0.25)
    p0 = H0 + outward(th) * r0 + Vector((0.0, 0.0, 0.05))
    p1 = H0 + outward(th1) * r1 + Vector((0.0, 0.0, z1))
    board((p0 + p1) / 2, p1 - p0, outward(th) + Vector((0.0, 0.0, 0.6)), (p1 - p0).length + 0.1, rng.uniform(0.16, 0.28))
for _ in range(9):                               # plaques stood up in it
    th = rng.uniform(0, 2 * math.pi)
    rho = rng.uniform(0.7, 1.3)
    hgt = rng.uniform(0.7, 1.1)
    c = H0 + outward(th) * rho + Vector((0.0, 0.0, 0.25 + hgt / 2))
    board(c, Vector((0.0, 0.0, 1.0)) + outward(th) * 0.18, outward(th), hgt, rng.uniform(0.22, 0.34))
SIGNPOSTS = [(-0.9, 0.95, 2.3), (1.15, 0.55, 2.0), (-1.2, -0.45, 1.8), (0.55, -1.25, 2.1), (1.0, -0.4, 1.55), (-0.3, -1.1, 1.65)]
for k, (dx, dy, hgt) in enumerate(SIGNPOSTS):    # posts standing out of the heap with boards nailed across them
    base = H0 + Vector((dx, dy, 0.0))
    cube(bmfor(POST), Matrix.Translation(base + Vector((0.0, 0.0, hgt / 2 - 0.1))) @ Matrix.Rotation(rng.uniform(0, 3), 4, 'Z'), (0.1, 0.1, hgt + 0.2))
    for j in range(rng.randint(1, 3)):
        yaw = FACE + math.pi / 2 + rng.uniform(-0.7, 0.7)
        xax = Vector((math.cos(yaw), math.sin(yaw), rng.uniform(-0.12, 0.12)))
        nrm = Vector((math.cos(yaw - math.pi / 2), math.sin(yaw - math.pi / 2), 0.0))
        if nrm.dot(CAM) < 0:
            nrm = -nrm
        board(base + Vector((0.0, 0.0, hgt - 0.15 - 0.3 * j)) + nrm * 0.07, xax, nrm, rng.uniform(0.6, 0.95), rng.uniform(0.18, 0.26))
for j, (dz, dyaw) in enumerate(((1.05, 0.0), (1.32, 0.25))):    # names nailed to the post box's own post
    yaw = FACE + math.pi / 2 + dyaw
    nrm = outward(FACE)
    board(H0 + Vector((0.0, 0.0, dz)) + nrm * 0.18, Vector((math.cos(yaw), math.sin(yaw), 0.05 * (j - 0.5))), nrm, 0.7, 0.2)


# ------------------------------------------------------------------ the prickly-pear cactus trees
def opuntia(k, x, y, h):
    r = random.Random(400 + k)
    z0 = ground(x, y)
    n = int(h / 0.16)
    prof = [((0.2 - 0.06 * i / n + (0.03 if i % 2 else 0.0)) * S, (h * i / n + 0.1) * S) for i in range(n + 1)]
    lathe(f'pbTrunk{k}', BARK, [(0.24 * S, 0.0)] + prof, W @ Vector((x, y, z0 - 0.1)), segs=12)
    top = Vector((x, y, z0 + h))

    def grow(p, d, depth):
        L = r.uniform(0.42, 0.62)
        m = Matrix.Translation(p + d * (L / 2 - 0.05)) @ axes(d, Vector((-d.y, d.x, 0.0))) @ Matrix.Rotation(r.uniform(-0.7, 0.7), 4, 'X')
        ellipsoid(bmfor(PAD), m, (L / 2, L * 0.37, 0.07), 16, 10)
        if r.random() < 0.3:                     # a flower or two on the pad's rim
            for s_ in (-1, 1)[: r.randint(1, 2)]:
                fm = m @ Matrix.Translation((L * 0.3, s_ * L * 0.28, 0.0)) @ axes(Vector((0.4, s_ * 1.0, 0.3)), Vector((0.0, 0.0, 1.0))) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
                bmesh.ops.create_cone(bmfor(FLOWER), cap_ends=True, segments=10, radius1=0.03, radius2=0.1, depth=0.09, matrix=W @ fm)
        tip = p + d * (L * 0.84)
        kids = (r.choice((1, 2, 2)) if depth < 2 else r.choice((0, 1, 1))) if depth < 3 else 0
        for _ in range(kids):
            d2 = (d + Vector((r.uniform(-0.7, 0.7), r.uniform(-0.7, 0.7), r.uniform(-0.5, 0.45)))).normalized()
            grow(tip, d2, depth + 1)
    branches = r.randint(5, 7)
    for c in range(branches):                    # short woody branches off the trunk's head, each starting a chain of pads
        az = 2 * math.pi * c / branches + r.uniform(-0.3, 0.3)
        el = r.uniform(0.25, 0.85)
        d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        p = top + Vector((0.0, 0.0, r.uniform(-0.35, 0.0)))
        q = p + d * r.uniform(0.25, 0.45)
        rs = []
        for i in range(5):
            t = i / 4
            cc = p + (q - p) * t
            rr = 0.11 - 0.04 * t
            m = axes(d, Vector((0.0, 0.0, 1.0)))
            rs.append([W @ (cc + m.to_3x3() @ Vector((0.0, math.cos(2 * math.pi * j / 8) * rr, math.sin(2 * math.pi * j / 8) * rr))) for j in range(8)])
        rings_into(bmfor(BARK), rs)
        grow(q, d, 0)


for k, (x, y, h) in enumerate(((2.9, 2.6, 1.8), (4.0, 0.2, 1.5), (-1.3, 3.9, 2.0))):
    opuntia(k, x, y, h)


# ------------------------------------------------------------------ the giant tortoise
def tortoise(x, y, yaw, s=1.2):
    z0 = ground(x, y)
    T = Matrix.Translation((x, y, z0)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Scale(s, 4)
    A, B, C, Z0 = 0.62, 0.5, 0.48, 0.3

    def on(lon, lat, lift=0.0):
        sv = Vector((math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat)))
        p = Vector((A * sv.x, B * sv.y, C * sv.z + Z0))
        nrm = Vector((sv.x / A, sv.y / B, sv.z / C)).normalized()
        return p + nrm * lift, nrm
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.0)
    for v in bm.verts:
        px, py, pz = v.co
        pz = pz if pz > 0 else pz * 0.25
        zz = C * pz + Z0 + (0.1 * (px - 0.55) / 0.45 if px > 0.55 and pz < 0.35 else 0.0)
        v.co = T @ Vector((A * px, B * py, zz))
    bmesh.ops.transform(bm, matrix=W, verts=bm.verts)
    finish('pbTortoiseShell', bm, SHELL, smooth_all=True)
    sc = bmfor(SCUTE)
    plates = [(0.0, 90.0, 0.17), (0.0, 64.0, 0.16), (0.0, 40.0, 0.14), (180.0, 64.0, 0.16), (180.0, 40.0, 0.14)]
    plates += [(sg * lon, 48.0, 0.16) for sg in (-1, 1) for lon in (45.0, 82.0, 120.0, 155.0)]
    plates += [(lon, 14.0, 0.085) for lon in range(0, 360, 18)]
    for lon, lat, r in plates:
        p, nrm = on(math.radians(lon), math.radians(lat))
        m = T @ Matrix.Translation(p) @ axes(nrm, Vector((0.0, 0.0, 1.0)) if abs(nrm.z) < 0.95 else Vector((1.0, 0.0, 0.0))) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
        bmesh.ops.create_cone(sc, cap_ends=True, segments=6, radius1=r, radius2=r * 0.72, depth=0.07, matrix=W @ m @ Matrix.Translation((0.0, 0.0, 0.02)))
        bmesh.ops.create_cone(sc, cap_ends=True, segments=6, radius1=r * 0.55, radius2=r * 0.35, depth=0.05, matrix=W @ m @ Matrix.Translation((0.0, 0.0, 0.07)))
    sk = bmfor(SKIN)
    for lx, ly in ((0.36, 0.32), (0.36, -0.32), (-0.36, 0.3), (-0.36, -0.3)):          # the legs, elephantine, and their feet
        top_, foot = Vector((lx, ly, 0.3)), Vector((lx * 1.12, ly * 1.2, 0.06))
        m = Matrix.Translation((top_ + foot) / 2) @ axes(top_ - foot, Vector((1.0, 0.0, 0.0))) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
        bmesh.ops.create_cone(sk, cap_ends=True, segments=12, radius1=0.12, radius2=0.1, depth=(top_ - foot).length, matrix=W @ T @ m)
        ellipsoid(sk, T @ Matrix.Translation(foot), (0.14, 0.13, 0.07), 12, 8)
    neck = [Vector((0.48, 0.0, 0.3)), Vector((0.66, 0.0, 0.36)), Vector((0.8, 0.0, 0.46)), Vector((0.9, 0.0, 0.5))]
    rs = []
    for i, c in enumerate(neck):
        rr = 0.1 - 0.012 * i
        rs.append([W @ T @ (c + Vector((0.0, math.cos(2 * math.pi * j / 10) * rr, math.sin(2 * math.pi * j / 10) * rr))) for j in range(10)])
    rings_into(sk, rs)
    ellipsoid(sk, T @ Matrix.Translation((0.98, 0.0, 0.51)) @ Matrix.Rotation(0.25, 4, 'Y'), (0.15, 0.095, 0.085), 14, 10)
    for e in (-1, 1):
        ellipsoid(bmfor(DARK), T @ Matrix.Translation((1.03, e * 0.072, 0.55)), (0.022, 0.018, 0.022), 8, 6)
    bmesh.ops.create_cone(sk, cap_ends=True, segments=8, radius1=0.05, radius2=0.01, depth=0.14, matrix=W @ T @ Matrix.Translation((-0.66, 0.0, 0.22)) @ Matrix.Rotation(-math.pi / 2 - 0.4, 4, 'Y'))


tortoise(2.4, -2.3, math.radians(205), 1.1)


# ------------------------------------------------------------------ the sea lion lying on the sand
def body(bm, T, spine, wide=1.15, tall=0.85, segs=16, belly=None):
    """A smooth body lofted through rings round a spine of (x, y, z, r) points, in the frame T."""
    rs = []
    for i, (x, y, z, r) in enumerate(spine):
        a = Vector(spine[max(0, i - 1)][:3])
        b = Vector(spine[min(len(spine) - 1, i + 1)][:3])
        t = (b - a).normalized()
        side = Vector((0.0, 0.0, 1.0)).cross(t).normalized()
        up = t.cross(side).normalized()
        c = Vector((x, y, z))
        ring = []
        for j in range(segs):
            ang = 2 * math.pi * j / segs
            p = c + side * math.cos(ang) * r * wide + up * math.sin(ang) * r * tall
            if belly is not None:
                p.z = max(p.z, belly(p))
            ring.append(W @ T @ p)
        rs.append(ring)
    rings_into(bm, rs)


def sea_lion(x, y, yaw):
    z0 = ground(x, y)
    T = Matrix.Translation((x, y, z0 - 0.02)) @ Matrix.Rotation(yaw, 4, 'Z')
    spine = [(-1.08, 0.0, 0.07, 0.06), (-0.92, 0.0, 0.1, 0.11), (-0.7, 0.0, 0.16, 0.18), (-0.42, 0.0, 0.22, 0.25), (-0.12, 0.0, 0.25, 0.28), (0.18, 0.0, 0.25, 0.27),
             (0.42, 0.0, 0.28, 0.23), (0.58, 0.0, 0.4, 0.18), (0.7, 0.0, 0.53, 0.15), (0.8, 0.0, 0.62, 0.14), (0.92, 0.0, 0.66, 0.13), (1.03, 0.0, 0.66, 0.1),
             (1.13, 0.0, 0.64, 0.07), (1.19, 0.0, 0.63, 0.035)]
    bm = bmfor(LION)
    body(bm, T, spine, 1.18, 0.88, 18, belly=lambda p: 0.03 if p.x < 0.5 else -1.0)
    for e in (-1, 1):                            # its fore flippers on the sand, its hind flippers splayed behind
        ellipsoid(bm, T @ Matrix.Translation((0.3, e * 0.42, 0.05)) @ Matrix.Rotation(e * -0.6, 4, 'Z') @ Matrix.Rotation(e * 0.25, 4, 'X'), (0.3, 0.11, 0.035), 14, 8)
        ellipsoid(bm, T @ Matrix.Translation((-1.18, e * 0.12, 0.05)) @ Matrix.Rotation(e * 0.35, 4, 'Z'), (0.22, 0.1, 0.045), 14, 8)
        ellipsoid(bmfor(DARK), T @ Matrix.Translation((1.03, e * 0.085, 0.72)), (0.028, 0.024, 0.026), 8, 6)
        bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.022, radius2=0.004, depth=0.06, matrix=W @ T @ Matrix.Translation((0.93, e * 0.12, 0.74)) @ Matrix.Rotation(-0.5, 4, 'Y'))
    ellipsoid(bmfor(DARK), T @ Matrix.Translation((1.19, 0.0, 0.645)), (0.03, 0.04, 0.025), 8, 6)


sea_lion(-0.6, -3.8, math.radians(-14))


# ------------------------------------------------------------------ the marine iguanas basking on the rocks
IG_SPINE = [(0.3, 0.0, 0.03), (0.27, 0.0, 0.058), (0.22, 0.0, 0.075), (0.16, 0.0, 0.072), (0.11, 0.0, 0.076), (0.04, 0.0, 0.11), (-0.06, 0.0, 0.125),
            (-0.16, 0.0, 0.118), (-0.26, 0.0, 0.09), (-0.35, 0.03, 0.066), (-0.45, 0.1, 0.05), (-0.52, 0.2, 0.038), (-0.55, 0.31, 0.028), (-0.53, 0.41, 0.019),
            (-0.47, 0.49, 0.011), (-0.4, 0.53, 0.005)]
IG_FEET = [(0.07, 1), (0.07, -1), (-0.2, 1), (-0.2, -1)]


def on_rock(x, y):
    z = ground(x, y)
    for t in SURF:
        hit = t.ray_cast(Vector((x, y, 30.0)), Vector((0.0, 0.0, -1.0)))
        if hit[0] is not None and hit[0].z > z + 0.12:
            return True
    return False


def iguana_fits(x, y, yaw, s, bend):
    R = Matrix.Rotation(yaw, 3, 'Z')
    pts = [(u, v * bend) for u, v, r in IG_SPINE] + [(u + 0.02, e * 0.17) for u, e in IG_FEET]
    for u, v in pts:
        q = Vector((x, y, 0.0)) + R @ (Vector((u, v, 0.0)) * s)
        if not on_rock(q.x, q.y):
            return False
    return True


def iguana(k, x, y, yaw, s=1.35, bend=1.0):
    """A marine iguana basking on the rock: its chunky body draped over the rock's shape, its tail curled
    along it, its short legs tucked in close, the spiny crest raised down its back, salt on its head."""
    R = Matrix.Rotation(yaw, 3, 'Z')
    world = []
    for u, v, r in IG_SPINE:
        p = Vector((x, y, 0.0)) + R @ (Vector((u, v * bend, 0.0)) * s)
        world.append((p.x, p.y, surface(p.x, p.y) + r * s * 0.72, r * s))
    body(bmfor(IGUANA), Matrix.Identity(4), world, 1.45, 0.72, 12)
    head = Vector(world[2][:3])
    ellipsoid(bmfor(SALT), Matrix.Translation(head + Vector((0.0, 0.0, 0.05 * s))) @ Matrix.Rotation(yaw, 4, 'Z'), (0.065 * s, 0.055 * s, 0.022 * s), 10, 6)
    for e in (-1, 1):
        ellipsoid(bmfor(DARK), Matrix.Translation(head + R @ Vector((0.02, e * 0.075, 0.02)) * s), (0.015 * s, 0.013 * s, 0.013 * s), 6, 4)
    for i in range(1, 12):                       # the crest, raised, tallest over the neck and shoulders
        a, b_ = Vector(world[i][:3]), Vector(world[i + 1][:3])
        for f in (0.0, 0.5):
            c = a + (b_ - a) * f
            r = world[i][3]
            hgt = (0.1 if 3 <= i <= 6 else 0.07 if i < 10 else 0.045) * s
            bmesh.ops.create_cone(bmfor(IGUANA), cap_ends=True, segments=5, radius1=0.022 * s, radius2=0.0, depth=hgt,
                                  matrix=W @ Matrix.Translation(c + Vector((0.0, 0.0, r * 0.72 + hgt / 2 - 0.01))))
    for u, e in IG_FEET:                         # short legs tucked in close, the feet stubby on the rock
        hip = Vector((x, y, 0.0)) + R @ (Vector((u, e * 0.09, 0.0)) * s)
        foot = Vector((x, y, 0.0)) + R @ (Vector((u + 0.03, e * 0.17, 0.0)) * s)
        pts = [hip + Vector((0.0, 0.0, surface(hip.x, hip.y) + 0.06 * s)), foot + Vector((0.0, 0.0, surface(foot.x, foot.y) + 0.02 * s))]
        rs = []
        for i, p in enumerate(pts):
            rr = (0.045 if i == 0 else 0.035) * s
            rs.append([W @ (p + Vector((math.cos(2 * math.pi * j / 8) * rr, math.sin(2 * math.pi * j / 8) * rr, 0.0))) for j in range(8)])
        rings_into(bmfor(IGUANA), rs)
        ellipsoid(bmfor(IGUANA), Matrix.Translation(pts[1] + Vector((0.0, 0.0, -0.01 * s))) @ Matrix.Rotation(yaw, 4, 'Z'), (0.06 * s, 0.045 * s, 0.022 * s), 8, 6)


IGUANAS = 0
for k, (x, y, yaw0, bend, sz) in enumerate(((-3.0, -1.55, 0.4, 1.0, 1.35), (-2.75, 2.15, -0.5, 1.0, 1.35), (-3.4, 3.2, 2.0, -1.0, 1.1))):
    for step in range(24):                       # turned until all of it lies on the rock
        yaw = yaw0 + ((step + 1) // 2) * 0.26 * (1 if step % 2 else -1)
        if iguana_fits(x, y, yaw, sz, bend):
            iguana(k, x, y, yaw, s=sz, bend=bend)
            IGUANAS += 1
            break
print(f'IGUANAS placed: {IGUANAS}')


# ------------------------------------------------------------------ a driftwood log on the sand
def log(name, pts, r0, r1):
    rs = []
    for i, p in enumerate(pts):
        a = Vector(pts[max(0, i - 1)])
        b = Vector(pts[min(len(pts) - 1, i + 1)])
        t = (b - a).normalized()
        side = Vector((0.0, 0.0, 1.0)).cross(t).normalized()
        up = t.cross(side)
        rr = r0 + (r1 - r0) * i / (len(pts) - 1)
        c = Vector(p)
        rs.append([W @ (c + side * math.cos(2 * math.pi * j / 10) * rr + up * math.sin(2 * math.pi * j / 10) * rr) for j in range(10)])
    rings_into(bmfor(DRIFT), rs)


lp = [(1.2 + 0.4 * i, -4.0 - 0.1 * i + 0.06 * math.sin(i), 0.0) for i in range(5)]
lp = [(x, y, ground(x, y) + 0.1) for x, y, _ in lp]
log('pbLog', lp, 0.13, 0.08)
log('pbLogBranch', [lp[2], (lp[2][0] + 0.25, lp[2][1] - 0.4, lp[2][2] + 0.02), (lp[2][0] + 0.35, lp[2][1] - 0.75, lp[2][2])], 0.06, 0.03)

# ------------------------------------------------------------------ build what was gathered
for name, (bm, mat) in BMS.items():
    soft = mat in (PAD, LION, IGUANA, SKIN, FLOWER, SALT, DARK, DRIFT, BARK)
    finish(name + 'Parts', bm, mat, smooth_sides=False, smooth_all=soft)
render('post-office-bay')
