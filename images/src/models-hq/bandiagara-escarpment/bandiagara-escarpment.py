# The Cliff of Bandiagara (Land of the Dogons), Mali, in the high-quality look (hq.py, parts.py, scenery.py), laid out
# in metres and kept low: a Dogon village under the escarpment as a museum model. The sandstone cliff runs across the
# back in its beds, buttresses and gullies, talus heaped below; tucked into a ledge halfway up its face, the old Tellem
# dwellings and granaries, small mud towers in the shadow of the overhang. At its foot the village climbs the talus:
# flat-roofed mud houses in walled clusters and the tall square granaries under their thatched hats, two tiers of
# millet stalks with a topknot; the toguna, the men's shelter with its thick roof of stalks on stout pillars, stands
# in front. Out on the plain stand the millet fields, two old baobabs and acacias in clumps; villagers go about.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P bandiagara-escarpment.py -- bandiagara-escarpment-1024.png 1024 bandiagara-escarpment.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery as sc

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.04, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(6505)
CLIFF_H = 0.5                                       # the escarpment's height, tile units (about 12.5 m)

PLOTS = [(-0.5, -0.86, 0.2, 0.12), (0.08, -0.92, 0.22, 0.12), (-0.22, -1.18, 0.2, 0.1), (0.58, -0.9, 0.16, 0.12)]   # tile units


def in_plot(x, y, margin=0.0):
    return any(abs(x - px) < hw + margin and abs(y - py) < hh + margin for px, py, hw, hh in PLOTS)


class Fields:
    """The millet fields out on the plain: their hoed sandy soil, kept clear of trees and grass drifts."""
    order = 2

    def __init__(self, land_):
        self.i_soil = land_.mat(material('bdFieldSoil', '#a98a5e', 0.95, vary='#9c7f56', vary_scale=60.0, bump=0.6, bump_scale=700.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if in_plot(x, y):
            return self.i_soil
        return None

    def clear(self, x, y, r):
        return not in_plot(x, y, r)

    def dress(self):
        """The millet itself is planted once the ground is built (below)."""


land = Land(grass=('#9d9a5c', '#929254'), earth='#a87d57', cut='#8f6a48')
land.add(Fields(land))
cliff(land, [(-1.35, 0.2), (-0.75, 0.3), (-0.15, 0.36), (0.45, 0.32), (1.0, 0.24), (1.35, 0.12)], height=CLIFF_H, seed=17,
      colours=('#bf8a5c', '#cc976a', '#a97650', '#c4905f'), talus='#9e8a72', back=0.6)
land.build()
K = Kit(PL)


def gz(x, y, r=0.0):
    return land.ground(x * S, y * S, r * S) / S


def flat(x, y, r):
    """Whether a footprint of radius r metres stands on ground gentle enough to build on, below the cliff."""
    return land.slope(x * S, y * S) < 0.45 and gz(x, y) < 3.5 and PL.r(x, y) < PL.reach - r - 2.0


# ------------------------------------------------------------------ materials
MUD = cavity(material('bdMud', '#9c6c48', 0.95, vary='#916342', vary_scale=60, bump=0.5, bump_scale=500), 0.03, 0.5)
MUD_LIGHT = cavity(material('bdMudLight', '#b5835c', 0.95, vary='#a97a55', vary_scale=60, bump=0.5, bump_scale=500), 0.03, 0.5)
ROCK = cavity(material('bdLedge', '#b8835a', 0.9, vary='#a97650', vary_scale=40, bump=0.8, bump_scale=300), 0.04, 0.5)
THATCH = cavity(material('bdThatch', '#bfa064', 0.95, vary='#b0915a', vary_scale=200, bump=0.9, bump_scale=900), 0.03, 0.45)
DARK = material('bdDark', '#1d1611', 0.9)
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
CLUSTERS = [(-24.0, -2.0, 0.2), (-13.0, 1.0, -0.1), (-2.0, -1.5, 0.05), (9.0, 1.5, 0.3), (20.0, -3.0, -0.2), (-7.0, -10.0, 0.15),
            (13.0, -9.0, -0.05), (-19.0, -12.5, 0.1), (24.0, -13.0, -0.15)]
n_gr = 0
for cx, cy, ca in CLUSTERS:
    houses, granaries = rng.randint(2, 3), rng.randint(3, 4)
    for k in range(houses + granaries):
        size = 2.8 if k < houses else 1.4
        x, y, tries = cx, cy, 0
        while not free(x, y, size) and tries < 40:
            x, y, tries = cx + rng.uniform(-6.0, 6.0), cy + rng.uniform(-4.5, 4.5), tries + 1
        if not free(x, y, size):
            continue
        a = ca + rng.uniform(-0.12, 0.12)
        if k < houses:
            top = house(x, y, a, rng.uniform(4.0, 5.5), rng.uniform(3.2, 4.2), rng.uniform(2.6, 3.4), 'mud' if k % 2 else 'mudLight')
            if rng.random() < 0.5:
                SPOTS.append((x + rng.uniform(-1.0, 1.0), y + rng.uniform(-0.8, 0.8), top))
        else:
            granary(x, y, a, rng.uniform(1.9, 2.4), rng.uniform(3.0, 3.9), 100 + n_gr)
            n_gr += 1
    for i in range(13):                          # the cluster's low front wall, a gap at its middle for the way in
        x, y = cx - 6.0 + i, cy - 5.0
        if free(x, y, 0.3) and abs(x - cx) > 1.2:
            z = gz(x, y)
            K.turned_box('mud', x, y, 1.05, 0.45, z - 0.4, z + 1.3, 0.0)

# ------------------------------------------------------------------ the toguna in front of the village
TGX, TGY = 2.0, -16.0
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
def face(x, z):
    """Where the cliff's face stands at height z metres above x: walking back from the talus till the ground rises past z."""
    y = -2.0
    while gz(x, y) < z and y < 30.0:
        y += 0.2
    return y


ZM = 0.45 * CLIFF_H / S                             # the ledge's height on the face
for k, x in enumerate((-14.0, -9.5, -5.0, -0.5, 4.0, 8.5)):
    y = min(face(x, ZM - 0.6), face(x, ZM + 3.6)) + 0.3
    K.box('ledge', x - 3.0, y - 2.4, x + 3.0, y + 0.6, ZM - 1.0, ZM)                 # the shelf of rock under the overhang
    K.box('dark', x - 2.6, y - 0.3, x + 2.6, y + 0.8, ZM, ZM + 3.6)                   # the shadowed cave behind
    if k % 3 == 1:
        cylinder(f'tellemRound{k}', MUD, 0.9 * S, 2.6 * S, PL.p(x - 1.1, y - 1.2, ZM - 0.1), segs=12)
        K.box('mud', x + 0.3, y - 1.9, x + 2.0, y - 0.3, ZM - 0.1, ZM + 2.1)
        K.box('dark', x + 0.85, y - 1.96, x + 1.45, y - 1.8, ZM + 0.6, ZM + 1.5)
    else:
        K.box('mud', x - 1.05, y - 2.0, x + 1.05, y - 0.3, ZM - 0.1, ZM + 2.5)
        K.box('dark', x - 0.35, y - 2.06, x + 0.35, y - 1.9, ZM + 0.7, ZM + 1.7)


# ------------------------------------------------------------------ baobabs and acacias on the plain, millet in drifts
def baobab(x, y, h, seed):
    """A baobab in the dry season: its vast swollen trunk, a few thick branches flung out, sparse leaves at their tips."""
    pr = random.Random(seed)
    z0 = gz(x, y, 2.0)
    lathe(f'baobab{seed}', BARK, [(r * S, zz * S) for r, zz in ((1.9, -0.4), (2.1, 0.6), (1.85, 2.5), (1.5, 0.75 * h), (1.15, h))],
          PL.p(x, y, z0), segs=20, smooth=True)
    blobs = []
    for k in range(7):
        a = 2 * math.pi * k / 7 + pr.uniform(-0.3, 0.3)
        out = pr.uniform(2.4, 3.6)
        tip = (x + out * math.cos(a), y + out * math.sin(a), z0 + h + pr.uniform(1.2, 2.4))
        tube(f'baobabBranch{seed}_{k}', BARK, [PL.p(x + 0.6 * math.cos(a), y + 0.6 * math.sin(a), z0 + h - 0.5),
                                              PL.p(x + 0.6 * out * math.cos(a), y + 0.6 * out * math.sin(a), z0 + h + 0.6), PL.p(*tip)], 0.3 * S)
        blobs.append((PL.p(*tip), pr.uniform(1.5, 1.9) * S, 0.7))
        blobs.append((PL.p(tip[0] + 0.9 * math.cos(a + 1.2), tip[1] + 0.9 * math.sin(a + 1.2), tip[2] - 0.5), pr.uniform(1.1, 1.4) * S, 0.7))
    blobs.append((PL.p(x, y, z0 + h + 2.2), 1.8 * S, 0.7))
    blob_cloud(f'baobabLeaves{seed}', LEAF, blobs, subdivisions=2)
    land.occupy(x * S, y * S, 5.0 * S)


def plant_millet():
    """Millet in rows across each field, a tussock of leaves to each plant, two greens row by row."""
    mats = [material('bdMillet', '#a8a24f', 0.9, vary='#b3ab57', vary_scale=200.0), material('bdMilletGold', '#bfac5c', 0.9, vary='#c9b866', vary_scale=200.0)]
    V, F = [[], []], [[], []]
    pr = random.Random(77)
    for px, py, hw, hh in PLOTS:
        rows = int(2 * hh / (0.8 * S))
        for i in range(rows):
            y = py - hh + (i + 0.5) * 2 * hh / rows
            x = px - hw + pr.uniform(0.1, 0.4) * S
            while x < px + hw - 0.2 * S:
                h = pr.uniform(1.5, 2.0) * S
                if math.hypot(x, y) + h < PL.reach * S - 0.02:
                    sc._tussock(V[i % 2], F[i % 2], x, y + pr.uniform(-0.1, 0.1) * S, land.z(x, y) - 0.1 * h, h, pr, blades=9)
                x += pr.uniform(0.6, 0.8) * S
    for n, mat in enumerate(mats):
        sc._mesh(f'millet{n}', V[n], F[n], [mat], smooth=True)


plant_millet()
baobab(-25.0, -19.0, 7.0, 1)
baobab(24.0, -15.0, 6.0, 2)
ACACIA = ('#6f8a3e', '#7c9446', '#667f39')
wood(land, (-0.95, -1.05, 0.2), kind='broadleaf', size=0.06, cap=10, density=1.4, seed=61, colours=ACACIA)
wood(land, (0.95, -0.95, 0.2), kind='broadleaf', size=0.06, cap=10, density=1.4, seed=62, colours=ACACIA)
wood(land, (0.4, -1.25, 0.16), kind='broadleaf', size=0.055, cap=6, density=1.4, seed=68, colours=ACACIA)
wood(land, (-0.55, 0.85, 0.3), kind='broadleaf', size=0.05, cap=10, seed=65, colours=ACACIA)
wood(land, (0.5, 0.9, 0.25), kind='broadleaf', size=0.05, cap=8, seed=66, colours=ACACIA)
wood(land, (-0.1, 0.72, 0.13), kind='broadleaf', size=0.05, cap=5, seed=69, colours=ACACIA)          # small clumps on the plateau
wood(land, (-1.0, 0.55, 0.12), kind='broadleaf', size=0.05, cap=4, seed=70, colours=ACACIA)
wood(land, (0.95, 0.55, 0.12), kind='broadleaf', size=0.05, cap=4, seed=71, colours=ACACIA)
wood(land, (0.62, -1.18, 0.09), kind='broadleaf', size=0.05, cap=3, seed=72, colours=ACACIA)         # and on the plain's front strip
wood(land, (-0.6, -1.22, 0.08), kind='broadleaf', size=0.05, cap=3, seed=73, colours=ACACIA)
grass_drifts(land, lambda x, y: (y - 0.42) / 0.2 - 0.1 * abs(x), size=0.032, density=2.2, cap=420, seed=74,
             colours=('#8d8a4c', '#9a9454', '#7f8046'))
grass_drifts(land, lambda x, y: (-1.0 - y) / 0.15 - 0.1 * abs(x), size=0.034, density=2.2, cap=260, seed=75,
             colours=('#8f9a4c', '#9aa254', '#7f8a46'))


def boulders(n, x0, x1, y0, y1, seed):
    """Fallen sandstone blocks strewn over the ground (scenery's own blocks), kept off fields, trees and buildings."""
    pr = random.Random(seed)
    V, F = [], []
    placed, tries = 0, 0
    while placed < n and tries < 40 * n:
        x, y, r = pr.uniform(x0, x1), pr.uniform(y0, y1), pr.uniform(0.018, 0.038)
        tries += 1
        if land.clear(x, y, r) and not in_plot(x, y, r) and land.slope(x, y) < 0.5:
            sc._block(V, F, x, y, land.z(x, y) - 0.3 * r, r, pr)
            land.occupy(x, y, r)
            placed += 1
    sc._mesh(f'boulders{seed}', V, F, [scenery_rock(f'bdBoulder{seed}', '#b8865d', dark='#a37550')], smooth=False)


boulders(16, -1.1, 1.1, 0.45, 1.25, 91)
boulders(12, -1.2, 1.2, -1.42, -1.0, 92)
grass_drifts(land, lambda x, y: (-0.2 - y) / 0.4 - 0.3 * abs(x), size=0.035, cap=260, seed=67, colours=('#8f9a4c', '#9aa254', '#7f8a46'))
grass_drifts(land, lambda x, y: (y - 0.55) / 0.3 - 0.2 * abs(x), size=0.03, cap=140, seed=64, colours=('#8d8a4c', '#9a9454', '#7f8046'))

# ------------------------------------------------------------------ villagers
SPOTS += [(x, y, gz(x, y)) for x, y in ((-16.0, -18.0), (-6.0, -21.0), (8.0, -20.0), (15.0, -16.5), (-12.0, -25.0), (4.0, -27.0), (17.5, -19.5))]
K.people(SPOTS, PL.people_scale(1.5), seed=6505)
blob_cloud('hatTops', THATCH, TOPS, subdivisions=2)
K.build({'mud': MUD, 'mudLight': MUD_LIGHT, 'dark': DARK, 'stalks': THATCH, 'ledge': ROCK})

R_TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # the cliff's face and the village to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('bandiagara-escarpment')
