# The Pitons in the high-quality look (hq.py, parts.py), laid out in metres, after the toon: Saint Lucia's
# two volcanic plugs drawn as a miniature, cut short, rising out of a clear Caribbean sea. Gros Piton on
# the right broad and massive, its rounded summit dome lumpy with a second knob, a long shoulder running
# south and down into the sea; Petit Piton on the left slimmer and steeper, its narrower top knob leaning
# toward the bay, sheer faces on its seaward side. Both are cut by deep wandering gullies between strong
# spurs and broken by bands of cliff, so their outlines are rough; rainforest covers them in crowns of
# varied size, darker down the gullies, paler on the spurs, tall trees standing out of the canopy, with
# dark rock showing on the cliffs. Their summits are bare dark grey-brown volcanic rock patched with
# clinging scrub, the forest climbing into it along a ragged line. Between them the bay of Jalousie: a
# broad crescent of white sand with coconut palms leaning over it and visitors on it, a lawn behind and
# the forested land rising to the back, sinking low toward the rim; turquoise shallows over the sand
# deepening to blue, surf along the shore and round the Pitons' feet, and a white sailing yacht at
# anchor in the bay. The sea is cut clean at the tile's edge, its surface level to the rim over a matte
# section of water.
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
    """The Pitons' bare rock: dark grey-brown volcanic rock, streaked down its fall line, in soft paler and
    darker patches, scrub clinging to it in green patches, darker in its clefts."""
    mat = material('ptRock', '#51493f', 0.9, bump=0.6, bump_scale=0.8 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = n.new('ShaderNodeTexCoord').outputs['Object']
    col = n.new('ShaderNodeRGB')
    col.outputs[0].default_value = lin('#51493f')
    out = col.outputs[0]
    for scale, seed, a, b, hexcol in (((1.0 / (1.6 * S), 1.0 / (1.6 * S), 1.0 / (14.0 * S)), 0.0, 0.42, 0.62, '#3d3731'),
                                      ((1.0 / (12.0 * S),) * 3, 4.0, 0.5, 0.64, '#62594e'),
                                      ((1.0 / (6.0 * S),) * 3, 8.0, 0.52, 0.62, '#4a6331')):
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
        span.inputs['To Max'].default_value = 0.9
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
M['ptCrownDark'] = material('ptCrownDark', '#244522', 0.9, vary='#2b4f28', vary_scale=0.15 / S)
M['ptCrownA'] = material('ptCrownA', '#2f5a2a', 0.9, vary='#376431', vary_scale=0.15 / S)
M['ptCrownB'] = material('ptCrownB', '#43712f', 0.9, vary='#4c7b35', vary_scale=0.15 / S)
M['ptCrownC'] = material('ptCrownC', '#5b8838', 0.9, vary='#65923f', vary_scale=0.15 / S)
M['ptCrownTall'] = material('ptCrownTall', '#557f34', 0.9, vary='#5e893a', vary_scale=0.15 / S)
M['ptScrub'] = material('ptScrub', '#3f5a2c', 0.9, vary='#486433', vary_scale=0.15 / S)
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
GX, GY, GTOP = 60.0, -25.0, 108.0                                 # Gros Piton's middle and summit
PX, PY, PTOP = -72.0, -46.0, 100.0                                # Petit Piton's


def coast(X):
    """Where the shore of the bay runs, y at x."""
    return -50.0 + 0.012 * (X + 17.0) ** 2


def land(X, Y):
    """The bay's floor and the land rising behind it, sinking low toward the rim."""
    e = Y - coast(X)
    if e < 0.0:
        return max(BED, 0.07 * e - 0.0022 * e * e)                # the bay shelving gently, turquoise over the sand, then blue
    fall = sst(PL.reach - 2.0, PL.reach - 30.0, PL.r(X, Y))
    return 1.0 * sst(0.0, 5.0, e) + (6.0 * sst(12.0, 90.0, e) + 1.5 * noise.noise((X / 18.0, Y / 18.0, 1.0)) * sst(8.0, 30.0, e)) * fall


def smax(a, b, k):
    """The higher of a and b, blended smoothly where they meet, the blend fading out down at the sea bed."""
    k *= sst(BED + 0.5, BED + 8.0, min(a, b))
    return 0.5 * (a + b + math.sqrt((a - b) ** 2 + k * k))


def mass(X, Y, cx, cy, R, Ht, p, q, steep, seed):
    """One mass of a Piton: rounded at its top (p), flaring at its foot (q), its reach wavering round it,
    drawn in on its seaward side by steep."""
    dx, dy = X - cx, Y - cy
    th = math.atan2(dy, dx)
    c, s = math.cos(th), math.sin(th)
    reach = R * (1.0 + 0.09 * noise.noise((2.0 * c, 2.0 * s, seed))) * (1.0 - steep * sst(0.3, 0.95, -s))
    x = math.hypot(dx, dy) / reach
    if x >= 1.0:
        return BED
    return BED + (Ht - BED) * (1.0 - x ** p) ** q


def shoulder(X, Y, x0, y0, h0, x1, y1, h1, hw):
    """A shoulder: a ridge falling from (x0, y0, h0) to (x1, y1, h1), rounded in section, its end
    rounding down under the sea."""
    vx, vy = x1 - x0, y1 - y0
    t = max(0.0, min(1.0, ((X - x0) * vx + (Y - y0) * vy) / (vx * vx + vy * vy)))
    dist = math.hypot(X - x0 - t * vx, Y - y0 - t * vy) / (hw * (1.0 + 0.12 * noise.noise((X / 15.0, Y / 15.0, 30.0))))
    if dist >= 1.0:
        return BED
    return BED + (h0 + (h1 - h0) * t - BED) * (1.0 - dist * dist) ** 1.3


def folds(X, Y, cx, cy, seed):
    """How far down a gully's middle (1) and how high on a spur (1) (X, Y) lies on a Piton, the gullies
    running down its flanks from (cx, cy) and wandering as they fall."""
    dx, dy = X - cx, Y - cy
    d = math.hypot(dx, dy)
    th = math.atan2(dy, dx)
    c, s = math.cos(th), math.sin(th)
    g = noise.noise((2.4 * c, 2.4 * s, d / 28.0 + seed))
    wide = 0.1 + 0.08 * (1.0 + noise.noise((1.3 * c, 1.3 * s, seed + 40.0)))
    return math.exp(-(g / wide) ** 2), min(1.0, abs(g) / 0.6)


def carve(X, Y, h, cx, cy, top, bands, sheer, seed):
    """Cut a Piton's flanks: broken bands of cliff at the given heights (sheer on its seaward side), deep
    gullies between strong spurs, finer rills between them, all fading out at its summit and its foot."""
    dx, dy = X - cx, Y - cy
    d = math.hypot(dx, dy)
    th = math.atan2(dy, dx)
    c, s = math.cos(th), math.sin(th)
    mask = max(sst(-0.3, 0.1, noise.noise((X / 22.0, Y / 22.0, seed + 60.0))), sheer * sst(0.3, 0.8, -s))
    for b in bands:
        t = (h - b + 6.0) / 12.0
        if 0.0 < t < 1.0:
            h += mask * 12.0 * (t ** 4 / (t ** 4 + (1.0 - t) ** 4) - t)
    gully, spur = folds(X, Y, cx, cy, seed)
    deep = 8.0 + 4.0 * noise.noise((1.8 * c, 1.8 * s, seed + 41.0))
    rill = math.exp(-(noise.noise((5.5 * c, 5.5 * s, d / 16.0 + seed + 5.0)) / 0.07) ** 2)
    weight = sst(BED + 4.0, 20.0, h) * sst(top + 4.0, top - 26.0, h)
    return h + (3.5 * spur - deep * gully - 3.0 * rill) * weight


def gros(X, Y):
    """Gros Piton: a broad body, its summit dome lumpy with a second knob, its long shoulder running south."""
    h = smax(mass(X, Y, 64.0, -28.0, 55.0, 88.0, 1.6, 1.5, 0.0, 2.0), mass(X, Y, 58.0, -24.0, 42.0, 108.0, 2.4, 1.2, 0.0, 3.0), 6.0)
    h = smax(h, mass(X, Y, 68.0, -19.0, 17.0, 104.0, 2.2, 1.2, 0.0, 4.0), 4.0)
    h = smax(h, shoulder(X, Y, 80.0, -30.0, 72.0, 98.0, -38.0, 16.0, 16.0), 6.0)
    return carve(X, Y, h, GX, GY, GTOP, (34.0, 60.0), 0.0, 2.0)


def petit(X, Y):
    """Petit Piton: a slimmer body, its narrower top knob leaning toward the bay, sheer on its seaward side."""
    h = smax(mass(X, Y, -74.0, -48.0, 32.0, 80.0, 1.5, 1.3, 0.25, 1.0), mass(X, Y, -69.0, -45.0, 22.0, 100.0, 2.5, 1.15, 0.2, 5.0), 5.0)
    return carve(X, Y, h, PX, PY, PTOP, (30.0, 55.0, 80.0), 1.0, 7.0)


def H(X, Y):
    return max(land(X, Y), gros(X, Y), petit(X, Y))


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def site(X, Y):
    """Which Piton (X, Y) lies on, as its summit's height (0 off both), and how far down a gully and how
    high on a spur it lies there."""
    g, p, l = gros(X, Y), petit(X, Y), land(X, Y)
    if g >= p and g >= l:
        return (GTOP, *folds(X, Y, GX, GY, 2.0))
    if p >= l:
        return (PTOP, *folds(X, Y, PX, PY, 7.0))
    return 0.0, 0.0, 0.0


def bare(X, Y, Z, top):
    """True where a Piton's dark rock shows: its summit above a ragged line, the forest climbing into it."""
    return Z > 0.74 * top + 12.0 * noise.noise((X / 9.0, Y / 9.0, 3.0)) + 5.0 * noise.noise((X / 3.5, Y / 3.5, 13.0))


def bay(X, Y):
    """True on the beach and lawn between the Pitons."""
    return abs(X + 17.0) < 27.0 and Y - coast(X) < 30.0


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    Z = z / S
    if Z < -0.05:
        return 3
    top, _, _ = site(X, Y)
    if top > 0.0:
        if bare(X, Y, Z, top) or nz < 0.15:                       # the summit, and the faces of the cliffs
            return 1
        if Z < 1.2:
            return 6
        return 0
    if bay(X, Y):
        if Y - coast(X) < 12.0:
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


# ------------------------------------------------------------------ the rainforest: crowns of varied size, dark in the gullies, pale on the spurs, tall trees standing out
grid = {}
CROWNS = {M['ptCrownDark']: [], M['ptCrownA']: [], M['ptCrownB']: [], M['ptCrownC']: [], M['ptCrownTall']: [], M['ptScrub']: []}


def crown(X, Y, r, tall):
    """Put a crown at (X, Y) if the ground there is forest and there is room; its green from where it
    stands, a tall tree's raised above the canopy."""
    z = H(X, Y)
    top, gully, spur = site(X, Y)
    if z < 0.8 or PL.r(X, Y) > PL.reach - 1.2 * r - 0.3 or bay(X, Y):
        return
    if top > 0.0 and bare(X, Y, z + 1.5, top):
        return
    gx, gy = int(X // 7.0), int(Y // 7.0)
    near = [grid.get((gx + i, gy + j), []) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    if any(math.sqrt((X - ox) ** 2 + (Y - oy) ** 2 + (z - oz) ** 2) < 0.72 * (r + orr) for cell in near for ox, oy, oz, orr in cell):
        return
    if math.hypot(H(X + 0.6, Y) - H(X - 0.6, Y), H(X, Y + 0.6) - H(X, Y - 0.6)) > 7.8:   # too sheer for trees: the cliffs' rock shows
        return
    grid.setdefault((gx, gy), []).append((X, Y, z, r))
    mat = rng.choice((M['ptCrownA'], M['ptCrownB'], M['ptCrownB'], M['ptCrownC']))
    lift = 0.55 * r
    if gully > 0.45:
        mat = M['ptCrownDark']
    elif spur > 0.75:
        mat = M['ptCrownC']
    if tall:
        mat, lift = M['ptCrownTall'], r + 2.5
    CROWNS[mat].append((PL.p(X, Y, z + lift), r * S, rng.uniform(0.65, 0.9)))


for cx, cy, R in ((GX, GY, 62.0), (PX, PY, 36.0)):               # over the Pitons, sampled round each so their steep flanks fill too
    for _ in range(110000):
        d, a = R * rng.random() ** 0.7, rng.uniform(0.0, 2 * math.pi)
        tall = rng.random() < 0.03
        r = 1.3 + 1.9 * rng.random() ** 1.5
        if tall:
            r = rng.uniform(3.4, 4.4)
        crown(cx + d * math.cos(a), cy + d * math.sin(a), r, tall)
for _ in range(45000):                                            # over the land behind
    crown(rng.uniform(-130.0, 130.0), rng.uniform(-60.0, 130.0), 1.6 + 1.6 * rng.random() ** 1.5, rng.random() < 0.02)
for _ in range(30000):                                            # scrub clinging to the summits' rock in patches
    for cx, cy, R, top in ((GX - 2.0, GY + 1.0, 30.0, GTOP), (PX + 3.0, PY + 1.0, 15.0, PTOP)):
        X, Y = cx + rng.uniform(-R, R), cy + rng.uniform(-R, R)
        z = H(X, Y)
        if bare(X, Y, z, top) and noise.noise((X / 6.0, Y / 6.0, 77.0)) > 0.3 and len(CROWNS[M['ptScrub']]) < 260:
            CROWNS[M['ptScrub']].append((PL.p(X, Y, z + 0.3), rng.uniform(0.8, 1.4) * S, 0.6))
for k, (mat, blobs) in enumerate(CROWNS.items()):
    blob_cloud(f'forest{k}', mat, blobs, subdivisions=2)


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
for _ in range(3000):
    X = rng.uniform(-40.0, 6.0)
    Y = coast(X) + rng.uniform(10.0, 20.0)
    if len(trees) < 15 and all(math.hypot(X - tx, Y - ty) > 4.5 for tx, ty in trees):
        trees.append((X, Y))
        palm(f'palm{len(trees)}', X, Y, rng.uniform(9.0, 12.0), rng.uniform(1.5, 3.5), -math.pi / 2 + rng.uniform(-0.5, 0.5), 300 + len(trees))
finish('fronds', FRONDS, M['ptFrond'])
finish('dryFronds', DRY, M['ptDry'])
blob_cloud('nuts', M['ptNut'], NUTS, subdivisions=2)
visitors = []
for _ in range(600):
    X = rng.uniform(-38.0, 4.0)
    Y = coast(X) + rng.uniform(1.5, 9.0)
    if len(visitors) < 13 and all(math.hypot(X - vx, Y - vy) > 2.5 for vx, vy, _ in visitors):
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
for cx, cy, R, seed in ((GX, GY, 70.0, 2.0), (PX, PY, 40.0, 7.0)):
    count = int(11.0 * R)
    for k in range(count):
        a = 2 * math.pi * k / count
        d = 0.3 * R
        while H(cx + d * math.cos(a), cy + d * math.sin(a)) > 0.0 and d < 1.4 * R:
            d += 0.25
        x, y = cx + d * math.cos(a), cy + d * math.sin(a)
        if PL.r(x, y) < PL.reach - 1.0 and land(x, y) < 0.0 and noise.noise((3.0 * math.cos(a), 3.0 * math.sin(a), seed + 9.0)) > -0.2:
            foam.append((PL.p(x, y, 0.04), rng.uniform(0.6, 0.9) * S, 0.25))
blob_cloud('foam', M['ptFoam'], foam, subdivisions=2)

# ------------------------------------------------------------------ the yacht at anchor in the bay, sails up
YX, YY, YA = -17.0, -74.0, 0.15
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
