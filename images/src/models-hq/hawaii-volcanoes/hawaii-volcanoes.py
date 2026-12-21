# Kīlauea, Hawaiʻi Volcanoes, in the high-quality look (hq.py): the summit caldera, a broad bowl sunk
# into the shield volcano with sheer walls of layered basalt, its floor of fresh black lava; in it the
# crater of Halemaʻumaʻu, its lava lake glowing through a crust broken into plates, a fountain playing
# on it and a plume of steam and gas rising and drifting off; yellow sulphur banks steaming on the
# rim; the dark pāhoehoe flows of the shield round it, and the ʻōhiʻa forest on the rim's wetter side,
# red with lehua blossom. A stylised landscape, drawn from shapes, not elevation data.
# Run: blender -b --factory-startup -P hawaii-volcanoes.py -- hawaii-volcanoes-1024.png 1024 hawaii-volcanoes.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from mathutils.noise import noise

setup(base=False)
rng = random.Random(1983)


def smoothstep(a, b, t):
    t = min(1.0, max(0.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def nz2(x, y, s, z=0.71):
    return noise(Vector((x * s, y * s, z)))


def lava_lake(name):
    """A lava lake: dark crust in plates, molten lava glowing in the cracks between them."""
    mat = material(name, '#2a2421', 0.55, bump=0.3, bump_scale=120)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    vor = n.new('ShaderNodeTexVoronoi')
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs['Scale'].default_value = 18.0
    l.new(coord.outputs['Object'], vor.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin('#ff7a1c')
    els[1].position, els[1].color = 0.07, (0, 0, 0, 1)
    l.new(vor.outputs['Distance'], ramp.inputs['Fac'])
    bsdf = n['Principled BSDF']
    l.new(ramp.outputs['Color'], bsdf.inputs['Emission Color'])
    bsdf.inputs['Emission Strength'].default_value = 3.5
    crust = n.new('ShaderNodeMix')
    crust.data_type = 'RGBA'
    crust.inputs['A'].default_value = lin('#d9481a')
    crust.inputs['B'].default_value = lin('#2b2522')
    mr = n.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 0.0, 0.08
    l.new(vor.outputs['Distance'], mr.inputs['Value'])
    l.new(mr.outputs['Result'], crust.inputs['Factor'])
    l.new(crust.outputs['Result'], bsdf.inputs['Base Color'])
    return mat


def crowns(name, spots):
    """ʻŌhiʻa trees: a trunk each, crowns of soft blobs in two greens, dotted with red lehua blossom."""
    trunks = bmesh.new()
    leaf, dark, bloom = [], [], []
    for x, y, z, h, r in spots:
        bmesh.ops.create_cone(trunks, cap_ends=True, cap_tris=False, segments=6, radius1=r * 0.16, radius2=r * 0.1, depth=h * 0.6,
                              matrix=Matrix.Translation((x, y, z + h * 0.3)))
        for k in range(4):
            a = k * 1.7 + rng.uniform(0, 0.6)
            c = (x + r * 0.45 * math.cos(a), y + r * 0.45 * math.sin(a), z + h * rng.uniform(0.62, 0.8))
            (leaf if k % 2 else dark).append((c, r * rng.uniform(0.5, 0.65), 0.8))
        dark.append(((x, y, z + h * 0.86), r * 0.62, 0.8))
        for k in range(5):
            a = rng.uniform(0, 6.3)
            bloom.append(((x + r * 0.62 * math.cos(a), y + r * 0.62 * math.sin(a), z + h * rng.uniform(0.7, 0.95)), r * 0.13, 1.0))
    finish(name + 'Trunks', trunks, M['trunk'], smooth_sides=False)
    blob_cloud(name + 'Leaf', M['ohia'], leaf, subdivisions=2)
    blob_cloud(name + 'LeafDark', M['ohiaDark'], dark, subdivisions=2)
    blob_cloud(name + 'Lehua', M['lehua'], bloom, subdivisions=1)


M['basalt'] = material('pahoehoe', '#5a544e', 0.82, vary='#4b4642', vary_scale=14, bump=0.55, bump_scale=90)
M['oldFlow'] = material('oldFlow', '#6f5f52', 0.88, vary='#7d6b5b', vary_scale=10, bump=0.5, bump_scale=90)
M['flowNew'] = material('newFlow', '#3c3835', 0.45, vary='#46413d', vary_scale=20, bump=0.5, bump_scale=120, coat=0.3)
M['wall'] = layered('calderaWall', ['#6e655c', '#5c544c', '#7a7065', '#635a52', '#857a6c'], scale=7.0, distortion=1.5, detail=2.0, rough=0.85, bump=0.4, bump_scale=60)
M['ash'] = material('tephra', '#8a7d6c', 0.9, vary='#7b6f60', vary_scale=10, bump=0.3, bump_scale=200)
M['sulphur'] = material('sulphurBank', '#d8c44a', 0.8, vary='#e6d77a', vary_scale=16, bump=0.3, bump_scale=160)
M['scrubland'] = material('ohiaScrub', '#6f8f45', 0.88, vary='#62803d', vary_scale=12, bump=0.3, bump_scale=200)
M['lake'] = lava_lake('lavaLake')
M['fountain'] = material('fountain', '#ffcf6a', 0.5, emission=('#ffb347', 12.0))
M['ohia'] = material('ohia', '#5f8e3e', 0.85, vary='#6c9a46', vary_scale=14, bump=0.35, bump_scale=90)
M['ohiaDark'] = material('ohiaDark', '#406f34', 0.85, vary='#4b7b3b', vary_scale=14, bump=0.35, bump_scale=90)
M['lehua'] = material('lehua', '#d23a2f', 0.6)
M['steam'] = material('volcanicSteam', '#e9ebee', 0.9, vary='#d7dbe0', vary_scale=3, sss=0.12)
M['gas'] = material('vog', '#c7c4c0', 0.9, vary='#b8b4af', vary_scale=3, sss=0.1)

CAL = (0.08, 0.28, 0.98, 0.74)             # the caldera: middle, half axes
PIT = (0.2, 0.36, 0.42)                     # Halemaʻumaʻu: middle, radius
FLOOR_Z, LAKE_Z = 0.07, -0.035
SULPHUR = [(-0.62, -0.42, 0.12), (-0.4, -0.58, 0.08), (0.82, -0.36, 0.09)]


def shield(x, y):
    """The shield's summit: rising from the base's edge to the caldera's rim, higher behind, lumpy with old flows."""
    rc = math.hypot((x - CAL[0]) / (CAL[2] + 0.55), (y - CAL[1]) / (CAL[3] + 0.6))
    up = 1.0 - smoothstep(0.6, 1.35, rc)
    return up * (0.2 + 0.1 * smoothstep(-0.8, 1.0, y)) + 0.02 * nz2(x, y, 3) * up + 0.008 * nz2(x, y, 11)


def cal_e(x, y):
    cx, cy, rx, ry = CAL
    a = math.atan2(y - cy, x - cx)
    return math.hypot((x - cx) / rx, (y - cy) / ry) * (1.0 + 0.05 * math.sin(a * 4.0 + 1.0) + 0.03 * nz2(x, y, 5))


def H(x, y):
    e = cal_e(x, y)
    s = shield(x, y)
    lip = 0.05 * math.exp(-((e - 1.04) / 0.08) ** 2)          # the rim raised a little round the bowl
    h = s + lip
    if e < 1.0:
        front = smoothstep(-0.6, 0.6, y - CAL[1])                # the far walls the steeper
        floor = FLOOR_Z + 0.01 * nz2(x, y, 7)
        h = floor + (s + lip - floor) * smoothstep(0.9 - 0.04 * front, 1.0, e)
        r = math.hypot(x - PIT[0], y - PIT[1]) / PIT[2]
        if r < 1.0:                                              # Halemaʻumaʻu: a pit inside the caldera, a terrace part way down, its lake at the bottom
            mid = LAKE_Z + 0.5 * (floor - LAKE_Z)
            h = mid + (floor - mid) * smoothstep(0.92, 1.0, r) if r > 0.8 else LAKE_Z + (mid - LAKE_Z) * smoothstep(0.7, 0.8, r)
    return h                                                     # cut straight at the edge: no slope down to the rim


NAMES = ['basalt', 'flowNew', 'wall', 'ash', 'sulphur', 'scrubland', 'lake', 'oldFlow']


def forest_side(x, y):
    """The rim's wetter north-east side, where the ʻōhiʻa forest grows: the left and back of the tile."""
    return (y - 0.45 * x) > 0.55 + 0.15 * nz2(x, y, 3) and cal_e(x, y) > 1.12


def pick(z, nz, x, y):
    e = cal_e(x, y)
    r = math.hypot(x - PIT[0], y - PIT[1]) / PIT[2]
    if e < 1.0 and r < 0.7:
        return NAMES.index('lake')
    if nz < 0.62:
        return NAMES.index('wall')
    if e < 1.0:
        if z > FLOOR_Z + 0.04:
            return NAMES.index('ash')                     # the rim's top, never the floor's fresh black lava
        return NAMES.index('flowNew' if r > 1.05 or nz > 0.9 else 'wall')
    for sx, sy, sr in SULPHUR:
        if math.hypot(x - sx, y - sy) < sr * (1.0 + 0.3 * nz2(x, y, 12)):
            return NAMES.index('sulphur')
    if forest_side(x, y):
        return NAMES.index('scrubland')
    if e < 1.18:
        return NAMES.index('ash')
    # fresher flows in narrow tongues running down the shield from the caldera
    a = math.atan2(y - CAL[1], x - CAL[0])
    flow = math.sin(a * 9.0 + 2.4 * nz2(x, y, 2.5) + 1.5 * math.hypot(x, y))
    if flow > 0.8:
        return NAMES.index('flowNew')
    return NAMES.index('oldFlow' if flow < -0.85 else 'basalt')


land = ground_tile(H, [M[n] for n in NAMES], pick, rings=320, segs=960)

# ------------------------------------------------------------------ the lake's fountain, the plume of steam and gas, the sulphur banks' steam
FOUNT = []
fx, fy = PIT[0] + 0.05, PIT[1] + 0.02
for k in range(40):
    t = rng.random()
    a = rng.uniform(0, 6.3)
    d = 0.035 * t
    FOUNT.append(((fx + d * math.cos(a), fy + d * math.sin(a), G + LAKE_Z + 0.01 + 0.1 * (1.0 - t) ** 0.7 * rng.uniform(0.5, 1.0)), rng.uniform(0.006, 0.012), 1.0))
blob_cloud('lavaFountain', M['fountain'], FOUNT, subdivisions=1)
STEAM, GAS = [], []
for k in range(120):
    t = k / 119.0
    z = G + LAKE_Z + 0.08 + t * 1.15
    cx = PIT[0] - 0.05 + 0.45 * t ** 1.6
    cy = PIT[1] + 0.05 + 0.18 * t ** 1.6
    rr = 0.06 + 0.15 * t
    for j in range(2):
        a = rng.uniform(0, 6.3)
        d = rr * rng.uniform(0, 0.6)
        (STEAM if rng.random() < 0.7 else GAS).append(((cx + d * math.cos(a), cy + d * math.sin(a), z + rng.uniform(-0.03, 0.03)), rr * rng.uniform(0.55, 0.85), 0.85))
for sx, sy, sr in SULPHUR:                                   # low wisps drifting off the sulphur banks
    for k in range(3):
        t = k / 2.0
        STEAM.append(((sx + 0.05 * t, sy + 0.02 * t, G + shield(sx, sy) + 0.03 + 0.025 * t), 0.03 + 0.015 * t, 0.4))
blob_cloud('steamPlume', M['steam'], STEAM, subdivisions=2)
blob_cloud('gasPlume', M['gas'], GAS, subdivisions=2)

# ------------------------------------------------------------------ the ʻōhiʻa forest on the wetter side, scattered trees and scrub elsewhere
TREES = []
for p in scatter_on(land, 30000, (-1.5, 1.5, -1.5, 1.5), lambda p, m: math.hypot(p.x, p.y) < 1.44, seed=4):
    if cal_e(p.x, p.y) < 1.14:
        continue
    dense = forest_side(p.x, p.y)
    if (dense and rng.random() < 0.12) or (not dense and cal_e(p.x, p.y) > 1.25 and rng.random() < 0.0015):
        h = rng.uniform(0.07, 0.11)
        TREES.append((p.x, p.y, p.z - 0.004, h, h * rng.uniform(0.42, 0.5)))
    if len(TREES) > 420:
        break
crowns('ohia', TREES)
print('TREES', len(TREES))
render('hawaii-volcanoes')
