# Torres del Paine (Chile) in the high-quality look (hq.py, scenery.py), laid out in metres with the relief
# squeezed as a museum model: the classic view from the Base Las Torres lookout. The three granite towers
# stand side by side at the back, Torre Sur on the left (broad, its summit a sharp point), Torre Central in
# the middle (slender, sheer, a squared crown) and Torre Norte on the right (shorter, its rounded crest
# sloping away to the right), joined low down by cols; each is pale grey granite cut by vertical joints,
# chimneys and cracks, with slabs standing proud of the faces, horizontal joints and ledges, snow lying on
# the ledges and slab tops, the rock streaked dark where water runs and warm where it has weathered. Their
# sedimentary cap is long eroded away (the Cuernos keep theirs): the dark, bedded hornfels of the contact
# shows in the cirque's headwall under them and in the shoulders that close the cirque on both sides.
# Below the headwall the cirque's bench holds a small hanging glacier, crevassed, its blue ice front
# standing over the talus; snow lies in patches on the bench, the shoulders and in the couloirs. Talus
# cones ribbed down their fall lines spill from the couloirs to the glacial lagoon, a turquoise-green tarn
# in its own basin, held by the terminal moraine where the lookout is, with lateral moraines along its
# sides; the slopes are boulder fields, big blocks rolled to the bottom. Hikers climb the moraine trail and
# stand on its crest; lenga beech woods and dark shrubs cover the lower slopes at both sides, and the
# Patagonian turf runs round to the rim. The ground is one piece with its base (ground_tile), every rise
# coming down to the turf's top inside the rim.
# Run: blender -b --factory-startup -P torres-del-paine.py -- torres-del-paine-1024.png 1024 torres-del-paine.blend [samples]
import os
import sys
import math
import random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import sst, cavity, multi
from parts import Kit
from scenery import Land, wood, _block
from mathutils import noise as mnoise

setup(base=False)
S = 0.012
PL = Plan(S)
K = Kit(PL)
rng = random.Random(4417)
CA, SA = math.cos(math.radians(32.0)), math.sin(math.radians(32.0))


# ------------------------------------------------------------------ the plan: u across the view, v away from the camera
def xy(u, v):
    return CA * u + SA * v, -SA * u + CA * v


def uv(x, y):
    return CA * x - SA * y, SA * x + CA * y


def P(u, v, z):
    return PL.p(*xy(u, v), z)


def n2(u, v, f, seed):
    return mnoise.noise(Vector((u * f, v * f, seed)))


def smax(a, b, k):
    m = max(a, b)
    return m + k * math.log(math.exp((a - m) / k) + math.exp((b - m) / k))


def smin(a, b, k):
    return -smax(-a, -b, k)


def seg_d(u, v, pts):
    best = 1e9
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        du, dv = u1 - u0, v1 - v0
        t = max(0.0, min(1.0, ((u - u0) * du + (v - v0) * dv) / (du * du + dv * dv)))
        best = min(best, math.hypot(u - u0 - t * du, v - v0 - t * dv))
    return best


# ------------------------------------------------------------------ materials
def mix_in(mat, fac, colour):
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base_ = n['Principled BSDF'].inputs['Base Color']
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(fac, m.inputs['Factor'])
    if base_.links:
        l.new(base_.links[0].from_socket, m.inputs[6])
    else:
        m.inputs[6].default_value = base_.default_value
    m.inputs[7].default_value = lin(colour)
    l.new(m.outputs[2], base_)


def ranged(mat, src, lo, hi, amount):
    n, l = mat.node_tree.nodes, mat.node_tree.links
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(src, r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
    r.inputs['To Max'].default_value = amount
    return r.outputs['Result']


def tex(mat, size, stretch=1.0, detail=3.0, shift=0.0):
    """Noise over the model, its features about `size` metres across and `stretch` times as tall."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (size * S), 1.0 / (size * S), 1.0 / (size * stretch * S))
    mp.inputs['Location'].default_value = (shift, 2.0 * shift, 0.5 * shift)
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs['Vector'])
    t = n.new('ShaderNodeTexNoise')
    t.inputs['Detail'].default_value = detail
    l.new(mp.outputs['Vector'], t.inputs['Vector'])
    return t.outputs['Fac']


def product(mat, a, b):
    n, l = mat.node_tree.nodes, mat.node_tree.links
    m = n.new('ShaderNodeMath')
    m.operation = 'MULTIPLY'
    l.new(a, m.inputs[0])
    l.new(b, m.inputs[1])
    return m.outputs[0]


def beds(mat, thick, dip, colour, amount):
    """Bedding: each bed `thick` metres, dipping, wavy, its own shade."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], sep.inputs[0])
    a = n.new('ShaderNodeMath')
    a.operation = 'MULTIPLY_ADD'
    l.new(sep.outputs['X'], a.inputs[0])
    a.inputs[1].default_value = dip
    l.new(sep.outputs['Z'], a.inputs[2])
    b = n.new('ShaderNodeMath')
    b.operation = 'MULTIPLY_ADD'
    l.new(a.outputs[0], b.inputs[0])
    b.inputs[1].default_value = 1.0 / (thick * S)
    l.new(ranged(mat, tex(mat, 18.0, 0.4, 2.0, 7.0), 0.3, 0.7, 1.6), b.inputs[2])
    fl = n.new('ShaderNodeMath')
    fl.operation = 'FLOOR'
    l.new(b.outputs[0], fl.inputs[0])
    wn = n.new('ShaderNodeTexWhiteNoise')
    wn.noise_dimensions = '1D'
    l.new(fl.outputs[0], wn.inputs['W'])
    mix_in(mat, ranged(mat, wn.outputs['Value'], 0.35, 1.0, amount), colour)


def granite(name, base, light):
    """Paine granite: pale grey, warm and rust-tinged in broad weathered patches, cooler where fresh, streaked
    dark down the faces where the water runs, speckled with its dark crystals, dark in its cracks."""
    mat = material(name, base, 0.8, vary=light, vary_scale=9, bump=0.5, bump_scale=450)
    mix_in(mat, ranged(mat, tex(mat, 22.0, 1.3, 2.0, 1.0), 0.52, 0.66, 0.5), '#c9ad87')
    mix_in(mat, ranged(mat, tex(mat, 8.0, 2.0, 3.0, 2.0), 0.36, 0.48, 0.35), '#99948b')
    mix_in(mat, product(mat, ranged(mat, tex(mat, 2.5, 24.0, 2.0, 3.0), 0.56, 0.66, 0.85),
                        ranged(mat, tex(mat, 12.0, 2.0, 2.0, 4.0), 0.42, 0.56, 1.0)), '#6c6861')
    mix_in(mat, ranged(mat, tex(mat, 0.3, 1.0, 4.0, 5.0), 0.6, 0.72, 0.4), '#7a756d')
    return cavity(mat, 0.04, 0.28)


def hornfels(name, base, light):
    """The dark baked sediments under the granite: brown-black, in thin wavy beds, rusty in patches."""
    mat = material(name, base, 0.88, vary=light, vary_scale=12, bump=0.6, bump_scale=380)
    beds(mat, 1.7, 0.22, '#3b3631', 0.45)
    mix_in(mat, ranged(mat, tex(mat, 16.0, 1.0, 2.0, 8.0), 0.52, 0.64, 0.45), '#6d5b49')
    return cavity(mat, 0.03, 0.32)


def gravel(name, base, light, chip, ao=0.55):
    mat = material(name, base, 0.95, vary=light, vary_scale=40, bump=1.0, bump_scale=1100)
    mix_in(mat, ranged(mat, tex(mat, 0.45, 1.0, 3.0, 9.0), 0.58, 0.68, 0.6), chip)
    return cavity(mat, 0.012, ao)


M['tpGranite'] = granite('tpGranite', '#b9b3a8', '#c8c2b6')
M['tpHornfels'] = hornfels('tpHornfels', '#5b534b', '#655d54')
M['tpGraniteGround'] = granite('tpGraniteGround', '#aaa499', '#b8b2a7')
M['tpTurf'] = material('tpTurf', '#788547', 0.95, vary='#8b9152', vary_scale=10, bump=0.6, bump_scale=900)
mix_in(M['tpTurf'], ranged(M['tpTurf'], tex(M['tpTurf'], 9.0, 1.0, 3.0, 11.0), 0.55, 0.68, 0.55), '#a49d64')
mix_in(M['tpTurf'], ranged(M['tpTurf'], tex(M['tpTurf'], 5.0, 1.0, 3.0, 12.0), 0.58, 0.7, 0.45), '#5c6c36')
mix_in(M['tpTurf'], ranged(M['tpTurf'], tex(M['tpTurf'], 0.4, 1.0, 5.0, 13.0), 0.52, 0.62, 0.45), '#66733c')
M['tpScree'] = gravel('tpScree', '#978f83', '#857d72', '#bdb6aa')
M['tpScree2'] = gravel('tpScree2', '#7f786e', '#716a61', '#a29b8f')
M['tpMoraine'] = gravel('tpMoraine', '#978d7f', '#a59b8c', '#bfb6a6')
mix_in(M['tpMoraine'], ranged(M['tpMoraine'], tex(M['tpMoraine'], 7.0, 1.0, 3.0, 14.0), 0.56, 0.68, 0.4), '#7f8148')
M['tpTrail'] = material('tpTrail', '#d4cbb8', 0.95, vary='#c6bca8', vary_scale=30, bump=0.5, bump_scale=900)
M['tpSnow'] = material('tpSnow', '#f3f6f8', 0.55, vary='#e1e8ee', vary_scale=12, bump=0.2, bump_scale=300, sss=0.06)
M['tpIce'] = material('tpIce', '#d9e8ee', 0.32, vary='#c3dce7', vary_scale=14, bump=0.25, bump_scale=250, sss=0.08)
M['tpIceBlue'] = material('tpIceBlue', '#7fb8cf', 0.25, vary='#98c9db', vary_scale=20, bump=0.3, bump_scale=250, sss=0.1)
M['tpLakebed'] = material('tpLakebed', '#62746a', 0.9, vary='#56685e', vary_scale=20)
M['tpBoulder'] = cavity(material('tpBoulder', '#b3ada2', 0.85, vary='#a19b91', vary_scale=60, bump=0.8, bump_scale=700), 0.01, 0.5)
mix_in(M['tpBoulder'], ranged(M['tpBoulder'], tex(M['tpBoulder'], 0.25, 1.0, 4.0, 15.0), 0.6, 0.72, 0.4), '#7c776f')
M['tpBoulderDark'] = cavity(material('tpBoulderDark', '#5f5850', 0.88, vary='#6b635a', vary_scale=60, bump=0.8, bump_scale=700), 0.01, 0.5)
M['tpShrub'] = material('tpShrub', '#4f5d30', 0.88, vary='#5a6936', vary_scale=60, bump=0.5, bump_scale=300)
M['tpShrub2'] = material('tpShrub2', '#66713a', 0.88, vary='#717c42', vary_scale=60, bump=0.5, bump_scale=300)


def lake_material():
    """The glacial lagoon: milky turquoise-green, pale over the shallows by its shores, deeper in the middle,
    lightly rippled."""
    mat = bpy.data.materials.new('tpLake')
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    b = n['Principled BSDF']
    at = n.new('ShaderNodeAttribute')
    at.attribute_type = 'GEOMETRY'
    at.attribute_name = 'depth'
    mr = n.new('ShaderNodeMapRange')
    mr.clamp = True
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 0.0, 4.5
    l.new(at.outputs['Fac'], mr.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.0, lin('#a6d2c2')
    el[1].position, el[1].color = 1.0, lin('#2f9690')
    mid = el.new(0.22)
    mid.color = lin('#66bcae')
    l.new(mr.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.16
    coord = n.new('ShaderNodeTexCoord')
    wv = n.new('ShaderNodeTexNoise')
    wv.inputs['Scale'].default_value = 140.0
    wv.inputs['Detail'].default_value = 3.0
    l.new(coord.outputs['Object'], wv.inputs['Vector'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.12
    bump.inputs['Distance'].default_value = 0.001
    l.new(wv.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], b.inputs['Normal'])
    return mat


M['tpLake'] = lake_material()


# ------------------------------------------------------------------ the ground
LEVEL = 4.6                                                  # the lagoon's surface
LAKE = (-6.0, -36.0, 48.0, 21.0)                             # its middle, half its width and depth
GLACIER = (-4.0, 16.0, 34.0, 9.0)
TRAIL = [(44.0, -104.0), (36.0, -96.0), (22.0, -92.0), (8.0, -87.0), (-6.0, -83.0), (6.0, -77.0), (-4.0, -71.0),
         (-14.0, -66.5), (-28.0, -63.5), (-42.0, -57.5), (-52.0, -52.0)]
CONES = [(-66.0, 10.0, 26.0, 6.0), (-22.0, 12.0, 30.0, 7.0), (21.0, 12.0, 28.0, 6.5), (63.0, 10.0, 26.0, 6.0)]
COULOIRS = (-22.0, 21.0, -66.0, 64.0)
RIDGES = [[(-70.0, 44.0, 74.0), (-82.0, 20.0, 42.0), (-92.0, -6.0, 12.0)],
          [(70.0, 46.0, 84.0), (84.0, 22.0, 46.0), (93.0, -8.0, 12.0)]]
LATERAL = [((-57.0, -56.0), (-64.0, 0.0)), ((52.0, -54.0), (60.0, 0.0))]


def lake_q(u, v):
    du, dv = (u - LAKE[0]) / LAKE[2], (v - LAKE[1]) / LAKE[3]
    a = math.atan2(dv, du)
    return math.hypot(du, dv) / (1.0 + 0.07 * math.sin(3 * a + 0.6) + 0.05 * math.sin(5 * a + 2.1) + 0.03 * math.sin(8 * a + 1.0))


def ice_q(u, v):
    du, dv = (u - GLACIER[0]) / GLACIER[2], (v - GLACIER[1]) / GLACIER[3]
    a = math.atan2(dv, du)
    return math.hypot(du, dv) / (1.0 + 0.08 * math.sin(4 * a + 1.3) + 0.05 * math.sin(7 * a + 0.2))


def dam(u, v):
    """The terminal moraine holding the lagoon, curving round its front: the lookout is on its crest."""
    return 6.5 * math.exp(-((v - (-66.0 + 0.0055 * u * u)) / 10.0) ** 2) * (1 - sst(46.0, 72.0, abs(u)))


def lateral(u, v):
    z = 0.0
    for (u0, v0), (u1, v1) in LATERAL:
        du, dv = u1 - u0, v1 - v0
        t = max(0.0, min(1.0, ((u - u0) * du + (v - v0) * dv) / (du * du + dv * dv)))
        d = math.hypot(u - u0 - t * du, v - v0 - t * dv)
        z = max(z, (6.5 + 4.0 * t) * math.exp(-(d / 8.0) ** 2))
    return z


def cones(u, v):
    """Talus cones spilling from the couloirs, ribbed down their fall lines: their height and the rib."""
    z, rib = 0.0, 0.0
    for cu, cv, R, h in CONES:
        du, dv = u - cu, v - cv
        d = math.hypot(du, dv)
        if d < R:
            a = math.atan2(dv, du)
            rb = mnoise.noise(Vector((3.5 * math.cos(a), 3.5 * math.sin(a), 0.05 * d + cu)))
            zc = h * (1 - d / R) ** 1.5 * (1.0 + 0.3 * rb) * sst(6.0, -4.0, dv)
            if zc > z:
                z, rib = zc, rb
    return z, rib


def headwall_foot(u):
    return 31.0 + 2.5 * math.cos((u + 40.0) / 13.0) + 1.5 * n2(u, 0.0, 0.15, 7.0)


def couloir(u):
    return max(math.exp(-((u - c) / 4.0) ** 2) for c in COULOIRS)


def cirque(u, v):
    """The talus slope up from the lagoon, the bench under the glacier and the dark headwall under the towers,
    the bowl's sides rising to the shoulders."""
    w = v + 0.004 * u * u                                                   # the cirque curves forward at its sides
    t = min(1.0, max(0.0, (w + 22.0) / 38.0))
    z = 25.0 * t ** 1.3
    z += 4.0 * sst(14.0, 30.0, w)
    hv = headwall_foot(u)
    z += 22.0 * sst(hv - 4.0, hv + 5.0, w) + 2.0 * n2(u, v, 0.12, 8.0) * sst(hv - 4.0, hv + 2.0, w)
    z -= 8.0 * couloir(u) * sst(hv - 3.0, hv + 8.0, w) * (1 - sst(hv + 9.0, hv + 16.0, w))
    z *= 1 - sst(62.0, 92.0, abs(u))                                       # closed at its sides by the shoulders
    return z


def glacier(u, v):
    q = ice_q(u, v)
    if q >= 1.0:
        return 0.0
    thick = 6.5 * (1.0 - q ** 4) ** 0.5
    ph = (v - 0.004 * (u + 6.0) ** 2) / 3.6 + 0.5 * n2(u, v, 0.07, 21.0)      # crevasses, bowed down the ice
    f = ph - math.floor(ph)
    c = max(0.0, 1.0 - abs(f - 0.5) / 0.1) * sst(-0.1, 0.2, n2(u, v, 0.09, 22.0)) * (1 - sst(0.62, 0.8, q))
    return thick - 2.4 * c


def ridges(u, v):
    best = -1e9
    for pts in RIDGES:
        for (u0, v0, h0), (u1, v1, h1) in zip(pts, pts[1:]):
            su, sv = u1 - u0, v1 - v0
            t = max(0.0, min(1.0, ((u - u0) * su + (v - v0) * sv) / (su * su + sv * sv)))
            d = math.hypot(u - u0 - t * su, v - v0 - t * sv)
            crest = h0 + (h1 - h0) * t + 4.0 * n2(u, v, 0.06, 13.0) + 2.0 * n2(u, v, 0.2, 14.0) + 6.0 * abs(n2(u, v, 0.11, 15.0)) - 2.0
            p = d if d > 3.0 else d * d / 6.0 + 1.5
            best = max(best, crest - (1.4 + 0.012 * crest) * p * (1.0 + 0.25 * n2(u, v, 0.08, 11.0)))
    return best


def trail_d(u, v):
    return seg_d(u, v, TRAIL)


def raw(u, v):
    z = 2.0 + 5.0 * sst(-75.0, 10.0, v) + 0.8 * n2(u, v, 0.035, 1.0) + 0.3 * n2(u, v, 0.12, 2.0)
    z += dam(u, v) + lateral(u, v) + cirque(u, v) + cones(u, v)[0] + glacier(u, v)
    z = smax(z, ridges(u, v), 4.0)
    q = lake_q(u, v)
    z = smin(z, LEVEL - 4.2 + 4.8 * q * q, 2.0)                             # the lagoon's basin, fading into the slopes round it
    td = trail_d(u, v)
    if td < 2.0:
        z -= 0.3 * (1 - sst(0.6, 1.6, td))
    return z


def height(u, v):
    """The ground's height in metres, every rise brought down to the turf's top before the rim."""
    F = 1.0 - sst(84.0, 117.0, math.hypot(u, v))
    return 0.1 + (raw(u, v) - 0.1) * F


def world_h(x, y):
    return height(*uv(x / S, y / S)) * S


GI = {k: i for i, k in enumerate(('turf', 'scree', 'hornfels', 'granite', 'snow', 'ice', 'iceBlue', 'trail', 'moraine', 'lakebed', 'scree2'))}
GMATS = [M['tpTurf'], M['tpScree'], M['tpHornfels'], M['tpGraniteGround'], M['tpSnow'], M['tpIce'], M['tpIceBlue'],
         M['tpTrail'], M['tpMoraine'], M['tpLakebed'], M['tpScree2']]


def pick(z, nzv, x, y):
    if math.hypot(x, y) > 1.43:
        return GI['turf']
    u, v = uv(x / S, y / S)
    zm = z / S
    q = lake_q(u, v)
    if q < 1.05 and zm < LEVEL + 0.15:
        return GI['lakebed']
    if trail_d(u, v) < 1.2:
        return GI['trail']
    if ice_q(u, v) < 1.0 and zm > 20.0:
        return GI['ice'] if nzv > 0.62 else GI['iceBlue']
    snowy = n2(u, v, 0.09, 31.0) + 0.5 * n2(u, v, 0.3, 32.0)
    if zm > 38.0 and abs(u) < 40.0 and couloir(u) + 0.6 * n2(u, v, 0.35, 37.0) + 0.3 * n2(u, v, 1.1, 39.0) > 0.85 and nzv > 0.3 and v + 0.004 * u * u > headwall_foot(u) - 2.0:
        return GI['snow']                                                   # snow down the couloirs
    if nzv < 0.55 and zm > 18.0:
        return GI['hornfels']
    if zm > 34.0 and nzv > 0.7 and snowy > 0.28 - (zm - 34.0) / 140.0:
        return GI['snow']
    if zm > 46.0:
        return GI['scree2'] if n2(u, v, 0.12, 35.0) > 0.0 else GI['hornfels']
    if abs(u) > 70.0 and zm < 26.0 and nzv > 0.6:                          # the shoulders' lower flanks, grown over
        return GI['turf'] if n2(u, v, 0.08, 38.0) > -0.3 + 0.02 * zm else GI['scree']
    if v + 0.004 * u * u > -24.0 and zm > LEVEL + 0.4 and abs(u) < 78.0:
        zc, rib = cones(u, v)
        return GI['scree2'] if (zc > 1.0 and rib > 0.18) or n2(u, v, 0.07, 36.0) > 0.3 else GI['scree']
    if dam(u, v) > 1.5 or lateral(u, v) > 1.5 or q < 1.25:
        return GI['moraine']
    if zm > 16.0:
        return GI['scree2'] if nzv < 0.75 else GI['scree']
    return GI['turf'] if n2(u, v, 0.05, 33.0) > -0.22 else GI['moraine']


ground = ground_tile(world_h, GMATS, pick, rings=300, segs=900)
land = Land(base=world_h)                                                  # the heights for the woods (the tile is laid above)

# the lagoon fills its basin: never higher than the ground that holds it
leak = 0
for i in range(720):
    a = 2 * math.pi * i / 720
    for qq in (0.98, 1.1, 1.25):
        u_, v_ = LAKE[0] + qq * LAKE[2] * math.cos(a), LAKE[1] + qq * LAKE[3] * math.sin(a)
        if qq > 1.1 and raw(u_, v_) < LEVEL + 0.3:
            leak += 1
            if leak < 6:
                print('lagoon low rim at', round(u_, 1), round(v_, 1), round(raw(u_, v_), 2))
print('lagoon rim points below its level:', leak)


def lake_water():
    """The lagoon's surface over its basin, its edge tucked under the banks, its depth kept for the colour."""
    step = 0.8
    us = [LAKE[0] - 1.3 * LAKE[2] + step * i for i in range(int(2.6 * LAKE[2] / step) + 2)]
    vs = [LAKE[1] - 1.3 * LAKE[3] + step * j for j in range(int(2.6 * LAKE[3] / step) + 2)]
    gz = [[height(u, v) for u in us] for v in vs]
    bm = bmesh.new()
    lay = {}

    def vert(i, j):
        if (i, j) not in lay:
            lay[(i, j)] = bm.verts.new(P(us[i], vs[j], LEVEL))
        return lay[(i, j)]
    for j in range(len(vs) - 1):
        for i in range(len(us) - 1):
            if min(gz[j][i], gz[j][i + 1], gz[j + 1][i], gz[j + 1][i + 1]) < LEVEL + 0.05 and lake_q(us[i] + 0.4, vs[j] + 0.4) < 1.2:
                bm.faces.new((vert(i, j), vert(i + 1, j), vert(i + 1, j + 1), vert(i, j + 1)))
    bm.verts.index_update()
    order = [(key, bv.index) for key, bv in lay.items()]
    me = bpy.data.meshes.new('tpLagoon')
    bm.to_mesh(me)
    bm.free()
    at = me.attributes.new('depth', 'FLOAT', 'POINT')
    for (i, j), idx in order:
        at.data[idx].value = max(0.0, LEVEL - gz[j][i])
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.materials.append(M['tpLake'])
    ob = bpy.data.objects.new('tpLagoon', me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


lake_water()


# ------------------------------------------------------------------ the three granite towers and the cols between them
def angd(a, b):
    return abs((a - b + math.pi) % (2 * math.pi) - math.pi)


# tc (where the summit begins), how much and how sharply it narrows, its crown (rings: scale, rise in metres),
# the apex's rise, the teeth on the crest, the lean across it (metres, + higher on the right), the apex's shift
SUMMITS = {
    'sur': (0.82, 0.8, 0.85, ((0.72, 1.6), (0.46, 3.8), (0.22, 6.2)), 9.0, 2.8, 2.5, 0.16),
    'central': (0.9, 0.3, 1.3, ((0.75, 0.8), (0.5, 1.4), (0.25, 1.9)), 2.6, 2.2, 3.0, -0.05),
    'norte': (0.74, 0.62, 1.8, ((0.7, 1.4), (0.45, 2.4), (0.2, 3.0)), 3.4, 1.5, -7.0, -0.1),
    'col': (0.7, 0.3, 1.0, ((0.6, 1.5), (0.3, 3.0)), 4.0, 5.0, 0.0, 0.0),
}


def granite_tower(name, cu, cv, hw, hd, z0, H, kind, seed):
    """A granite tower: an irregular block in plan, its broad faces flat between rounded arêtes, narrowing a
    little as it rises; cut from foot to crest by chimneys and by vertical cracks running part of the way,
    wandering as they rise, most of them on the faces turned to the lookout; slabs standing proud of the
    faces with sharp edges; horizontal joints; ledges where the face steps back; its summit by `kind`.
    Snow lies on every ledge and slab top that faces the sky."""
    sr = random.Random(seed)
    tc, shrink, sexp, crown, lift, teeth, lean, shift = SUMMITS[kind]
    N = 300
    corners = [(r * math.cos(a), r * math.sin(a)) for a, r in
               ((math.radians(d + sr.uniform(-8.0, 8.0)), sr.uniform(0.95, 1.07)) for d in (14, 62, 104, 150, 196, 238, 282, 330))]

    def reach_of(ca, sa):
        best = 9.0
        for (x0, y0), (x1, y1) in zip(corners, corners[1:] + corners[:1]):
            ex, ey = x1 - x0, y1 - y0
            den = ca * ey - sa * ex
            if abs(den) > 1e-9 and -1e-6 <= (x0 * sa - y0 * ca) / den <= 1.0 + 1e-6 and (x0 * ey - y0 * ex) / den > 0.0:
                best = min(best, (x0 * ey - y0 * ex) / den)
        return best
    R0 = [reach_of(math.cos(2 * math.pi * k / N), math.sin(2 * math.pi * k / N)) for k in range(N)]
    R = [sum(R0[(k + j) % N] for j in range(-4, 5)) / 9.0 for k in range(N)]      # arêtes rounded a little

    def front_angle(spread):
        return -math.pi / 2 + sr.uniform(-spread, spread) if sr.random() < 0.75 else sr.uniform(0.0, 2 * math.pi)
    joints = [(front_angle(1.3), sr.uniform(0.035, 0.055), sr.uniform(3.0, 5.0), sr.uniform(-0.2, 0.05), sr.uniform(0.8, 1.1), sr.uniform(0.0, 9.0))
              for _ in range(4)]                                                  # chimneys
    for _ in range(34):                                                           # cracks
        b = sr.uniform(-0.1, 0.75)
        joints.append((front_angle(1.45), sr.uniform(0.012, 0.022), sr.uniform(1.1, 2.4), b, b + sr.uniform(0.18, 0.6), sr.uniform(0.0, 9.0)))
    slabs = []
    for _ in range(14):
        t0 = sr.uniform(0.02, 0.7)
        slabs.append((front_angle(1.3), sr.uniform(0.06, 0.3), t0, t0 + sr.uniform(0.12, 0.35), sr.uniform(0.6, 1.6)))
    ledges = [(sr.uniform(0.04, 0.9), sr.uniform(0.5, 1.6), front_angle(1.2), sr.uniform(0.2, 1.0)) for j in range(5)]
    hcracks = [(sr.uniform(0.05, 0.9), front_angle(1.3), sr.uniform(0.15, 0.7), sr.uniform(0.3, 0.6)) for _ in range(5)]
    seed_f = float(seed)

    def ring_at(t):
        sh = 1.0 + 0.07 * (1 - sst(0.0, 0.12, t)) - 0.13 * t + 0.035 * math.sin(7.0 * t + seed_f)
        sd = 1.0
        if t > tc:
            q = (t - tc) / (1 - tc)
            sh *= 1 - shrink * q ** sexp
            sd = 1 - 0.18 * q
        win = [(s0, sw, sst(t0 - 0.45 / H, t0, t) * (1 - sst(t1, t1 + 0.45 / H, t)), out) for s0, sw, t0, t1, out in slabs if t0 - 0.5 / H < t < t1 + 0.5 / H]
        led = [(depth * sst(lt, lt + 0.6 / H, t), la, lw) for lt, depth, la, lw in ledges if t > lt]
        hcr = [(ha, hw_, hdp * max(0.0, 1 - abs(t - ht) * H / 0.45)) for ht, ha, hw_, hdp in hcracks if abs(t - ht) * H < 0.45]
        jts = [(ja + 0.04 * math.sin(6.0 * t + ph), jw, jd * sst(b, b + 0.03, t) * (1 - sst(e - 0.03, e, t))) for ja, jw, jd, b, e, ph in joints if b < t < e]
        top = sst(tc, 1.0, t)
        pts = []
        for k in range(N):
            a = 2 * math.pi * k / N
            ca, sa = math.cos(a), math.sin(a)
            m = 0.0
            for ja, jw, jd in jts:
                d_ = angd(a, ja)
                if d_ < jw:
                    m += jd * (1 - d_ / jw) ** 0.6
            for s0, sw, wt, out in win:
                d_ = angd(a, s0)
                if d_ < sw + 0.02:
                    m -= out * wt * sst(sw + 0.015, sw - 0.005, d_)
            for dep, la, lw in led:
                d_ = angd(a, la)
                if d_ < lw + 0.15:
                    m += dep * sst(lw + 0.15, lw - 0.1, d_)
            for ha, hw_, dep in hcr:
                d_ = angd(a, ha)
                if d_ < hw_ + 0.1:
                    m += dep * sst(hw_ + 0.1, hw_ - 0.1, d_)
            m += 0.4 * mnoise.noise(Vector((2.0 * ca, 2.0 * sa, seed_f + 0.012 * t * H))) + 0.18 * mnoise.noise(Vector((7.0 * ca, 7.0 * sa, seed_f + 0.06 * t * H)))
            m += 0.9 * max(0.0, mnoise.noise(Vector((5.0 * ca, 5.0 * sa, seed_f + 3.0 + 0.01 * t * H))))     # pillars and flutes, wandering as they rise
            s_ = sh * R[k]
            ru, rv = hw * s_ * ca, hd * s_ * sd * sa
            rho = math.hypot(ru, rv)
            f = max(0.25, 1 - m / rho)
            u = cu + ru * f + shift * hw * top
            v = cv + rv * f
            z = z0 + t * H + teeth * top * max(0.0, mnoise.noise(Vector((5.0 * ca, 5.0 * sa, seed_f + 9.0)))) + lean * top * ca
            pts.append(P(u, v, z))
        return pts

    ts = {k * 0.9 / H for k in range(int(tc * H / 0.9) + 1)} | {tc + k * 0.45 / H for k in range(int((1 - tc) * H / 0.45) + 1)}
    for s0, sw, t0, t1, out in slabs:
        ts |= {t0 - 0.45 / H, t0, t1, t1 + 0.45 / H}
    for lt, depth, la, lw in ledges:
        ts |= {lt, lt + 0.3 / H, lt + 0.6 / H}
    for ht, ha, hw_, hdp in hcracks:
        ts |= {ht - 0.45 / H, ht, ht + 0.45 / H}
    ts = sorted(t for t in ts if 0.0 <= t <= 1.0)
    bm = bmesh.new()
    rings = [[bm.verts.new(p) for p in ring_at(t)] for t in ts]
    c = sum((bv.co for bv in rings[-1]), Vector()) / N
    rim = [sum((rings[-1][(k + j) % N].co for j in range(-6, 7)), Vector()) / 13 for k in range(N)]
    for f_, rise in crown:
        ring = []
        for k, p_ in enumerate(rim):
            co = c + (p_ - c) * f_
            a = 2 * math.pi * k / N
            ring.append(bm.verts.new(co + Vector((0.0, 0.0, S * (rise + 0.6 * teeth * max(0.0, mnoise.noise(Vector((4.0 * math.cos(a), 4.0 * math.sin(a), seed_f + 19.0 + f_)))))))))
        rings.append(ring)
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(N):
            j = (k + 1) % N
            bm.faces.new((a_[k], a_[j], b_[j], b_[k]))
    bm.faces.new(list(reversed(rings[0])))
    apex = bm.verts.new(c + Vector((0.0, 0.0, lift * S)))
    for k in range(N):
        bm.faces.new((rings[-1][k], rings[-1][(k + 1) % N], apex))
    bm.normal_update()
    for f in bm.faces:
        if f.normal.z > 0.8:
            cc = f.calc_center_median()
            if mnoise.noise(Vector((cc.x * 9.0, cc.y * 9.0, cc.z * 9.0 + seed_f))) > -0.05:
                f.material_index = 1
    return multi(f'tpTower{name}', bm, [M['tpGranite'], M['tpSnow']], smooth=True)


def foot(cu, cv, hw, hd):
    return min(height(cu + hw * math.cos(a), cv + hd * math.sin(a)) for a in (k * math.pi / 8 for k in range(16))) - 3.0


TOWERS = (('Sur', -47.0, 52.0, 23.0, 16.0, 200.0, 'sur', 71),               # name, middle (u, v), half width and depth, summit height
          ('Central', 0.0, 50.0, 19.0, 15.0, 197.0, 'central', 23),
          ('Norte', 46.0, 52.0, 20.0, 15.5, 178.0, 'norte', 57),
          ('ColSur', -23.0, 55.0, 11.0, 9.0, 118.0, 'col', 91),
          ('ColNorte', 23.5, 55.0, 11.0, 9.0, 98.0, 'col', 93))
for name, cu, cv, hw, hd, top, kind, seed in TOWERS:
    z0 = foot(cu, cv, hw, hd)
    granite_tower(name, cu, cv, hw, hd, z0, top - z0 - SUMMITS[kind][4], kind, seed)


# ------------------------------------------------------------------ boulder fields
BV = {'g': ([], []), 'd': ([], [])}


def boulder(u, v, r, kind, sink=0.0):
    x, y = xy(u, v)
    if math.hypot(x, y) + r > PL.reach - 4.0:
        return
    zr = min(height(u + r * i, v + r * j) for i, j in ((0, 0), (0.7, 0.7), (-0.7, 0.7), (0.7, -0.7), (-0.7, -0.7)))
    V, F = BV[kind]
    _block(V, F, x * S, y * S, (zr - sink) * S, r * S, rng)


def free(u, v, pad=0.0):
    return lake_q(u, v) > 1.0 + pad and ice_q(u, v) > 1.04 and trail_d(u, v) > 2.2


for _ in range(3200):                                                         # the talus: big blocks rolled to the bottom
    u, v = rng.uniform(-82.0, 82.0), rng.uniform(-34.0, 18.0)
    if not free(u, v, 0.02) or abs(u) > 80.0 - 0.3 * max(0.0, v):
        continue
    t = min(1.0, max(0.0, (v + 0.004 * u * u + 22.0) / 38.0))
    zc, rib = cones(u, v)
    if rng.random() > 0.55 + 0.45 * sst(0.0, 3.0, zc):
        continue
    if v + 0.004 * u * u < -24.0 or v + 0.004 * u * u > headwall_foot(u) - 3.0:
        continue
    boulder(u, v, 0.4 + 3.2 * rng.random() ** 2.6 * (1.5 - t), 'd' if rng.random() < 0.28 else 'g')
for _ in range(240):                                                          # the bench and the glacier's margins
    u, v = rng.uniform(-60.0, 60.0), rng.uniform(8.0, 34.0)
    if free(u, v) and 14.0 < v + 0.004 * u * u < headwall_foot(u) - 1.0:
        boulder(u, v, 0.4 + 1.6 * rng.random() ** 2, 'd' if rng.random() < 0.4 else 'g')
for _ in range(220):                                                          # the lagoon's shore, some half drowned
    a = rng.uniform(0.0, 2 * math.pi)
    qq = rng.uniform(0.84, 1.15)
    u, v = LAKE[0] + qq * LAKE[2] * math.cos(a), LAKE[1] + qq * LAKE[3] * math.sin(a)
    if trail_d(u, v) > 2.2:
        boulder(u, v, 0.4 + 1.3 * rng.random() ** 2, 'g' if rng.random() < 0.75 else 'd', 0.2)
for _ in range(700):                                                          # the moraines and the slopes in front
    u, v = rng.uniform(-100.0, 100.0), rng.uniform(-114.0, -24.0)
    if not free(u, v, 0.15):
        continue
    mor = dam(u, v) + lateral(u, v)
    if rng.random() > 0.12 + 0.88 * sst(1.0, 5.0, mor):
        continue
    r = 0.3 + 1.9 * rng.random() ** 2.5 + (2.2 if rng.random() < 0.03 else 0.0)
    boulder(u, v, r, 'g' if rng.random() < 0.8 else 'd')
for _ in range(500):                                                          # the shoulders' ledges and lower slopes
    u, v = rng.uniform(-105.0, 105.0), rng.uniform(-40.0, 60.0)
    if abs(u) < 66.0 or not free(u, v):
        continue
    boulder(u, v, 0.4 + 2.0 * rng.random() ** 2.5, 'd' if rng.random() < 0.7 else 'g')
for key, mat in (('g', M['tpBoulder']), ('d', M['tpBoulderDark'])):
    V, F = BV[key]
    me = bpy.data.meshes.new(f'tpBoulders{key}')
    me.from_pydata(V, [], F)
    me.update()
    me.materials.append(mat)
    ob = bpy.data.objects.new(f'tpBoulders{key}', me)
    bpy.context.scene.collection.objects.link(ob)


# ------------------------------------------------------------------ lenga woods and shrubs on the lower slopes
def tile_poly(pts):
    return [tuple(c * S for c in xy(u, v)) for u, v in pts]


def keep_clear(x, y, r):
    u, v = uv(x / S, y / S)
    return lake_q(u, v) < 1.3 or trail_d(u, v) < r / S + 2.5 or dam(u, v) > 3.0


LENGA = ('#557f31', '#65903a', '#47702b')
wood(land, tile_poly([(-112.0, -26.0), (-86.0, -30.0), (-68.0, -50.0), (-60.0, -74.0), (-48.0, -100.0), (-70.0, -104.0), (-100.0, -70.0)]),
     kind='broadleaf', size=0.04, cap=170, seed=41, colours=LENGA, edge=0.3, gaps=0.2, avoid=keep_clear)
wood(land, tile_poly([(112.0, -24.0), (86.0, -28.0), (68.0, -48.0), (60.0, -72.0), (52.0, -104.0), (70.0, -104.0), (100.0, -66.0)]),
     kind='broadleaf', size=0.04, cap=170, seed=43, colours=LENGA, edge=0.3, gaps=0.2, avoid=keep_clear)
for sign, sd in ((-1.0, 45), (1.0, 47)):                                     # up the shoulders' outer flanks
    wood(land, tile_poly([(sign * u, v) for u, v in ((118.0, -26.0), (92.0, -22.0), (90.0, 6.0), (96.0, 34.0), (108.0, 40.0), (118.0, 10.0))]),
         kind='broadleaf', size=0.038, cap=90, seed=sd, colours=LENGA, edge=0.35, gaps=0.3, avoid=keep_clear)

shrubs = {'tpShrub': [], 'tpShrub2': []}
for _ in range(1400):
    u, v = rng.uniform(-95.0, 95.0), rng.uniform(-116.0, -46.0)
    x, y = xy(u, v)
    if math.hypot(x, y) > PL.reach - 5.0 or keep_clear(x * S, y * S, 0.02) or n2(u, v, 0.06, 51.0) < 0.0:
        continue
    if not land.clear(x * S, y * S, 0.012):
        continue
    key = 'tpShrub' if rng.random() < 0.6 else 'tpShrub2'
    r = rng.uniform(0.6, 1.3)
    z = height(u, v)
    for _k in range(rng.randint(2, 4)):
        a, o = rng.uniform(0.0, 2 * math.pi), rng.uniform(0.2, 0.7) * r
        shrubs[key].append((P(u + o * math.cos(a), v + o * math.sin(a), z + 0.35 * r), r * S * rng.uniform(0.55, 0.8), rng.uniform(0.6, 0.75)))
    if sum(len(b) for b in shrubs.values()) > 700:
        break
for key, blobs in shrubs.items():
    blob_cloud(f'{key}Clumps', M[key], blobs, subdivisions=2)


# ------------------------------------------------------------------ hikers on the moraine trail and at the lookout
def along(fr):
    cum = [0.0]
    for a, b in zip(TRAIL, TRAIL[1:]):
        cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    s = fr * cum[-1]
    for k in range(len(TRAIL) - 1):
        if cum[k + 1] >= s:
            t = (s - cum[k]) / (cum[k + 1] - cum[k])
            return TRAIL[k][0] + (TRAIL[k + 1][0] - TRAIL[k][0]) * t, TRAIL[k][1] + (TRAIL[k + 1][1] - TRAIL[k][1]) * t
    return TRAIL[-1]


spots = [along(fr) for fr in (0.1, 0.17, 0.3, 0.38, 0.47, 0.56, 0.9, 0.96)]
spots += [(-17.0, -67.5), (-20.5, -66.0), (-23.5, -67.0), (-11.0, -67.5), (-32.0, -63.5), (-7.0, -69.0)]
people = []
for u, v in spots:
    x, y = xy(u, v)
    people.append((x, y, height(u, v) - 0.05))
K.people(people, PL.people_scale(1.5), seed=17)

render('torres-del-paine')
