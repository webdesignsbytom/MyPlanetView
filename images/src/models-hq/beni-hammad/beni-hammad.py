# The Al Qal'a of Beni Hammad in Algeria in the high-quality look (hq.py, parts.py), laid out in metres (the
# mosque's enclosure drawn closer in): the ruined first capital of the Hammadid emirs on the slopes of the
# Hodna mountains, and the minaret of its Great Mosque, the one thing still standing. The square tower of
# coursed rubble on its dressed-stone plinth, its top broken off; its face to the courtyard divided by
# raised strips into three tall panels: in the middle, the doorway up its steps, a little horseshoe window,
# a tall blind niche under a polylobed arch, a horseshoe window, and the scalloped shell niche near the top;
# in the side panels stacked narrow niches, round, horseshoe and lobed; string courses across, a few green
# and ochre glazed tiles left in the spandrels; slit windows lighting the stair on its sides. Round it the
# mosque's broken walls of rubble, the courtyard's worn flagstones, and the rows of pier stumps of the
# prayer hall with fallen blocks among them; a path through the ruins, visitors; the mountain rising behind
# with its limestone ledges, scrub and Aleppo pines, cut straight at the base's edge with its beds of
# limestone and marl down the side. Turned a little towards the camera.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P beni-hammad.py -- beni-hammad-1024.png 1024 beni-hammad.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
rng = random.Random(1007)
PL = Plan(0.066, origin=(0.0, 3.0))
S = PL.S

M['bhRubble'] = cavity(rubble('bhRubble', '#bea67f', '#7c6a52', 0.5, 0.28, S, vary='#ab926b'), 0.02, 0.5)
M['bhDressed'] = cavity(material('bhDressed', '#cdb68f', 0.85, vary='#c0a780', vary_scale=14, bump=0.25, bump_scale=200), 0.02, 0.5)
M['bhNiche'] = cavity(material('bhNiche', '#7a654b', 0.95, vary='#6c5940', vary_scale=20, bump=0.3, bump_scale=200), 0.03, 0.55)
M['bhDark'] = material('bhDark', '#30271e', 0.95)
M['bhTile'] = material('bhTile', '#3f7b5b', 0.35, vary='#356b4f', vary_scale=30)
M['bhTileOchre'] = material('bhTileOchre', '#c39b47', 0.4, vary='#b38b3d', vary_scale=30)
M['bhRuin'] = cavity(rubble('bhRuin', '#b49b77', '#776550', 0.5, 0.3, S, vary='#a28a66'), 0.02, 0.5)
M['bhSteppe'] = material('bhSteppe', '#a9a46a', 0.92, vary='#97995c', vary_scale=9, bump=0.4, bump_scale=300)
M['bhEarth'] = material('bhEarth', '#a88f6c', 0.95, vary='#9a8261', vary_scale=12, bump=0.4, bump_scale=260)
M['bhFlags'] = cavity(rubble('bhFlags', '#c2b49a', '#8f8270', 0.9, 0.9, S, vary='#b1a389', joint=0.05), 0.02, 0.6)
M['bhRock'] = cavity(material('bhRock', '#a59d8e', 0.9, vary='#8f877a', vary_scale=6, bump=0.7, bump_scale=60), 0.03, 0.5)
M['bhPath'] = material('bhPath', '#cfc3a6', 0.95, vary='#c1b597', vary_scale=20, bump=0.4, bump_scale=400)
M['bhSoil'] = material('bhSoil', '#6e5840', 0.95, vary='#7a6449', vary_scale=12, bump=0.4, bump_scale=120)
M['bhLime'] = cavity(banded(material('bhLime', '#b3a993', 0.9, vary='#bfb59f', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.006, strength=0.3), 0.03, 0.5)
M['bhMarl'] = banded(material('bhMarl', '#998a72', 0.92, vary='#a4957c', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.005, strength=0.25)
M['bhScrub'] = material('bhScrub', '#4f5f34', 0.9, vary='#5a6a3a', vary_scale=14, bump=0.5, bump_scale=110)
M['bhScrubLight'] = material('bhScrubLight', '#6b7642', 0.9, vary='#76804a', vary_scale=14, bump=0.5, bump_scale=110)
M['bhPine'] = material('bhPine', '#40603a', 0.88, vary='#4a6b40', vary_scale=14, bump=0.45, bump_scale=90)


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def patches(x, y, scale, seed):
    """A smooth field, 0 to 1, for clumps and patches."""
    return 0.5 + 0.5 * noise.noise(Vector((x * scale + seed, y * scale - seed, 0.37 * seed)))


MX, MY0, MY1 = 19.3, -40.0, 8.3          # the mosque's inner faces: its side walls at x = +-MX, the north wall's inner face at MY1
CY0 = -5.0                               # the prayer hall's front, the courtyard's south side
PATH = [(11.5, -24.0), (8.5, -14.0), (4.2, -6.5), (1.6, 1.0), (0.0, 4.4)]


def seg_dist(X, Y, pts):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(X - ax - t * dx, Y - ay - t * dy))
    return best


def inside(X, Y):
    """How far inside the mosque's walls a point is (metres, negative outside)."""
    return min(MX - abs(X), MY1 - Y)


# ------------------------------------------------------------------ the ground: the mosque's floor, the mountain behind, a fall to the front
def gh(X, Y):
    out = ease(-inside(X, Y) / 3.0)
    hill = 7.5 * ease((Y - 12.0) / 14.0) + 1.3 * math.sin(X * 0.21 + 1.0) * ease((Y - 11.0) / 8.0) + 1.4 * ease((abs(X) - 20.0) / 6.0)
    rough = 0.35 * math.sin(X * 0.7 + Y * 0.4) + 0.25 * math.sin(X * 0.33 - Y * 0.9)
    fall = -0.9 * ease((-Y - 14.0) / 10.0)
    return (hill + rough) * out + fall + 0.06 * math.sin(X * 1.3 + Y * 0.8) * (1.0 - out)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


NAMES = ['bhSteppe', 'bhEarth', 'bhFlags', 'bhRock', 'bhPath', 'bhSoil', 'bhLime', 'bhMarl']
STEPPE, EARTH, FLAGS, ROCK, PATHS, SOIL, LIME, MARL = range(len(NAMES))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if nz < 0.8 and patches(X, Y, 0.25, 2.2) > 0.5 or Y > 13.0 and patches(X, Y, 0.3, 6.1) > 0.74:
        return ROCK                                         # limestone ledges on the mountain
    if seg_dist(X, Y, PATH) < 0.9 + 0.15 * math.sin(X * 1.7):
        return PATHS
    if inside(X, Y) > 0.0:
        if Y > CY0 + 0.5 and patches(X, Y, 0.45, 3.3) > 0.4:
            return FLAGS                                    # the courtyard's worn flagstones, in patches
        return STEPPE if patches(X, Y, 0.35, 8.8) > 0.5 else EARTH
    return STEPPE


def side(z, x, y):
    """The cut down the base's edge: the ground's own cover, its soil, then beds of limestone and marl."""
    top = gh(*plan_of(x, y)) * S
    if z > top - 0.01:
        return pick(z, 1.0, x, y)
    if z > top - 0.03:
        return SOIL
    u = z + 0.012 * math.sin(math.atan2(y, x) * 4.0 + 0.6)
    return MARL if math.sin(u * 95.0) + 0.5 * math.sin(u * 230.0 + 1.0) > 0.6 else LIME


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M[n] for n in NAMES], pick, rings=340, segs=1000, side=side, side_rows=32)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ arch outlines, as (u, z) points from z 0
def horseshoe(w, h, steps=14):
    """A horseshoe arch: jambs w apart, the arc bulging past them and closing over the top at h."""
    a = w / 2
    beta = math.radians(24.0)
    rho = a / math.cos(beta)
    zc = h - rho
    arc = [(rho * math.cos(t), zc + rho * math.sin(t)) for t in [-beta + (math.pi + 2 * beta) * k / steps for k in range(steps + 1)]]
    return [(a, 0.0)] + arc + [(-a, 0.0)]


def lobed(w, h, lobes=5, steps=60):
    """A polylobed arch: its intrados scalloped into `lobes` lobes between cusps."""
    a = w / 2
    zs = h - a
    arc = [(a * (0.84 + 0.16 * abs(math.sin(lobes * t))) * math.cos(t), zs + a * (0.84 + 0.16 * abs(math.sin(lobes * t))) * math.sin(t))
           for t in [math.pi * k / steps for k in range(steps + 1)]]
    return [(a, 0.0), (a, zs)] + arc + [(-a, zs), (-a, 0.0)]


def round_arch(w, h, steps=16):
    a = w / 2
    return [(a, 0.0)] + [(a * math.cos(t), h - a + a * math.sin(t)) for t in [math.pi * k / steps for k in range(steps + 1)]] + [(-a, 0.0)]


def lifted(pts, du, dz):
    return [(u + du, z + dz) for u, z in pts]


# ------------------------------------------------------------------ the minaret
TX, TY, TH, HW = 0.0, 9.0, 22.4, 3.25    # its middle, the broken top's floor, its half width
FACES = {'south': (TX, TY - HW, 0.0, -1.0), 'west': (TX - HW, TY, -1.0, 0.0), 'east': (TX + HW, TY, 1.0, 0.0), 'north': (TX, TY + HW, 0.0, 1.0)}


def strip(face, u0, u1, z0, z1, d1, role='dressed'):
    x, y, nx, ny = FACES[face]
    K.relief(role, x, y, nx, ny, -0.1, d1, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])


def niche(face, u, z, w, h, shape, frame=0.32, role='niche', d_frame=0.26):
    """A blind niche (or, with role 'dark', an opening) at u along a face, its foot at z: its shadowed
    back, and a raised frame round it following its arch."""
    x, y, nx, ny = FACES[face]
    inner = shape(w, h)
    K.relief(role, x, y, nx, ny, -0.1, 0.03, lifted(inner, u, z))
    outer = round_arch(w + 2 * frame, h + frame) if shape is lobed else shape(w + 2 * frame, h + frame)
    K.relief('dressed', x, y, nx, ny, -0.1, d_frame, lifted(outer, u, z) + list(reversed(lifted(inner, u, z))))


def plaque(face, u, z, r, role, sides=4):
    """A glazed tile left in a spandrel: a square set on its point, or a little round boss."""
    x, y, nx, ny = FACES[face]
    K.relief(role, x, y, nx, ny, -0.1, 0.12, [(u + r * math.cos(math.pi / 2 + 2 * math.pi * k / sides), z + r * math.sin(math.pi / 2 + 2 * math.pi * k / sides)) for k in range(sides)])


K.box('rubble', TX - HW, TY - HW, TX + HW, TY + HW, -0.5, TH)
OUT = [(TX - HW, TY - HW), (TX + HW, TY - HW), (TX + HW, TY + HW), (TX - HW, TY + HW)]
K.plinth('dressed', OUT, h=0.9, out=0.25)
# the broken top: the walls round the stair's well standing to uneven heights over its floor, each face's
# stretch running on over the corner at its far end, so no two meet face to face
for face, (x, y, nx, ny) in FACES.items():
    u = 1.0 - HW
    while u < HW - 0.2:
        du = min(HW - u, rng.uniform(0.7, 1.5))
        hh = TH + rng.uniform(0.3, 2.3) * (0.4 + 0.6 * abs(math.sin(u * 0.9 + len(face))))
        K.relief('rubble', x, y, nx, ny, -1.0, 0.0, [(u, TH), (u + du, TH), (u + du, hh + rng.uniform(-0.25, 0.25)), (u, hh)])
        u += du
# the face to the courtyard: three tall panels between raised strips, string courses across
for s in (-1.0, 1.0):                                              # the edge strips wrap the corners, over the sides' own
    strip('south', s * 2.65, s * (HW + 0.32), 0.9, TH - 0.4, 0.45)
    strip('south', s * 1.05, s * 1.45, 0.9, TH - 0.6, 0.36)
for z in (7.0, 14.0):
    strip('south', -HW - 0.38, HW + 0.38, z, z + 0.35, 0.42)
strip('south', -HW - 0.38, HW + 0.38, TH - 1.3, TH - 0.9, 0.42)
# the middle panel: the doorway up its steps, a horseshoe window, the lobed niche, a horseshoe window, the shell niche
niche('south', 0.0, 0.9, 1.2, 2.6, horseshoe, role='dark')
for k in range(3):
    K.box('dressed', -1.0, TY - HW - 0.55 - 0.5 * (2 - k), 1.0, TY - HW - 0.2, -0.3, 0.29 * (k + 1))
niche('south', 0.0, 4.3, 0.7, 1.6, horseshoe, frame=0.22, role='dark')
niche('south', 0.0, 7.9, 1.6, 5.3, lobed)
niche('south', 0.0, 14.9, 0.9, 2.4, horseshoe, frame=0.25, role='dark')
niche('south', 0.0, 18.3, 1.7, 3.0, lambda w, h: lobed(w, h, lobes=9))
x, y, nx, ny = FACES['south']
for k in range(9):                                                  # the shell's ribs, fanning up from its foot
    a = math.pi * (k + 0.5) / 9
    c, s_ = math.cos(a), math.sin(a)
    K.relief('dressed', x, y, nx, ny, -0.1, 0.13, [(0.06 * s_, 19.75 - 0.06 * c), (0.62 * c + 0.05 * s_, 19.75 + 0.62 * s_ - 0.05 * c),
                                                   (0.62 * c - 0.05 * s_, 19.75 + 0.62 * s_ + 0.05 * c), (-0.06 * s_, 19.75 + 0.06 * c)])
# the side panels: stacked narrow niches
for s in (-1.0, 1.0):
    u = s * 2.05
    niche('south', u, 1.6, 0.7, 3.4, round_arch, frame=0.2)
    niche('south', u, 7.9, 0.7, 5.0, round_arch, frame=0.2)
    niche('south', u, 14.9, 0.7, 2.6, horseshoe, frame=0.2)
    niche('south', u, 18.5, 0.75, 2.6, lambda w, h: lobed(w, h, lobes=3), frame=0.2)
# the glazed tiles left in the spandrels
for u, z, r, role, n in ((-0.85, 13.2, 0.16, 'tile', 4), (0.85, 13.2, 0.16, 'tile', 4), (-0.85, 21.1, 0.14, 'ochre', 12), (0.85, 21.1, 0.14, 'ochre', 12),
                         (-0.7, 17.3, 0.13, 'tile', 4), (0.7, 17.3, 0.13, 'tile', 4), (-0.45, 6.25, 0.12, 'ochre', 12), (0.45, 6.25, 0.12, 'ochre', 12)):
    plaque('south', u, z, r, role, n)
# the sides: raised edge strips, slit windows up the stair, a few small niches
for face in ('west', 'east', 'north'):
    for s in (-1.0, 1.0):
        strip(face, s * 2.75, s * HW, 0.9, TH - 0.4, 0.3)
    strip(face, -HW, HW, 14.0, 14.35, 0.36)
    for k, z in enumerate((2.6, 6.0, 9.4, 12.6, 16.0, 19.4)):
        niche(face, 0.9 * (1 if k % 2 else -1), z, 0.32, 1.0, round_arch, frame=0.14, role='dark', d_frame=0.18)
    niche(face, 0.0, 15.2, 1.2, 2.4, horseshoe, frame=0.22)

# ------------------------------------------------------------------ the mosque's broken walls
def ruin_wall(ax, ay, bx, by, thick, h0, h1, seed):
    """A wall of rubble standing to ragged heights between h0 and h1, in stretches, cut at the base's edge."""
    wr = random.Random(seed)
    length = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / length, (by - ay) / length
    t = 0.0
    while t < length - 0.3:
        dt = min(length - t, wr.uniform(1.4, 3.2))
        if wr.random() < 0.88:
            hh = wr.uniform(h0, h1)
            p0, p1 = (ax + ux * t, ay + uy * t), (ax + ux * (t + dt), ay + uy * (t + dt))
            gx, gy = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
            z0 = gh(gx, gy) - 0.4
            K.clipped('ruin', [(p0[0] - uy * thick / 2, p0[1] + ux * thick / 2), (p1[0] - uy * thick / 2, p1[1] + ux * thick / 2),
                               (p1[0] + uy * thick / 2, p1[1] - ux * thick / 2), (p0[0] + uy * thick / 2, p0[1] - ux * thick / 2)], z0, z0 + 0.4 + hh, margin=0.008)
            if hh > 1.0 and wr.random() < 0.5:                      # a broken step on its top
                e = wr.uniform(0.3, 0.6) * dt
                K.clipped('ruin', [(p0[0] - uy * thick * 0.3, p0[1] + ux * thick * 0.3), (p0[0] + ux * e - uy * thick * 0.3, p0[1] + uy * e + ux * thick * 0.3),
                                   (p0[0] + ux * e + uy * thick * 0.3, p0[1] + uy * e - ux * thick * 0.3), (p0[0] + uy * thick * 0.3, p0[1] - ux * thick * 0.3)],
                          z0 + 0.3 + hh, z0 + 0.4 + hh + wr.uniform(0.3, 0.7), margin=0.008)
        t += dt


ruin_wall(-30.0, MY1 + 0.7, TX - HW - 0.1, MY1 + 0.7, 1.4, 1.2, 3.4, 1)
ruin_wall(TX + HW + 0.1, MY1 + 0.7, 30.0, MY1 + 0.7, 1.4, 1.2, 3.4, 2)
for s in (-1.0, 1.0):
    ruin_wall(s * (MX + 0.7), MY1 + 1.4, s * (MX + 0.7), MY0, 1.4, 0.4, 2.2, 3 + int(s))
ruin_wall(-MX, CY0, -2.0, CY0, 1.0, 0.3, 1.1, 7)                    # the prayer hall's front, open in the middle
ruin_wall(2.0, CY0, MX, CY0, 1.0, 0.3, 1.1, 8)

# ------------------------------------------------------------------ the prayer hall's pier stumps and fallen blocks, a few stones in the courtyard
for i in range(1, 13):
    X = -MX + 2.97 * i
    for Y in (CY0, CY0 - 3.6, CY0 - 7.2, CY0 - 10.8, CY0 - 14.4):
        if PL.r(X, Y) > PL.reach - 1.6 or seg_dist(X, Y, PATH) < 1.6 or rng.random() < 0.15:
            continue
        hh = rng.uniform(0.25, 1.7)
        z = gh(X, Y)
        K.turned_box('ruin', X, Y, 0.95, 0.95, z - 0.4, z + hh, rng.uniform(-0.06, 0.06))
        if rng.random() < 0.35:
            a = rng.uniform(0, math.tau)
            bx, by = X + 1.2 * math.cos(a), Y + 1.2 * math.sin(a)
            if seg_dist(bx, by, PATH) > 1.4 and PL.r(bx, by) < PL.reach - 1.6:
                zb = gh(bx, by)
                K.turned_box('ruin', bx, by, rng.uniform(0.6, 1.0), rng.uniform(0.4, 0.6), zb - 0.15, zb + rng.uniform(0.3, 0.5), a)
for k in range(9):
    X, Y = rng.uniform(-15.0, 15.0), rng.uniform(CY0 + 2.0, MY1 - 2.0)
    if math.hypot(X - TX, Y - TY) > 6.0 and seg_dist(X, Y, PATH) > 1.4:
        zb = gh(X, Y)
        K.turned_box('dressed', X, Y, rng.uniform(0.6, 1.1), rng.uniform(0.4, 0.7), zb - 0.15, zb + rng.uniform(0.3, 0.55), rng.uniform(0, math.tau))

# ------------------------------------------------------------------ the mountain's scrub in clumps, its Aleppo pines
SCRUB, SCRUB_LIGHT, PINES = [], [], []
TRUNKS = bmesh.new()
for k in range(5000):
    X, Y = rng.uniform(-24.0, 24.0), rng.uniform(-20.0, 27.0)
    if PL.r(X, Y) > PL.reach - 1.8 or inside(X, Y) > -1.6 or seg_dist(X, Y, PATH) < 1.8 or math.hypot(X - TX, Y - TY) < 6.5:
        continue
    z = gh(X, Y)
    clump = patches(X, Y, 0.22, 4.4) * 0.7 + patches(X, Y, 0.8, 9.2) * 0.3
    roll = rng.random()
    if roll < (clump - 0.5) * 0.35:                                    # a bush of juniper and lentisk: a few crowns run together
        dark = rng.random() < 0.7
        for j in range(rng.randint(3, 6)):
            a, e = rng.uniform(0, math.tau), rng.uniform(0.0, 0.9)
            bx, by = X + e * math.cos(a), Y + e * math.sin(a)
            r = rng.uniform(0.45, 0.85)
            (SCRUB if dark else SCRUB_LIGHT).append((PL.p(bx, by, gh(bx, by) + r * 0.3), r * S, 0.65))
    elif Y > 11.0 and roll > 0.988 and clump > 0.45 and PL.r(X, Y) < PL.reach - 3.0:
        h = rng.uniform(5.5, 7.5)
        bmesh.ops.create_cone(TRUNKS, cap_ends=True, segments=8, radius1=0.22 * S, radius2=0.12 * S, depth=h * 0.8 * S,
                              matrix=Matrix.Translation(PL.p(X + 0.2, Y, z + h * 0.4 - 0.2)) @ Matrix.Rotation(0.06, 4, 'Y'))
        for j in range(5):
            a = j * math.tau / 5 + rng.uniform(-0.3, 0.3)
            PINES.append((PL.p(X + 0.4 + 1.1 * math.cos(a), Y + 1.1 * math.sin(a), z + h * rng.uniform(0.78, 0.9)), rng.uniform(1.0, 1.4) * S, 0.5))
        PINES.append((PL.p(X + 0.4, Y, z + h * 0.97), 1.3 * S, 0.5))
finish('pineTrunks', TRUNKS, M['trunk'], smooth_sides=False)
blob_cloud('scrub', M['bhScrub'], SCRUB)
blob_cloud('scrubLight', M['bhScrubLight'], SCRUB_LIGHT)
blob_cloud('pines', M['bhPine'], PINES)

# ------------------------------------------------------------------ visitors
K.people([(x, y, gh(x, y)) for x, y in ((9.6, -18.0), (6.9, -11.0), (3.6, -4.0), (1.2, 2.2), (-2.4, 3.4), (-6.0, 0.5), (7.5, 1.0), (-9.0, -8.5))],
         PL.people_scale(), seed=1007)

K.build({'rubble': M['bhRubble'], 'dressed': M['bhDressed'], 'niche': M['bhNiche'], 'dark': M['bhDark'], 'tile': M['bhTile'], 'ochre': M['bhTileOchre'],
         'ruin': M['bhRuin']})
R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('beni-hammad')
