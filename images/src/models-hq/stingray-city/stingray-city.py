# Stingray City in the high-quality look (hq.py, parts.py), laid out in metres, cut like a museum model:
# the sandbar in Grand Cayman's North Sound, a long pale bank of rippled white sand under waist-deep,
# crystal-clear water, falling away on every side through turquoise to blue, with sand waves on its
# slopes, dark turtle-grass beds and coral heads in the deeper water and the sun's caustics playing on the
# bottom. Visitors stand waist-deep on the bar while southern stingrays glide round their legs, grey-brown
# diamonds with whip tails, one held up at the surface; their shadows fall on the sand. Two boats lie at
# anchor off the bar, bows into the trade wind: a white dive boat with a blue canopy and outboards, and a
# white sailing catamaran with its mainsail up. The water's surface is gently rippled, and at the tile's
# edge it shows in section above the sand and limestone.
# Run: blender -b --factory-startup -P stingray-city.py -- stingray-city-1024.png 1024 stingray-city.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
rng = random.Random(1986)
PL = Plan(0.07, origin=(0.0, 0.0))
S = PL.S
ZW = 3.2                                                               # the water's level above the base
R_EDGE = 1.495                                                         # the water's section at the tile's edge (units)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, f):
    return a + (b - a) * f


def nz(a, b, c):
    return noise.noise(Vector((a, b, c)))


# ------------------------------------------------------------------ materials
def seabed(name, stops, deepest):
    """The sandy bottom as the clear water shows it, coloured by its depth below the surface (stops: a
    depth in metres and its colour): white sand going pale aqua, turquoise, then blue; mottled, with
    dark turtle-grass beds in the deeper water and the sun's caustics netting the shallows."""
    mat = material(name, stops[0][1], 0.6, bump=0.35, bump_scale=1.0 / (0.12 * S))
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    bsdf = n['Principled BSDF']
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + (ZW - deepest) * S
    span.inputs['From Max'].default_value = G + ZW * S
    span.inputs['To Min'].default_value = 1.0
    span.inputs['To Max'].default_value = 0.0
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin(stops[0][1])
    els[1].position, els[1].color = 1.0, lin(stops[-1][1])
    for depth, colour in stops[1:-1]:
        els.new(depth / deepest).color = lin(colour)
    l.new(span.outputs['Result'], ramp.inputs['Fac'])

    def noise_tex(scale, detail=4.0):
        tx = n.new('ShaderNodeTexNoise')
        tx.inputs['Scale'].default_value = scale
        tx.inputs['Detail'].default_value = detail
        l.new(coord.outputs['Object'], tx.inputs['Vector'])
        return tx.outputs['Fac']

    def mix(fac, a, b, blend='MIX'):
        mx = n.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        mx.blend_type = blend
        if isinstance(fac, float):
            mx.inputs['Factor'].default_value = fac
        else:
            l.new(fac, mx.inputs['Factor'])
        for sock, v in ((mx.inputs['A'], a), (mx.inputs['B'], b)):
            if isinstance(v, tuple):
                sock.default_value = v
            else:
                l.new(v, sock)
        return mx.outputs['Result']

    def ramp_of(fac, a, b, pa, pb):
        rp = n.new('ShaderNodeValToRGB')
        rp.color_ramp.elements[0].position, rp.color_ramp.elements[0].color = pa, a
        rp.color_ramp.elements[1].position, rp.color_ramp.elements[1].color = pb, b
        l.new(fac, rp.inputs['Fac'])
        return rp.outputs['Color']

    white, black = (1.0, 1.0, 1.0, 1.0), (0.0, 0.0, 0.0, 1.0)
    colour = mix(1.0, ramp.outputs['Color'], ramp_of(noise_tex(1.0 / (2.5 * S)), lin('#dfe6dc'), white, 0.35, 0.65), 'MULTIPLY')
    grass = n.new('ShaderNodeMath')                                    # turtle grass: patches, only below about 2 m
    grass.operation = 'MULTIPLY'
    l.new(ramp_of(noise_tex(1.0 / (4.0 * S), 5.0), black, white, 0.56, 0.62), grass.inputs[0])
    l.new(ramp_of(span.outputs['Result'], black, white, 0.45, 0.6), grass.inputs[1])
    tufts = ramp_of(noise_tex(1.0 / (0.25 * S)), lin('#2f6f63'), lin('#4c8a72'), 0.35, 0.65)
    colour = mix(grass.outputs['Value'], colour, tufts)
    vor = n.new('ShaderNodeTexVoronoi')                                # caustics, brightest in the shallows
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs['Scale'].default_value = 1.0 / (1.1 * S)
    warp = n.new('ShaderNodeTexNoise')
    warp.inputs['Scale'].default_value = 1.0 / (2.0 * S)
    l.new(coord.outputs['Object'], warp.inputs['Vector'])
    shift = n.new('ShaderNodeVectorMath')
    shift.operation = 'MULTIPLY_ADD'
    shift.inputs[1].default_value = (0.4 * S, 0.4 * S, 0.0)
    l.new(warp.outputs['Color'], shift.inputs[0])
    l.new(coord.outputs['Object'], shift.inputs[2])
    l.new(shift.outputs['Vector'], vor.inputs['Vector'])
    lines = ramp_of(vor.outputs['Distance'], white, black, 0.0, 0.045)
    shallow = ramp_of(span.outputs['Result'], (0.17, 0.17, 0.17, 1.0), black, 0.2, 0.75)
    fade = ramp_of(noise_tex(1.0 / (1.8 * S)), (0.15, 0.15, 0.15, 1.0), white, 0.35, 0.7)   # brighter here, fading there
    glow = mix(1.0, mix(1.0, lines, shallow, 'MULTIPLY'), fade, 'MULTIPLY')
    colour = mix(1.0, colour, glow, 'ADD')
    l.new(colour, bsdf.inputs['Base Color'])
    rip = n.new('ShaderNodeTexWave')                                   # fine ripples in the sand
    rip.wave_type = 'BANDS'
    rip.bands_direction = 'X'
    rip.inputs['Scale'].default_value = 0.314 / (0.35 * S)
    rip.inputs['Distortion'].default_value = 3.0
    rip.inputs['Detail'].default_value = 2.0
    l.new(coord.outputs['Object'], rip.inputs['Vector'])
    fine = [x for x in n if x.bl_idname == 'ShaderNodeBump'][0]
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.35
    bump.inputs['Distance'].default_value = 0.002
    l.new(rip.outputs['Fac'], bump.inputs['Height'])
    l.new(fine.outputs['Normal'], bump.inputs['Normal'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def clear_water(name, tint, haze, opacity):
    """Crystal-clear water: see-through with a faint tint, a little turquoise haze and the sky's sheen
    growing at a glancing view, rippled; shadows pass straight through, so the bottom stays lit."""
    mat = material(name, haze, 0.04, bump=0.15, bump_scale=1.0 / (0.6 * S), coat=0.5)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    clear = n.new('ShaderNodeBsdfTransparent')
    clear.inputs['Color'].default_value = lin(tint)
    weight = n.new('ShaderNodeLayerWeight')
    weight.inputs['Blend'].default_value = 0.3
    fac = n.new('ShaderNodeMath')
    fac.operation = 'MULTIPLY_ADD'
    fac.inputs[1].default_value = 0.5
    fac.inputs[2].default_value = opacity
    l.new(weight.outputs['Fresnel'], fac.inputs[0])
    mix = n.new('ShaderNodeMixShader')
    l.new(fac.outputs[0], mix.inputs[0])
    l.new(clear.outputs[0], mix.inputs[1])
    l.new(bsdf.outputs[0], mix.inputs[2])
    path = n.new('ShaderNodeLightPath')
    through = n.new('ShaderNodeBsdfTransparent')
    top = n.new('ShaderNodeMixShader')
    l.new(path.outputs['Is Shadow Ray'], top.inputs[0])
    l.new(mix.outputs[0], top.inputs[1])
    l.new(through.outputs[0], top.inputs[2])
    l.new(top.outputs[0], n['Material Output'].inputs['Surface'])
    return mat


def water_cut(name, top_colour, bottom_colour, deep, low):
    """The water in section at the tile's edge, as in a museum model: glossy, pale turquoise under the
    surface darkening to blue at the bottom, faintly mottled."""
    mat = material(name, top_colour, 0.5, vary=top_colour, vary_scale=0.5 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    bsdf = n['Principled BSDF']
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + low * S
    span.inputs['From Max'].default_value = G + ZW * S
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin(bottom_colour)
    ramp.color_ramp.elements[1].color = lin(top_colour)
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    mx = n.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    mx.blend_type = 'MULTIPLY'
    mx.inputs['Factor'].default_value = 1.0
    l.new(ramp.outputs['Color'], mx.inputs['A'])
    l.new(bsdf.inputs['Base Color'].links[0].from_socket, mx.inputs['B'])
    l.new(mx.outputs['Result'], bsdf.inputs['Base Color'])
    geo = n.new('ShaderNodeNewGeometry')                               # from within the water, the deep sea going on beyond the edge
    beyond = n.new('ShaderNodeBsdfDiffuse')
    beyond.inputs['Color'].default_value = lin(deep)
    face = n.new('ShaderNodeMixShader')
    l.new(geo.outputs['Backfacing'], face.inputs[0])
    l.new(bsdf.outputs[0], face.inputs[1])
    l.new(beyond.outputs[0], face.inputs[2])
    path = n.new('ShaderNodeLightPath')                                # and no shadow cast on the bottom
    through = n.new('ShaderNodeBsdfTransparent')
    top = n.new('ShaderNodeMixShader')
    l.new(path.outputs['Is Shadow Ray'], top.inputs[0])
    l.new(face.outputs[0], top.inputs[1])
    l.new(through.outputs[0], top.inputs[2])
    l.new(top.outputs[0], n['Material Output'].inputs['Surface'])
    return mat


M['srBed'] = seabed('srBed', [(0.0, '#eef2df'), (0.6, '#d9f1e2'), (0.95, '#bfeadf'), (1.4, '#8fdcd4'), (2.0, '#4fc1cb'), (2.7, '#2ea1c4'),
                              (3.4, '#1f80b3')], 3.4)
M['srWater'] = clear_water('srWater', '#e8fbf6', '#47c4c6', 0.08)
M['srWaterCut'] = water_cut('srWaterCut', '#56c6c9', '#1f7fae', '#2a98bf', 0.0)
M['srSandCut'] = material('srSandCut', '#e6d9bb', 0.95, vary='#d8c9a6', vary_scale=0.4 / S, bump=0.4, bump_scale=1.0 / (0.06 * S))
M['srLime'] = cavity(material('srLime', '#cbbd9c', 0.9, vary='#b9aa88', vary_scale=0.5 / S, bump=0.6, bump_scale=1.0 / (0.1 * S)), 0.04, 0.75)
M['srLime2'] = cavity(material('srLime2', '#b8a988', 0.9, vary='#a99a79', vary_scale=0.5 / S, bump=0.6, bump_scale=1.0 / (0.1 * S)), 0.04, 0.75)
M['srRayTop'] = material('srRayTop', '#5f5849', 0.55, vary='#524b3e', vary_scale=1.0 / (0.25 * S), bump=0.2, bump_scale=1.0 / (0.05 * S), coat=0.3)
M['srRayBelly'] = material('srRayBelly', '#e9e6dc', 0.5)
M['srEye'] = material('srEye', '#24211c', 0.3, coat=0.5)
M['srHull'] = material('srHull', '#f3f4f1', 0.3, vary='#e9eae6', vary_scale=10, coat=0.3)
M['srBand'] = material('srBand', '#2a64a0', 0.4, coat=0.3)
M['srDeck'] = material('srDeck', '#d9d6cc', 0.7)
M['srCanopy'] = material('srCanopy', '#2f7bb8', 0.7)
M['srSteel'] = material('srSteel', '#c8ccd0', 0.3, metallic=0.8)
M['srMotor'] = material('srMotor', '#2b2d30', 0.4)
M['srGlass'] = material('srGlass', '#36464f', 0.15, coat=0.6)
M['srSail'] = material('srSail', '#f6f4ee', 0.75, sss=0.05)
M['srNet'] = material('srNet', '#8c989e', 0.8)
M['srRope'] = material('srRope', '#d6ccb0', 0.8)
M['srBrain'] = cavity(material('srBrain', '#a49568', 0.8, vary='#8f8a62', vary_scale=1.0 / (0.15 * S), bump=0.9, bump_scale=1.0 / (0.04 * S)), 0.03, 0.6)
M['srFinger'] = material('srFinger', '#9a8c66', 0.8, vary='#8c8460', vary_scale=1.0 / (0.2 * S), bump=0.5, bump_scale=1.0 / (0.03 * S))
M['srFan'] = material('srFan', '#7a6c8c', 0.8, vary='#6c6280', vary_scale=1.0 / (0.2 * S))
M['srFoam'] = material('srFoam', '#f3faf8', 0.45)


# ------------------------------------------------------------------ the bottom: the sandbar and the deeper water round it
BX, BY, BA = -1.3, 0.4, math.radians(16.0)                             # the bar's middle and its long axis
RA, RB = 12.0, 7.3


def bar_q(x, y):
    """How far out from the bar's middle (1 at its edge), its outline a little ragged."""
    u = (x - BX) * math.cos(BA) + (y - BY) * math.sin(BA)
    v = -(x - BX) * math.sin(BA) + (y - BY) * math.cos(BA)
    return math.hypot(u / RA, v / RB) + 0.1 * nz(x * 0.07, y * 0.07, 1.0) + 0.04 * nz(x * 0.2, y * 0.2, 1.5)


def depth_out(x, y):
    """0 on the bar's top, 1 down in the deep water."""
    return smooth((bar_q(x, y) - 0.92) / 0.75)


def bed(x, y):
    """The bottom's height: the bar waist-deep, a little shallower in its middle, its slopes in sand
    waves, the deep floor undulating; rippled all over by the current."""
    f = depth_out(x, y)
    crest = ZW - 0.95 + 0.17 * (1.0 - smooth(bar_q(x, y) / 0.9))
    deep = 0.3 + 0.3 * nz(x * 0.09, y * 0.09, 2.0) + 0.12 * nz(x * 0.3, y * 0.3, 2.5)
    rip = 0.045 * math.sin(2 * math.pi * (x + 0.9 * nz(x * 0.25, y * 0.25, 3.0)) / 0.95)
    dunes = 0.16 * math.sin(2 * math.pi * (0.9 * x + 0.35 * y + 2.5 * nz(x * 0.06, y * 0.06, 4.0)) / 3.6)
    return lerp(crest, deep, f) + rip * (1.0 - 0.4 * f) + dunes * 4.0 * f * (1.0 - f)


def surf(x, y):
    """The water's rippled surface, stilled to level over the last metres to the rim."""
    calm = smooth((R_EDGE / S - math.hypot(x, y) - 0.3) / 2.0)
    return ZW + calm * (0.045 * math.sin(0.95 * x + 0.35 * y + 0.3) + 0.03 * math.sin(-0.4 * x + 1.3 * y + 1.7) + 0.025 * nz(x * 0.45, y * 0.45, 8.0))


def rim_side(z, x, y):
    """The tile's side under the water: sand, then beds of coral limestone."""
    zm = z / S
    top = bed(x / S, y / S)
    if top - zm < 0.14:                                                # the rounded lip, under the water's section: the bottom's own colour
        return 0
    if top - zm < 0.5 + 0.15 * nz(x / S * 0.3, y / S * 0.3, 5.0):
        return 1
    return 2 if math.floor((zm + 0.25 * nz(x / S * 0.2, y / S * 0.2, 6.0)) / 0.45) % 2 == 0 else 3


ground_tile(lambda x, y: bed(x / S, y / S) * S, [M['srBed'], M['srSandCut'], M['srLime'], M['srLime2']], lambda z, n, x, y: 0,
            rings=380, segs=1200, side=rim_side, side_rows=14)
K = Kit(PL)


# ------------------------------------------------------------------ the water: the rippled surface, and its section at the edge
def water():
    NR, NS = 110, 640
    Rm = R_EDGE / S
    bm = bmesh.new()
    centre = bm.verts.new(PL.p(0.0, 0.0, surf(0.0, 0.0)))
    rings = []
    for i in range(1, NR + 1):
        r = Rm * i / NR
        rings.append([bm.verts.new(PL.p(r * math.cos(2 * math.pi * k / NS), r * math.sin(2 * math.pi * k / NS),
                                        surf(r * math.cos(2 * math.pi * k / NS), r * math.sin(2 * math.pi * k / NS)))) for k in range(NS)])
    for k in range(NS):
        bm.faces.new((centre, rings[0][k], rings[0][(k + 1) % NS]))
    for a, b in zip(rings, rings[1:]):
        for k in range(NS):
            bm.faces.new((a[k], b[k], b[(k + 1) % NS], a[(k + 1) % NS]))
    foot = [bm.verts.new(PL.p(Rm * math.cos(2 * math.pi * k / NS), Rm * math.sin(2 * math.pi * k / NS),
                              bed(Rm * math.cos(2 * math.pi * k / NS), Rm * math.sin(2 * math.pi * k / NS)) - 0.3)) for k in range(NS)]
    edge = rings[-1]
    for k in range(NS):
        f = bm.faces.new((edge[k], foot[k], foot[(k + 1) % NS], edge[(k + 1) % NS]))
        f.material_index = 1
    for k in range(NS):                                                # a crisp square corner where the surface meets the section
        bm.edges.get((edge[k], edge[(k + 1) % NS])).smooth = False
    multi('sea', bm, [M['srWater'], M['srWaterCut']], smooth=True)


water()


# ------------------------------------------------------------------ coral heads and sea fans in the deeper water
CORALS = []
BRAIN, FANS = [], []
for _ in range(4000):
    if len(CORALS) >= 10:
        break
    x, y = rng.uniform(-21.0, 21.0), rng.uniform(-21.0, 21.0)
    r = rng.uniform(0.6, 1.3)
    if PL.r(x, y) + 1.3 * r > PL.reach - 0.3 or ZW - bed(x, y) < 2.2 or any(math.hypot(x - cx, y - cy) < r + cr + 2.5 for cx, cy, cr in CORALS):
        continue
    CORALS.append((x, y, r))
    z0 = bed(x, y)
    BRAIN.append((PL.p(x, y, z0 + 0.15 * r), r * S, 0.62))
    for _ in range(rng.randint(2, 4)):
        a = rng.uniform(0.0, 2 * math.pi)
        d = r * rng.uniform(0.5, 0.9)
        BRAIN.append((PL.p(x + d * math.cos(a), y + d * math.sin(a), z0 + 0.05 * r), r * rng.uniform(0.45, 0.65) * S, 0.6))
    if rng.random() < 0.6:                                             # finger coral growing up beside it
        a = rng.uniform(0.0, 2 * math.pi)
        fx, fy = x + 1.1 * r * math.cos(a), y + 1.1 * r * math.sin(a)
        for k in range(rng.randint(6, 10)):
            ox, oy = fx + rng.uniform(-0.35, 0.35), fy + rng.uniform(-0.35, 0.35)
            h = rng.uniform(0.35, 0.75)
            tube(f'finger{len(CORALS)}_{k}', M['srFinger'], [PL.p(ox, oy, bed(ox, oy) - 0.05), PL.p(ox + rng.uniform(-0.08, 0.08), oy + rng.uniform(-0.08, 0.08), bed(ox, oy) + h)],
                 0.055 * S).data.use_fill_caps = True
    if rng.random() < 0.5:                                             # a sea fan, flat across the current
        a = rng.uniform(-0.4, 0.4)
        fx, fy = x - 1.0 * r * math.sin(a), y + 1.0 * r * math.cos(a)
        FANS.append((fx, fy, a, rng.uniform(0.6, 0.95)))
blob_cloud('brainCoral', M['srBrain'], BRAIN, subdivisions=3)
for k, (fx, fy, a, h) in enumerate(FANS):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(PL.p(fx, fy, bed(fx, fy) + 0.45 * h)) @ Matrix.Rotation(a, 4, 'Z')
                        @ Matrix.Diagonal((0.5 * h * S, 0.04 * S, 0.5 * h * S, 1.0)), verts=bm.verts)
    finish(f'seaFan{k}', bm, M['srFan'], smooth_all=True)


# ------------------------------------------------------------------ the boats at anchor, bows into the east wind
class Frame:
    def __init__(self, x, y, a, z):
        self.x, self.y, self.a, self.z = x, y, a, z
        self.c, self.s = math.cos(a), math.sin(a)

    def at(self, u, v):
        return self.x + self.c * u - self.s * v, self.y + self.s * u + self.c * v


def hull(name, F, L, half_beam, D, draft, band=None, stern=0.85):
    """A hull L long: a pointed bow raised a little, the sheer running back to a square transom, white
    below and, if asked, a coloured band under the sheer; its deck inside. stern: the transom's width
    as a share of the beam."""
    white, blue, deck = bmesh.new(), bmesh.new(), bmesh.new()
    secs_w, secs_b, secs_d = [], [], []
    z0 = F.z - draft
    for i in range(21):
        s = i / 20
        u = (s - 0.5) * L
        bow = max(0.0, s - 0.45) / 0.55
        half = max(0.03, half_beam * (stern + (1.0 - stern) * smooth(s / 0.45)) * (1 - bow) ** 1.3)
        sheer = z0 + D + 0.3 * bow * bow
        keel = z0 + 0.45 * bow ** 1.6
        low = sheer - 0.25 if band else sheer
        prof = [(-half, low), (-half * 0.96, keel + (low - keel) * 0.45), (-half * 0.5, keel + 0.08), (0.0, keel), (half * 0.5, keel + 0.08),
                (half * 0.96, keel + (low - keel) * 0.45), (half, low)]
        secs_w.append([white.verts.new(PL.p(*F.at(u, v), w)) for v, w in prof])
        if band:
            secs_b.append([blue.verts.new(PL.p(*F.at(u, v * k_), w)) for v, w, k_ in ((-half, low, 1.0), (-half, sheer, 1.02), (half, sheer, 1.02), (half, low, 1.0))])
        secs_d.append([deck.verts.new(PL.p(*F.at(u, v), z0 + D - 0.15 + 0.25 * bow * bow)) for v in (-half * 0.93, half * 0.93)])
    for s0, s1 in zip(secs_w, secs_w[1:]):
        for j in range(len(s0) - 1):
            white.faces.new((s0[j], s1[j], s1[j + 1], s0[j + 1]))
    for s0, s1 in zip(secs_d, secs_d[1:]):
        deck.faces.new((s0[0], s1[0], s1[1], s0[1]))
    white.faces.new(list(reversed(secs_w[0])))
    white.faces.new(secs_w[-1])
    finish(name, white, M['srHull'], smooth_sides=True)
    if band:
        for s0, s1 in zip(secs_b, secs_b[1:]):
            for j in range(3):
                blue.faces.new((s0[j], s1[j], s1[j + 1], s0[j + 1]))
        blue.faces.new(list(reversed(secs_b[0])))
        blue.faces.new(secs_b[-1])
        finish(name + 'Band', blue, M[band], smooth_sides=True)
    finish(name + 'Deck', deck, M['srDeck'], smooth_sides=False)
    return z0 + D


def prism_uv(name, mat, F, profile, v0, v1):
    """A piece of a boat's superstructure: profile (along the boat, height above the sea) carried across
    it from v0 to v1."""
    bm = bmesh.new()
    rows = [[bm.verts.new(PL.p(*F.at(u, v), F.z + z)) for u, z in profile] for v in (v0, v1)]
    n = len(profile)
    for k in range(n):
        bm.faces.new((rows[0][k], rows[0][(k + 1) % n], rows[1][(k + 1) % n], rows[1][k]))
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[1])))
    finish(name, bm, mat, smooth_sides=False)


def dive_hull(name, F, L, B, D, draft):
    """A dive boat's hull lofted from its sections: a pointed, flared bow raised a little, the sheer
    sweeping down to a broad square transom, a vee bottom turning through rounded bilges into flaring
    topsides; a blue band under the sheer, a rubbing strake along it, and its deck inside."""
    z0 = F.z - draft
    N = 26
    secs, bands, rails, decks = [], [], [], []
    for i in range(N + 1):
        s = i / N
        u = (s - 0.5) * L
        t = max(0.0, s - 0.42) / 0.58
        hb = B / 2 * (0.9 + 0.1 * smooth(s / 0.42)) * max(0.0, 1.0 - t ** 1.7) ** 0.85
        hw = hb * (0.97 - 0.12 * t)                                    # the waterline narrower than the sheer: the flare
        zs = z0 + D - 0.12 * (1.0 - smooth(s / 0.5)) + 0.5 * t * t     # the sheer
        zk = z0 + 0.6 * t ** 1.8                                       # the keel rising to the stem
        dr = (zs - zk) * (0.32 + 0.25 * t)                             # the vee, deeper forward
        side = [(0.0, zk), (0.35 * hw, zk + 0.14 * dr), (0.68 * hw, zk + 0.4 * dr), (0.9 * hw, zk + 0.68 * dr), (hw, zk + dr),
                (lerp(hw, hb, 0.55), lerp(zk + dr, zs, 0.5)), (hb, zs)]
        secs.append([(-v, z) for v, z in reversed(side[1:])] + side)
        lo = lerp(zk + dr, zs, 0.62)
        bands.append([(-lerp(hw, hb, 0.68) * 1.012, lo), (-hb * 1.012, zs), (hb * 1.012, zs), (lerp(hw, hb, 0.68) * 1.012, lo)])
        rails.append((u, hb, zs))
        decks.append((u, hb * 0.92, zs - 0.18))
    hull_bm, band_bm, deck_bm = bmesh.new(), bmesh.new(), bmesh.new()
    rows = [[hull_bm.verts.new(PL.p(*F.at(u, v), z)) for v, z in sec] for (u, _, _), sec in zip(rails, secs)]
    for a, b in zip(rows, rows[1:]):
        for j in range(len(a) - 1):
            hull_bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    transom = hull_bm.faces.new(list(reversed(rows[0])))
    for e in transom.edges:
        e.smooth = False
    brows = [[band_bm.verts.new(PL.p(*F.at(u, v), z)) for v, z in sec] for (u, _, _), sec in zip(rails, bands)]
    for a, b in zip(brows, brows[1:]):
        band_bm.faces.new((a[0], b[0], b[1], a[1]))
        band_bm.faces.new((a[2], b[2], b[3], a[3]))
    drows = [[deck_bm.verts.new(PL.p(*F.at(u, v), z)) for v in (-w, w)] for u, w, z in decks]
    for a, b in zip(drows, drows[1:]):
        deck_bm.faces.new((a[0], b[0], b[1], a[1]))
    multi(name, hull_bm, [M['srHull']], smooth=True)
    finish(name + 'Band', band_bm, M['srBand'], smooth_all=True)
    finish(name + 'Deck', deck_bm, M['srDeck'], smooth_sides=False)
    for sign in (-1.0, 1.0):                                           # the rubbing strakes
        tube(f'{name}Strake{sign:+.0f}', M['srHull'], [PL.p(*F.at(u, sign * hb * 1.02), z + 0.02) for u, hb, z in rails], 0.05 * S)
    return z0 + D


def anchor_line(name, x, y, z, a, reach):
    """The anchor's line from the bow, slanting down ahead to the bottom."""
    bx, by = x + math.cos(a) * reach, y + math.sin(a) * reach
    tube(name, M['srRope'], [PL.p(x, y, z), PL.p((x + bx) / 2, (y + by) / 2, (z + bed(bx, by)) / 2 - 0.25), PL.p(bx, by, bed(bx, by))], 0.03 * S)


def dive_boat(x, y, a, L):
    """The dive boat: its hull with a blue band, a console, a blue canopy on its frame over the seats,
    twin outboards and a boarding ladder at the stern."""
    F = Frame(x, y, a, ZW)
    Bm = L * 0.34
    top = dive_hull('diveBoat', F, L, Bm, 1.3, 0.45)
    deck = top - 0.15
    K.turned_box('console', *F.at(0.1 * L, 0.0), L * 0.1, Bm * 0.36, deck, deck + 0.85, a)
    K.turned_box('glass', *F.at(0.15 * L, 0.0), L * 0.02, Bm * 0.36, deck + 0.85, deck + 1.15, a)
    for u in (-0.36, 0.02):
        for v in (-0.42, 0.42):
            px, py = F.at(u * L, v * Bm)
            cylinder(f'post{u}{v}', M['srSteel'], 0.035 * S, 2.05 * S, PL.p(px, py, deck), segs=8)
    K.turned_box('canopy', *F.at(-0.17 * L, 0.0), L * 0.44, Bm * 0.94, deck + 2.0, deck + 2.12, a)
    for v in (-0.17, 0.17):                                            # the outboards: a cowl on the transom, its leg down into the water
        px, py = F.at(-0.54 * L, v * Bm)
        K.turned_box('motor', *F.at(-0.555 * L, v * Bm), 0.16, 0.12, ZW - 0.6, top - 0.1, a)
        K.turned_box('motor', px, py, 0.62, 0.42, top - 0.1, top + 0.45, a)
        K.turned_box('cowl', px, py, 0.5, 0.36, top + 0.45, top + 0.55, a)
    for v in (-0.08, 0.08):                                            # the ladder down the transom
        px, py = F.at(-0.52 * L, (v + 0.3) * Bm)
        tube(f'ladder{v}', M['srSteel'], [PL.p(px, py, deck + 0.4), PL.p(*F.at(-0.6 * L, (v + 0.3) * Bm), ZW - 0.8)], 0.03 * S)
    bx, by = F.at(0.5 * L, 0.0)
    anchor_line('diveAnchor', bx, by, top + 0.2, a, 5.0)
    return F, deck


def catamaran(x, y, a, L):
    """A sailing catamaran: two slender hulls joined by a bridge deck with its cabin and hard top, a
    trampoline forward, the mast stayed to the bows and hulls, and its mainsail set on the boom."""
    F = Frame(x, y, a, ZW)
    W = 2.3                                                            # each hull's middle off the centre line
    for v in (-W, W):
        top = hull(f'catHull{v:+.0f}', Frame(*F.at(0.0, v), a, ZW), L, 0.6, 1.45, 0.5, stern=0.75)
    dz = top + 0.05
    K.turned_box('deck', *F.at(-0.17 * L, 0.0), 0.62 * L, 2 * W + 0.7, dz - 0.3, dz, a)
    h = dz - ZW
    prism_uv('catCabin', M['srHull'], F, [(-0.26 * L, h), (0.1 * L, h), (0.1 * L - 0.25, h + 0.55), (0.1 * L - 1.2, h + 1.05), (-0.26 * L, h + 1.05)],
             -W + 0.25, W - 0.25)                                       # the cabin, its windscreen raked
    prism_uv('catWindows', M['srGlass'], F, [(-0.23 * L, h + 0.45), (0.1 * L - 0.2, h + 0.45), (0.1 * L - 0.27, h + 0.6), (0.1 * L - 1.05, h + 0.92),
                                             (-0.23 * L, h + 0.92)], -W + 0.21, W - 0.21)
    K.turned_box('hull', *F.at(-0.385 * L, 0.0), 0.26 * L, 2 * W + 0.2, dz + 2.15, dz + 2.27, a)          # the hard top over the cockpit
    for v in (-W, W):
        px, py = F.at(-0.49 * L, v)
        cylinder(f'catPost{v}', M['srSteel'], 0.04 * S, 2.15 * S, PL.p(px, py, dz), segs=8)
    K.turned_box('net', *F.at(0.27 * L, 0.0), 0.3 * L, 2 * W - 1.0, dz - 0.12, dz - 0.06, a)
    K.turned_box('deck', *F.at(0.43 * L, 0.0), 0.3, 2 * W + 0.6, dz - 0.3, dz - 0.05, a)                 # the forward beam
    mx, my = F.at(0.0, 0.0)
    mast_top = dz + 10.3
    cylinder('mast', M['srSteel'], 0.09 * S, (mast_top - dz - 1.05) * S, PL.p(mx, my, dz + 1.05), segs=12)
    boom_z = dz + 2.75
    clew = F.at(-4.6, 0.0)
    tube('boom', M['srSteel'], [PL.p(mx, my, boom_z), PL.p(*clew, boom_z)], 0.07 * S)
    bm = bmesh.new()                                                   # the mainsail, its belly filled to the side
    rows, cols = 14, 8
    grid = []
    for i in range(rows + 1):
        fz = i / rows
        z = lerp(boom_z + 0.08, mast_top - 0.3, fz)
        length = 4.5 * (1.0 - fz) + 0.35 * fz + 0.5 * math.sin(math.pi * fz) * (1.0 - fz)
        row = []
        for j in range(cols + 1):
            fu = j / cols
            belly = 0.45 * math.sin(math.pi * fu) * (0.4 + 0.6 * (1.0 - fz))
            row.append(bm.verts.new(PL.p(*F.at(-0.08 - fu * length, belly), z)))
        grid.append(row)
    for i in range(rows):
        for j in range(cols):
            bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
    finish('mainsail', bm, M['srSail'], smooth_all=True)
    for (u, v) in ((0.5, 0.0), (-0.02, -W), (-0.02, W)):               # the forestay and the shrouds
        tube(f'stay{u}{v}', M['srSteel'], [PL.p(mx, my, mast_top - 0.2), PL.p(*F.at(u * L, v), dz + 0.1)], 0.018 * S)
    bx, by = F.at(0.45 * L, 0.0)
    anchor_line('catAnchor', bx, by, dz - 0.2, a, 4.0)
    return F, dz


DIVE, DIVE_DECK = dive_boat(-13.0, 6.6, math.radians(12.0), 8.5)
CAT, CAT_DECK = catamaran(4.3, 12.6, math.radians(-4.0), 10.5)
K.build({'console': M['srHull'], 'cowl': M['srHull'], 'glass': M['srGlass'], 'canopy': M['srCanopy'], 'motor': M['srMotor'], 'deck': M['srDeck'], 'hull': M['srHull'],
         'net': M['srNet']})


# ------------------------------------------------------------------ the visitors, waist-deep on the bar, and a few aboard
WADERS = []
for _ in range(5000):
    if len(WADERS) >= 12:
        break
    gx, gy = rng.choice(((-5.2, 1.3), (1.3, 2.1), (-1.3, -3.4), (4.7, -1.3)))
    x, y = gx + rng.uniform(-2.3, 2.3), gy + rng.uniform(-2.0, 2.0)
    if not 0.82 < ZW - bed(x, y) < 1.05 or any(math.hypot(x - wx, y - wy) < 1.1 for wx, wy in WADERS):
        continue
    WADERS.append((x, y))
SPOTS = [(x, y, bed(x, y)) for x, y in WADERS]
SPOTS += [(*DIVE.at(-0.25 * 8.5, -0.6), DIVE_DECK), (*DIVE.at(-0.05 * 8.5, 0.7), DIVE_DECK), (*CAT.at(-0.45 * 10.5, 0.8), CAT_DECK)]
K.people(SPOTS, PL.people_scale(1.0), seed=1986)
FOAM = []
for x, y in WADERS:                                                    # the little ring of ripples where each stands in the water
    for k in range(9):
        a = 2 * math.pi * k / 9 + rng.uniform(-0.2, 0.2)
        d = rng.uniform(0.26, 0.36)
        FOAM.append((PL.p(x + d * math.cos(a), y + d * math.sin(a), surf(x, y) + 0.01), rng.uniform(0.05, 0.085) * S, 0.35))
blob_cloud('wakeRings', M['srFoam'], FOAM, subdivisions=2)


# ------------------------------------------------------------------ the southern stingrays gliding round them
def ray(name, x, y, z, heading, span, roll=0.0, pitch=0.0, phase=0.0, bend=0.0):
    """A southern stingray: a broad diamond disc span metres across, its body raised in the middle and
    its wings thin, rippling as it glides; eyes on top; a long whip tail."""
    a, b, h = 0.44 * span, 0.5 * span, 0.08 * span
    rot = Matrix.Rotation(heading, 3, 'Z') @ Matrix.Rotation(roll, 3, 'X') @ Matrix.Rotation(pitch, 3, 'Y')

    def place(lx, ly, lz):
        p = rot @ Vector((lx, ly, lz))
        return PL.p(x + p.x, y + p.y, z + p.z)

    def outline(th):
        c, s = math.cos(th), math.sin(th)
        ox = math.copysign(abs(c) ** 1.25, c)
        oy = math.copysign(abs(s) ** 1.25, s)
        return a * ox * (0.9 if ox > 0 else 1.0), b * oy

    def lift(lx, ly):
        return 0.06 * span * math.sin(phase - 2.4 * lx / a) * (abs(ly) / b) ** 1.6

    NR, NT = 8, 56
    bm = bmesh.new()
    rings_t, rings_b = [], []
    for i in range(1, NR + 1):
        rho = i / NR
        rt, rb = [], []
        for k in range(NT):
            ox, oy = outline(2 * math.pi * k / NT)
            lx, ly = ox * rho, oy * rho
            t = (1.0 - rho * rho) ** 0.55 * (0.45 + 0.55 * math.exp(-(ly / (0.3 * b)) ** 2))
            rt.append(bm.verts.new(place(lx, ly, h * t + lift(lx, ly))))
            rb.append(rt[-1] if i == NR else bm.verts.new(place(lx, ly, -0.4 * h * t + lift(lx, ly))))
        rings_t.append(rt)
        rings_b.append(rb)
    ct, cb = bm.verts.new(place(0.0, 0.0, h)), bm.verts.new(place(0.0, 0.0, -0.4 * h))
    faces_t, faces_b = [], []
    for k in range(NT):
        j = (k + 1) % NT
        faces_t.append(bm.faces.new((ct, rings_t[0][k], rings_t[0][j])))
        faces_b.append(bm.faces.new((cb, rings_b[0][j], rings_b[0][k])))
        for i in range(NR - 1):
            faces_t.append(bm.faces.new((rings_t[i][k], rings_t[i + 1][k], rings_t[i + 1][j], rings_t[i][j])))
            faces_b.append(bm.faces.new((rings_b[i][j], rings_b[i + 1][j], rings_b[i + 1][k], rings_b[i][k])))
    for f in faces_b:
        f.material_index = 1
    multi(name, bm, [M['srRayTop'], M['srRayBelly']], smooth=True)
    for side in (-1.0, 1.0):                                           # its eyes, standing up on top
        lx, ly = 0.42 * a, side * 0.13 * b
        EYES.append((place(lx, ly, 0.85 * h), 0.03 * span * S, 0.8))
    tail = [place(-a * 0.97 - 2.6 * a * q, bend * math.sin(q * math.pi * 0.6) * a, 0.1 * h - 0.25 * a * q * q) for q in (0.0, 0.2, 0.45, 0.7, 1.0)]
    tube(name + 'Tail', M['srRayTop'], tail, 0.028 * S)


EYES = []
RAYS = []
for k, (wx, wy) in enumerate(WADERS):                                  # round the waders' legs: low over the sand, some higher, one held up
    if k % 4 == 3:
        continue
    for _ in range(40):
        a = rng.uniform(0.0, 2 * math.pi)
        d = rng.uniform(0.7, 1.6)
        x, y = wx + d * math.cos(a), wy + d * math.sin(a)
        if all(math.hypot(x - rx, y - ry) > 1.5 for rx, ry, _ in RAYS) and all(math.hypot(x - ox, y - oy) > 0.75 for ox, oy in WADERS):
            break
    held = k == 1
    if held:                                                           # lifted to the surface in front of the visitor
        x, y = wx + 0.55 * math.cos(a), wy + 0.55 * math.sin(a)
    z = surf(x, y) - 0.06 if held else bed(x, y) + rng.uniform(0.12, 0.55)
    span = rng.uniform(1.3, 1.7)
    RAYS.append((x, y, span))
    ray(f'ray{k}', x, y, z, a + math.pi / 2 + rng.uniform(-0.5, 0.5), span, roll=rng.uniform(-0.15, 0.15), pitch=rng.uniform(-0.08, 0.08),
        phase=rng.uniform(0.0, 2 * math.pi), bend=rng.uniform(-0.5, 0.5))
for _ in range(3000):                                                  # and a few cruising in over the bar's edge
    if len(RAYS) >= 16:
        break
    x, y = rng.uniform(-17.0, 17.0), rng.uniform(-12.0, 12.0)
    if not 1.0 < ZW - bed(x, y) < 2.4 or PL.r(x, y) > PL.reach - 3.0 or any(math.hypot(x - rx, y - ry) < 3.0 for rx, ry, _ in RAYS):
        continue
    span = rng.uniform(1.25, 1.6)
    RAYS.append((x, y, span))
    ray(f'ray{len(RAYS)}', x, y, bed(x, y) + rng.uniform(0.2, 0.6), math.atan2(BY - y, BX - x) + rng.uniform(-0.6, 0.6), span,
        roll=rng.uniform(-0.12, 0.12), phase=rng.uniform(0.0, 2 * math.pi), bend=rng.uniform(-0.5, 0.5))
blob_cloud('rayEyes', M['srEye'], EYES, subdivisions=2)
render('stingray-city')
