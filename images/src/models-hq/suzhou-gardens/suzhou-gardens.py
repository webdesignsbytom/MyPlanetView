# The Classical Gardens of Suzhou in the high-quality look (hq.py), drawn from the middle part of the
# Humble Administrator's Garden, laid out in metres from OpenStreetMap's outlines and seen from the east,
# down the length of the main pond: the Wuzhu Youju pavilion in front, its white walls pierced by four
# round moon openings under a pyramidal roof with swept-up corners, the covered corridor behind it along
# the wall to the east garden; the pond with its lotus and its banks of grey Taihu rocks, the two wooded
# islands with the Xuexiang Yunwei pavilion on the west one's hill and the hexagonal Daishuang pavilion on
# the east one's, the hexagonal Hefeng Simian pavilion on its islet and the zigzag bridges to the shores;
# the Hall of Distant Fragrance (Yuanxiang Tang) on its stone terrace to the south, windows on all four
# sides, and Yiyu Xuan beside it at the water; the marble boat Xiangzhou at the pond's west end with its
# two-storey stern; the covered Xiaofeihong bridge and the water pavilion Xiaocanglang across the
# southern inlet; Jianshan Lou rising from the water at the north-west; the corridors along the walls,
# the moon gate Bieyou Dongtian through the wall to the west garden, where the hexagonal Yiliang pavilion
# stands on its hill over the wavy water corridor; the halls of the Loquat Garden and Haitang Chunwu to
# the south-east; the white garden walls with their grey-tiled copings and lattice windows, the halls of
# the Zhongwang Fu beyond them; willows, pines, bamboo and broadleaf trees, people on the paths and
# bridges. The garden's plan is turned 15 degrees from north so its halls stand square (OpenStreetMap
# outlines, ODbL).
# Run: blender -b --factory-startup -P suzhou-gardens.py -- suzhou-gardens-1024.png 1024 suzhou-gardens.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
import numpy as np

setup(base=False)
rng = random.Random(1509)
S = 0.0195              # metres to the tile's units
CX, CY = 10.0, 0.0      # the tile's middle, in the garden's metres
TURN = -117.0           # seen from the east, down the pond to the west
RC = PLINTH_R * 0.995 / S
PS = 1.7 * S / 0.077    # a person's scale
LAND, WATER = 0.7, 0.2  # the garden's ground and the ponds' surface, in metres over the turf


def lattice_material(name, paper, bar, cell):
    """Square lattice: panes of `paper` in a grid of `bar`-coloured bars, `cell` metres apart."""
    mat = ashlar(name, paper, bar, paper, cell, cell, S, rough=0.6)
    for node in mat.node_tree.nodes:
        if node.bl_idname == 'ShaderNodeTexBrick':
            node.offset = 0.0
            node.inputs['Mortar Size'].default_value = 0.09 * S
    return mat


M['plaster'] = cavity(material('suzhouPlaster', '#f4f2ed', 0.72, vary='#e9e6df', vary_scale=24, bump=0.05, bump_scale=200), 0.02, 0.5)
M['tileX'] = banded(material('suzhouTileX', '#55595d', 0.62, vary='#4c5054', vary_scale=14, bump=0.1, bump_scale=200), 'X', 0.314 / (0.45 * S), strength=0.5)
M['tileY'] = banded(material('suzhouTileY', '#55595d', 0.62, vary='#4c5054', vary_scale=14, bump=0.1, bump_scale=200), 'Y', 0.314 / (0.45 * S), strength=0.5)
M['ridge'] = material('suzhouRidge', '#3f4346', 0.6, vary='#484c50', vary_scale=20)
M['wood'] = material('suzhouWood', '#5b2d20', 0.55, vary='#4d251a', vary_scale=30, bump=0.05, bump_scale=200)
M['lattice'] = lattice_material('suzhouLattice', '#d8cdb3', '#4a2a1f', 0.42)
M['stone'] = cavity(ashlar('suzhouStone', '#b9b4a8', '#a09a8e', '#c1bcb1', 1.1, 0.5, S, rough=0.85), 0.02, 0.5)
M['slab'] = material('bridgeSlab', '#c4beb1', 0.8, vary='#b5afa1', vary_scale=20, bump=0.1, bump_scale=200)
M['pebble'] = material('pebblePath', '#aaa598', 0.9, vary='#8f8a7f', vary_scale=90, bump=0.3, bump_scale=900)
M['court'] = ashlar('courtyardSlabs', '#bab4a7', '#9f998d', '#c3bdb1', 0.9, 0.9, S, rough=0.85)
M['water'] = material('gardenPond', '#3e6c5d', 0.06, vary='#487868', vary_scale=3, coat=0.7, bump=0.08, bump_scale=40)
M['earth'] = material('gardenEarth', '#7f6b4d', 0.9, vary='#6f5c41', vary_scale=14, bump=0.4, bump_scale=120)
M['strata'] = banded(material('gardenStrata', '#8a7150', 0.9, vary='#79623f', vary_scale=10, bump=0.4, bump_scale=100), 'Z', 0.314 / (0.5 * S), strength=0.5)
M['moss'] = material('gardenMoss', '#5f9c3e', 0.85, vary='#528c35', vary_scale=7, bump=0.15, bump_scale=420)
M['bank'] = material('taihuBank', '#9d9b94', 0.88, vary='#7f7d77', vary_scale=6, bump=0.5, bump_scale=70)
M['taihu'] = material('taihuRock', '#9a988f', 0.85, vary='#7c7a73', vary_scale=5, bump=0.6, bump_scale=60)
M['lotus'] = material('lotusLeaf', '#5d8f3b', 0.6, vary='#6f9f46', vary_scale=40)
M['lotusFlower'] = material('lotusFlower', '#ee9fba', 0.5, sss=0.2)
M['willow'] = material('willowLeaf', '#9cc251', 0.7, vary='#8cb444', vary_scale=12)
M['pine'] = material('pineNeedles', '#2f5b34', 0.75, vary='#3a6b3d', vary_scale=10)
M['bamboo'] = material('bambooLeaf', '#71a03e', 0.7, vary='#82b14b', vary_scale=10)
M['cane'] = material('bambooCane', '#80a048', 0.5)
M['vermilion'] = material('rainbowRail', '#a9392b', 0.5)
M['moonRing'] = material('moonGateRing', '#8f9290', 0.6, vary='#858886', vary_scale=20)

# the ponds, the islands and the garden's wall, from OpenStreetMap, in metres
POND = [(-46.0, 53.6), (-48.9, 53.1), (-51.8, 53.0), (-54.4, 53.7), (-57.2, 53.3), (-58.5, 50.9), (-58.1, 48.0), (-39.4, 46.1), (-37.1, 44.1), (-35.1, 42.5), (-33.5, 39.8), (-33.7, 34.7), (-34.2, 31.1), (-34.9, 28.4), (-35.8, 25.9), (-37.2, 23.3), (-39.7, 22.3), (-42.7, 21.4), (-46.1, 19.9), (-49.2, 17.8), (-51.1, 15.0), (-52.0, 12.3), (-52.3, 8.6), (-52.3, 5.9), (-50.4, 3.9), (-48.3, 2.0), (-45.6, 1.3), (-42.8, 1.8), (-40.2, 2.0), (-38.2, 0.2), (-36.3, -1.8), (-33.2, -2.8), (-23.1, -2.6), (-19.5, -2.5), (-19.4, -7.3), (-21.3, -19.5), (-22.8, -23.0), (-20.4, -25.0), (-19.4, -27.6), (-19.2, -33.3), (-19.1, -38.2), (-12.9, -38.2), (-12.5, -35.6), (-11.0, -31.7), (-9.1, -29.4), (-9.3, -26.8), (-11.2, -24.5), (-12.9, -21.9), (-13.7, -19.5), (-13.5, -16.7), (-12.0, -14.3), (-10.7, -12.0), (-11.0, -9.5), (-11.0, -6.8), (-10.3, -4.2), (-9.6, -1.7), (-6.6, -1.1), (3.1, -0.8), (23.8, 0.2), (42.7, 1.2), (63.3, 0.3), (63.8, 6.6), (61.9, 8.2), (59.4, 8.5), (57.2, 9.8), (57.1, 13.1), (57.3, 16.0), (57.6, 18.8), (58.6, 21.4), (59.2, 24.3), (59.9, 27.4), (57.2, 28.2), (57.7, 38.7), (49.6, 40.0), (50.2, 45.1), (46.8, 45.6), (43.1, 46.1), (38.5, 46.8), (33.3, 47.6), (27.9, 48.4), (22.5, 49.2), (17.6, 49.9), (13.4, 50.5), (10.3, 50.9), (7.8, 51.3), (5.1, 51.7), (2.4, 52.1), (-0.2, 52.5), (-2.7, 52.8), (-6.9, 53.4), (-10.0, 53.9), (-12.6, 54.4), (-15.9, 54.8), (-20.1, 55.3), (-24.9, 55.8), (-29.2, 56.1), (-32.2, 56.6), (-34.8, 57.1), (-37.4, 57.6), (-40.1, 57.0), (-42.9, 55.1)]
ISLE_W = [(-4.3, 37.6), (-2.3, 38.5), (0.6, 39.9), (3.8, 41.0), (7.3, 41.8), (10.6, 41.7), (13.4, 40.7), (15.6, 39.3), (17.2, 37.9), (18.8, 35.9), (20.1, 33.6), (21.2, 31.1), (22.2, 27.9), (22.8, 24.5), (22.4, 21.6), (21.2, 19.4), (19.4, 17.5), (17.0, 16.2), (15.1, 15.4), (12.8, 14.9), (10.3, 14.7), (8.0, 15.1), (6.0, 15.7), (3.8, 16.8), (1.5, 18.2), (-0.7, 19.3), (-2.8, 20.0), (-5.1, 19.6), (-6.4, 18.0), (-7.4, 15.5), (-8.3, 12.6), (-9.4, 10.1), (-10.5, 7.9), (-12.1, 6.6), (-14.6, 7.0), (-16.8, 8.6), (-19.0, 10.3), (-20.8, 11.8), (-22.6, 13.4), (-23.9, 15.1), (-23.9, 17.2), (-21.4, 19.1), (-18.8, 20.1), (-16.4, 21.4), (-14.6, 23.1), (-13.3, 24.9), (-12.3, 26.7), (-11.7, 28.9), (-11.3, 30.9), (-10.6, 33.0), (-9.5, 34.7), (-7.2, 36.2)]
ISLE_E = [(23.0, 31.1), (22.4, 33.6), (22.6, 36.2), (24.6, 38.2), (26.7, 38.4), (28.9, 38.0), (31.1, 37.2), (33.5, 36.4), (35.8, 35.9), (38.5, 35.4), (41.1, 34.3), (42.8, 33.2), (44.2, 31.4), (43.8, 29.2), (44.5, 27.0), (46.1, 25.6), (47.8, 24.0), (49.1, 22.3), (49.4, 20.0), (47.9, 18.6), (46.0, 17.7), (43.8, 17.9), (41.6, 17.9), (39.4, 17.7), (37.1, 18.0), (34.9, 18.3), (32.7, 18.2), (30.6, 18.0), (28.5, 17.8), (26.3, 18.6), (25.5, 20.8), (25.7, 23.0), (25.5, 25.0), (24.8, 27.1), (24.1, 29.0)]
WEST_POND = [(-101.2, -44.1), (-99.9, -46.7), (-97.3, -48.0), (-96.4, -50.4), (-96.9, -53.0), (-98.3, -55.2), (-98.9, -57.6), (-101.4, -57.1), (-102.8, -55.0), (-103.5, -52.4), (-103.7, -49.0), (-103.7, -46.2), (-103.7, -43.0), (-103.7, -39.7), (-103.6, -36.4), (-103.6, -33.5), (-103.5, -29.5), (-103.5, -26.8), (-103.8, -24.3), (-104.3, -20.8), (-105.2, -16.5), (-106.0, -11.7), (-106.4, -7.2), (-106.6, -3.5), (-106.5, -0.9), (-105.9, 4.2), (-99.7, 4.4), (-99.7, 11.1), (-100.1, 19.4), (-99.3, 22.0), (-97.0, 22.8), (-94.5, 23.5), (-94.0, 20.5), (-92.3, 18.0), (-88.9, 16.7), (-86.4, 16.3), (-83.9, 16.0), (-81.4, 15.8), (-78.6, 15.3), (-76.0, 14.9), (-73.2, 14.6), (-70.6, 15.5), (-68.1, 17.2), (-68.2, 19.7), (-67.7, 22.6), (-67.7, 25.7), (-68.2, 28.9), (-69.4, 31.6), (-71.5, 33.4), (-74.5, 34.8), (-72.7, 37.1), (-72.4, 39.8), (-73.4, 42.3), (-74.5, 45.2), (-74.2, 48.3), (-73.3, 50.7), (-66.1, 51.1), (-64.3, 49.4), (-63.1, 46.3), (-63.4, 43.5), (-64.6, 40.9), (-66.2, 38.5), (-66.2, 36.0), (-64.0, 34.4), (-61.6, 33.3), (-60.0, 31.0), (-59.1, 28.5), (-58.7, 25.6), (-58.2, 7.8), (-62.8, 7.9), (-65.5, 7.4), (-68.1, 9.2), (-71.3, 9.0), (-73.2, 7.1), (-73.7, 4.1), (-73.4, 1.3), (-74.0, -1.2), (-75.8, -3.2), (-75.4, -0.5), (-77.6, -1.9), (-89.5, -1.6), (-91.5, 0.1), (-90.0, -2.1), (-90.2, -6.9), (-92.4, -4.9), (-94.4, -3.4), (-95.7, -5.8), (-96.4, -8.6), (-97.7, -11.3), (-98.7, -13.9), (-99.6, -17.4), (-99.7, -20.0), (-99.4, -23.2), (-98.7, -25.7), (-98.0, -28.2), (-98.4, -31.4), (-98.7, -34.3), (-98.5, -36.9), (-99.4, -39.3), (-101.1, -42.0)]
POOL_S = [(4.0, -23.4), (2.5, -22.9), (0.9, -23.1), (-0.5, -25.1), (-1.1, -27.3), (-1.4, -29.3), (-1.6, -31.0), (-1.8, -32.7), (-1.3, -34.2), (0.5, -34.8), (3.0, -34.1), (4.7, -33.6), (6.6, -33.3), (8.7, -33.2), (10.8, -33.2), (12.9, -33.4), (14.9, -33.7), (16.5, -33.9), (18.7, -34.3), (20.4, -34.3), (21.8, -32.9), (22.0, -31.4), (20.8, -29.8), (19.0, -29.0), (17.3, -28.7), (15.3, -28.5), (12.9, -28.3), (10.6, -27.9), (9.1, -27.5), (7.4, -26.3), (6.1, -25.3), (4.5, -24.0)]
POOL_X = [(-26.3, -43.5), (-28.5, -45.8), (-28.4, -48.9), (-26.6, -49.4), (-25.3, -49.6), (-23.8, -49.9), (-22.2, -50.0), (-20.6, -50.0), (-18.9, -49.7), (-17.4, -49.3), (-16.0, -48.5), (-14.9, -47.7), (-13.9, -46.8), (-12.7, -45.3), (-12.1, -44.1)]
POOL_L = [(51.6, -24.8), (52.8, -24.6), (54.0, -24.1), (54.9, -23.5), (56.1, -23.3), (57.1, -23.5), (58.0, -24.3), (58.3, -25.4), (58.2, -26.7), (57.9, -27.8), (57.4, -28.8), (56.5, -29.6), (55.6, -30.1), (54.5, -30.3), (53.4, -30.5), (52.1, -30.5)]
WALL = [(207.6, 44.1), (206.4, 32.7), (204.2, 13.1), (201.2, -15.1), (190.3, -115.4), (174.7, -114.3), (172.7, -145.2), (158.7, -144.2), (143.9, -143.2), (145.2, -123.1), (124.3, -121.5), (124.5, -115.4), (103.7, -115.1), (102.9, -112.2), (97.4, -111.9), (89.0, -111.4), (78.3, -110.9), (66.1, -110.3), (67.4, -50.4), (22.7, -46.6), (22.7, -47.7), (22.4, -54.8), (22.3, -58.6), (17.3, -58.5), (7.1, -58.3), (7.2, -54.0), (7.4, -37.5), (-8.0, -37.3), (-8.2, -40.1), (-9.4, -52.2), (-31.6, -52.2), (-31.7, -49.1), (-31.8, -45.9), (-32.1, -30.1), (-37.8, -30.2), (-49.9, -30.6), (-58.0, -30.8), (-58.3, -18.9), (-54.0, -18.8), (-54.2, -12.8), (-60.3, -13.2), (-60.8, -17.5), (-61.8, -17.6), (-62.4, -17.6), (-69.0, -18.0), (-94.6, -19.5), (-94.0, -20.4), (-93.5, -21.6), (-92.9, -23.2), (-92.5, -33.7), (-87.7, -33.8), (-87.5, -42.6), (-82.9, -60.0), (-88.1, -60.4), (-94.5, -60.9), (-105.6, -61.7), (-105.9, -58.5), (-120.0, -59.3), (-121.3, -26.4), (-145.3, -26.5), (-145.1, 14.0), (-134.0, 14.1), (-131.0, 55.4), (-120.7, 54.2), (-119.7, 61.0), (-119.3, 63.8), (-117.8, 74.5), (-9.5, 63.7), (-6.4, 101.0), (210.2, 74.5), (207.6, 44.1)]
CHANNEL = [(-19.8, -37.0), (-12.4, -37.0), (-12.0, -44.6), (-20.0, -44.6)]     # the inlet under Xiaocanglang
BOW_WATER = [(-27.5, -2.4), (-19.3, -2.4), (-19.3, -8.8), (-27.5, -8.8)]       # the water round the boat's bow
WATERS = [POND, WEST_POND, POOL_S, POOL_X, POOL_L, CHANNEL, BOW_WATER]
ISLES = [ISLE_W, ISLE_E]

# ------------------------------------------------------------------ the ground, worked out on a half-metre grid
STEP = 0.5
GX0, GY0 = CX - RC - 3.0, CY - RC - 3.0
NX = NY = int((2 * RC + 6.0) / STEP) + 1
XX, YY = np.meshgrid(GX0 + STEP * np.arange(NX), GY0 + STEP * np.arange(NY))


def inside(poly):
    res = np.zeros(XX.shape, dtype=bool)
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if ay != by:
            res ^= ((ay > YY) != (by > YY)) & (XX < ax + (bx - ax) * (YY - ay) / (by - ay))
    return res


def distance(lines, closed=True):
    d = np.full(XX.shape, 1e6)
    for line in lines:
        ends = line[1:] + line[:1] if closed else line[1:]
        for (ax, ay), (bx, by) in zip(line, ends):
            dx, dy = bx - ax, by - ay
            L2 = dx * dx + dy * dy
            if L2 > 1e-9:
                t = np.clip(((XX - ax) * dx + (YY - ay) * dy) / L2, 0.0, 1.0)
                d = np.minimum(d, np.hypot(XX - ax - t * dx, YY - ay - t * dy))
    return d


def smooth_np(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def box_mask(x0, x1, y0, y1, margin):
    return (XX > x0 - margin) & (XX < x1 + margin) & (YY > y0 - margin) & (YY < y1 + margin)


wet = inside(POND) ^ inside(ISLE_W) ^ inside(ISLE_E)
for poly in WATERS[1:]:
    wet |= inside(poly)
SHORE = np.where(wet, -1.0, 1.0) * distance(WATERS + ISLES)
GARDEN = inside(WALL)

HILLS = [                       # (x, y, radius, height): the islands' mounds and the rockeries
    (12.5, 27.5, 9.0, 3.6),     # Xuexiang Yunwei's, on the west island
    (-3.0, 29.0, 12.0, 2.6),
    (-17.0, 25.0, 6.0, 1.4),
    (37.0, 29.5, 8.0, 3.2),     # Daishuang's, on the east island
    (29.0, 23.0, 5.0, 1.2),
    (45.0, -12.6, 7.5, 3.0),    # Xiuqi's
    (34.0, -18.0, 7.0, 1.6),
    (17.0, -40.0, 8.0, 2.4),    # the rockery inside the gate
    (-1.0, -29.0, 5.0, 1.5),
    (-61.2, -2.0, 7.5, 4.6),    # Yiliang's, in the west garden
    (-40.0, 54.0, 13.0, 2.2),   # along the north shore
    (12.0, 60.0, 12.0, 2.0),
    (-49.0, 28.0, 7.0, 1.8),
    (63.0, 23.0, 5.0, 1.0),
]
mound = sum(h * smooth_np(1.0 - np.hypot(XX - x, YY - y) / r) for x, y, r, h in HILLS)
bank = WATER - 0.35 + (LAND - WATER + 0.35) * smooth_np(SHORE / 1.2)
HEIGHT = np.where(SHORE >= 0.0, bank + mound * smooth_np((SHORE - 1.5) / 4.0), WATER - 0.4 - 0.4 * smooth_np(-SHORE / 3.0))

PATHS = [                       # the garden's paths, paved with pebbles
    [(-8.4, 21.5), (-7.1, 23.8), (-6.2, 26.7), (-5.5, 29.6), (-3.9, 32.0), (-1.9, 33.9), (0.7, 35.5), (3.2, 36.4), (5.9, 36.8), (9.2, 36.9), (12.8, 36.2), (16.1, 34.4), (18.4, 32.3), (20.4, 29.5), (21.3, 26.5), (21.4, 23.8), (20.7, 21.1), (18.8, 19.5), (15.9, 18.3), (13.1, 17.7), (9.6, 18.0), (6.1, 19.3), (3.4, 20.3), (0.9, 21.1), (-2.0, 21.6), (-4.4, 22.4), (-7.1, 23.8)],
    [(26.8, 27.1), (29.3, 26.5), (31.5, 25.0), (33.8, 23.9), (36.5, 23.3), (39.9, 23.0), (42.5, 22.8), (45.0, 22.5), (47.8, 21.9), (49.3, 21.5)],
    [(35.4, 30.2), (31.3, 32.6), (28.5, 32.2), (27.5, 29.8), (26.8, 27.1)],
    [(38.8, 28.9), (41.0, 27.3), (42.4, 24.9), (42.5, 22.8)],
    [(-53.5, 8.6), (-53.8, 13.9), (-52.2, 16.7), (-50.0, 18.4), (-47.6, 20.1), (-45.1, 21.7), (-42.0, 22.9), (-38.5, 23.6), (-35.1, 42.4)],
    [(23.7, -10.1), (25.0, -7.0), (26.9, -4.3), (29.8, -1.9), (33.9, -0.3), (36.8, -0.0), (40.4, 0.1), (44.4, 0.0), (48.7, -0.1), (53.1, -0.3), (57.2, -0.6), (60.8, -0.8), (66.1, -1.1)],
    [(10.3, -34.9), (10.1, -37.9), (10.2, -40.6), (10.8, -43.2), (13.0, -45.5), (16.3, -46.4), (19.3, -46.6), (21.9, -46.4), (24.5, -44.6), (26.2, -40.8), (26.7, -37.9), (27.3, -34.2), (27.8, -30.1), (28.3, -25.8), (28.8, -21.7), (29.2, -17.9), (29.5, -14.9)],
    [(8.7, -33.3), (10.9, -35.2), (13.6, -37.0), (15.7, -38.8), (17.8, -41.5), (19.7, -44.6), (20.5, -46.7)],
    [(57.2, 46.9), (53.9, 47.4), (50.2, 48.0), (45.7, 48.7), (40.6, 49.5), (35.2, 50.3), (29.9, 51.1), (25.0, 51.8), (20.7, 52.4), (17.4, 52.7), (13.8, 53.1), (8.7, 53.8), (2.4, 54.7), (-4.5, 55.7), (-8.6, 56.3), (-11.6, 56.7), (-18.4, 57.7), (-24.5, 58.6), (-29.4, 59.3), (-32.7, 59.8), (-35.2, 60.3), (-38.6, 60.9), (-43.2, 61.8), (-45.7, 62.3), (-48.2, 62.8), (-52.9, 63.7)],
    [(-24.1, 16.8), (-20.8, 15.5), (-17.6, 13.7), (-14.2, 11.0), (-11.1, 7.4)],
    [(-24.1, 16.8), (-21.6, 16.7), (-17.9, 17.0), (-13.8, 17.9), (-10.0, 19.9), (-8.4, 21.5)],
    [(-11.1, 7.4), (-11.6, 10.1), (-11.6, 13.2), (-10.7, 17.1), (-8.4, 21.5)],
    [(4.4, 36.6), (5.1, 33.5), (6.5, 31.2), (7.2, 28.5), (7.2, 26.0), (6.6, 23.4), (5.1, 19.7)],
    [(6.8, 30.6), (9.4, 30.9), (12.4, 31.0), (15.9, 30.9), (19.9, 30.3)],
    [(-59.1, 44.4), (-49.7, 44.8), (-39.4, 45.1), (-37.4, 43.3), (-36.0, 43.1)],
    [(-49.7, 44.8), (-51.2, 41.5), (-50.8, 32.9), (-47.6, 32.9), (-47.5, 27.7), (-45.3, 26.5), (-45.1, 21.7)],
    [(-77.0, -6.7), (-74.2, -6.3), (-71.7, -4.9), (-70.6, -2.5), (-70.2, 0.1), (-69.4, 3.1), (-67.5, 5.0), (-65.5, 6.6), (-62.8, 7.2), (-57.3, 7.1)],
    [(34.7, -23.8), (33.0, -20.8), (30.5, -19.9), (28.8, -21.7)],
    [(34.0, -22.1), (30.5, -16.2), (30.3, -13.1), (31.9, -10.8)],
    [(29.5, -14.9), (30.7, -11.9), (33.6, -10.4), (36.3, -10.5), (38.9, -10.8), (41.1, -12.4), (42.2, -14.7), (42.4, -18.2), (42.1, -21.2), (41.7, -23.6)],
    [(50.4, -0.2), (50.0, -6.1), (49.1, -8.7), (47.5, -10.7), (46.6, -11.2)],
    [(-22.3, -7.6), (-21.9, -19.2), (-23.7, -23.4), (-20.3, -26.3)],
    [(-6.6, -1.4), (-6.6, -12.6), (-6.5, -25.4)],
    [(80.0, -40.0), (78.0, -20.0), (79.0, 0.0), (77.5, 20.0), (78.5, 40.0)],
]
PATH_MASK = (distance(PATHS, closed=False) < 0.8) & (SHORE > 0.4)

H_L, D_L, P_L, G_L = HEIGHT.tolist(), SHORE.tolist(), PATH_MASK.tolist(), GARDEN.tolist()


def at(grid, x, y):
    """The grid's value at (x, y) metres, read bilinearly."""
    fx, fy = (x - GX0) / STEP, (y - GY0) / STEP
    i, j = min(NX - 2, max(0, int(fx))), min(NY - 2, max(0, int(fy)))
    tx, ty = fx - i, fy - j
    r0, r1 = grid[j], grid[j + 1]
    return (r0[i] * (1 - tx) + r0[i + 1] * tx) * (1 - ty) + (r1[i] * (1 - tx) + r1[i + 1] * tx) * ty


def cell(grid, x, y):
    return grid[min(NY - 1, max(0, round((y - GY0) / STEP)))][min(NX - 1, max(0, round((x - GX0) / STEP)))]


def ground(x, y):
    return at(H_L, x, y)


def pick(z, nz, x, y):
    X, Y = x / S + CX, y / S + CY
    if cell(D_L, X, Y) < 1.6:
        return 2                # the banks of grey rock
    if not cell(G_L, X, Y):
        return 4                # the paved courtyards beyond the garden's wall
    if cell(P_L, X, Y):
        return 3
    return 1 if nz < 0.8 else 0


# the ground one piece with its base (ground_tile): the garden's top wraps over the edge in its own colours,
# brought down to the turf's top at the rim; where the pond reaches the rim at the back, its water runs on
# to the edge as the ground's own surface in the water's colour, a hair under the ponds' surface
RIM_W = 1.44            # from here out the ponds are the ground's own water, and no bare earth shows
WATERLINE = WATER - 0.03


def rim_wet(x, y):
    return math.hypot(x, y) > RIM_W and ground(x / S + CX, y / S + CY) < WATERLINE + 0.001


def tile_height(x, y):
    z = ground(x / S + CX, y / S + CY)
    return (max(z, WATERLINE) if math.hypot(x, y) > RIM_W else z) * S


def tile_pick(z, nz, x, y):
    if rim_wet(x, y):
        return 5
    k = pick(z, nz, x, y)
    return 0 if k == 1 and math.hypot(x, y) > RIM_W else k


M['courtEdge'] = material('courtEdge', '#b6b0a3', 0.88)     # the paving's own grey, plain, down the side
land = ground_tile(tile_height, [M['moss'], M['earth'], M['bank'], M['pebble'], M['court'], M['water'], M['courtEdge']], tile_pick,
                   rings=300, segs=1200, side_as={4: 6})
ponds = slab('ponds', M['water'], [(-2.0, -2.0), (2.0, -2.0), (2.0, 2.0), (-2.0, 2.0)], G - 0.002, G + WATER * S, margin=PLINTH_R - RIM_W - 0.01)

BEFORE = set(bpy.data.objects)


def P(x, y, z):
    return Vector(((x - CX) * S, (y - CY) * S, G + z * S))


def in_tile(x, y, pad=0.0):
    return math.hypot(x - CX, y - CY) < RC - pad


# everything of one kind goes into one mesh
WOOD, STONE, PLASTER, LATT, FRAME, VERMILION, CANE = (bmesh.new() for _ in range(7))
ROOF = bmesh.new()      # its faces: tiles laid along x, tiles laid along y, the gables' plaster, the eaves' boards
TX, TY, TP, TW = 0, 1, 2, 3


def add_box(bm, x, y, z0, z1, w, d, ang=0.0):
    """A box w x d metres (w along the angle `ang`) about (x, y), from z0 to z1 metres."""
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, (z0 + z1) / 2)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((w * S, d * S, (z1 - z0) * S, 1)))


def add_col(bm, x, y, z0, z1, r=0.13):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=r * S, radius2=r * 0.9 * S, depth=(z1 - z0) * S, matrix=Matrix.Translation(P(x, y, (z0 + z1) / 2)))


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def lowest(pts):
    return min(ground(x, y) for x, y in pts)


def unit(dx, dy):
    length = math.hypot(dx, dy)
    return dx / length, dy / length


def strip(pts, half):
    """The two edges of a band `half` metres either side of a polyline, mitred at its bends."""
    left, right = [], []
    for k, (x, y) in enumerate(pts):
        dirs = []
        if k > 0:
            dirs.append(unit(x - pts[k - 1][0], y - pts[k - 1][1]))
        if k < len(pts) - 1:
            dirs.append(unit(pts[k + 1][0] - x, pts[k + 1][1] - y))
        nx, ny = unit(sum(-dy for dx, dy in dirs), sum(dx for dx, dy in dirs))
        reach = half / max(0.35, -nx * dirs[0][1] + ny * dirs[0][0])
        left.append((x + nx * reach, y + ny * reach))
        right.append((x - nx * reach, y - ny * reach))
    return left, right


def ribbon(bm, left, right, z0s, z1s):
    """A solid band between two edge lines, from heights z0s up to z1s (metres, one per point)."""
    lb = [bm.verts.new(P(x, y, z)) for (x, y), z in zip(left, z0s)]
    lt = [bm.verts.new(P(x, y, z)) for (x, y), z in zip(left, z1s)]
    rb = [bm.verts.new(P(x, y, z)) for (x, y), z in zip(right, z0s)]
    rt = [bm.verts.new(P(x, y, z)) for (x, y), z in zip(right, z1s)]
    for k in range(len(left) - 1):
        bm.faces.new((lt[k], rt[k], rt[k + 1], lt[k + 1]))
        bm.faces.new((lb[k + 1], rb[k + 1], rb[k], lb[k]))
        bm.faces.new((lb[k], lt[k], lt[k + 1], lb[k + 1]))
        bm.faces.new((rb[k + 1], rt[k + 1], rt[k], rb[k]))
    bm.faces.new((lb[0], rb[0], rt[0], lt[0]))
    bm.faces.new((lt[-1], rt[-1], rb[-1], lb[-1]))


def level(z, pts):
    return [z] * len(pts)


def crossings(a, b, radius):
    """Where the segment a-b crosses the circle of `radius` metres about the tile's middle (0 to 1 along it)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    fx, fy = a[0] - CX, a[1] - CY
    qa, qb, qc = dx * dx + dy * dy, 2 * (fx * dx + fy * dy), fx * fx + fy * fy - radius * radius
    disc = qb * qb - 4 * qa * qc
    if disc <= 0.0:
        return []
    root = math.sqrt(disc)
    return sorted(t for t in ((-qb - root) / (2 * qa), (-qb + root) / (2 * qa)) if 0.0 < t < 1.0)


def clip_line(pts, pad=0.6):
    """The pieces of a polyline inside the base, `pad` metres in from its rim."""
    pieces, cur = [], []
    for a, b in zip(pts, pts[1:]):
        marks = [0.0] + crossings(a, b, RC - pad) + [1.0]
        for t0, t1 in zip(marks, marks[1:]):
            tm = (t0 + t1) / 2
            if in_tile(a[0] + (b[0] - a[0]) * tm, a[1] + (b[1] - a[1]) * tm, pad):
                if not cur:
                    cur = [(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0)]
                cur.append((a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1))
            elif cur:
                pieces.append(cur)
                cur = []
    if cur:
        pieces.append(cur)
    return pieces


def along(pts, spacing):
    """Points along a polyline no more than `spacing` metres apart, its corners among them."""
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        n = max(1, math.ceil(math.dist(a, b) / spacing))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    return out


def slope(f):
    """Tiles running down the face's slope."""
    f.normal_update()
    f.material_index = TY if abs(f.normal.x) > abs(f.normal.y) else TX


# ------------------------------------------------------------------ the roofs
def roof_shell(ring, edges, place, gable_t=2.0, fascia=0.3, close_top=True, NT=10, NU=12):
    """A roof's surface into ROOF. ring(t, e, u) is the local point (x, y, z metres) on ring t (0 the eave,
    1 the top) along edge e at u (-1 to 1); place(x, y) turns local x, y into the garden's. The eave gets a
    board `fascia` metres deep; on edges 1 and 3 the faces above gable_t are upright plaster gables."""
    def vert(x, y, z):
        gx, gy = place(x, y)
        return ROOF.verts.new(P(gx, gy, z))
    n = edges * NU
    eave = [ring(0.0, e, -1 + 2 * j / NU) for e in range(edges) for j in range(NU)]
    rings = [[vert(*ring(i / NT, e, -1 + 2 * j / NU)) for e in range(edges) for j in range(NU)] for i in range(NT + 1)]
    lip_top = [vert(x, y, z) for x, y, z in eave]
    lip_low = [vert(x, y, z - fascia) for x, y, z in eave]
    for k in range(n):
        ROOF.faces.new((lip_low[k], lip_low[(k + 1) % n], lip_top[(k + 1) % n], lip_top[k])).material_index = TW
    ROOF.faces.new(lip_low[::-1]).material_index = TW
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        upright = (i + 0.5) / NT > gable_t
        for k in range(n):
            f = ROOF.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
            if upright and k // NU in (1, 3):
                f.material_index = TP
            else:
                slope(f)
    if close_top:
        slope(ROOF.faces.new(rings[-1]))


def rect_ring(A, B, ridge, hip, h, curl, flare, z0):
    """A rectangular roof's rings: half-sizes A along the ridge and B across at the eave; the hips rise
    through the share `hip` of the height, above it the ends stand upright (0: a plain gable roof)."""
    def ring(t, e, u):
        lift = (1.0 - t) ** 2 * abs(u) ** 4
        fall = min(1.0, t / hip) if hip > 0.0 else 1.0
        X = A - (A - ridge) * fall + flare * lift
        Y = max(0.05, B * (1.0 - t)) + flare * lift
        z = z0 + h * t ** 1.6 + curl * lift
        return ((u * X, -Y, z), (X, u * Y, z), (-u * X, Y, z), (-X, -u * Y, z))[e]
    return ring


def poly_ring(R, n, rot, h, curl, flare, z0):
    """A pavilion's pyramid roof's rings: an n-sided eave of corner radius R, turned by rot."""
    def ring(t, e, u):
        r = max(0.05, R * (1.0 - t))
        a0, a1 = rot + 2 * math.pi * e / n, rot + 2 * math.pi * (e + 1) / n
        s = (u + 1.0) / 2.0
        x = r * (math.cos(a0) * (1 - s) + math.cos(a1) * s)
        y = r * (math.sin(a0) * (1 - s) + math.sin(a1) * s)
        lift = (1.0 - t) ** 2 * abs(u) ** 4
        grow = 1.0 + flare * lift / math.hypot(x, y)
        return (x * grow, y * grow, z0 + h * t ** 1.6 + curl * lift)
    return ring


def ridge_line(name, pts, radius):
    tube(name, M['ridge'], pts, radius * S)


def hips(name, ring, edges, place, top=1.0, ridge=0.0):
    """The ridges up the roof's corners, each swept up at the eave in the Suzhou way."""
    for e in range(edges):
        pts = [ring(top * i / 10, e, -1.0) for i in range(11)]
        x0, y0, z0 = pts[0]
        ox, oy = unit(x0 - math.copysign(ridge, x0), y0)
        line = [(x0 + ox * 0.55, y0 + oy * 0.55, z0 + 0.8)] + [(x, y, z + 0.15) for x, y, z in pts]
        ridge_line(f'{name}Hip{e}', [P(*place(x, y), z) for x, y, z in line], 0.13)


def finial(name, x, y, z, size=1.0):
    lathe(name, M['ridge'], [(r * size * S, h * size * S) for r, h in ((0.32, 0.0), (0.42, 0.25), (0.22, 0.6), (0.36, 0.85), (0.0, 1.3))], P(x, y, z), segs=10, smooth=True)


def hall_roof(name, cx, cy, z0, A, B, h, along_y=False, hip=0.5, curl=1.0, flare=0.4):
    """A Suzhou roof over a hall: hip-and-gable (hip < 1), hipped (1) or plain gabled (0), eave
    half-sizes A along the ridge and B across, rising h metres from z0, its corners swept up `curl` and
    out `flare` metres; the ridge along x, or along y."""
    ridge = A - B * hip

    def place(x, y):
        return (cx - y, cy + x) if along_y else (cx + x, cy + y)
    ring = rect_ring(A, B, ridge, hip, h, curl, flare, z0)
    roof_shell(ring, 4, place, gable_t=hip if hip > 0.0 else -1.0)
    if curl > 0.3:
        hips(name, ring, 4, place, ridge=ridge)
    zt = z0 + h + 0.2
    if ridge > 0.5:
        end = curl * 0.6
        line = [(-ridge - 0.6, 0.0, zt + 0.25 + end), (-ridge - 0.25, 0.0, zt + 0.1 + end * 0.4), (-ridge, 0.0, zt), (ridge, 0.0, zt), (ridge + 0.25, 0.0, zt + 0.1 + end * 0.4), (ridge + 0.6, 0.0, zt + 0.25 + end)]
        ridge_line(name + 'Ridge', [P(*place(x, y), z) for x, y, z in line], 0.24)
    else:
        finial(name + 'Finial', cx, cy, z0 + h - 0.1)


def pavilion_roof(name, cx, cy, z0, R, h, n, rot, curl=1.0, flare=0.45):
    def place(x, y):
        return (cx + x, cy + y)
    ring = poly_ring(R, n, rot, h, curl, flare, z0)
    roof_shell(ring, n, place, NU=8)
    hips(name, ring, n, place, top=0.92)
    finial(name + 'Finial', cx, cy, z0 + h - 0.15, 1.2)


def skirt(name, cx, cy, z0, A, B, a, b, h, along_y=False, curl=0.7, flare=0.3):
    """A skirt of roof round a storey, from eave half-sizes A x B up to a x b, rising h metres."""
    def place(x, y):
        return (cx - y, cy + x) if along_y else (cx + x, cy + y)

    def ring(t, e, u):
        lift = (1.0 - t) ** 2 * abs(u) ** 4
        X = A + (a - A) * t + flare * lift
        Y = B + (b - B) * t + flare * lift
        z = z0 + h * t ** 1.3 + curl * lift
        return ((u * X, -Y, z), (X, u * Y, z), (-u * X, Y, z), (-X, -u * Y, z))[e]
    roof_shell(ring, 4, place, close_top=False, NT=5)
    hips(name, ring, 4, place, top=0.8)


# ------------------------------------------------------------------ halls, pavilions, corridors
def hall_body(x0, x1, y0, y1, z0, h, along_y=False, porch=1.1, windows='long'):
    """Dark columns round a core of lattice windows over a plaster dado, and a beam and lattice frieze
    under the eaves. windows 'long' puts the lattice on the sides along the ridge, 'all' all round,
    'open' leaves the hall open."""
    nx, ny = max(2, round((x1 - x0) / 3.6)), max(2, round((y1 - y0) / 3.6))
    for i in range(nx + 1):
        for y in (y0, y1):
            add_col(WOOD, x0 + (x1 - x0) * i / nx, y, z0, z0 + h)
    for j in range(1, ny):
        for x in (x0, x1):
            add_col(WOOD, x, y0 + (y1 - y0) * j / ny, z0, z0 + h)
    for xa, ya, xb, yb in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
        ang = math.atan2(yb - ya, xb - xa)
        L = math.dist((xa, ya), (xb, yb))
        add_box(WOOD, (xa + xb) / 2, (ya + yb) / 2, z0 + h - 0.35, z0 + h, L + 0.25, 0.22, ang)
        add_box(LATT, (xa + xb) / 2, (ya + yb) / 2, z0 + h - 0.8, z0 + h - 0.35, L, 0.06, ang)
    if windows == 'open':
        return
    a0, a1, b0, b1 = x0 + porch, x1 - porch, y0 + porch, y1 - porch
    mx, my = (a0 + a1) / 2, (b0 + b1) / 2
    add_box(PLASTER, mx, my, z0, z0 + 0.9, a1 - a0, b1 - b0)
    if windows == 'all':
        add_box(LATT, mx, my, z0 + 0.9, z0 + h - 0.2, a1 - a0, b1 - b0)
        return
    add_box(PLASTER, mx, my, z0 + 0.9, z0 + h - 0.2, a1 - a0, b1 - b0)
    if along_y:
        for x in (a0, a1):
            add_box(LATT, x, my, z0 + 0.95, z0 + h - 0.5, 0.1, b1 - b0 - 0.6)
    else:
        for y in (b0, b1):
            add_box(LATT, mx, y, z0 + 0.95, z0 + h - 0.5, a1 - a0 - 0.6, 0.1)


def platform(pts, lift, floor=None):
    """A stone platform under a building, `lift` metres over the highest ground it covers (or at `floor`)."""
    top = max(ground(x, y) for x, y in pts) + lift if floor is None else floor
    prism(STONE, pts, lowest(pts) - 0.4, top)
    return top


def hall(name, x0, x1, y0, y1, lift, h, rise, along_y=False, windows='long', hip=0.5, curl=1.1, floor=None):
    """A Suzhou hall on its stone platform under a hip-and-gable roof, the eaves 1.2 metres out."""
    z0 = platform(rect(x0 - 0.6, x1 + 0.6, y0 - 0.6, y1 + 0.6), lift, floor)
    hall_body(x0, x1, y0, y1, z0, h, along_y, windows=windows)
    A, B = (x1 - x0) / 2 + 1.2, (y1 - y0) / 2 + 1.2
    if along_y:
        A, B = B, A
    hall_roof(name, (x0 + x1) / 2, (y0 + y1) / 2, z0 + h + 0.25, A, B, rise, along_y, hip=hip, curl=curl)
    return z0


def tower(name, x0, x1, y0, y1, lift, h1, h2, rise, along_y=False, floor=None):
    """A two-storey building: the lower storey with a skirt of roof round it, the upper one set in."""
    z0 = platform(rect(x0 - 0.6, x1 + 0.6, y0 - 0.6, y1 + 0.6), lift, floor)
    hall_body(x0, x1, y0, y1, z0, h1, along_y, windows='all')
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
    zu = z0 + h1 + 0.3
    add_box(WOOD, cx, cy, z0 + h1, zu, 2 * hx + 0.3, 2 * hy + 0.3)
    ux, uy = hx - 0.9, hy - 0.9
    A, B, a, b = (hy, hx, uy, ux) if along_y else (hx, hy, ux, uy)
    skirt(name + 'Skirt', cx, cy, z0 + h1 - 0.1, A + 1.1, B + 1.1, a - 0.25, b - 0.25, 1.2, along_y)
    hall_body(cx - ux, cx + ux, cy - uy, cy + uy, zu, h2, along_y, porch=0.35, windows='all')
    hall_roof(name, cx, cy, zu + h2 + 0.25, a + 1.2, b + 1.2, rise, along_y, curl=1.2)
    return z0


def pavilion(name, cx, cy, n, R, h, rise, rot, seats=True, entrances=(0,), curl=1.0, floor=None):
    """An open pavilion: n dark columns at corner radius R on a stone base, beams and a lattice frieze
    under the eaves, seats with leaning backs along the sides but the entrances, and a pyramid roof."""
    corners = [(cx + R * math.cos(rot + 2 * math.pi * k / n), cy + R * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]
    base = [(cx + (R + 0.5) * math.cos(rot + 2 * math.pi * k / n), cy + (R + 0.5) * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]
    z0 = platform(base + [(cx, cy)], 0.4, floor)
    for x, y in corners:
        add_col(WOOD, x, y, z0, z0 + h, 0.12)
    for k in range(n):
        (xa, ya), (xb, yb) = corners[k], corners[(k + 1) % n]
        ang, L = math.atan2(yb - ya, xb - xa), math.dist((xa, ya), (xb, yb))
        mx, my = (xa + xb) / 2, (ya + yb) / 2
        add_box(WOOD, mx, my, z0 + h - 0.3, z0 + h, L + 0.2, 0.18, ang)
        add_box(LATT, mx, my, z0 + h - 0.7, z0 + h - 0.3, L - 0.2, 0.05, ang)
        if seats and k not in entrances:
            ix, iy = unit(cx - mx, cy - my)
            add_box(WOOD, mx + ix * 0.22, my + iy * 0.22, z0 + 0.38, z0 + 0.46, L - 0.3, 0.42, ang)
            add_box(WOOD, mx, my, z0, z0 + 0.38, L - 0.3, 0.06, ang)
            add_box(WOOD, mx - ix * 0.05, my - iy * 0.05, z0 + 0.46, z0 + 0.95, L - 0.3, 0.06, ang)
    pavilion_roof(name, cx, cy, z0 + h + 0.2, R + 1.2, rise, n, rot, curl)
    return z0


def gable_roof(name, pts, zs, half, rise, fascia=0.2):
    """A tiled gable roof along a polyline, its eaves `half` metres either side, mitred at the bends."""
    left, right = strip(pts, half)

    def row(line, dz):
        return [ROOF.verts.new(P(x, y, z + dz)) for (x, y), z in zip(line, zs)]
    ridge = row(pts, rise)
    eave_l, eave_r = row(left, 0.0), row(right, 0.0)
    lip_l, lip_r = row(left, 0.0), row(right, 0.0)
    low_l, low_r = row(left, -fascia), row(right, -fascia)
    for k in range(len(pts) - 1):
        slope(ROOF.faces.new((eave_l[k], eave_l[k + 1], ridge[k + 1], ridge[k])))
        slope(ROOF.faces.new((ridge[k], ridge[k + 1], eave_r[k + 1], eave_r[k])))
        ROOF.faces.new((low_l[k + 1], low_l[k], lip_l[k], lip_l[k + 1])).material_index = TW
        ROOF.faces.new((low_r[k], low_r[k + 1], lip_r[k + 1], lip_r[k])).material_index = TW
        ROOF.faces.new((low_l[k], low_l[k + 1], low_r[k + 1], low_r[k])).material_index = TW
    ROOF.faces.new((eave_r[0], ridge[0], eave_l[0])).material_index = TP
    ROOF.faces.new((eave_l[-1], ridge[-1], eave_r[-1])).material_index = TP
    ridge_line(name + 'Ridge', [P(x, y, z + rise + 0.12) for (x, y), z in zip(pts, zs)], 0.16)


def moon_wall(name, cx, cy, ang, W, z0, H, T, zc, r, N=40):
    """An upright plaster panel W metres wide, H tall from z0 and T thick, centred on (cx, cy) along the
    angle `ang`, with a round opening of radius r, its middle zc above z0, lined with a grey stone ring."""
    ux, uy = math.cos(ang), math.sin(ang)
    nx, ny = -uy, ux
    angs = [2 * math.pi * (k + 0.5) / N for k in range(N)]
    corner_angles = sorted((math.atan2(v - zc, u) % (2 * math.pi), (u, v)) for u, v in ((W / 2, 0.0), (W / 2, H), (-W / 2, H), (-W / 2, 0.0)))

    def ray(a):
        ca, sa = math.cos(a), math.sin(a)
        reach = [(W / 2) / abs(ca)] if abs(ca) > 1e-9 else []
        if sa > 1e-9:
            reach.append((H - zc) / sa)
        if sa < -1e-9:
            reach.append(zc / -sa)
        return (min(reach) * ca, zc + min(reach) * sa)
    rim, at_ray = [], []
    for k, a in enumerate(angs):
        at_ray.append(len(rim))
        rim.append(ray(a))
        nxt = angs[k + 1] if k + 1 < N else angs[0] + 2 * math.pi
        rim += [c for ca, c in corner_angles if a < ca < nxt or a < ca + 2 * math.pi < nxt]

    def loop(pts, side):
        return [PLASTER.verts.new(P(cx + ux * u + nx * side * T / 2, cy + uy * u + ny * side * T / 2, z0 + v)) for u, v in pts]
    hole = [(r * math.cos(a), zc + r * math.sin(a)) for a in angs]
    m = len(rim)
    sides = []
    for side in (1, -1):
        inner, outer = loop(hole, side), loop(rim, side)
        sides.append((inner, outer))
        for k in range(N):
            span = (at_ray[(k + 1) % N] - at_ray[k]) % m
            arc = [outer[(at_ray[k] + i) % m] for i in range(span + 1)]
            PLASTER.faces.new([inner[k], inner[(k + 1) % N]] + arc[::-1])
    (fi, fo), (bi, bo) = sides
    for k in range(N):
        PLASTER.faces.new((fi[k], bi[k], bi[(k + 1) % N], fi[(k + 1) % N]))
    for i in range(m):
        PLASTER.faces.new((fo[i], fo[(i + 1) % m], bo[(i + 1) % m], bo[i]))
    frame = Matrix.Translation(P(cx, cy, z0 + zc)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
    annulus(name + 'Ring', M['moonRing'], (r + 0.22) * S, (r - 0.07) * S, -(T / 2 + 0.05) * S, (T / 2 + 0.05) * S, segs=64, matrix=frame)


def wall(name, pts, h=4.0, half=0.2, windows=5.5):
    """A white garden wall along a polyline, cut to the base, under a little roof of grey tiles, with
    lattice windows through it every `windows` metres (0 for none)."""
    for n, piece in enumerate(clip_line(pts, 3.0)):          # the walls end before the ground comes down to the rim
        left, right = strip(piece, half)
        low = min(ground(x, y) for x, y in along(piece, 2.0)) - 0.5
        ribbon(PLASTER, left, right, level(low, piece), level(LAND + h, piece))
        gable_roof(f'{name}{n}Coping', piece, level(LAND + h - 0.05, piece), half + 0.32, 0.42, fascia=0.12)
        for a, b in zip(piece, piece[1:]):
            L = math.dist(a, b)
            count = int(L / windows) if windows else 0
            ang = math.atan2(b[1] - a[1], b[0] - a[0])
            for i in range(count):
                t = (i + 0.5) / count
                x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                add_box(FRAME, x, y, LAND + 1.4, LAND + 2.7, 1.5, 2 * half + 0.05, ang)
                add_box(LATT, x, y, LAND + 1.55, LAND + 2.55, 1.2, 2 * half + 0.1, ang)



def T(x, y):
    return ((x - CX) * S, (y - CY) * S)


def paved(name, pts, top, mat=M['court']):
    """A paved terrace or courtyard, its sides standing down into any water as a stone embankment."""
    slab(name, mat, [T(x, y) for x, y in pts], G + (WATER - 0.3) * S, G + top * S, margin=0.02)


def balustrade(bm, line, z, height=0.55, spacing=1.6):
    """A low rail along a line: posts about every `spacing` metres and a rail on top."""
    for x, y in along(line, spacing):
        add_box(bm, x, y, z, z + height, 0.16, 0.16)
    rl, rr = strip(line, 0.06)
    ribbon(bm, rl, rr, level(z + height - 0.12, line), level(z + height, line))


def extend(pts, reach):
    """A polyline lengthened `reach` metres at both ends."""
    ax, ay = unit(pts[0][0] - pts[1][0], pts[0][1] - pts[1][1])
    bx, by = unit(pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1])
    return [(pts[0][0] + ax * reach, pts[0][1] + ay * reach)] + pts[1:-1] + [(pts[-1][0] + bx * reach, pts[-1][1] + by * reach)]


def bridge(name, pts, z=LAND + 0.05, half=0.75):
    """A low bridge of stone slabs on stone piers, zigzagging over the water, with a low stone rail."""
    pts = extend(pts, 0.8)
    left, right = strip(pts, half)
    ribbon(STONE, left, right, level(z - 0.3, pts), level(z, pts))
    for a, b in zip(pts, pts[1:]):
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        n = max(1, round(math.dist(a, b) / 2.5))
        for i in range(n + 1):
            x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
            add_box(STONE, x, y, WATER - 0.6, z - 0.3, 0.45, 2 * half - 0.3, ang)
    for side in strip(pts, half - 0.08):
        balustrade(STONE, side, z)


def corridor(name, pts, zs=None, half=1.1, h=2.6, rise=0.9, seats=True, rails=None, deck=None):
    """A covered corridor along a polyline: a stone floor (at zs metres, one per point; else on the
    garden's level), dark columns either side about every 2.8 metres, beams and a lattice frieze under a
    tiled gable roof that follows its bends; seats along the sides, or `rails` (a mesh) on a bridge,
    whose floor is a deck `deck` metres thick rather than standing on the ground."""
    pts = along(pts, 1.5) if zs is None else pts
    zs = level(LAND + 0.25, pts) if zs is None else zs
    fl, fr = strip(pts, half + 0.3)
    if deck is None:
        bottoms = [min(z - 0.6, ground(x, y) - 0.3) for (x, y), z in zip(pts, zs)]
    else:
        bottoms = [z - deck for z in zs]
    ribbon(STONE, fl, fr, bottoms, zs)
    for side in strip(pts, half):
        spots = along(side, 2.8)
        for k, (x, y) in enumerate(spots):
            z = zs[round(k * (len(zs) - 1) / max(1, len(spots) - 1))]
            add_col(WOOD, x, y, z, z + h, 0.11)
        bl, br = strip(side, 0.1)
        ribbon(WOOD, bl, br, [z + h - 0.3 for z in zs], [z + h for z in zs])
        ll, lr = strip(side, 0.03)
        ribbon(LATT, ll, lr, [z + h - 0.65 for z in zs], [z + h - 0.3 for z in zs])
        if rails is not None:
            ribbon(rails, ll, lr, [z + 0.5 for z in zs], [z + 0.95 for z in zs])
        elif seats:
            ribbon(WOOD, bl, br, [z + 0.38 for z in zs], [z + 0.46 for z in zs])
            ribbon(WOOD, ll, lr, [z + 0.46 for z in zs], [z + 0.9 for z in zs])
    gable_roof(name, pts, [z + h + 0.15 for z in zs], half + 0.6, rise)


# ------------------------------------------------------------------ terraces and courtyards
TERRACES = [            # (name, outline, top, paving)
    ('yuanxiangTerrace', [(3.3, -11.3), (3.1, -0.8), (23.8, 0.2), (23.9, -8.6), (21.0, -9.7), (7.9, -9.6), (7.9, -18.2), (6.1, -20.4), (3.3, -17.7)], LAND + 0.25, M['court']),
    ('haitangCourt', [(58.7, -8.6), (59.1, -1.7), (66.7, -2.0), (67.0, -13.6), (65.5, -9.0)], LAND + 0.12, M['pebble']),
    ('loquatCourt', [(51.6, -24.8), (54.0, -24.1), (56.4, -23.3), (58.3, -25.4), (57.9, -28.0), (56.1, -29.9), (53.4, -30.5), (51.1, -35.4), (66.5, -36.2), (67.6, -15.3), (56.6, -14.7), (56.2, -21.5), (51.8, -21.3)], LAND + 0.12, M['court']),
    ('yulanCourt', [(-50.2, -20.2), (-49.9, -30.6), (-37.8, -30.2), (-38.0, -19.9)], LAND + 0.12, M['court']),
]
for name, pts, top, mat in TERRACES:
    paved(name, pts, top, mat)
balustrade(STONE, [(3.4, -1.3), (23.6, -0.3)], LAND + 0.25)

# ------------------------------------------------------------------ the halls
HALLS = [               # name, x0, x1, y0, y1, platform, column height, roof rise, ridge along y, windows
    ('yuanxiang', 7.9, 21.0, -18.3, -9.6, 0.9, 4.6, 3.6, False, 'all'),        # the Hall of Distant Fragrance
    ('yiyu', -5.2, 3.3, -11.6, -1.6, 0.6, 3.9, 3.0, True, 'long'),
    ('yulan', -49.6, -38.4, -20.2, -8.8, 0.6, 4.2, 3.2, False, 'long'),
    ('linglong', 44.0, 50.0, -30.9, -23.1, 0.5, 3.6, 2.7, True, 'long'),
    ('tingyu', 51.8, 61.3, -43.9, -37.4, 0.5, 3.6, 2.8, False, 'long'),
    ('haitang', 58.5, 65.5, -13.5, -8.6, 0.5, 3.6, 2.6, False, 'long'),
    ('southHall', 9.9, 22.7, -54.8, -47.4, 0.6, 4.0, 3.0, False, 'long'),
    ('southWestHall', -55.8, -50.6, -29.2, -21.0, 0.5, 3.8, 2.6, True, 'long'),
    ('northEastHall', 57.5, 65.5, 43.0, 48.0, 0.5, 3.6, 2.6, False, 'long'),
    ('xuexiang', 10.1, 15.4, 25.7, 29.9, 0.4, 3.0, 2.4, False, 'open'),        # on the west island's hill
    ('xiuqi', 43.3, 46.7, -15.6, -9.6, 0.4, 3.0, 2.4, True, 'open'),
]
for name, x0, x1, y0, y1, lift, h, rise, along_y, windows in HALLS:
    hall(name, x0, x1, y0, y1, lift, h, rise, along_y, windows)

# Xiaocanglang, the water pavilion across the inlet, on stone piers
XZ = LAND + 0.3
prism(STONE, rect(-22.1, -12.9, -43.8, -37.4), XZ - 0.35, XZ)
for x in (-22.1, -19.8, -17.5, -15.2, -12.9):
    for y in (-43.5, -37.7):
        add_box(STONE, x, y, WATER - 0.6, XZ - 0.35, 0.5, 0.5)
hall_body(-21.5, -13.5, -43.2, -38.0, XZ, 3.2, windows='open')
hall_roof('xiaocanglang', -17.5, -40.6, XZ + 3.45, 5.2, 3.8, 2.5, curl=1.1)

# Jianshan Lou, two storeys rising from the water at the north-west
tower('jianshan', -30.7, -18.0, 35.6, 44.9, 0.0, 3.4, 3.0, 3.0, floor=WATER + 0.9)

# ------------------------------------------------------------------ the pavilions
SQ = math.sqrt(2.0)
PAVILIONS = [           # name, x, y, sides, corner radius, column height, roof rise, turn, entrances
    ('hefeng', -14.4, 14.8, 6, 2.0, 3.0, 2.6, 0.0, (1, 4)),                   # Hefeng Simian, on its islet
    ('daishuang', 37.05, 29.45, 6, 2.0, 3.0, 2.6, 0.0, (2,)),                 # on the east island's hill
    ('yiliang', -61.2, -2.0, 6, 1.9, 3.0, 2.5, 0.0, (0,)),                    # on its hill in the west garden
    ('lvyi', 52.9, 41.8, 4, 1.6 * SQ, 2.9, 2.3, math.pi / 4, (2,)),
    ('jiashi', 43.55, -40.2, 4, 1.8 * SQ, 3.0, 2.4, math.pi / 4, (1,)),
    ('songfeng', -10.6, -32.6, 4, 1.7 * SQ, 3.0, 2.4, math.pi / 4, (3,)),
    ('dezhen', -21.85, -31.0, 4, 2.0 * SQ, 3.0, 2.4, math.pi / 4, (0, 1, 2)),
    ('zhiqing', -30.15, -47.45, 4, 1.5 * SQ, 2.8, 2.2, math.pi / 4, (3,)),
]
for name, x, y, n, R, h, rise, rot, gates in PAVILIONS:
    pavilion(name, x, y, n, R, h, rise, rot, entrances=gates)

# Wuzhu Youju: white walls pierced by four round moon openings, a veranda of columns round them
WX, WY = 62.55, 14.25
WZ = platform(rect(WX - 3.5, WX + 3.5, WY - 3.5, WY + 3.5), 0.45)
for i in range(3):
    for x, y in ((-3.0 + 2.0 * i, -3.0), (3.0, -3.0 + 2.0 * i), (3.0 - 2.0 * i, 3.0), (-3.0, 3.0 - 2.0 * i)):
        add_col(WOOD, WX + x, WY + y, WZ, WZ + 3.6, 0.12)
for x, y, ang in ((0.0, -3.0, 0.0), (3.0, 0.0, math.pi / 2), (0.0, 3.0, 0.0), (-3.0, 0.0, math.pi / 2)):
    add_box(WOOD, WX + x, WY + y, WZ + 3.25, WZ + 3.6, 6.25, 0.2, ang)
    add_box(LATT, WX + x, WY + y, WZ + 2.85, WZ + 3.25, 5.8, 0.06, ang)
for k, (x, y, ang, width) in enumerate(((0.0, -1.9, 0.0, 4.1), (0.0, 1.9, 0.0, 4.1), (-1.9, 0.0, math.pi / 2, 3.5), (1.9, 0.0, math.pi / 2, 3.5))):
    moon_wall(f'wuzhuWall{k}', WX + x, WY + y, ang, width, WZ, 3.35, 0.3, 1.75, 1.25)
pavilion_roof('wuzhu', WX, WY, WZ + 3.8, 4.2 * SQ, 3.0, 4, math.pi / 4, curl=1.25)

# ------------------------------------------------------------------ the marble boat, Xiangzhou, its bow in the water
HULL = [(-38.3, -7.6), (-24.0, -7.6), (-22.4, -6.3), (-21.9, -5.2), (-22.4, -4.1), (-24.0, -2.8), (-38.3, -2.8)]
DECK = LAND + 0.5
prism(STONE, HULL, WATER - 0.4, DECK)
balustrade(STONE, [(-24.8, -7.35), (-24.0, -7.35), (-22.6, -6.2), (-22.15, -5.2), (-22.6, -4.2), (-24.0, -3.05), (-24.8, -3.05)], DECK, height=0.5, spacing=1.0)
hall_body(-28.4, -24.8, -6.9, -3.5, DECK, 3.0, windows='open')                 # the open pavilion at the bow
hall_roof('boatBow', -26.6, -5.2, DECK + 3.25, 2.6, 2.3, 2.0, curl=1.0)
hall_body(-32.8, -28.4, -6.9, -3.5, DECK, 2.6, porch=0.25)                     # the cabin
hall_roof('boatCabin', -30.6, -5.2, DECK + 2.85, 2.5, 2.1, 1.2, hip=0.0, curl=0.25, flare=0.1)
tower('chengguan', -38.0, -33.0, -7.3, -3.1, 0.0, 3.0, 2.6, 2.4, along_y=True, floor=DECK + 0.15)    # its two-storey stern
prism(STONE, rect(-27.2, -25.4, -10.4, -7.4), WATER - 0.4, DECK - 0.25)       # the gangplank to the shore

# ------------------------------------------------------------------ the covered corridors and the rainbow bridge
CORRIDORS = [
    [(69.0, -34.0), (69.5, -22.0), (70.4, -17.5), (70.0, -12.8), (69.6, -1.3), (69.2, 28.8), (58.3, 29.3), (58.8, 41.0)],
    [(-51.1, -20.2), (-51.2, -9.0), (-53.5, -8.5), (-53.6, 4.6)],
    [(-37.0, -8.0), (-37.0, -28.8), (-30.6, -28.8), (-30.6, -45.4)],
    [(-30.6, -38.9), (-22.4, -38.9)],
    [(-12.6, -38.9), (-8.6, -38.9), (-8.6, -35.9), (8.6, -35.9), (8.6, -53.8)],
    [(-3.9, -35.9), (-3.9, -18.7), (2.2, -18.7), (2.2, -12.2)],
    [(-3.9, -25.0), (-6.6, -25.0), (-10.4, -23.1)],
    [(-24.4, -31.4), (-30.6, -31.4)],
]
for k, line in enumerate(CORRIDORS):
    corridor(f'corridor{k}', line)
RAINBOW = along([(-10.4, -23.1), (-20.7, -28.6)], 0.8)          # Xiaofeihong, the covered bridge, arching over the inlet
corridor('xiaofeihong', RAINBOW, [LAND + 0.25 + 0.9 * math.sin(math.pi * k / (len(RAINBOW) - 1)) for k in range(len(RAINBOW))], seats=False, rails=VERMILION, deck=0.35)
WAVY = [p for p in along([(-57.7, 6.6), (-58.0, 17.0), (-58.4, 27.0), (-59.4, 32.0)], 1.0) if in_tile(*p, 2.6)]
corridor('waterCorridor', WAVY, [WATER + 1.0 + 0.4 * math.sin(0.5 * k) for k in range(len(WAVY))])

BRIDGES = [
    [(-11.6, 8.2), (-7.7, 1.9), (-7.0, 0.3), (-6.4, -1.0)],
    [(-39.0, 23.7), (-34.8, 23.2), (-33.0, 19.4), (-29.9, 20.0), (-28.5, 17.6), (-23.6, 16.7)],
    [(-15.0, 45.0), (-12.7, 46.2), (-11.6, 48.3), (-10.9, 50.2), (-8.8, 51.9), (-8.7, 54.4)],
    [(21.9, 26.6), (25.4, 27.0)],
    [(48.9, 21.6), (53.8, 20.6), (58.7, 19.8)],
    [(-36.4, 43.2), (-35.0, 43.0), (-31.3, 42.5)],
    [(8.6, -26.6), (8.4, -31.4), (8.7, -33.6)],
]
for k, line in enumerate(BRIDGES):
    bridge(f'bridge{k}', line)

# ------------------------------------------------------------------ the walls, and the moon gate to the west garden
OUTER = [(67.4, -50.4), (22.7, -46.6), (22.7, -47.7), (22.4, -54.8), (22.3, -58.6), (17.3, -58.5), (7.1, -58.3), (7.2, -54.0), (7.4, -37.5), (-8.0, -37.3), (-8.2, -40.1), (-9.4, -52.2), (-31.6, -52.2), (-31.7, -49.1), (-31.8, -45.9), (-32.1, -30.1), (-37.8, -30.2), (-49.9, -30.6), (-58.0, -30.8), (-58.3, -18.9), (-54.0, -18.8), (-54.2, -12.8), (-60.3, -13.2), (-60.8, -17.5), (-69.0, -18.0), (-94.6, -19.5)]
EAST = [(71.0, -34.0), (67.4, -50.4), (66.1, -110.3)]      # north of the Loquat Garden the east garden lies open
NORTH = [(-117.8, 74.5), (-9.5, 63.7), (-6.4, 101.0)]
for name, line in (('outerWall', OUTER), ('eastWall', EAST), ('northWall', NORTH), ('divideSouth', [(-54.2, -12.8), (-54.8, 5.4)]),
                   ('divideNorth', [(-55.4, 9.0), (-55.8, 30.0), (-56.4, 46.0)]), ('haitangWall', [(58.6, -8.4), (58.6, -1.6), (66.9, -1.6)])):
    wall(name, line)
moon_wall('bieyou', -54.05, 7.2, math.pi / 2, 4.4, LAND - 0.3, 4.9, 3.4, 1.85, 1.25)    # Bieyou Dongtian
hall_roof('bieyouRoof', -54.05, 7.2, LAND + 4.75, 2.7, 2.2, 1.4, along_y=True, curl=0.8)

# ------------------------------------------------------------------ the Zhongwang Fu's halls beyond the walls
HOUSES = []             # halls in rows facing south, each row's courtyard before it, filling the paved ground
OPEN = (~GARDEN) & (distance([OUTER, EAST, NORTH], closed=False) > 1.8) & (np.hypot(XX - CX, YY - CY) < RC - 2.0)
SUM = np.pad(np.cumsum(np.cumsum(~OPEN, axis=0), axis=1), ((1, 0), (1, 0)))


def clear(x0, x1, y0, y1):
    """Whether the box is all open paved ground, none of it taken by a hall already placed."""
    i0, i1 = int((x0 - GX0) / STEP), int((x1 - GX0) / STEP) + 1
    j0, j1 = int((y0 - GY0) / STEP), int((y1 - GY0) / STEP) + 1
    if i0 < 0 or j0 < 0 or i1 > NX or j1 > NY:
        return False
    if SUM[j1, i1] - SUM[j0, i1] - SUM[j1, i0] + SUM[j0, i0]:
        return False
    return not any(x0 < hx1 and hx0 < x1 and y0 < hy1 and hy0 < y1 for hx0, hx1, hy0, hy1 in HOUSES)


for gy in np.arange(CY - RC, CY + RC, 1.0):
    for gx in np.arange(CX - RC, CX + RC, 1.0):
        for w, d in ((14.0, 8.0), (11.0, 7.0), (8.0, 6.0)):
            x0, x1, y0, y1 = float(gx), float(gx) + w, float(gy), float(gy) + d
            if clear(x0 - 1.2, x1 + 1.2, y0 - 4.0, y1 + 1.2):
                HOUSES.append((x0, x1, y0, y1))
                break
print('HOUSES', len(HOUSES))
for k, (x0, x1, y0, y1) in enumerate(HOUSES):
    add_box(PLASTER, (x0 + x1) / 2, (y0 + y1) / 2, LAND - 0.3, LAND + 4.2, x1 - x0, y1 - y0)
    for i in range(round((x1 - x0) / 3.5)):
        add_box(LATT, x0 + (x1 - x0) * (i + 0.5) / round((x1 - x0) / 3.5), y0, LAND + 0.9, LAND + 3.2, 1.6, 0.1)
    hall_roof(f'house{k}', (x0 + x1) / 2, (y0 + y1) / 2, LAND + 4.2, (x1 - x0) / 2 + 0.3, (y1 - y0) / 2 + 0.8, 2.6, hip=0.0, curl=0.25, flare=0.0)

# ------------------------------------------------------------------ where things stand: for the rocks, trees and people to keep clear of
FOOTPRINTS = [(x0 - 0.6, x1 + 0.6, y0 - 0.6, y1 + 0.6) for _, x0, x1, y0, y1, *_ in HALLS]
FOOTPRINTS += [(x - R - 0.5, x + R + 0.5, y - R - 0.5, y + R + 0.5) for _, x, y, _, R, *_ in PAVILIONS]
FOOTPRINTS += [(WX - 3.5, WX + 3.5, WY - 3.5, WY + 3.5), (-38.3, -21.9, -7.6, -2.8), (-22.1, -12.9, -43.8, -37.4), (-31.3, -17.4, 35.0, 45.5), (-55.8, -52.3, 5.0, 9.4)]
FOOTPRINTS += [(x0, x1, y0, y1) for x0, x1, y0, y1 in HOUSES]
BUILT = np.zeros(XX.shape, dtype=bool)
for x0, x1, y0, y1 in FOOTPRINTS:
    BUILT |= box_mask(x0, x1, y0, y1, 0.0)
WALL_LINES = [OUTER, EAST, NORTH, [(-54.2, -12.8), (-54.8, 5.0)], [(-55.4, 9.4), (-55.8, 30.0), (-56.4, 46.0)], [(58.6, -8.4), (58.6, -1.6), (66.9, -1.6)]]
TO_CORRIDOR = distance(CORRIDORS + BRIDGES + [RAINBOW, WAVY], closed=False)
TO_WALL = distance(WALL_LINES, closed=False)
ON_TERRACE = np.zeros(XX.shape, dtype=bool)
for _, pts, _, _ in TERRACES:
    ON_TERRACE |= inside(pts)
ROCK_CLEAR = (BUILT | (TO_CORRIDOR < 1.6) | ON_TERRACE).tolist()
BUSY = np.zeros(XX.shape, dtype=bool)
for x0, x1, y0, y1 in FOOTPRINTS:
    BUSY |= box_mask(x0, x1, y0, y1, 3.5)
TREE_CLEAR = (BUSY | (TO_CORRIDOR < 3.2) | (TO_WALL < 2.0) | PATH_MASK | ON_TERRACE | (SHORE < 2.2)).tolist()
WALKS = ((PATH_MASK | ON_TERRACE) & ~BUILT & (TO_CORRIDOR > 1.0)).tolist()
TERRACE_L = ON_TERRACE.tolist()

# ------------------------------------------------------------------ Taihu rocks along the shores, and a few standing ones
ROCKS = bmesh.new()


def rock(bm, x, y, z, r, tall=1.0):
    """A lumpy grey rock about r metres across, `tall` times as high."""
    mark = len(bm.verts)
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r * S, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Diagonal((1.0 + 0.3 * rng.random(), 1.0 + 0.3 * rng.random(), tall, 1)))
    bm.verts.ensure_lookup_table()
    centre = P(x, y, z)
    for i in range(mark, len(bm.verts)):
        bm.verts[i].co = centre + (bm.verts[i].co - centre) * (0.72 + 0.5 * rng.random())


LAND_GRID = (SHORE > 0.0).tolist()
for poly in WATERS + ISLES:
    for a, b in zip(poly, poly[1:] + poly[:1]):
        L = math.dist(a, b)
        if L < 0.1:
            continue
        nx, ny = unit(b[1] - a[1], a[0] - b[0])
        for i in range(int(L / 1.4)):
            t = (i + rng.random()) / int(L / 1.4)
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            shoreline = cell(LAND_GRID, x + nx * 1.5, y + ny * 1.5) != cell(LAND_GRID, x - nx * 1.5, y - ny * 1.5)
            if shoreline and in_tile(x, y, 1.5) and not cell(ROCK_CLEAR, x, y):
                rock(ROCKS, x, y, WATER + 0.05, 0.4 + 0.45 * rng.random(), 0.8 + 0.5 * rng.random())
for x, y, h in ((5.0, -21.6, 3.2), (24.6, -20.2, 2.6), (61.0, -5.5, 3.0), (-44.0, -25.0, 2.8), (-35.6, -16.0, 2.4), (14.0, -43.0, 3.0), (52.5, -18.5, 2.5)):
    z = ground(x, y)
    for k in range(3):
        rock(ROCKS, x + 0.3 * math.cos(2.1 * k), y + 0.3 * math.sin(2.1 * k), z + h * (0.2 + 0.3 * k), 0.75 - 0.12 * k, 1.6)
finish('taihuRocks', ROCKS, M['taihu'], smooth_all=True)

# ------------------------------------------------------------------ lotus in the ponds
LEAVES, FLOWERS = bmesh.new(), bmesh.new()
for x0, x1, y0, y1, count in ((2.0, 42.0, 0.8, 6.0, 140), (-31.0, -14.0, -1.0, 12.0, 90), (44.0, 57.0, 2.0, 17.0, 80), (51.0, 58.5, -30.5, -23.0, 40), (-14.0, 22.0, 43.0, 52.0, 70), (-19.0, -12.0, -24.0, -4.0, 40)):
    for clump in range(count // 10):
        cx_, cy_ = rng.uniform(x0, x1), rng.uniform(y0, y1)
        for i in range(10):
            x, y = cx_ + rng.gauss(0.0, 1.4), cy_ + rng.gauss(0.0, 1.1)
            if cell(D_L, x, y) > -0.9 or not in_tile(x, y, 1.0):
                continue
            r = rng.uniform(0.3, 0.6)
            up = rng.random() < 0.3
            tilt = Matrix.Rotation(rng.uniform(-0.25, 0.25), 4, 'X') @ Matrix.Rotation(rng.uniform(-0.25, 0.25), 4, 'Y')
            z = WATER + (rng.uniform(0.3, 0.8) if up else 0.03)
            bmesh.ops.create_cone(LEAVES, cap_ends=True, segments=12, radius1=r * S, radius2=r * 1.05 * S, depth=0.05 * S, matrix=Matrix.Translation(P(x, y, z)) @ tilt)
            if up:
                bmesh.ops.create_cone(LEAVES, cap_ends=False, segments=4, radius1=0.02 * S, radius2=0.02 * S, depth=(z - WATER) * S, matrix=Matrix.Translation(P(x, y, (z + WATER) / 2)))
            if rng.random() < 0.12:
                fx, fy = x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.6, 0.6)
                bmesh.ops.create_cone(FLOWERS, cap_ends=True, segments=8, radius1=0.12 * S, radius2=0.2 * S, depth=0.22 * S, matrix=Matrix.Translation(P(fx, fy, WATER + 0.75)))
                bmesh.ops.create_cone(LEAVES, cap_ends=False, segments=4, radius1=0.02 * S, radius2=0.02 * S, depth=0.6 * S, matrix=Matrix.Translation(P(fx, fy, WATER + 0.34)))
finish('lotusLeaves', LEAVES, M['lotus'], smooth_sides=False)
finish('lotusFlowers', FLOWERS, M['lotusFlower'], smooth_all=True)

# ------------------------------------------------------------------ trees: willows by the water, pines on the hills, bamboo, broadleaf trees
def willow(name, x, y, h=7.0):
    z = G + ground(x, y) * S
    tx, ty = T(x, y)
    cylinder(name + 'Trunk', M['trunk'], 0.26 * S, h * 0.7 * S, (tx, ty, z), segs=10, r2=0.18 * S)
    bm = bmesh.new()
    top = P(x, y, ground(x, y) + h - 1.6)
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=2.4 * S, matrix=Matrix.Translation(top) @ Matrix.Diagonal((1.0, 1.0, 0.6, 1)))
    for k in range(28):
        a = 2 * math.pi * k / 28 + rng.uniform(-0.1, 0.1)
        rr = rng.uniform(1.4, 2.5)
        drop = rng.uniform(2.2, 3.6)
        base = top + Vector((math.cos(a) * rr * S, math.sin(a) * rr * S, -0.6 * S))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=0.08 * S, radius2=0.28 * S, depth=drop * S, matrix=Matrix.Translation(base - Vector((0, 0, drop * S / 2))))
    finish(name, bm, M['willow'], smooth_all=True)


def pine(name, x, y, h=6.5):
    z0 = ground(x, y)
    lean = rng.uniform(0, 2 * math.pi)
    lx, ly = math.cos(lean), math.sin(lean)
    tube(name + 'Trunk', M['trunk'], [P(x, y, z0 - 0.2), P(x + lx * 0.6, y + ly * 0.6, z0 + h * 0.4), P(x + lx * 1.4, y + ly * 1.4, z0 + h * 0.75), P(x + lx * 1.6, y + ly * 1.6, z0 + h)], 0.2 * S)
    bm = bmesh.new()
    for k, (f, r) in enumerate(((0.55, 1.9), (0.75, 1.6), (0.95, 1.3), (0.85, 1.0))):
        side = 1.2 if k % 2 else -0.9
        cx_ = x + lx * 1.4 * f - ly * side * 0.8
        cy_ = y + ly * 1.4 * f + lx * side * 0.8
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r * S, matrix=Matrix.Translation(P(cx_, cy_, z0 + h * f + 0.3)) @ Matrix.Diagonal((1.25, 1.0, 0.42, 1)))
    finish(name, bm, M['pine'], smooth_all=True)


def bamboo(name, x, y, n=14):
    z0 = ground(x, y) - 0.2
    bm = bmesh.new()
    for k in range(n):
        bx, by = x + rng.gauss(0.0, 0.7), y + rng.gauss(0.0, 0.7)
        hh = rng.uniform(4.5, 7.0)
        tilt = Matrix.Rotation(rng.uniform(-0.12, 0.12), 4, 'X') @ Matrix.Rotation(rng.uniform(-0.12, 0.12), 4, 'Y')
        bmesh.ops.create_cone(CANE, cap_ends=True, segments=6, radius1=0.045 * S, radius2=0.03 * S, depth=hh * S, matrix=Matrix.Translation(P(bx, by, z0 + hh / 2)) @ tilt)
        for j in range(3):
            f = 0.55 + 0.17 * j
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rng.uniform(0.5, 0.8) * S, matrix=Matrix.Translation(P(bx + rng.uniform(-0.4, 0.4), by + rng.uniform(-0.4, 0.4), z0 + hh * f)) @ Matrix.Diagonal((1.0, 1.0, 1.4, 1)))
    finish(name, bm, M['bamboo'], smooth_all=True)


WILLOWS = []            # leaning over the water here and there, never in front of a building
tries = 0
while len(WILLOWS) < 13 and tries < 20000:
    tries += 1
    x, y = rng.uniform(CX - RC, CX + RC), rng.uniform(CY - RC, CY + RC)
    if in_tile(x, y, 4.0) and 1.2 < cell(D_L, x, y) < 2.6 and not cell(ROCK_CLEAR, x, y) and x < 56.0 and all(math.dist((x, y), q) > 14.0 for q in WILLOWS):
        WILLOWS.append((x, y))
for k, (x, y) in enumerate(WILLOWS):
    willow(f'willow{k}', x, y, rng.uniform(6.0, 7.5))
PINES = [p for p in ((15.5, 23.5), (8.5, 30.5), (-6.0, 30.0), (40.0, 31.5), (33.5, 27.5), (48.0, -12.0), (-62.5, 2.5), (-58.5, -6.0), (17.5, -42.5), (2.0, -37.5)) if cell(D_L, *p) > 1.5]
for k, (x, y) in enumerate(PINES):
    pine(f'pine{k}', x, y, rng.uniform(5.5, 7.5))
BAMBOO = [p for p in ((25.5, -14.5), (-46.0, -6.0), (-28.0, -14.5), (5.0, -21.5), (63.0, -18.0), (-14.0, -47.0), (40.0, -33.5), (-33.5, -36.0)) if cell(D_L, *p) > 1.5]
for k, (x, y) in enumerate(BAMBOO):
    bamboo(f'bamboo{k}', x, y)

WOOD_AREAS = [          # OpenStreetMap's woods: the islands, the banks, the rockeries
    (9.1, 25.9, -48.5, -24.8), (-3.1, 9.2, -35.9, -19.3), (23.8, 33.4, -8.6, 0.7), (-75.0, -11.0, 45.5, 66.0), (31.6, 41.6, -25.6, -11.6), (-77.0, -65.5, -5.8, 9.4), (-24.1, -12.1, 6.5, 16.5), (-23.9, 22.7, 7.9, 41.9),
    (-55.2, -48.4, 18.2, 32.4), (-45.6, -38.5, 25.7, 43.3), (-11.0, 58.0, 48.0, 74.0), (-52.8, -34.5, -8.9, 5.9), (-31.7, -8.7, -52.2, -43.1),
    (-13.8, -4.7, -35.5, -1.1), (22.3, 49.5, 17.7, 38.4), (43.3, 59.1, -20.3, -1.2), (25.5, 49.5, -15.3, -0.8), (-66.8, -56.7, 32.6, 51.6),
    (-70.5, -54.2, -6.3, 5.5), (-35.6, -22.6, -22.8, -11.2), (22.7, 66.0, -46.0, -20.8),
]
TAKEN = [(x, y) for x, y in WILLOWS + PINES + BAMBOO]
tries, k = 0, 0
while k < 60 and tries < 20000:
    tries += 1
    x0, x1, y0, y1 = WOOD_AREAS[rng.randrange(len(WOOD_AREAS))]
    x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
    if not in_tile(x, y, 3.0) or cell(TREE_CLEAR, x, y) or any(math.dist((x, y), q) < 4.6 for q in TAKEN):
        continue
    TAKEN.append((x, y))
    tx, ty = T(x, y)
    tree(f'tree{k}', tx, ty, h=rng.uniform(5.0, 7.5) * S, r=rng.uniform(1.6, 2.4) * S, mat='leafDark' if k % 3 == 0 else 'leaf', z=G + ground(x, y) * S)
    k += 1

# ------------------------------------------------------------------ people on the paths, terraces and bridges
SHIRTS = ('red', 'blue', 'yellow', 'white', 'green')
SPOTS = [(-9.3, 4.5, LAND + 0.05), (-31.0, 19.75, LAND + 0.05), (-11.8, 48.0, LAND + 0.05), (52.0, 20.97, LAND + 0.05), (23.5, 26.8, LAND + 0.05),
         (-15.4, -25.55, LAND + 1.15), (-23.2, -5.0, DECK), (-23.6, -5.9, DECK)]     # on the bridges, the rainbow bridge's top, the boat's bow
for k, (x, y, z) in enumerate(SPOTS):
    person(f'onBridge{k}', *T(x, y), rng.random() * 6.28, SHIRTS[k % 5], scale=PS, z=G + z * S)
k, tries = 0, 0
while k < 40 and tries < 20000:
    tries += 1
    x, y = rng.uniform(CX - RC, CX + RC), rng.uniform(CY - RC, CY + RC)
    if not in_tile(x, y, 3.0) or not cell(WALKS, x, y):
        continue
    top = LAND + 0.25 if cell(TERRACE_L, x, y) else ground(x, y)
    person(f'p{k}', *T(x, y), rng.random() * 6.28, SHIRTS[k % 5], scale=PS, z=G + top * S + 0.0005)
    k += 1

# ------------------------------------------------------------------ the meshes, and the whole turned to the view
finish('timber', WOOD, M['wood'], smooth_sides=False)
finish('stonework', STONE, M['stone'], smooth_sides=False)
finish('plasterWalls', PLASTER, M['plaster'], smooth_sides=False)
finish('lattice', LATT, M['lattice'], smooth_sides=False)
finish('windowFrames', FRAME, M['moonRing'], smooth_sides=False)
finish('rainbowRails', VERMILION, M['vermilion'], smooth_sides=False)
finish('bambooCanes', CANE, M['cane'], smooth_all=True)
roofs = multi('roofs', ROOF, [M['tileX'], M['tileY'], M['plaster'], M['wood']], smooth=False)
for poly in roofs.data.polygons:
    poly.use_smooth = poly.material_index < TP

R = Matrix.Rotation(math.radians(TURN), 4, 'Z')
for ob in [land, ponds] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('suzhou-gardens')
