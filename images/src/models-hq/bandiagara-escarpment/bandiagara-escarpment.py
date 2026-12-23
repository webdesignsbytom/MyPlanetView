# The Cliff of Bandiagara (Land of the Dogons), Mali, in the high-quality look (hq.py, parts.py, scenery.py), laid out
# in metres and kept low: a Dogon village under the escarpment as a museum model. The sandstone cliff runs across the
# back in its beds, buttresses and gullies, talus heaped below; tucked into a ledge halfway up its face, the old Tellem
# dwellings and granaries, small mud towers in the shadow of the overhang. At its foot the village climbs the talus:
# flat-roofed mud houses in walled clusters and the tall square granaries under their thatched hats, two tiers of
# millet stalks with a topknot; the toguna, the men's shelter with its thick roof of stalks on stout pillars, stands
# in front. Out on the sandy plain grow millet in drifts and two old baobabs, acacias in clumps; villagers go about.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P bandiagara-escarpment.py -- bandiagara-escarpment-1024.png 1024 bandiagara-escarpment.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.03, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(6505)
CLIFF_H = 0.42                                      # the escarpment's height, tile units (about 14 m)

land = Land(grass=('#c7a176', '#bf9a6f'), earth='#a9805a', cut='#8f6a48')
cliff(land, [(-1.35, 0.3), (-0.75, 0.4), (-0.15, 0.46), (0.45, 0.42), (1.0, 0.34), (1.35, 0.22)], height=CLIFF_H, seed=17,
      colours=('#b48d68', '#c29d78', '#a07a58', '#b89472'), talus='#a8865f', back=0.6)
land.build()
K = Kit(PL)


def gz(x, y, r=0.0):
    return land.ground(x * S, y * S, r * S) / S


def flat(x, y, r):
    """Whether a footprint of radius r metres stands on ground gentle enough to build on, below the cliff."""
    return land.slope(x * S, y * S) < 0.45 and gz(x, y) < 3.5 and PL.r(x, y) < PL.reach - r - 2.0


# ------------------------------------------------------------------ materials
MUD = cavity(material('bdMud', '#a87c55', 0.95, vary='#9c714c', vary_scale=60, bump=0.5, bump_scale=500), 0.03, 0.5)
MUD_LIGHT = cavity(material('bdMudLight', '#b98d63', 0.95, vary='#ad8159', vary_scale=60, bump=0.5, bump_scale=500), 0.03, 0.5)
THATCH = cavity(material('bdThatch', '#bfa064', 0.95, vary='#b0915a', vary_scale=200, bump=0.9, bump_scale=900), 0.03, 0.45)
DARK = material('bdDark', '#2e241c', 0.85)
TIMBER = material('bdTimber', '#6a5440', 0.85, vary='#5e4a38', vary_scale=60)
BARK = cavity(material('bdBaobab', '#9d8a7a', 0.85, vary='#8f7d6e', vary_scale=120, bump=0.7, bump_scale=500), 0.03, 0.5)
LEAF = material('bdBaobabLeaf', '#6f8f3e', 0.85, vary='#7a9a46', vary_scale=60, bump=0.4, bump_scale=120)


# ------------------------------------------------------------------ the granaries' thatched hats
def thatch_hat(name, x, y, z, r, h, seed, tops):
    """A granary's hat of millet stalks: a lower tier flaring to a ragged eave, a step, an upper tier, a tufted
    topknot (into tops); leaning a little; never a smooth cone."""
    pr = random.Random(seed)
    tilt = (pr.uniform(-0.08, 0.08), pr.uniform(-0.08, 0.08))
    rings = []
    for rf, hf, jag in ((1.08, 0.0, 0.16), (1.0, 0.1, 0.1), (0.8, 0.38, 0.05), (0.62, 0.48, 0.02), (0.74, 0.48, 0.14), (0.68, 0.56, 0.08),
                        (0.46, 0.76, 0.04), (0.22, 0.92, 0.02), (0.07, 1.0, 0.0)):
        ring = []
        for j in range(24):
            th = 2 * math.pi * j / 24
            rr = r * rf * (1.0 + jag * (0.5 * math.sin(9.0 * th + seed) + pr.uniform(-0.5, 0.5)))
            ring.append(PL.p(x + rr * math.cos(th) + tilt[0] * hf * h, y + rr * math.sin(th) + tilt[1] * hf * h, z + hf * h))
        rings.append(ring)
    loft(name, THATCH, rings, cap=True, smooth=False)
    tops.append((PL.p(x + tilt[0] * h, y + tilt[1] * h, z + h + 0.15), 0.32 * S, 1.3))


TOPS = []
SPOTS = []
TAKEN = []


def free(x, y, r):
    return flat(x, y, r) and all(math.hypot(x - tx, y - ty) > r + tr + 0.6 for tx, ty, tr in TAKEN)


def house(x, y, a, w, d, h, mat):
    """A flat-roofed mud house with its low parapet's rounded lip, a dark doorway and a small window."""
    z0 = gz(x, y, 0.6 * max(w, d))
    K.turned_box(mat, x, y, w, d, z0 - 0.6, z0 + h, a)
    K.turned_box(mat, x, y, w + 0.2, d + 0.2, z0 + h - 0.05, z0 + h + 0.3, a)
    K.turned_box(mat, x, y, w - 0.3, d - 0.3, z0 + h - 0.1, z0 + h + 0.31, a)
    ca, sa = math.cos(a), math.sin(a)
    K.turned_box('dark', x + 0.5 * d * sa, y - 0.5 * d * ca, 0.9, 0.12, z0, z0 + 1.8, a)
    K.turned_box('dark', x + 0.5 * d * sa + 0.3 * w * ca, y - 0.5 * d * ca + 0.3 * w * sa, 0.5, 0.12, z0 + 1.4, z0 + 1.9, a)
    TAKEN.append((x, y, 0.6 * max(w, d)))
    land.occupy(x * S, y * S, 0.7 * max(w, d) * S)
    return z0 + h


def granary(x, y, a, g, gh, seed):
    """A tall square mud granary with its high hatch under its thatched hat."""
    z0 = gz(x, y, 0.7 * g)
    K.turned_box('mudLight' if seed % 3 else 'mud', x, y, g, g, z0 - 0.5, z0 + gh, a)
    K.turned_box('dark', x + 0.5 * g * math.sin(a), y - 0.5 * g * math.cos(a), 0.6, 0.1, z0 + gh - 1.4, z0 + gh - 0.7, a)
    thatch_hat(f'hat{seed}', x, y, z0 + gh - 0.25, 0.82 * g, rng.uniform(1.7, 2.2), seed, TOPS)
    TAKEN.append((x, y, 0.8 * g))
    land.occupy(x * S, y * S, 0.9 * g * S)


# ------------------------------------------------------------------ the village at the cliff's foot, in walled clusters
CLUSTERS = [(-24.0, 1.0, 0.2), (-13.0, 4.0, -0.1), (-2.0, 1.5, 0.05), (9.0, 4.5, 0.3), (20.0, 0.0, -0.2), (-7.0, -7.0, 0.15), (13.0, -6.0, -0.05)]
n_gr = 0
for cx, cy, ca in CLUSTERS:
    houses, granaries = rng.randint(2, 3), rng.randint(2, 4)
    for k in range(houses + granaries):
        for attempt in range(40):
            x, y = cx + rng.uniform(-6.0, 6.0), cy + rng.uniform(-4.5, 4.5)
            size = 2.8 if k < houses else 1.4
            if free(x, y, size):
                break
        else:
            continue
        a = ca + rng.uniform(-0.12, 0.12)
        if k < houses:
            top = house(x, y, a, rng.uniform(4.0, 5.5), rng.uniform(3.2, 4.2), rng.uniform(2.6, 3.4), 'mud' if k % 2 else 'mudLight')
            if rng.random() < 0.5:
                SPOTS.append((x + rng.uniform(-1.0, 1.0), y + rng.uniform(-0.8, 0.8), top))
        else:
            granary(x, y, a, rng.uniform(1.9, 2.4), rng.uniform(3.0, 3.9), 100 + n_gr)
            n_gr += 1
    wall = [(cx - 6.5, cy - 5.0), (cx + 6.5, cy - 5.0)]
    for (ax, ay), (bx, by) in (wall,):
        steps_n = int(math.hypot(bx - ax, by - ay) / 1.0)
        for i in range(steps_n):
            t = (i + 0.5) / steps_n
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            if free(x, y, 0.3) and abs(x - cx) > 1.2:
                z = gz(x, y)
                K.turned_box('mud', x, y, 1.05, 0.45, z - 0.4, z + 1.3, 0.0)

# ------------------------------------------------------------------ the toguna in front of the village
TGX, TGY = 2.0, -12.0
tg = gz(TGX, TGY, 3.5)
for i in (-1, 0, 1):
    for j in (-1, 0, 1):
        tube(f'togunaPillar{i}_{j}', MUD, [PL.p(TGX + 2.6 * i, TGY + 1.7 * j, tg - 0.3), PL.p(TGX + 2.6 * i, TGY + 1.7 * j, tg + 1.55)], 0.32 * S)
K.box('stalks', TGX - 3.6, TGY - 2.5, TGX + 3.6, TGY + 2.5, tg + 1.5, tg + 2.0)
K.box('stalks', TGX - 3.2, TGY - 2.2, TGX + 3.2, TGY + 2.2, tg + 2.0, tg + 2.55)
K.box('stalks', TGX - 2.6, TGY - 1.8, TGX + 2.6, TGY + 1.8, tg + 2.55, tg + 2.95)
TAKEN.append((TGX, TGY, 4.2))
land.occupy(TGX * S, TGY * S, 4.4 * S)
SPOTS += [(TGX - 1.3, TGY - 0.4, tg - 0.6), (TGX + 1.2, TGY + 0.3, tg - 0.6), (TGX + 0.1, TGY - 1.0, tg - 0.6)]

# ------------------------------------------------------------------ the Tellem dwellings on a ledge halfway up the cliff
for k, x in enumerate((-19.0, -15.5, -11.0, -6.5, -2.0, 3.0, 7.5, 12.0)):
    y = 6.0
    while gz(x, y) < 0.5 * CLIFF_H / S and y < 30.0:
        y += 0.25
    z = gz(x, y)
    y += 0.4
    K.box('dark', x - 1.6, y - 0.2, x + 1.6, y + 1.2, z - 0.3, z + 2.6)
    if k % 3 == 1:
        cylinder(f'tellemRound{k}', MUD, 0.75 * S, 1.9 * S, PL.p(x, y - 0.9, z - 0.2), segs=12)
    else:
        K.box('mud', x - 0.8, y - 1.6, x + 0.8, y - 0.2, z - 0.2, z + 1.7)
        K.box('dark', x - 0.25, y - 1.66, x + 0.25, y - 1.5, z + 0.5, z + 1.2)


# ------------------------------------------------------------------ baobabs and acacias on the plain, millet in drifts
def baobab(x, y, h, seed):
    """A baobab in the dry season: its vast swollen trunk, a few thick branches flung out, sparse leaves at their tips."""
    pr = random.Random(seed)
    z0 = gz(x, y, 2.0)
    lathe(f'baobab{seed}', BARK, [(r * S, zz * S) for r, zz in ((1.9, -0.4), (2.1, 0.6), (1.85, 2.5), (1.5, 0.75 * h), (1.15, h))],
          PL.p(x, y, z0), segs=20, smooth=True)
    blobs = []
    for k in range(6):
        a = 2 * math.pi * k / 6 + pr.uniform(-0.3, 0.3)
        out = pr.uniform(2.2, 3.4)
        tip = (x + out * math.cos(a), y + out * math.sin(a), z0 + h + pr.uniform(1.2, 2.4))
        tube(f'baobabBranch{seed}_{k}', BARK, [PL.p(x + 0.6 * math.cos(a), y + 0.6 * math.sin(a), z0 + h - 0.5),
                                              PL.p(x + 0.6 * out * math.cos(a), y + 0.6 * out * math.sin(a), z0 + h + 0.6), PL.p(*tip)], 0.3 * S)
        blobs.append((PL.p(*tip), pr.uniform(0.9, 1.3) * S, 0.75))
        blobs.append((PL.p(tip[0] + 0.6, tip[1], tip[2] - 0.4), pr.uniform(0.6, 0.9) * S, 0.75))
    blob_cloud(f'baobabLeaves{seed}', LEAF, blobs, subdivisions=2)
    land.occupy(x * S, y * S, 4.0 * S)


baobab(-26.0, -22.0, 6.5, 1)
baobab(22.0, -27.0, 5.5, 2)
wood(land, (-0.2, -1.05, 0.3), kind='broadleaf', size=0.05, cap=12, seed=61, colours=('#6f8a3e', '#7c9446', '#667f39'))
wood(land, (1.0, -0.55, 0.22), kind='broadleaf', size=0.05, cap=8, seed=62, colours=('#6f8a3e', '#7c9446', '#667f39'))
grass_drifts(land, lambda x, y: (-0.25 - y) / 0.4, size=0.035, cap=320, seed=63, colours=('#c9b064', '#b9a258', '#a99a52'))
grass_drifts(land, lambda x, y: (y - 0.6) / 0.3, size=0.03, cap=120, seed=64, colours=('#8d8a4c', '#9a9454', '#7f8046'))

# ------------------------------------------------------------------ villagers
for k in range(7):
    x, y = rng.uniform(-28.0, 26.0), rng.uniform(-30.0, -10.0)
    if PL.r(x, y) < PL.reach - 4.0:
        SPOTS.append((x, y, gz(x, y)))
K.people(SPOTS, PL.people_scale(1.5), seed=6505)
blob_cloud('hatTops', THATCH, TOPS, subdivisions=2)
K.build({'mud': MUD, 'mudLight': MUD_LIGHT, 'dark': DARK, 'stalks': THATCH})

R_TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # the cliff's face and the village to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('bandiagara-escarpment')
