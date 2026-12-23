# Grace Bay in the high-quality look (hq.py, parts.py), laid out in metres, after the toon: the long
# white beach of Providenciales curving across the tile, the sea in front of it crystal clear, pale
# turquoise over rippled sand with the sunlight's net playing on the bottom, deepening to a stronger
# blue; farther out the barrier reef, dark coral heads under the water and the surf breaking white in
# an unbroken line along it, the deep blue beyond. On the sand rows of umbrellas, white, blue and
# yellow, over white loungers, visitors walking the beach and wading in the shallows, and a sailing
# catamaran in the bay. Behind the beach a low dune of sea grape and dune grass with casuarinas and
# coconut palms along it, and behind them the low white resorts, their long balconies facing the sea.
# The sea is cut clean at the tile's edge, its surface level to the rim over a matte section of water.
# Run: blender -b --factory-startup -P grace-bay.py -- grace-bay-1024.png 1024 grace-bay.blend [samples]
import os, sys, itertools
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
PL = Plan(0.02, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(3907)
R_EDGE = 1.495                                                    # the water's section at the tile's edge (units)
BED = -3.8


def water():
    """The sea: crystal clear, turquoise over the sand, deepening to blue; shadows pass, a light ripple on it."""
    mat = material('gbWater', '#c4f1ee', 0.08, bump=0.08, bump_scale=0.5 / S, transmission=1.0)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf, out = n['Principled BSDF'], n['Material Output']
    bsdf.inputs['IOR'].default_value = 1.12
    clear = n.new('ShaderNodeBsdfTransparent')
    path = n.new('ShaderNodeLightPath')
    mix = n.new('ShaderNodeMixShader')
    l.new(path.outputs['Is Shadow Ray'], mix.inputs['Fac'])
    l.new(bsdf.outputs['BSDF'], mix.inputs[1])
    l.new(clear.outputs['BSDF'], mix.inputs[2])
    l.new(mix.outputs['Shader'], out.inputs['Surface'])
    vol = n.new('ShaderNodeVolumeAbsorption')
    vol.inputs['Color'].default_value = lin('#1fa8cc')
    vol.inputs['Density'].default_value = 16.0
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


def water_cut():
    """The sea in section at the tile's edge, as in a museum model: matte, blue under the surface darkening
    with depth; from within, the deep sea going on beyond the edge; no shadow cast."""
    mat = material('gbWaterCut', '#1d6a80', 0.7)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Specular IOR Level'].default_value = 0.1
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + BED * S
    span.inputs['From Max'].default_value = G
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#0f3a4c')
    ramp.color_ramp.elements[1].color = lin('#1e6478')
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    beyond = n.new('ShaderNodeBsdfDiffuse')
    beyond.inputs['Color'].default_value = lin('#0f3a4c')
    face = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Backfacing'], face.inputs[0])
    l.new(bsdf.outputs[0], face.inputs[1])
    l.new(beyond.outputs[0], face.inputs[2])
    through = n.new('ShaderNodeBsdfTransparent')
    top = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], top.inputs[0])
    l.new(face.outputs[0], top.inputs[1])
    l.new(through.outputs[0], top.inputs[2])
    l.new(top.outputs[0], n['Material Output'].inputs['Surface'])
    return mat


def seabed():
    """The sand under the water: white, rippled, the sunlight's net playing over it, greying as it deepens."""
    mat = material('gbBed', '#efe6cc', 0.9)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = n.new('ShaderNodeTexCoord').outputs['Object']
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord, sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + BED * S
    span.inputs['From Max'].default_value = G
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#a9b0a2')
    ramp.color_ramp.elements[1].color = lin('#f1e8cf')
    ramp.color_ramp.elements[1].position = 0.85
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    vor = n.new('ShaderNodeTexVoronoi')                           # the sunlight's net, soft
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs['Scale'].default_value = 1.0 / (2.2 * S)
    l.new(coord, vor.inputs['Vector'])
    net = n.new('ShaderNodeMapRange')
    net.inputs['From Min'].default_value, net.inputs['From Max'].default_value = 0.0, 0.14
    net.inputs['To Min'].default_value, net.inputs['To Max'].default_value = 0.16, 0.0
    l.new(vor.outputs['Distance'], net.inputs['Value'])
    shallow = n.new('ShaderNodeMapRange')                         # the net only in the shallows, where the sun reaches the bottom
    shallow.inputs['From Min'].default_value, shallow.inputs['From Max'].default_value = G - 2.0 * S, G
    l.new(sep.outputs['Z'], shallow.inputs['Value'])
    lit = n.new('ShaderNodeMath')
    lit.operation = 'MULTIPLY'
    l.new(net.outputs['Result'], lit.inputs[0])
    l.new(shallow.outputs['Result'], lit.inputs[1])
    light = n.new('ShaderNodeMix')
    light.data_type = 'RGBA'
    light.blend_type = 'SCREEN'
    l.new(lit.outputs[0], light.inputs[0])
    l.new(ramp.outputs['Color'], light.inputs[6])
    light.inputs[7].default_value = lin('#ffffff')
    l.new(light.outputs[2], n['Principled BSDF'].inputs['Base Color'])
    wave = n.new('ShaderNodeTexWave')                             # sand ripples
    wave.inputs['Scale'].default_value = 1.0 / (0.9 * S)
    wave.inputs['Distortion'].default_value = 4.0
    wave.inputs['Detail Scale'].default_value = 1.5
    l.new(coord, wave.inputs['Vector'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.25
    l.new(wave.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


def creased(mat, depth):
    """Darken a material down in its creases and hollows (ambient occlusion within `depth` metres)."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    col = n['Principled BSDF'].inputs['Base Color']
    ao = n.new('ShaderNodeAmbientOcclusion')
    ao.inputs['Distance'].default_value = depth * S
    ao.only_local = True
    hollow = n.new('ShaderNodeMapRange')
    hollow.inputs['From Min'].default_value, hollow.inputs['From Max'].default_value = 1.0, 0.4
    l.new(ao.outputs['AO'], hollow.inputs['Value'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    l.new(hollow.outputs['Result'], mix.inputs[0])
    l.new(col.links[0].from_socket, mix.inputs[6])
    mix.inputs[7].default_value = lin('#6f6a66')
    l.new(mix.outputs[2], col)
    return mat


M['gbWater'] = water()
M['gbWaterCut'] = water_cut()
M['gbBed'] = seabed()
M['gbSand'] = material('gbSand', '#f4eedd', 0.9, vary='#ece4cf', vary_scale=0.3 / S, bump=0.2, bump_scale=2.0 / S)
M['gbWet'] = material('gbWet', '#ddd2b6', 0.5, vary='#d4c8ab', vary_scale=0.3 / S, coat=0.2)
M['gbReef'] = creased(material('gbReef', '#9a9274', 0.9, vary='#8a846a', vary_scale=0.4 / S, bump=0.6, bump_scale=3.0 / S), 1.0)
M['gbDune'] = material('gbDune', '#d9d2b5', 0.95, vary='#b9b98a', vary_scale=0.4 / S, bump=0.3, bump_scale=2.0 / S)
M['gbLawn'] = material('gbLawn', '#7d9645', 0.95, vary='#86a04c', vary_scale=0.3 / S)
M['gbPath'] = material('gbPath', '#e6dccb', 0.85)
M['gbCut'] = material('gbCut', '#cfc2a2', 0.95)
M['gbFoam'] = material('gbFoam', '#f4f8f7', 0.6)
M['gbSeaGrape'] = material('gbSeaGrape', '#6f8a35', 0.8, vary='#7c963d', vary_scale=0.3 / S)
M['gbScrub'] = material('gbScrub', '#8d9a55', 0.9, vary='#97a35d', vary_scale=0.3 / S)
M['gbCasuarina'] = material('gbCasuarina', '#5b6a4a', 0.95, vary='#64734f', vary_scale=0.3 / S)
M['gbTrunk'] = material('gbTrunk', '#8a7a62', 0.9)
M['gbBark'] = material('gbBark', '#5e5044', 0.9)
M['gbFrond'] = material('gbFrond', '#5e8a35', 0.85)
M['gbDry'] = material('gbDry', '#9a8a52', 0.9)
M['gbNut'] = material('gbNut', '#6b5a2a', 0.8)
M['gbWall'] = material('gbWall', '#f4f1e8', 0.75)
M['gbRoof'] = material('gbRoof', '#e2d6bc', 0.8)
M['gbGlass'] = material('gbGlass', '#3c5664', 0.15, coat=0.6)
M['gbRail'] = material('gbRail', '#fbfaf6', 0.6)
M['gbPool'] = material('gbPool', '#59c3cf', 0.1, coat=0.6)
M['gbCanvasW'] = material('gbCanvasW', '#f6f4ee', 0.8)
M['gbCanvasB'] = material('gbCanvasB', '#2f6cb0', 0.8)
M['gbCanvasY'] = material('gbCanvasY', '#f0c23a', 0.8)
M['gbPole'] = material('gbPole', '#cfc6b2', 0.6)
M['gbLounger'] = material('gbLounger', '#f2f1ec', 0.6)
M['gbHull'] = material('gbHull', '#f4f3ee', 0.4, coat=0.4)
M['gbNet'] = material('gbNet', '#3b4248', 0.8)
M['gbSail'] = material('gbSail', '#f6f4ec', 0.8)
M['gbMast'] = material('gbMast', '#cfd2d4', 0.4, metallic=0.6)


# ------------------------------------------------------------------ the beach curving across the tile, the sea and its reef in front, the dune behind
def shore(X):
    """Where the water's edge runs, y at x."""
    return -12.0 + 0.0035 * X * X + 1.2 * noise.noise((X / 25.0, 0.5, 1.0))


def reef(X):
    """Where the reef's crest runs, y at x."""
    return shore(X) - 44.0 + 3.0 * noise.noise((X / 30.0, 0.5, 2.0))


def coral(X, Y):
    """How high the coral heads scattered across the lagoon inside the reef stand at (X, Y)."""
    q = Y - reef(X)
    return 1.1 * sst(0.3, 0.55, noise.noise((X / 6.0, Y / 6.0, 4.0))) * sst(0.0, 4.0, q) * sst(28.0, 12.0, q) * sst(PL.reach - 4.0, PL.reach - 16.0, PL.r(X, Y))


def H(X, Y):
    e = Y - shore(X)
    if e < 0.0:
        sand = max(BED + 0.4, 0.09 * e - 0.0006 * e * e)
        g = math.exp(-((Y - reef(X)) / 3.5) ** 2) * sst(PL.reach - 3.0, PL.reach - 16.0, PL.r(X, Y))   # the reef sinking away before the rim
        crest = -0.35 + 0.5 * noise.noise((X / 4.0, Y / 4.0, 3.0))  # the reef's crest, just awash in places
        return max(sand + (crest - sand) * g, sand + coral(X, Y))
    fall = sst(PL.reach - 2.0, PL.reach - 18.0, PL.r(X, Y))       # the dune sinking low toward the rim
    dune = 2.2 * math.exp(-((e - 30.0) / 4.5) ** 2) * (1.0 + 0.3 * noise.noise((X / 9.0, 0.5, 5.0))) * fall
    return 1.5 * sst(0.0, 28.0, e) + dune + 0.15 * noise.noise((X / 6.0, Y / 6.0, 6.0))


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    Z = z / S
    e = Y - shore(X)
    if Z < -0.05:
        if abs(Y - reef(X)) < 6.0 or coral(X, Y) > 0.3:
            return 3
        return 0
    if e < 2.5:
        return 2
    if e < 27.0:
        return 1
    if e < 36.0:
        return 4
    if abs(X - 0.5 * math.sin(Y / 4.0)) < 1.3:                   # the path through the dune to the resorts
        return 6
    return 5


def side(z, x, y):
    return 7


ground = ground_tile(lambda x, y: H(*plan_of(x, y)) * S,
                     [M['gbBed'], M['gbSand'], M['gbWet'], M['gbReef'], M['gbDune'], M['gbLawn'], M['gbPath'], M['gbCut']],
                     pick, rings=330, segs=1050, side=side, side_rows=8)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def sea():
    """The sea: its surface level right to the tile's edge, and there its section down to the bottom, a
    crisp square corner between the two."""
    NS = 720
    Rm = R_EDGE / S
    bm = bmesh.new()
    rings = [[bm.verts.new(PL.p(rr * math.cos(2 * math.pi * k / NS), rr * math.sin(2 * math.pi * k / NS), 0.0)) for k in range(NS)]
             for rr in (Rm * 0.25, Rm * 0.5, Rm * 0.75, Rm)]
    centre = bm.verts.new(PL.p(0.0, 0.0, 0.0))
    for k in range(NS):
        bm.faces.new((centre, rings[0][k], rings[0][(k + 1) % NS]))
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(NS):
            bm.faces.new((a[k], b[k], b[(k + 1) % NS], a[(k + 1) % NS]))
    edge = rings[-1]
    foot = [bm.verts.new(PL.p(Rm * math.cos(2 * math.pi * k / NS), Rm * math.sin(2 * math.pi * k / NS), BED - 0.1)) for k in range(NS)]
    for k in range(NS):
        bm.faces.new((edge[k], foot[k], foot[(k + 1) % NS], edge[(k + 1) % NS])).material_index = 1
    bm.faces.new(list(reversed(foot))).material_index = 1
    multi('sea', bm, [M['gbWater'], M['gbWaterCut']], smooth=False)


sea()


def local(x0, y0, a, u, v):
    """The point u ahead and v to the left of (x0, y0), facing a."""
    return x0 + u * math.cos(a) - v * math.sin(a), y0 + u * math.sin(a) + v * math.cos(a)


def limb(bm, p0, p1, r0, r1, segs):
    """A tapered round limb from p0 to p1, in metres."""
    a, b = PL.p(*p0), PL.p(*p1)
    d = b - a
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r0 * S, radius2=r1 * S, depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ rot)


SHAPES = {}


def part(mat):
    return SHAPES.setdefault(mat, bmesh.new())


# ------------------------------------------------------------------ the surf breaking along the reef, the lap of the water along the beach, in unbroken lines
surf = []
for k in range(1500):
    X = -75.0 + 150.0 * k / 1500
    y = reef(X) - 1.2 + 0.6 * noise.noise((X / 5.0, 0.5, 7.0))
    if PL.r(X, y) < PL.reach - 16.0 and noise.noise((X / 14.0, 0.5, 8.0)) > -0.35:   # broken here and there where the reef has gaps, none where it sinks
        surf.append((PL.p(X, y, 0.05), rng.uniform(0.9, 1.3) * S, 0.3))
        if noise.noise((X / 3.0, 0.5, 9.0)) > 0.1:
            surf.append((PL.p(X + rng.uniform(-0.4, 0.4), y - 1.4, 0.04), rng.uniform(0.6, 0.9) * S, 0.25))
for k in range(1400):
    X = -75.0 + 150.0 * k / 1400
    y = shore(X) + 0.2
    while H(X, y) > 0.0 and y > -75.0:
        y -= 0.1
    if PL.r(X, y) < PL.reach - 1.0 and noise.noise((X / 6.0, 0.5, 10.0)) > -0.25:
        surf.append((PL.p(X, y, 0.03), rng.uniform(0.35, 0.55) * S, 0.25))
blob_cloud('surf', M['gbFoam'], surf, subdivisions=2)


# ------------------------------------------------------------------ the dune: sea grape, dune grass, casuarinas and coconut palms
def frond(bm, base, a, L, lift, droop):
    """A coconut frond: its midrib arching out and down from the crown, leaflets along both sides
    hanging down in a V."""
    ca, sa = math.cos(a), math.sin(a)
    prev = None
    for i in range(13):
        t = i / 12
        p = base + Vector((ca * L * t, sa * L * t, L * (lift * t - droop * t * t)))
        w = 0.55 * math.sin(math.pi * min(1.0, t * 1.15)) + 0.05
        left = p + Vector((-sa * w, ca * w, -0.35 * w))
        right = p + Vector((sa * w, -ca * w, -0.35 * w))
        cur = [bm.verts.new(PL.p(*q)) for q in (left, p, right)]
        if prev:
            bm.faces.new((prev[0], prev[1], cur[1], cur[0]))
            bm.faces.new((prev[1], prev[2], cur[2], cur[1]))
        prev = cur


NUTS = []
FRONDS, DRY = bmesh.new(), bmesh.new()


def palm(name, x, y, h, lean, la, seed):
    """A coconut palm: its trunk curving as it rises toward the sea, its crown of arching fronds, a couple
    of dry ones hanging, and its cluster of nuts."""
    pr = random.Random(seed)
    z = H(x, y)
    pts = []
    for t in (0.0, 0.25, 0.5, 0.75, 1.0):
        pts.append(Vector((x + math.cos(la) * lean * t * t, y + math.sin(la) * lean * t * t, z - 0.3 + h * t)))
    tube(name + 'Trunk', M['gbTrunk'], [PL.p(*p) for p in pts], 0.2 * S)
    top = pts[-1]
    for k in range(13):
        a = 2 * math.pi * k / 13 + pr.uniform(-0.15, 0.15)
        frond(FRONDS, top, a, pr.uniform(3.2, 4.0), pr.uniform(0.25, 0.75), pr.uniform(0.75, 1.0))
    for _ in range(2):
        frond(DRY, top - Vector((0, 0, 0.3)), pr.uniform(0, 2 * math.pi), 2.6, -0.6, 0.3)
    for k in range(5):
        a = 2 * math.pi * k / 5
        NUTS.append((PL.p(top.x + 0.26 * math.cos(a), top.y + 0.26 * math.sin(a), top.z - 0.4), 0.16 * S, 1.0))


def casuarina(x, y, h, seed):
    """A casuarina: a leaning trunk forking under a tall, open, ragged crown of grey-green needles in loose
    drooping clumps."""
    cr = random.Random(seed)
    z = H(x, y)
    lx, ly = cr.uniform(-1.2, 1.2), cr.uniform(-1.2, 1.2)
    limb(part(M['gbBark']), (x, y, z - 0.2), (x + lx, y + ly, z + 0.8 * h), 0.22, 0.08, 8)
    blobs = []
    for _ in range(9):
        t = cr.uniform(0.4, 1.0)
        b, d = cr.uniform(0.0, 2 * math.pi), cr.uniform(0.6, 2.4) * (1.15 - t)
        cx, cy = x + lx * t + d * math.cos(b), y + ly * t + d * math.sin(b)
        limb(part(M['gbBark']), (x + lx * t * 0.8, y + ly * t * 0.8, z + 0.8 * t * h), (cx, cy, z + t * h), 0.07, 0.04, 5)
        blobs.append((PL.p(cx, cy, z + t * h), cr.uniform(1.1, 1.9) * S, 0.6))
    blob_cloud(f'casuarina{seed}', M['gbCasuarina'], blobs, subdivisions=2)


grape = []
for _ in range(9000):                                             # sea grape in rounded mounds along the dune, in its two greens
    X = rng.uniform(-75.0, 75.0)
    e = rng.uniform(28.5, 40.0)
    Y = shore(X) + e
    r = rng.uniform(1.0, 1.8)
    if PL.r(X, Y) < PL.reach - 1.2 * r - 0.3 and abs(X - 0.5 * math.sin(Y / 4.0)) > 2.2 and noise.noise((X / 7.0, Y / 7.0, 11.0)) > -0.25 \
            and len(grape) < 340 and all(math.hypot(X - gx, Y - gy) > 1.5 * r for gx, gy, _ in grape):
        grape.append((X, Y, r))
blob_cloud('seaGrape', M['gbSeaGrape'], [(PL.p(X, Y, H(X, Y) + 0.5 * r), r * S, 0.75) for X, Y, r in grape if noise.noise((X / 5.0, Y / 5.0, 12.0)) > -0.1], subdivisions=3)
blob_cloud('seaGrape2', M['gbScrub'], [(PL.p(X, Y, H(X, Y) + 0.5 * r), r * S, 0.75) for X, Y, r in grape if noise.noise((X / 5.0, Y / 5.0, 12.0)) <= -0.1], subdivisions=3)
trees = []
for _ in range(3000):
    X = rng.uniform(-62.0, 62.0)
    Y = shore(X) + rng.uniform(24.0, 34.0)
    if len(trees) < 22 and PL.r(X, Y) < PL.reach - 6.0 and abs(X) > 4.0 and all(math.hypot(X - tx, Y - ty) > 6.0 for tx, ty in trees):
        trees.append((X, Y))
for k, (X, Y) in enumerate(trees):
    if k % 4 == 0:
        casuarina(X, Y, rng.uniform(11.0, 14.0), 500 + k)
    else:
        palm(f'palm{k}', X, Y, rng.uniform(8.0, 11.0), rng.uniform(1.0, 3.0), -math.pi / 2 + rng.uniform(-0.5, 0.5), 300 + k)
finish('fronds', FRONDS, M['gbFrond'])
finish('dryFronds', DRY, M['gbDry'])
blob_cloud('nuts', M['gbNut'], NUTS, subdivisions=2)

# ------------------------------------------------------------------ the resorts behind: low white blocks, long balconies facing the sea, a pool before each
for cx, w, floors in ((-30.0, 24.0, 4), (1.0, 24.0, 3), (32.0, 24.0, 4)):
    cy = shore(cx) + 46.0
    z0 = H(cx, cy) - 0.3
    d = 13.0
    top = z0 + 0.3 + 3.2 * floors
    K.box('wall', cx - w / 2, cy, cx + w / 2, cy + d, z0, top)
    K.box('roof', cx - w / 2 - 0.3, cy - 0.3, cx + w / 2 + 0.3, cy + d + 0.3, top, top + 0.5)
    K.box('roof', cx - w / 2 + 2.0, cy + 3.0, cx - w / 2 + 6.0, cy + 7.0, top + 0.5, top + 2.0)   # a stair head on the roof
    for f in range(floors):
        fz = z0 + 0.3 + 3.2 * f
        K.box('glass', cx - w / 2 + 0.6, cy - 0.05, cx + w / 2 - 0.6, cy + 0.1, fz + 0.9, fz + 2.9)   # the long glass of each floor behind its balcony
        if f > 0:
            K.box('rail', cx - w / 2 + 0.3, cy - 1.8, cx + w / 2 - 0.3, cy, fz, fz + 0.25)   # the balcony slab
            K.box('rail', cx - w / 2 + 0.3, cy - 1.8, cx + w / 2 - 0.3, cy - 1.65, fz + 0.25, fz + 1.2)   # its parapet
        for j in range(1, 6):                                     # the walls between the suites
            px = cx - w / 2 + w * j / 6
            K.box('wall', px - 0.15, cy - 1.8, px + 0.15, cy, fz, fz + 3.2)
    K.box('pool', cx - 7.0, cy - 9.5, cx + 7.0, cy - 4.0, z0 + 0.2, z0 + 0.42)
    K.box('path', cx - 8.0, cy - 10.5, cx + 8.0, cy - 3.0, z0 + 0.1, z0 + 0.38)

# ------------------------------------------------------------------ the beach: umbrellas over loungers in rows, visitors on the sand and in the shallows
CANVAS = itertools.cycle((M['gbCanvasW'], M['gbCanvasB'], M['gbCanvasY'], M['gbCanvasB']))
SETS = []
for row in range(2):
    for k in range(13):
        X = -54.0 + 9.0 * k + 3.0 * row + rng.uniform(-1.0, 1.0)
        Y = shore(X) + 13.0 + 5.5 * row + rng.uniform(-0.8, 0.8)
        if PL.r(X, Y) < PL.reach - 4.0:
            SETS.append((X, Y, next(CANVAS)))
for X, Y, mat in SETS:
    z = H(X, Y)
    limb(part(M['gbPole']), (X, Y, z - 0.2), (X, Y, z + 2.4), 0.04, 0.04, 6)
    shade = part(mat)
    tip = shade.verts.new(PL.p(X, Y, z + 2.75))
    rim = [shade.verts.new(PL.p(X + 1.35 * math.cos(2 * math.pi * j / 8), Y + 1.35 * math.sin(2 * math.pi * j / 8), z + 2.15)) for j in range(8)]
    for j in range(8):
        shade.faces.new((tip, rim[j], rim[(j + 1) % 8]))
    for v in (-0.9, 0.9):                                         # a pair of loungers under it, their backs raised
        lx, ly = X + v, Y + 0.2
        K.box('lounger', lx - 0.32, ly - 1.0, lx + 0.32, ly + 0.6, z + 0.15, z + 0.35)
        K.solid('lounger', [(lx - 0.32, ly + 0.6), (lx + 0.32, ly + 0.6), (lx + 0.32, ly + 1.0), (lx - 0.32, ly + 1.0)], z + 0.35, z + 0.85)
visitors = []
for _ in range(600):
    X = rng.uniform(-60.0, 60.0)
    e = rng.uniform(-6.0, 20.0)
    Y = shore(X) + e
    if len(visitors) < 26 and PL.r(X, Y) < PL.reach - 3.0 and all(math.hypot(X - vx, Y - vy) > 2.5 for vx, vy, _ in visitors) \
            and all(math.hypot(X - sx, Y - sy) > 2.0 for sx, sy, _ in SETS):
        visitors.append((X, Y, H(X, Y)))
K.people(visitors, PL.people_scale(), seed=9)

# ------------------------------------------------------------------ a sailing catamaran in the bay
TX, TY, TA = 22.0, -34.0, 0.35
for v in (-2.3, 2.3):                                             # its two hulls
    K.solid('hull', [local(TX, TY, TA, u, v + w) for u, w in ((-5.5, -0.45), (4.0, -0.5), (5.8, 0.0), (4.0, 0.5), (-5.5, 0.45))], -0.3, 0.8)
K.turned_box('net', *local(TX, TY, TA, 1.2, 0.0), 4.5, 4.2, 0.7, 0.78, TA)   # the trampoline
K.turned_box('hull', *local(TX, TY, TA, -2.8, 0.0), 3.0, 4.4, 0.6, 1.5, TA)   # the cabin bridging the hulls
mx, my = local(TX, TY, TA, -0.8, 0.0)
tube('mast', M['gbMast'], [PL.p(mx, my, 1.5), PL.p(mx, my, 14.5)], 0.11 * S)
ex, ey = local(TX, TY, TA, -5.0, 0.0)
tube('boom', M['gbMast'], [PL.p(mx, my, 2.8), PL.p(ex, ey, 2.8)], 0.08 * S)
bx, by = local(TX, TY, TA, 4.2, 0.0)
cx_, cy_ = local(TX, TY, TA, 0.2, 1.4)
sails = bmesh.new()
for tri in (((mx, my, 2.9), (mx, my, 14.2), (ex, ey, 2.9)), ((bx, by, 1.0), (mx, my, 13.0), (cx_, cy_, 1.6))):   # the mainsail on its boom, the jib from the bow
    sails.faces.new([sails.verts.new(PL.p(*q)) for q in tri])
finish('sails', sails, M['gbSail'])
tube('forestay', M['gbMast'], [PL.p(bx, by, 1.0), PL.p(mx, my, 13.0)], 0.03 * S)

for mat, bm in SHAPES.items():
    finish(f'{mat.name}Shapes', bm, mat, smooth_all=True)
K.build({'wall': M['gbWall'], 'roof': M['gbRoof'], 'glass': M['gbGlass'], 'rail': M['gbRail'], 'pool': M['gbPool'], 'path': M['gbPath'],
         'lounger': M['gbLounger'], 'hull': M['gbHull'], 'net': M['gbNet']})

# turned a little, as the toon is
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [ground] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('grace-bay')
