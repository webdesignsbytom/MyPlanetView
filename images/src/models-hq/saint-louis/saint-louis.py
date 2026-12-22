# The island of Saint-Louis, Senegal, in the high-quality look (hq.py, parts.py), laid out in metres: the
# Faidherbe Bridge, the steel bridge from the mainland to the island over the Senegal River. Its spans of
# riveted trusses painted silver-grey, their top chords curving up over each span, the verticals and
# crossed diagonals between, the bracing over the roadway; the road deck and the footways along it; the
# steel piers standing in the river in pairs, the masonry abutments at the banks; the river under it with
# the painted pirogues of the fishermen, the sandy banks and their quays, palms and people. The bridge is
# drawn with three spans where it has eight, and the island's colonial houses are left out.
# The ground is one piece with the base (ground_tile): the river runs out over the edge.
# Run: blender -b --factory-startup -P saint-louis.py -- saint-louis-1024.png 1024 saint-louis.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5304)
PL = Plan(0.027, origin=(0.0, 0.0))
S = PL.S
M['slSteel'] = material('slSteel', '#b7bcc2', 0.45, vary='#a9aeb4', vary_scale=20, metallic=0.4)
M['slDeck'] = material('slDeck', '#6c6a6e', 0.85, vary='#605e62', vary_scale=40, bump=0.2, bump_scale=300)
M['slWalk'] = material('slWalk', '#a39d93', 0.85, vary='#958f85', vary_scale=40, bump=0.2, bump_scale=300)
M['slRiver'] = material('slRiver', '#4f7f84', 0.08, vary='#5a8b8f', vary_scale=5, bump=0.05, bump_scale=30, coat=0.5)
M['slSand'] = material('slSand', '#d8c49b', 0.92, vary='#cbb68b', vary_scale=24, bump=0.4, bump_scale=300)
M['slQuay'] = masonry('slQuay', '#b9ab92', '#8e8270', scale=90, rough=0.85, vary='#ab9d84')
M['slPalm'] = material('slPalm', '#4f8a36', 0.8, vary='#457a2f', vary_scale=14, bump=0.3, bump_scale=90)
M['slTrunk'] = material('slTrunk', '#8f7a60', 0.85, vary='#806b53', vary_scale=20, bump=0.3, bump_scale=200)
HULLS = [material(f'slHull{k}', c, 0.6, vary=c, vary_scale=20) for k, c in enumerate(('#2f6fb3', '#d24a3a', '#e8b83a', '#3f9a5a', '#f2efe6'))]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


XA = 47.0                                   # the abutments, where the banks rise from the river


def g(x, y):
    """Metres above the river: the banks rising beyond the abutments to their quays."""
    return 2.6 * smooth((abs(x) - XA + 1.0) / 2.0) + 0.4 * smooth((abs(x) - XA - 4.0) / 6.0)


def H(x, y):
    return g(x / S + PL.ox, y / S + PL.oy) * S


def pick(z, nz, x, y):
    if z < 0.25 * S:
        return 0
    if nz < 0.75:
        return 2
    return 1


land = ground_tile(H, [M['slRiver'], M['slSand'], M['slQuay']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
STEEL = bmesh.new()


def beam(p0, p1, w, d=None):
    """A steel member from p0 to p1 (metres), w by d metres in section."""
    a, b = PL.p(*p0), PL.p(*p1)
    v = b - a
    if v.length < 1e-6:
        return
    rot = v.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    m = Matrix.Translation((a + b) / 2) @ rot @ Matrix.Diagonal((w * S, (d or w) * S, v.length, 1.0))
    bmesh.ops.create_cube(STEEL, size=1.0, matrix=m)


# ------------------------------------------------------------------ the spans: curved trusses, deck, bracing
ZD = 6.8                                    # the deck's top above the river
TY = 5.2                                    # the trusses' half spacing
SPANS = [(-XA, -16.1), (-14.9, 14.9), (16.1, XA)]
for xa, xb in SPANS:
    L = xb - xa
    n = max(8, int(round(L / 3.6)))

    def top(t):
        return ZD + 1.8 + 5.4 * math.sin(math.pi * t) ** 0.85

    for sy in (-1, 1):
        y = sy * TY
        pts_b = [(xa + L * k / n, y, ZD - 0.4) for k in range(n + 1)]
        pts_t = [(xa + L * k / n, y, top(k / n)) for k in range(n + 1)]
        for k in range(n):
            beam(pts_b[k], pts_b[k + 1], 0.6, 0.9)
            beam(pts_t[k], pts_t[k + 1], 0.6, 0.7)
        for k in range(n + 1):
            beam(pts_b[k], pts_t[k], 0.35, 0.5)
        for k in range(n):
            beam(pts_b[k], pts_t[k + 1], 0.22, 0.3)
            beam(pts_t[k], pts_b[k + 1], 0.22, 0.3)
    for k in range(1, n):
        t = k / n
        if top(t) > ZD + 5.4:
            beam((xa + L * t, -TY, top(t)), (xa + L * t, TY, top(t)), 0.35, 0.4)
            if k % 2 == 0 and k < n - 1:
                t2 = (k + 1) / n
                beam((xa + L * t, -TY, top(t)), (xa + L * t2, TY, top(t2)), 0.18, 0.2)
                beam((xa + L * t, TY, top(t)), (xa + L * t2, -TY, top(t2)), 0.18, 0.2)
    K.box('deck', xa, -TY + 0.4, xb, TY - 0.4, ZD - 0.5, ZD)
    for sy in (-1, 1):
        K.box('walk', xa, sy * (TY + 0.5), xb, sy * (TY + 2.6), ZD - 0.2, ZD + 0.1)
        K.box('steelx', xa, sy * (TY + 2.5), xb, sy * (TY + 2.7), ZD + 0.1, ZD + 1.1)
    K.box('steelx', xa, -TY - 2.6, xb, TY + 2.6, ZD - 1.4, ZD - 0.5)

# ------------------------------------------------------------------ the piers in the river, the abutments on the banks
for xp in (-15.5, 15.5):
    for sy in (-1, 1):
        cylinder(f'pier{xp}{sy}', M['slSteel'], 1.5 * S, (ZD - 1.4 + 0.5) * S, PL.p(xp, sy * TY, -0.5), segs=24)
        cylinder(f'pierCap{xp}{sy}', M['slSteel'], 1.8 * S, 0.5 * S, PL.p(xp, sy * TY, ZD - 1.9), segs=24)
    beam((xp, -TY, 1.5), (xp, TY, 4.6), 0.4)
    beam((xp, TY, 1.5), (xp, -TY, 4.6), 0.4)
for sx in (-1, 1):
    K.box('quay', sx * (XA - 1.2), -TY - 4.0, sx * (XA + 4.5), TY + 4.0, -0.5, ZD - 1.4)
    K.box('walk', sx * (XA - 1.2), -TY - 2.6, sx * (XA + 4.5), TY + 2.6, ZD - 1.4, ZD - 0.5)
    K.box('deck', sx * XA, -TY + 0.4, sx * (XA + 4.5), TY - 0.4, ZD - 0.5, ZD)
finish('trusses', STEEL, M['slSteel'], smooth_sides=False)


# ------------------------------------------------------------------ the pirogues: long painted canoes, pointed and raised at both ends
def pirogue(name, x, y, a, L, B, mat, stripe):
    c, s_ = math.cos(a), math.sin(a)

    def w(u, v, z):
        return PL.p(x + c * u - s_ * v, y + s_ * u + c * v, z).to_tuple()
    rings = []
    for k in range(13):
        t = k / 12
        u = -L / 2 + L * t
        b = B * max(0.06, math.sin(math.pi * t) ** 0.7)
        rise = 0.9 * (2 * t - 1) ** 4
        rings.append([w(u, -b, 0.75 + rise), w(u, -0.6 * b, -0.15 + rise * 0.6), w(u, 0.6 * b, -0.15 + rise * 0.6), w(u, b, 0.75 + rise)])
    loft(name, mat, rings, smooth=False)
    srings = [[w(-L / 2 + L * k / 12, -(B * max(0.06, math.sin(math.pi * k / 12) ** 0.7) + 0.04), 0.55 + 0.9 * (2 * k / 12 - 1) ** 4),
               w(-L / 2 + L * k / 12, -(B * max(0.06, math.sin(math.pi * k / 12) ** 0.7) + 0.04), 0.78 + 0.9 * (2 * k / 12 - 1) ** 4),
               w(-L / 2 + L * k / 12, B * max(0.06, math.sin(math.pi * k / 12) ** 0.7) + 0.04, 0.78 + 0.9 * (2 * k / 12 - 1) ** 4),
               w(-L / 2 + L * k / 12, B * max(0.06, math.sin(math.pi * k / 12) ** 0.7) + 0.04, 0.55 + 0.9 * (2 * k / 12 - 1) ** 4)] for k in range(1, 12)]
    loft(name + 'Stripe', stripe, srings, smooth=False)


BOATS = [(-30.0, -15.0, 0.25, 0, 2), (-22.0, -25.0, -0.15, 1, 4), (5.0, -19.0, 0.4, 2, 0), (27.0, -14.0, -0.3, 3, 1), (-4.0, 18.0, 0.1, 4, 1),
         (28.0, 20.0, 0.5, 0, 3), (-34.0, 12.0, -0.2, 2, 1), (12.0, -30.0, 1.2, 1, 2), (-10.0, -33.0, 0.05, 3, 4), (34.0, -27.0, -0.6, 4, 0)]
for k, (x, y, a, m1, m2) in enumerate(BOATS):
    if PL.r(x, y) < PL.reach - 7.0:
        pirogue(f'pirogue{k}', x, y, a, rng.uniform(11.0, 14.0), 0.9, HULLS[m1], HULLS[m2])

# ------------------------------------------------------------------ palms on the banks, people on the bridge
for k, (x, y) in enumerate(((-50.5, -10.0), (-49.5, 11.5), (50.5, -9.5), (49.0, 12.5))):
    if PL.r(x, y) < PL.reach - 2.0:
        K.palm(x, y, rng.uniform(9.0, 11.0), g(x, y), name=f'palm{k}')
K.people([(rng.uniform(-40.0, 40.0), rng.choice((-1, 1)) * rng.uniform(6.0, 7.4), ZD + 0.1) for _ in range(8)]
         + [(rng.uniform(-54.0, -51.0), rng.uniform(-6.0, 6.0), 3.0) for _ in range(3)], PL.people_scale(), seed=5304)

K.build({'deck': M['slDeck'], 'walk': M['slWalk'], 'steelx': M['slSteel'], 'quay': M['slQuay'], 'palm': M['slPalm'], 'trunk': M['slTrunk']})

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('saint-louis')
