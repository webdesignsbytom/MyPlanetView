# Half Dome, Yosemite, in the high-quality look (hq.py): the granite dome with its sheer north-west
# face, sliced as if cut in half, streaked dark where water runs down it, its rounded back falling
# away in smooth exfoliated sheets; the talus apron at the face's foot, Mirror Lake below it and
# Tenaya Creek winding across the valley floor's meadow to the Merced; the valley's other granite
# walls behind, lower; ponderosa pines and firs on the floor and the ledges. A stylised landscape,
# drawn from shapes, not elevation data (the user's wish, 21 Dec 2026, for the US map's models).
# Run: blender -b --factory-startup -P half-dome.py -- half-dome-1024.png 1024 half-dome.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from mathutils.noise import noise

setup(base=False)
rng = random.Random(2141)


def streaked(mat, streak, scale=(16.0, 16.0, 0.35), amount=0.75):
    """Dark streaks running down a rock face (water stains on granite)."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = scale
    l.new(coord.outputs['Object'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.0
    nz.inputs['Detail'].default_value = 3.0
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.5, (1, 1, 1, 1)
    els[1].position, els[1].color = 0.62, lin(streak)
    l.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    bsdf = n['Principled BSDF']
    src = bsdf.inputs['Base Color'].links[0].from_socket
    mul = n.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = amount
    l.new(src, mul.inputs['A'])
    l.new(ramp.outputs['Color'], mul.inputs['B'])
    l.new(mul.outputs['Result'], bsdf.inputs['Base Color'])
    return mat


def conifers(name, spots, mats=('pine', 'fir')):
    """Many conifers as two meshes (a trunk, then three stacked cones each): spots are (x, y, z, h, r)."""
    bms = {m: bmesh.new() for m in mats}
    trunks = bmesh.new()
    for i, (x, y, z, h, r) in enumerate(spots):
        bm = bms[mats[i % len(mats)]]
        bmesh.ops.create_cone(trunks, cap_ends=True, cap_tris=False, segments=6, radius1=r * 0.16, radius2=r * 0.1, depth=h * 0.32,
                              matrix=Matrix.Translation((x, y, z + h * 0.14)))
        for z0, rr, hh in ((0.2, 1.0, 0.46), (0.44, 0.78, 0.38), (0.64, 0.55, 0.36)):
            bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=10, radius1=r * rr, radius2=0.0, depth=h * hh,
                                  matrix=Matrix.Translation((x, y, z + h * z0 + h * hh / 2)) @ Matrix.Rotation(rng.uniform(0, 6.3), 4, 'Z'))
    finish(name + 'Trunks', trunks, M['trunk'], smooth_sides=False)
    for m, bm in bms.items():
        finish(name + m, bm, M[m], smooth_all=True)


def smoothstep(a, b, t):
    t = min(1.0, max(0.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def nz2(x, y, s, z=0.37):
    return noise(Vector((x * s, y * s, z)))


# the dome's exfoliated sheets: faint bands of granite following its curve
M['granite'] = layered('domeGranite', ['#d6d1c7', '#cac4b9', '#d8d3c9', '#c6c0b4', '#d3cec4'], scale=2.6, distortion=1.2, detail=1.0, rough=0.62, bump=0.22, bump_scale=70)
M['face'] = streaked(material('faceGranite', '#cbc3b5', 0.7, vary='#bdb4a4', vary_scale=7, bump=0.35, bump_scale=55), '#6c6258')
M['cliff'] = streaked(material('valleyWall', '#c9c2b5', 0.72, vary='#bab3a6', vary_scale=3, bump=0.35, bump_scale=55), '#7d746a', amount=0.3)
M['talus'] = material('talus', '#b3ab9c', 0.9, vary='#9e9687', vary_scale=40, bump=0.5, bump_scale=160)
M['forest'] = material('forestFloor', '#5f8a3c', 0.9, vary='#557d36', vary_scale=14, bump=0.25, bump_scale=200)
M['pine'] = material('ponderosa', '#3f6a3a', 0.85, vary='#4b7842', vary_scale=14, bump=0.35, bump_scale=90)
M['fir'] = material('whiteFir', '#2f5a3a', 0.85, vary='#3a6845', vary_scale=14, bump=0.35, bump_scale=90)
M['lake'] = material('mirrorLake', '#3f8fa8', 0.05, vary='#4d9fb5', vary_scale=4, bump=0.02, bump_scale=40, coat=0.8)
M['boulder'] = material('boulder', '#bdb6a9', 0.85, vary='#a8a194', vary_scale=6, bump=0.4, bump_scale=60)

FLOOR = 0.0                 # the valley floor at the base's top, so the ground and the rim are one piece
EDGE = 0.06
# Half Dome: its middle, and its face's outward direction, turned 62 degrees off the camera's line so
# the face is seen at an angle and the dome's profile (a rounded back, a sheer drop) shows
C = (-0.3, 0.3)
TH = math.radians(176.0)
NX, NY = math.cos(TH), math.sin(TH)
TX, TY = -NY, NX
A_BACK, B_SIDE, HD = 1.05, 0.62, 1.08
LAKE = (C[0] + NX * 0.5 - TX * 0.08, C[1] + NY * 0.5 - TY * 0.08, 0.15, 0.1)


def creek_y(x):
    return -0.72 + 0.13 * math.sin(1.9 * x + 0.6) + 0.05 * math.sin(4.3 * x - 0.4)


def in_creek(x, y):
    return abs(y - creek_y(x)) < 0.055


def in_lake(x, y):
    cx, cy, rx, ry = LAKE
    return math.hypot((x - cx) / rx, (y - cy) / ry) < 1.0


def dome(x, y):
    u = (x - C[0]) * NX + (y - C[1]) * NY
    v = (x - C[0]) * TX + (y - C[1]) * TY
    vq = (v / B_SIDE) ** 2
    if u <= 0.0:
        q = math.sqrt((u / A_BACK) ** 2 + vq)
        if q >= 1.25:
            return 0.0, u
        top = HD * max(0.0, 1.0 - q ** 2.1) ** 0.62 * (1.0 + 0.06 * u / A_BACK)
        top += 0.12 * max(0.0, 1.25 - q) * max(0.0, 1.0 - q)       # the shoulders run out into the valley
        return top, u
    # the face: the dome's height at its edge, falling sheer within a few hundredths, onto the talus
    q = math.sqrt(vq)
    if q >= 1.0:
        return 0.0, u
    top = HD * max(0.0, 1.0 - q ** 2.1) ** 0.62
    drop = 1.0 - smoothstep(0.0, 0.03, u - 0.012 * math.sin(v * 9.0))
    talus = (0.3 + 0.05 * nz2(x, y, 14)) * max(0.0, 1.0 - u / 0.42) ** 1.3 * (1.0 - q ** 2)
    return max(top * drop, talus), u


def walls(x, y):
    """The valley's other granite walls behind, lower than the dome: a broken ridge round the back."""
    a = math.atan2(y, x)
    r = math.hypot(x, y)
    if not (0.05 < a < 2.6):
        return 0.0
    rise = smoothstep(0.92, 1.22, r + 0.08 * math.sin(a * 5.0))
    h = 0.48 + 0.14 * math.sin(a * 3.1 + 0.5) + 0.06 * nz2(x, y, 6)
    return rise * h * smoothstep(0.05, 0.4, a) * (1.0 - smoothstep(2.2, 2.6, a))


def ground(x, y):
    g = FLOOR + 0.012 * nz2(x, y, 5)
    if in_creek(x, y) or in_lake(x, y):
        return FLOOR - 0.016
    d = abs(y - creek_y(x))
    if d < 0.085:
        g = (FLOOR - 0.016) + (g - FLOOR + 0.016) * smoothstep(0.055, 0.085, d)
    cx, cy, rx, ry = LAKE
    e = math.hypot((x - cx) / rx, (y - cy) / ry)
    if e < 1.35:
        g = (FLOOR - 0.016) + (g - FLOOR + 0.016) * smoothstep(1.0, 1.35, e)
    return g


def H(x, y):
    d, _ = dome(x, y)
    h = max(ground(x, y), FLOOR + d if d > 0.0 else 0.0, FLOOR + walls(x, y))
    fade = min(1.0, max(0.0, (1.47 - math.hypot(x, y)) / EDGE))
    fade = fade * fade * (3 - 2 * fade)
    return FLOOR + (h - FLOOR) * fade


NAMES = ['forest', 'grass', 'granite', 'face', 'cliff', 'talus', 'lake']


def pick(z, nz, x, y):
    if (in_creek(x, y) or in_lake(x, y)) and z < FLOOR:
        return NAMES.index('lake')
    d, u = dome(x, y)
    if z > FLOOR + 0.1:
        if d > 0.0 and -0.02 < u < 0.06 and nz < 0.6:
            return NAMES.index('face')
        if d > 0.0 and u > 0.03 and z < FLOOR + 0.36:
            return NAMES.index('talus')
        if d > 0.0 and u <= 0.03:
            return NAMES.index('granite')              # the dome's back: smooth, pale exfoliated granite
        if nz < 0.55:
            return NAMES.index('cliff')
        return NAMES.index('granite')
    if d > 0.0 and u > 0.02 and z > FLOOR + 0.03:
        return NAMES.index('talus')
    # a meadow down the valley's middle, forest floor round it
    meadow = abs(y - creek_y(x) - 0.12) < 0.2 + 0.08 * nz2(x, y, 4) and abs(x) < 1.1
    return NAMES.index('grass' if meadow else 'forest')


land = ground_tile(H, [M[n] for n in NAMES], pick, rings=380, segs=1140)

# ------------------------------------------------------------------ boulders on the talus, pines and firs on the floor
BOULDERS, TREES = [], []
for p in scatter_on(land, 40000, (-1.5, 1.5, -1.5, 1.5), lambda p, m: math.hypot(p.x, p.y) < 1.4, seed=5):
    z = p.z - G
    d, u = dome(p.x, p.y)
    if d > 0 and 0.03 < u < 0.4 and FLOOR + 0.02 < z < FLOOR + 0.3 and len(BOULDERS) < 260 and rng.random() < 0.3:
        BOULDERS.append(((p.x, p.y, p.z + 0.004), rng.uniform(0.008, 0.02), 0.6))
        continue
    if in_creek(p.x, p.y) or in_lake(p.x, p.y) or z > FLOOR + 0.6:
        continue
    near_creek = abs(p.y - creek_y(p.x))
    meadow = abs(p.y - creek_y(p.x) - 0.12) < 0.24 and abs(p.x) < 1.1
    if meadow and rng.random() < 0.97:
        continue
    if near_creek < 0.09:
        continue
    steep_rock = z > FLOOR + 0.14
    if steep_rock and rng.random() < 0.85:
        continue
    if d > 0 and u < -0.05 and z > FLOOR + 0.25:          # never on the dome's own back
        continue
    if d > 0 and u > 0.0 and p.y < C[1] + 0.1 and rng.random() < 0.6:   # thinner in front of the face's foot
        continue
    if len(TREES) < 560 and rng.random() < 0.06:
        h = rng.uniform(0.07, 0.12)
        TREES.append((p.x, p.y, p.z - 0.004, h, h * rng.uniform(0.28, 0.34)))
blob_cloud('talusBoulders', M['boulder'], BOULDERS, subdivisions=1)
conifers('valleyConifers', TREES)
print('TREES', len(TREES), 'BOULDERS', len(BOULDERS))
render('half-dome')
