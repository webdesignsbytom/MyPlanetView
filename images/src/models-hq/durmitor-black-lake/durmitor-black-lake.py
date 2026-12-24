# Durmitor National Park, Montenegro, in the high-quality look (hq.py, scenery.py): the Black Lake under
# Međed. The lake's two lobes, the Big Lake and the Small Lake, joined by a narrow strait, lie dark green
# in a bowl of spruce and black pine; a pale pebble shore rings them and the walkers' path runs round
# them through the trees. Behind, the grey limestone massif of Međed rises steeply above the treeline,
# ribs and couloirs down its faces, scree at their feet and late snow lying in its gullies, a lower
# peak to its left; in front, meadows in tussocky drifts open out of the forest.
# Run: blender -b --factory-startup -P durmitor-black-lake.py -- durmitor-black-lake-1024.png 1024 durmitor-black-lake.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)

LEVEL = -0.012                                # the lake's surface, tile units
LOBES = [(-0.2, -0.3, 0.54, 0.34, 0.25), (0.43, -0.02, 0.25, 0.21, -0.4)]   # centre, half-axes, turn
STRAIT = ((0.2, -0.17), (0.3, 0.04), 0.055)


def nz(x, y, f=1.0, s=0.37):
    return mnoise.noise(Vector((x * f, y * f, s)))


def lake_f(x, y):
    """Above 0 in the lake, 0 on its shore, falling away outside."""
    best = -9.0
    for cx, cy, a, b, rot in LOBES:
        c, s_ = math.cos(rot), math.sin(rot)
        u = ((x - cx) * c + (y - cy) * s_) / a
        v = (-(x - cx) * s_ + (y - cy) * c) / b
        best = max(best, 1.0 - u * u - v * v)
    (ax, ay), (bx, by), w = STRAIT
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
    d = math.hypot(x - ax - t * dx, y - ay - t * dy)
    best = max(best, 1.0 - (d / w) ** 2)
    return best + 0.1 * nz(x, y, 4.0) + 0.04 * nz(x, y, 11.0, 1.3)


class Lake:
    """The Black Lake: its basin, a pebble shore, the path round it; the water itself."""
    order = 1

    def __init__(self, land):
        self.i_bed = land.mat(material('dmBed', '#3b4a40', 0.95))
        self.i_shore = land.mat(scenery_rock('dmShore', '#b9b4a8', scale=0.03))
        self.i_path = land.mat(material('dmPath', '#c2b49a', 0.95, vary='#b3a58b', vary_scale=60.0, bump=0.3, bump_scale=400.0))

    def shape(self, x, y, z):
        f = lake_f(x, y)
        if f >= 0.0:
            return LEVEL - 0.035 * sst(0.0, 0.4, f)
        return z + (LEVEL + 0.006 - z) * sst(-0.6, 0.0, f)

    def pick(self, z, nzv, x, y):
        f = lake_f(x, y)
        if f > -0.02:
            return self.i_bed
        if f > -0.09:
            return self.i_shore
        if -0.5 < f < -0.41:
            return self.i_path
        return None

    def clear(self, x, y, r):
        f = lake_f(x, y)
        return f < -0.12 - 6.0 * r and not (-0.56 - 5.0 * r < f < -0.35 + 5.0 * r)

    def dress(self):
        bm = bmesh.new()
        n, m, x0, y0, st = 185, 120, -0.76, -0.68, 0.008
        V = [[bm.verts.new((x0 + i * st, y0 + j * st, G + LEVEL)) for j in range(m)] for i in range(n)]
        F = [[lake_f(x0 + i * st, y0 + j * st) for j in range(m)] for i in range(n)]
        for i in range(n - 1):
            for j in range(m - 1):
                if max(F[i][j], F[i + 1][j], F[i][j + 1], F[i + 1][j + 1]) > -0.1:
                    bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
        for v in [v for v in bm.verts if not v.link_faces]:
            bm.verts.remove(v)
        finish('dmLake', bm, material('dmWater', '#21504c', 0.08, vary='#2b5f58', vary_scale=3.0, bump=0.03, bump_scale=40.0, coat=0.6))


def base(x, y):
    return 0.03 * sst(-0.3, 0.8, y) * sst(1.42, 1.1, math.hypot(x, y)) + 0.005 * nz(x * 1.6, y * 1.6, 1.0, 3.7)


land = Land(base=base, grass=('#6d9441', '#789e47'))
mountain(land, (0.22, 0.8), 0.5, 0.8, seed=8, snowline=0.55, ribs=7, rock=('#8c877e', '#9d978c'), scree='#a39d92')
mountain(land, (-0.74, 0.6), 0.4, 0.46, seed=13, snowline=0.7, ribs=5, rock=('#8a857c', '#98928a'), scree='#a39d92')
land.add(Lake(land))
land.build()

# ------------------------------------------------------------------ the forest of spruce and black pine round the lake, meadows
TREELINE = 0.16


def forest(x, y):
    """Dense stands: all round the lake, up the lower slopes to the treeline, and in clumps on the flats;
    open meadows between them and at the front left."""
    z = land.z(x, y)
    if z > TREELINE:
        return -1.0
    ring = sst(-2.6, -1.2, lake_f(x, y))
    slope = sst(0.035, 0.08, z)
    clumps = sst(0.08, 0.26, nz(x, y, 2.2, 5.1))
    meadow = sst(-0.7, -0.95, y) * sst(-0.05, -0.4, x)
    return min((1.0 - math.hypot(x, y) / (PLINTH_R - 0.04)) * 3.0, (max(ring, slope, clumps) - 0.5 - meadow) * 2.0)


wood(land, forest, kind='conifer', size=0.04, density=1.6, cap=560, seed=21, colours=('#284d2c', '#2f5a31', '#23452a'), gaps=0.12)
wood(land, forest, kind='conifer', size=0.034, density=1.2, cap=240, seed=22, colours=('#35603a', '#2c5532', '#3b6a3c'), gaps=0.15)
grass_drifts(land, area=lambda x, y: 1.0 if y < -0.62 and land.z(x, y) < 0.05 else -1.0, cap=300, seed=9)
render('durmitor-black-lake')
