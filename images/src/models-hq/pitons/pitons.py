# The Pitons in the high-quality look (hq.py, parts.py), laid out in metres, after the toon: Saint Lucia's
# two volcanic plugs drawn as a miniature, cut short, rising steep straight out of a clear Caribbean sea,
# Petit Piton on the left slimmer and steeper, Gros Piton on the right broader and taller, both thick with
# rainforest in smooth crowns of varied greens, cut by a few broad gullies down their flanks, bare grey
# rock showing on their upper faces. Between them the little bay of Jalousie: a crescent of white sand
# with coconut palms leaning over it and a few people on it, a lawn behind and the forested land rising
# to the back; turquoise shallows over the sand deepening to blue, surf along the shore and round the
# Pitons' feet, and a white sailing yacht at anchor in the bay, mainsail and jib up. The sea is cut clean
# at the tile's edge, its surface level to the rim over a matte section of water.
# Run: blender -b --factory-startup -P pitons.py -- pitons-1024.png 1024 pitons.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
PL = Plan(0.0115, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(6611)
R_EDGE = 1.495                                                    # the water's section at the tile's edge (units)
BED = -7.0


def water():
    """The sea: crystal clear, turquoise over the sand, deepening to blue; shadows pass."""
    mat = material('ptWater', '#bfefec', 0.12, bump=0.06, bump_scale=0.3 / S, transmission=1.0)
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
    vol.inputs['Density'].default_value = 12.0
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


def water_cut():
    """The sea in section at the tile's edge, as in a museum model: matte, blue under the surface darkening
    with depth; from within, the deep sea going on beyond the edge; no shadow cast."""
    mat = material('ptWaterCut', '#1d5f7a', 0.7)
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
    ramp.color_ramp.elements[0].color = lin('#0d3346')
    ramp.color_ramp.elements[1].color = lin('#1b5c72')
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    beyond = n.new('ShaderNodeBsdfDiffuse')
    beyond.inputs['Color'].default_value = lin('#0d3346')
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


def rock():
    """The Pitons' bare rock: grey, streaked down its fall line, in soft paler and darker patches, a little
    green with lichen, darker in its clefts."""
    mat = material('ptRock', '#7d766b', 0.9, bump=0.5, bump_scale=0.8 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = n.new('ShaderNodeTexCoord').outputs['Object']
    col = n.new('ShaderNodeRGB')
    col.outputs[0].default_value = lin('#7d766b')
    out = col.outputs[0]
    for scale, seed, a, b, hexcol in (((1.0 / (1.6 * S), 1.0 / (1.6 * S), 1.0 / (14.0 * S)), 0.0, 0.42, 0.62, '#615b53'),
                                      ((1.0 / (12.0 * S),) * 3, 4.0, 0.5, 0.64, '#8f897e'),
                                      ((1.0 / (9.0 * S),) * 3, 8.0, 0.55, 0.68, '#6d7459')):
        stretch = n.new('ShaderNodeMapping')
        stretch.inputs['Scale'].default_value = scale
        l.new(coord, stretch.inputs['Vector'])
        tex = n.new('ShaderNodeTexNoise')
        tex.noise_dimensions = '4D'
        tex.inputs['Scale'].default_value = 1.0
        tex.inputs['Detail'].default_value = 3.0
        tex.inputs['W'].default_value = seed
        l.new(stretch.outputs['Vector'], tex.inputs['Vector'])
        span = n.new('ShaderNodeMapRange')
        span.inputs['From Min'].default_value, span.inputs['From Max'].default_value = a, b
        span.inputs['To Max'].default_value = 0.85
        l.new(tex.outputs['Fac'], span.inputs['Value'])
        mix = n.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        l.new(span.outputs['Result'], mix.inputs[0])
        l.new(out, mix.inputs[6])
        mix.inputs[7].default_value = lin(hexcol)
        out = mix.outputs[2]
    l.new(out, n['Principled BSDF'].inputs['Base Color'])
    return creased(mat, 3.0)


def bed():
    """The sea's floor: white sand in the shallows, greying as it deepens, so the water over it runs from
    pale turquoise to deep blue."""
    mat = material('ptBed', '#e6dbbb', 0.9, bump=0.2, bump_scale=1.0 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + BED * S
    span.inputs['From Max'].default_value = G
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#a2ab9e')
    ramp.color_ramp.elements[1].color = lin('#eee4c6')
    ramp.color_ramp.elements[1].position = 0.8
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['ptWater'] = water()
M['ptWaterCut'] = water_cut()
M['ptFloor'] = creased(material('ptFloor', '#2f4a26', 0.9, vary='#36522b', vary_scale=0.1 / S), 3.0)
M['ptRock'] = rock()
M['ptSand'] = material('ptSand', '#efe6cf', 0.9, vary='#e6dcc2', vary_scale=0.2 / S, bump=0.2, bump_scale=1.0 / S)
M['ptBed'] = bed()
M['ptCut'] = material('ptCut', '#6a5a48', 0.95)
M['ptLawn'] = material('ptLawn', '#6f8a3c', 0.95, vary='#7a9443', vary_scale=0.1 / S, bump=0.3, bump_scale=1.0 / S)
M['ptShore'] = creased(material('ptShore', '#6b6258', 0.9, vary='#625a51', vary_scale=0.3 / S, bump=0.5, bump_scale=1.0 / S), 1.5)
M['ptCrownA'] = material('ptCrownA', '#2f5a2a', 0.9, vary='#376431', vary_scale=0.15 / S)
M['ptCrownB'] = material('ptCrownB', '#43712f', 0.9, vary='#4c7b35', vary_scale=0.15 / S)
M['ptCrownC'] = material('ptCrownC', '#5b8838', 0.9, vary='#65923f', vary_scale=0.15 / S)
M['ptTrunk'] = material('ptTrunk', '#8a7a62', 0.9)
M['ptFrond'] = material('ptFrond', '#5e8a35', 0.85)
M['ptDry'] = material('ptDry', '#9a8a52', 0.9)
M['ptNut'] = material('ptNut', '#6b5a2a', 0.8)
M['ptFoam'] = material('ptFoam', '#eef4f3', 0.7)
M['ptHull'] = material('ptHull', '#f4f3ee', 0.4, coat=0.4)
M['ptStripe'] = material('ptStripe', '#24456e', 0.5)
M['ptDeck'] = material('ptDeck', '#b59a6e', 0.8)
M['ptSail'] = material('ptSail', '#f6f4ec', 0.8)
M['ptMast'] = material('ptMast', '#cfd2d4', 0.4, metallic=0.6)


# ------------------------------------------------------------------ the two Pitons, the bay between them, the land behind
PLUGS = ((-58.0, -2.0, 36.0, 1.0, 105.0, 5.0, 1.0),               # Petit Piton: middle, foot's reach, stretch east-west, height, summit's rounding, seed
         (58.0, 6.0, 50.0, 1.1, 122.0, 8.0, 2.0))                 # Gros Piton, broader and taller, its shoulder long to the south


def coast(X):
    """Where the shore of the bay runs, y at x."""
    return -14.0 + 0.01 * (X + 4.0) ** 2


def land(X, Y):
    """The bay's floor and the land rising behind it."""
    e = Y - coast(X)
    if e < 0.0:
        return max(BED, 0.07 * e - 0.0022 * e * e)                # the bay shelving gently, turquoise over the sand, then blue
    fall = sst(PL.reach - 2.0, PL.reach - 30.0, PL.r(X, Y))       # the land sinking low toward the rim, its forest running on to it
    return 1.0 * sst(0.0, 5.0, e) + (6.0 * sst(12.0, 90.0, e) + 1.5 * noise.noise((X / 18.0, Y / 18.0, 1.0)) * sst(8.0, 30.0, e)) * fall


def plug(X, Y, cx, cy, R, sx, Ht, round_, seed):
    """A Piton: a steep volcanic plug with a rounded summit, a few broad gullies of varied width and depth
    down its flanks, its foot running down under the sea."""
    dx, dy = (X - cx) / sx, Y - cy
    d = math.hypot(dx, dy)
    th = math.atan2(dy, dx)
    c, s = math.cos(th), math.sin(th)
    reach = R * (1.0 + 0.07 * noise.noise((2.0 * c, 2.0 * s, seed)))
    x = (math.sqrt(d * d + round_ * round_) - round_) / reach
    if x >= 1.0:
        return BED
    g = noise.noise((2.6 * c, 2.6 * s, d / 30.0 + seed))
    wide = 0.12 + 0.08 * (1.0 + noise.noise((1.3 * c, 1.3 * s, seed + 40.0)))
    deep = 4.5 + 2.2 * noise.noise((1.8 * c, 1.8 * s, seed + 41.0))
    relief = (1.8 * abs(g) - deep * math.exp(-(g / wide) ** 2)) * 4.0 * x * (1.0 - x)
    crag = 2.2 * noise.noise((X / 5.0, Y / 5.0, seed + 20.0)) * (1.0 - x) ** 2   # knobbly crags about the summit
    return (Ht - BED) * (1.0 - x) ** 1.15 + BED + relief + crag


def H(X, Y):
    return max([land(X, Y)] + [plug(X, Y, *p) for p in PLUGS])


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def peak_of(X, Y):
    """The height of the Piton under (X, Y); 0 off both."""
    top = 0.0
    for cx, cy, R, sx, Ht, round_, seed in PLUGS:
        if plug(X, Y, cx, cy, R, sx, Ht, round_, seed) >= land(X, Y):
            top = Ht
    return top


def bare(X, Y, Z, top):
    """True where the Piton's rock shows: its upper faces above a ragged line, forest climbing up its
    ribs, and here and there a cliff lower down."""
    if Z > 0.7 * top + 11.0 * noise.noise((X / 8.0, Y / 8.0, 3.0)):
        return True
    return Z > 14.0 and noise.noise((X / 11.0, Y / 11.0, Z / 11.0 + 7.0)) > 0.48


def bay(X, Y):
    """True on the beach and lawn between the Pitons."""
    return abs(X + 8.0) < 22.0 and Y - coast(X) < 26.0


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    Z = z / S
    if Z < -0.05:
        return 3
    top = peak_of(X, Y)
    if top > 0.0:
        if bare(X, Y, Z, top):
            return 1
        if Z < 1.2:
            return 6
        return 0
    if bay(X, Y):
        if Y - coast(X) < 10.0:
            return 2
        return 5
    if Z < 0.8:
        return 6
    return 0


def side(z, x, y):
    return 4


ground = ground_tile(lambda x, y: H(*plan_of(x, y)) * S,
                     [M['ptFloor'], M['ptRock'], M['ptSand'], M['ptBed'], M['ptCut'], M['ptLawn'], M['ptShore']],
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
    foot = [bm.verts.new(PL.p(Rm * math.cos(2 * math.pi * k / NS), Rm * math.sin(2 * math.pi * k / NS), BED - 0.6)) for k in range(NS)]
    for k in range(NS):
        bm.faces.new((edge[k], foot[k], foot[(k + 1) % NS], edge[(k + 1) % NS])).material_index = 1
    bm.faces.new(list(reversed(foot))).material_index = 1
    multi('sea', bm, [M['ptWater'], M['ptWaterCut']], smooth=False)


sea()


def local(x0, y0, a, u, v):
    """The point u ahead and v to the left of (x0, y0), facing a."""
    return x0 + u * math.cos(a) - v * math.sin(a), y0 + u * math.sin(a) + v * math.cos(a)


# ------------------------------------------------------------------ the rainforest: smooth crowns in three greens over both Pitons and the land
grid = {}
CROWNS = ([], [], [])


def crown(X, Y, r):
    """Put a crown at (X, Y) if the ground there is forest and there is room."""
    z = H(X, Y)
    top = peak_of(X, Y)
    if z < 0.8 or PL.r(X, Y) > PL.reach - 1.2 * r - 0.3 or bay(X, Y):
        return
    if top > 0.0 and bare(X, Y, z + 1.5, top):
        return
    gx, gy = int(X // 7.0), int(Y // 7.0)
    near = [grid.get((gx + i, gy + j), []) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    if any(math.sqrt((X - ox) ** 2 + (Y - oy) ** 2 + (z - oz) ** 2) < 0.72 * (r + orr) for cell in near for ox, oy, oz, orr in cell):
        return
    grid.setdefault((gx, gy), []).append((X, Y, z, r))
    CROWNS[rng.randint(0, 2)].append((PL.p(X, Y, z + 0.55 * r), r * S, 0.8))


for cx, cy, R, sx, *_ in PLUGS:                                   # over the Pitons, sampled round each so their steep flanks fill too
    for _ in range(90000):
        d, a = rng.uniform(0.0, R), rng.uniform(0.0, 2 * math.pi)
        crown(cx + sx * d * math.cos(a), cy + d * math.sin(a), rng.uniform(1.6, 2.6))
for _ in range(40000):                                            # over the land behind
    crown(rng.uniform(-130.0, 130.0), rng.uniform(-40.0, 130.0), rng.uniform(2.0, 3.0))
for k, mat in enumerate((M['ptCrownA'], M['ptCrownB'], M['ptCrownC'])):
    blob_cloud(f'forest{k}', mat, CROWNS[k], subdivisions=2)


# ------------------------------------------------------------------ coconut palms leaning over the beach, a few people on it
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
    tube(name + 'Trunk', M['ptTrunk'], [PL.p(*p) for p in pts], 0.22 * S)
    top = pts[-1]
    for k in range(13):
        a = 2 * math.pi * k / 13 + pr.uniform(-0.15, 0.15)
        frond(FRONDS, top, a, pr.uniform(3.4, 4.2), pr.uniform(0.25, 0.75), pr.uniform(0.75, 1.0))
    for _ in range(2):
        frond(DRY, top - Vector((0, 0, 0.3)), pr.uniform(0, 2 * math.pi), 2.8, -0.6, 0.3)
    for k in range(5):
        a = 2 * math.pi * k / 5
        NUTS.append((PL.p(top.x + 0.28 * math.cos(a), top.y + 0.28 * math.sin(a), top.z - 0.4), 0.17 * S, 1.0))


trees = []
for _ in range(2000):
    X = rng.uniform(-28.0, 12.0)
    Y = coast(X) + rng.uniform(8.0, 16.0)
    if len(trees) < 11 and all(math.hypot(X - tx, Y - ty) > 4.5 for tx, ty in trees):
        trees.append((X, Y))
        palm(f'palm{len(trees)}', X, Y, rng.uniform(9.0, 12.0), rng.uniform(1.5, 3.5), -math.pi / 2 + rng.uniform(-0.5, 0.5), 300 + len(trees))
finish('fronds', FRONDS, M['ptFrond'])
finish('dryFronds', DRY, M['ptDry'])
blob_cloud('nuts', M['ptNut'], NUTS, subdivisions=2)
visitors = []
for _ in range(400):
    X = rng.uniform(-26.0, 10.0)
    Y = coast(X) + rng.uniform(1.5, 7.0)
    if len(visitors) < 9 and all(math.hypot(X - vx, Y - vy) > 2.5 for vx, vy, _ in visitors):
        visitors.append((X, Y, H(X, Y)))
K.people(visitors, PL.people_scale(), seed=8)

# ------------------------------------------------------------------ the surf along the shore and round the Pitons' feet, in unbroken lines
foam = []
for _ in range(1400):
    X = rng.uniform(-128.0, 128.0)
    y = coast(X) + 4.0
    while H(X, y) > 0.0 and y > -130.0:
        y -= 0.2
    if PL.r(X, y) < PL.reach - 1.0 and y > -128.0 and noise.noise((X / 6.0, 0.5, 9.0)) > -0.2:
        foam.append((PL.p(X + rng.uniform(-0.2, 0.2), y + rng.uniform(-0.3, 0.1), 0.04), rng.uniform(0.6, 0.9) * S, 0.25))
for cx, cy, R, sx, _, _, seed in PLUGS:
    count = int(11.0 * R)
    for k in range(count):
        a = 2 * math.pi * k / count
        d = 0.5 * R
        while H(cx + sx * d * math.cos(a), cy + d * math.sin(a)) > 0.0 and d < 1.3 * R:
            d += 0.25
        x, y = cx + sx * d * math.cos(a), cy + d * math.sin(a)
        if PL.r(x, y) < PL.reach - 1.0 and land(x, y) < 0.0 and noise.noise((3.0 * math.cos(a), 3.0 * math.sin(a), seed + 9.0)) > -0.2:
            foam.append((PL.p(x, y, 0.04), rng.uniform(0.6, 0.9) * S, 0.25))
blob_cloud('foam', M['ptFoam'], foam, subdivisions=2)

# ------------------------------------------------------------------ the yacht at anchor in the bay, sails up
YX, YY, YA = -4.0, -44.0, 0.15
K.solid('hull', [local(YX, YY, YA, u, v) for u, v in ((-6.0, -1.6), (2.5, -1.9), (5.0, -1.2), (6.5, 0.0), (5.0, 1.2), (2.5, 1.9), (-6.0, 1.6))], -0.5, 1.0)
K.solid('stripe', [local(YX, YY, YA, u, v) for u, v in ((-6.05, -1.62), (2.5, -1.92), (5.02, -1.22), (6.55, 0.0), (5.02, 1.22), (2.5, 1.92), (-6.05, 1.62))], 0.45, 0.6)
K.turned_box('deck', *local(YX, YY, YA, -0.8, 0.0), 6.5, 2.4, 1.0, 1.05, YA)
K.turned_box('hull', *local(YX, YY, YA, -1.0, 0.0), 3.4, 2.0, 1.05, 1.8, YA)
mx, my = local(YX, YY, YA, 1.0, 0.0)
tube('mast', M['ptMast'], [PL.p(mx, my, 1.0), PL.p(mx, my, 15.5)], 0.12 * S)
ex, ey = local(YX, YY, YA, -5.2, 0.0)
tube('boom', M['ptMast'], [PL.p(mx, my, 2.6), PL.p(ex, ey, 2.6)], 0.08 * S)
bx, by = local(YX, YY, YA, 6.3, 0.0)
cx_, cy_ = local(YX, YY, YA, 1.6, 0.9)
sails = bmesh.new()
for tri in (((mx, my, 2.7), (mx, my, 15.2), (ex, ey, 2.7)), ((bx, by, 1.2), (mx, my, 14.0), (cx_, cy_, 1.9))):   # the mainsail on its boom, the jib from the bow
    sails.faces.new([sails.verts.new(PL.p(*q)) for q in tri])
finish('sails', sails, M['ptSail'])
tube('forestay', M['ptMast'], [PL.p(bx, by, 1.2), PL.p(mx, my, 14.0)], 0.03 * S)

K.build({'hull': M['ptHull'], 'stripe': M['ptStripe'], 'deck': M['ptDeck']})

# turned a little, as the toon is
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [ground] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('pitons')
