# Kilimanjaro in the high-quality look (hq.py), from the real ground (the open terrain tiles in
# _sources/dem/: SRTM): Africa's highest mountain seen from the north, as from the Kenyan side; Kibo's
# broad dome with the snow and ice on its flat top and its crater's rim, Mawenzi's jagged peak beside
# it, the saddle between; the mountain's bands from its foot up, the giant heather thick on the lower
# slopes and thinning in drifts up through the moorland, the bare alpine desert and its scree, the snow. Heights drawn at 3 times
# their real height (the mountain is very broad for its height); the land cut straight at the base's
# edge, its beds of lava, tuff and ash showing down the cut.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P kilimanjaro.py -- kilimanjaro-1024.png 1024 kilimanjaro.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from mathutils import noise

setup(base=False)
rng = random.Random(1889)
M['heath'] = material('kiliHeath', '#8a8f52', 0.9, vary='#7d834a', vary_scale=14, bump=0.4, bump_scale=160)
M['alpine'] = cavity(material('kiliAlpineDesert', '#8f7f6c', 0.92, vary='#7f705f', vary_scale=14, bump=0.5, bump_scale=140), 0.02, 0.6)
M['scree'] = cavity(material('kiliScree', '#6f655c', 0.92, vary='#5d554d', vary_scale=20, bump=0.6, bump_scale=220), 0.02, 0.55)
M['snowKi'] = material('kiliSnow', '#f3f6f8', 0.5, vary='#e2e9ee', vary_scale=20, bump=0.1, bump_scale=120)
# the beds of the cut down the side, lowest the old lavas
M['kiliLava'] = cavity(banded(material('kiliLava', '#4b4541', 0.9, vary='#5a524c', vary_scale=9, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.008, strength=0.3), 0.03, 0.5)
M['kiliLava2'] = cavity(banded(material('kiliLava2', '#5c544c', 0.9, vary='#675e55', vary_scale=9, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.008, strength=0.3), 0.03, 0.5)
M['kiliTuff'] = banded(material('kiliTuff', '#7a6550', 0.92, vary='#857059', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.006, strength=0.25)
M['kiliAsh'] = banded(material('kiliAsh', '#8c806f', 0.92, vary='#968a78', vary_scale=10, bump=0.35, bump_scale=100), 'Z', 0.314 / 0.005, strength=0.25)
M['kiliSoil'] = material('kiliSoil', '#4f3b2c', 0.95, vary='#5c4634', vary_scale=12, bump=0.4, bump_scale=120)
# the plants: the giant heather and the moorland's groundsels
M['heather'] = material('kiliHeather', '#5f6a37', 0.9, vary='#6b7540', vary_scale=14, bump=0.4, bump_scale=110)
M['heatherDark'] = material('kiliHeatherDark', '#4a5a30', 0.9, vary='#556536', vary_scale=14, bump=0.4, bump_scale=110)
M['groundsel'] = material('giantGroundsel', '#4f6a35', 0.85, vary='#5c7a3d', vary_scale=14, bump=0.3, bump_scale=90)

LAT0, LON0 = -3.072, 37.376     # near Kibo, Mawenzi towards the edge
RADIUS_M = 11000.0
MPU = RADIUS_M / 1.45
BASE = 2700.0
EXAG = 3.0
elev = elevation('kilimanjaro', 11)
to = geo(LAT0, LON0, MPU, turn=148.0)       # seen from the north


def H(x, y):
    """The ground's height, cut straight at the base's edge (one piece with the rim: ground_tile)."""
    return max(0.0, elev(*to(x, y)) - BASE) * EXAG / MPU


NAMES = ['heath', 'alpine', 'scree', 'snowKi', 'kiliLava', 'kiliLava2', 'kiliTuff', 'kiliAsh', 'kiliSoil']
HEATH, ALPINE, SCREE, SNOW, LAVA, LAVA2, TUFF, ASH, SOIL = range(len(NAMES))


def pick(z, nz, x, y):
    m = elev(*to(x, y)) + 60.0 * math.sin(x * 23.0 + y * 17.0)
    if m > 5300.0 and nz > 0.5:
        return SNOW                                 # the snow and ice on the top
    if m > 4300.0:
        return SCREE if nz < 0.75 else ALPINE       # scree on the steep faces, alpine desert
    return HEATH                                    # heath and moorland


# the beds of the cut, from the base's wood up: lava flows of all thicknesses, thinner tuff and ash between
BEDS = []
beds = random.Random(5895)
level, last = -0.1, LAVA
while level < 0.8:
    kind = beds.choice([k for k in (LAVA, LAVA2, LAVA, LAVA2, TUFF, ASH) if k != last])
    level += beds.uniform(0.02, 0.075) if kind in (LAVA, LAVA2) else beds.uniform(0.01, 0.03)
    BEDS.append((level, kind))
    last = kind


def side(z, x, y):
    """The cut down the base's edge: the ground's own cover, its soil, then the beds of lava and ash."""
    top = H(x, y)
    if z > top - 0.012:
        return pick(z, 1.0, x, y)
    if z > top - 0.03:
        return SOIL
    a = math.atan2(y, x)
    u = z + 0.02 * math.sin(a * 3.0 + 1.0) + 0.008 * math.sin(a * 11.0)
    for level, kind in BEDS:
        if u < level:
            return kind
    return LAVA


land = ground_tile(H, [M[n] for n in NAMES], pick, rings=400, segs=1000, side=side, side_rows=40)


def patches(p, scale, seed):
    """A smooth field over the tile, 0 to 1, so the plants grow in drifts and clumps."""
    return 0.5 + 0.5 * noise.noise(Vector((p.x * scale + seed, p.y * scale - seed, 0.37 * seed)))


CROWNS = {k: [] for k in ('heather', 'heatherDark', 'groundsel')}
# ------------------------------------------------------------------ the heath: giant heather thick on the lower slopes, thinning upward in drifts, groundsels among it
kept = 0
for p in scatter_on(land, 80000, (-1.5, 1.5, -1.5, 1.5), lambda p, m: m == HEATH and math.hypot(p.x, p.y) < 1.46, seed=9):
    low = min(1.0, max(0.0, (3900.0 - elev(*to(p.x, p.y))) / 900.0))      # 1 at the heath's foot, 0 high on the moorland
    d = patches(p, 6.0, 1.7) * 0.7 + patches(p, 21.0, 5.3) * 0.3 + 0.35 * low
    if rng.random() > (d - 0.55) * 4.0:
        continue
    r = rng.uniform(0.008, 0.014) * (1.0 + 0.3 * low)
    kind = 'groundsel' if rng.random() < 0.15 * (1.0 - low) else ('heatherDark' if rng.random() < 0.3 + 0.4 * low else 'heather')
    CROWNS[kind].append(((p.x, p.y, p.z + r * 0.2), r, 0.5))
    kept += 1
    if kept >= 11000:
        break
for key, blobs in CROWNS.items():
    blob_cloud('kili' + key, M[key], blobs, subdivisions=1)
render('kilimanjaro')
