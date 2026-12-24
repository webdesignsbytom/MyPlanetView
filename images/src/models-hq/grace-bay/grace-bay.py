# Grace Bay in the high-quality look (hq.py, parts.py), laid out in metres, after the toon: the long
# white beach of Providenciales curving across the tile, the sea in front of it crystal clear, pale
# turquoise over rippled sand with the sunlight's net playing on the bottom, deepening to a stronger
# blue; farther out the barrier reef, its coral dark under the water, the surf breaking along its crest
# in a soft rolling lip of white with lacy sheets of broken foam torn with holes spreading behind it,
# parted here and there by gaps in the reef, the deep blue beyond; a thin lace of foam where the water
# laps the sand. On the beach neat rows of umbrellas over pairs of white loungers in front of each resort,
# yellow, white and blue, visitors walking the sand and wading, kayaks and paddleboards drawn up at the
# water's edge and a paddleboarder out in the shallows, and a sailing catamaran in the bay. Behind the
# beach a low dune of sea grape in two greens, two wooden boardwalks over it, one to a thatched beach bar
# on its deck. Set back among coconut palms three low-rise Caribbean resorts in cream and pale sand,
# hipped roofs or a flat roof with a parapet, shuttered doors in pale blue or sea green on balconies with
# white rails; pools with loungers on their decks between them. The sea is cut clean at the tile's edge,
# its surface level to the rim over a matte section of water.
# Run: blender -b --factory-startup -P grace-bay.py -- grace-bay-1024.png 1024 grace-bay.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
PL = Plan(0.028, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(3907)
R_EDGE = 1.495                                                    # the water's section at the tile's edge (units)
BED = -2.7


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
    shallow.inputs['From Min'].default_value, shallow.inputs['From Max'].default_value = G - 1.4 * S, G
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
def foam():
    """Whitewater: bright white where it heaps up, its thin films and edges a little blue-grey with the water under them."""
    mat = material('gbFoam', '#f4f8f7', 0.6, bump=0.35, bump_scale=1.2 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + 0.04 * S
    span.inputs['From Max'].default_value = G + 0.2 * S
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#c3dcdc')
    ramp.color_ramp.elements[1].color = lin('#f6faf9')
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['gbFoam'] = foam()
M['gbLap'] = material('gbLap', '#f4f8f7', 0.6)
M['gbSeaGrape'] = material('gbSeaGrape', '#6f8a35', 0.8, vary='#7c963d', vary_scale=0.3 / S)
M['gbScrub'] = material('gbScrub', '#8d9a55', 0.9, vary='#97a35d', vary_scale=0.3 / S)
M['gbTrunk'] = material('gbTrunk', '#8a7a62', 0.9)
M['gbFrond'] = material('gbFrond', '#5e8a35', 0.85)
M['gbDry'] = material('gbDry', '#9a8a52', 0.9)
M['gbNut'] = material('gbNut', '#6b5a2a', 0.8)
M['gbCream'] = material('gbCream', '#f2e6c9', 0.8)
M['gbSandWall'] = material('gbSandWall', '#e8d3ad', 0.8)
M['gbRoof'] = material('gbRoof', '#7f969b', 0.75)
M['gbFlatRoof'] = material('gbFlatRoof', '#d6cbb4', 0.85)
M['gbGlass'] = material('gbGlass', '#3c5664', 0.15, coat=0.6)
M['gbRail'] = material('gbRail', '#fbfaf6', 0.6)
M['gbShutBlue'] = material('gbShutBlue', '#9ccbe0', 0.7)
M['gbShutGreen'] = material('gbShutGreen', '#7fc0ab', 0.7)
M['gbPool'] = material('gbPool', '#59c3cf', 0.1, coat=0.6)
M['gbDeck'] = material('gbDeck', '#a3805a', 0.8)
M['gbThatch'] = material('gbThatch', '#b99d66', 0.95, vary='#a98e5a', vary_scale=0.5 / S, bump=0.4, bump_scale=3.0 / S)
M['gbCanvasW'] = material('gbCanvasW', '#f6f4ee', 0.8)
M['gbCanvasB'] = material('gbCanvasB', '#2f6cb0', 0.8)
M['gbCanvasY'] = material('gbCanvasY', '#f0c23a', 0.8)
M['gbPole'] = material('gbPole', '#cfc6b2', 0.6)
M['gbLounger'] = material('gbLounger', '#f2f1ec', 0.6)
M['gbKayakY'] = material('gbKayakY', '#f2c230', 0.35, coat=0.4)
M['gbKayakB'] = material('gbKayakB', '#1f86b8', 0.35, coat=0.4)
M['gbBoardB'] = material('gbBoardB', '#7ec4e0', 0.35, coat=0.4)
M['gbHull'] = material('gbHull', '#f4f3ee', 0.4, coat=0.4)
M['gbNet'] = material('gbNet', '#3b4248', 0.8)
M['gbSail'] = material('gbSail', '#f6f4ec', 0.8)
M['gbMast'] = material('gbMast', '#cfd2d4', 0.4, metallic=0.6)


# ------------------------------------------------------------------ the beach curving across the tile, the sea and its reef in front, the dune behind
def shore(X):
    """Where the water's edge runs, y at x."""
    return -6.0 + 0.006 * X * X + 0.9 * noise.noise((X / 18.0, 0.5, 1.0))


def facing(X):
    """The way the shore runs at x, as an angle (the resorts and the rows on the beach follow it)."""
    return math.atan(0.012 * X)


def reef(X):
    """Where the reef's crest runs, y at x."""
    return shore(X) - 21.0 + 2.2 * noise.noise((X / 22.0, 0.5, 2.0))


def H(X, Y):
    e = Y - shore(X)
    if e < 0.0:
        sand = max(BED + 0.4, 0.06 * e - 0.0006 * e * e)
        g = math.exp(-((Y - reef(X)) / 2.6) ** 2) * sst(PL.reach - 3.0, PL.reach - 12.0, PL.r(X, Y))   # the reef sinking away before the rim
        crest = -0.3 + 0.3 * noise.noise((X / 3.0, Y / 3.0, 3.0))  # the reef's crest, just under the water
        return sand + (crest - sand) * g
    fall = sst(PL.reach - 2.0, PL.reach - 14.0, PL.r(X, Y))       # the dune sinking low toward the rim
    dune = 1.8 * math.exp(-((e - 18.0) / 3.5) ** 2) * (1.0 + 0.3 * noise.noise((X / 7.0, 0.5, 5.0))) * fall
    land = 1.1 * sst(0.0, 20.0, e) + dune + 0.12 * noise.noise((X / 5.0, Y / 5.0, 6.0)) * sst(2.0, 6.0, e)
    return land * (1.0 - sst(PL.reach - 4.0, PL.reach - 0.5, PL.r(X, Y)))      # the beach eased to the turf's top before the rim


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    Z = z / S
    e = Y - shore(X)
    if Z < -0.05:
        if abs(Y - reef(X)) < 4.5:
            return 3
        return 0
    if e < 2.0:
        return 2
    if e < 13.5:
        return 1
    if e < 23.0:
        return 4
    return 5


ground = ground_tile(lambda x, y: H(*plan_of(x, y)) * S,
                     [M['gbBed'], M['gbSand'], M['gbWet'], M['gbReef'], M['gbDune'], M['gbLawn'], M['gbWaterCut']],
                     pick, rings=330, segs=1050, side_as={0: 6, 3: 6})     # under the sea the edge wears the water's section, the beach and the dune their own
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def sea():
    """The sea: its surface level right to the tile's edge, and there its section down to the bottom, a
    crisp square corner between the two."""
    NS = 720
    Rm = R_EDGE / S
    # where the beach or the dune meets the edge the sea's rim dips under the ground (brought down to the turf's top there),
    # so no sliver of water shows past it at the rim
    land = [plan_of(R_EDGE * math.cos(2 * math.pi * k / NS), R_EDGE * math.sin(2 * math.pi * k / NS)) for k in range(NS)]
    land = [Y >= shore(X) for X, Y in land]
    bm = bmesh.new()
    rings = [[bm.verts.new(PL.p(rr * math.cos(2 * math.pi * k / NS), rr * math.sin(2 * math.pi * k / NS), 0.0)) for k in range(NS)]
             for rr in (Rm * 0.25, Rm * 0.5, Rm * 0.75, Rm - 0.07 / S)]
    rings.append([bm.verts.new(PL.p(Rm * math.cos(2 * math.pi * k / NS), Rm * math.sin(2 * math.pi * k / NS), -0.012 / S if land[k] else 0.0)) for k in range(NS)])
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


def rect(f, u0, v0, u1, v1):
    """The rectangle u0..u1 along a frame and v0..v1 back from it, in plan; f is (x, y, angle)."""
    return [local(*f, u, v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]


def limb(bm, p0, p1, r0, r1, segs):
    """A tapered round limb from p0 to p1, in metres."""
    a, b = PL.p(*p0), PL.p(*p1)
    d = b - a
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r0 * S, radius2=r1 * S, depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ rot)


SHAPES = {}


def part(mat):
    return SHAPES.setdefault(mat, bmesh.new())


ROOFS = {}


def hipped(mat, f, u0, v0, u1, v1, z, rise):
    """A hipped roof over the rectangle, its eaves at z, its ridge `rise` above along the long way."""
    bm = ROOFS.setdefault(mat, bmesh.new())
    c = [bm.verts.new(PL.p(*local(*f, u, v), z)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    half = (v1 - v0) / 2
    r = [bm.verts.new(PL.p(*local(*f, u, v0 + half), z + rise)) for u in (u0 + half, u1 - half)]
    bm.faces.new((c[0], c[1], r[1], r[0]))
    bm.faces.new((c[1], c[2], r[1]))
    bm.faces.new((c[2], c[3], r[0], r[1]))
    bm.faces.new((c[3], c[0], r[0]))
    bm.faces.new((c[3], c[2], c[1], c[0]))


def sheet(name, mat, line, d0, d1, base, height, cover):
    """A sheet lying along `line` (y at x), d metres across it: `cover` above 0 where it lies, torn into
    holes where it isn't; at `base` plus `height`, the height thinning to nothing at every edge so the
    edges are soft."""
    xs = [-56.0 + 0.25 * i for i in range(449)]
    ds = [d0 + 0.2 * j for j in range(round((d1 - d0) / 0.2) + 1)]
    cov = {(i, j): cover(X, d) for i, X in enumerate(xs) for j, d in enumerate(ds)}
    bm = bmesh.new()
    verts = {}

    def vert(q):
        if q not in verts:
            X, d = xs[q[0]], ds[q[1]]
            verts[q] = bm.verts.new(PL.p(X, line(X) + d, base(X, d) + height(X, d) * sst(0.0, 0.35, cov[q])))
        return verts[q]
    for i in range(len(xs) - 1):
        for j in range(len(ds) - 1):
            quad = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            if sum(cov[q] for q in quad) > 0.0:
                bm.faces.new([vert(q) for q in quad])
    finish(name, bm, mat, smooth_all=True)


# ------------------------------------------------------------------ the surf on the reef: a soft rolling lip where the wave breaks, lacy broken foam spreading behind; the lap of foam on the sand
def break_line(X):
    return reef(X) - 1.2 + 1.4 * noise.noise((X / 8.0, 0.5, 27.0))


def breaking(X):
    """How far the wave has broken along the reef here: 1 where its lip rolls over, 0 where only its foam is left."""
    return sst(-0.25, 0.15, noise.noise((X / 7.0, 0.5, 26.0)))


def foam_height(X, d):
    w = 0.45 + 0.5 * sst(-0.1, 0.1, d)                            # the lip's seaward face steeper than its back
    lip = (0.35 + 0.15 * noise.noise((X / 3.0, 0.5, 21.0))) * breaking(X) * math.exp(-(d / w) ** 2)
    heap = 0.16 * math.exp(-d / 3.0) * (1.0 + 0.5 * noise.noise((X / 1.8, d / 1.8, 22.0))) * sst(-0.3, 0.8, d)
    return lip + heap


def foam_cover(X, d):
    lace = 0.3 - 0.07 * d + 1.4 * noise.noise((X / 3.5, d / 1.0, 23.0)) + 0.5 * noise.noise((X / 1.2, d / 0.5, 24.0)) \
        + 0.8 * breaking(X) * math.exp(-(d / 0.8) ** 2)              # torn into holes and streaks, whole along the lip
    front = 3.0 * (d + 0.7 - 1.0 * (1.0 - breaking(X)) + 0.8 * noise.noise((X / 3.0, 0.5, 25.0)))   # none seaward of the lip
    gaps = 3.0 * (noise.noise((X / 10.0, 0.5, 8.0)) + 0.35) + 1.5 * noise.noise((X / 2.0, d / 1.5, 28.0))   # broken where the reef has gaps, raggedly
    rim = (PL.reach - 9.0 - PL.r(X, break_line(X) + d)) / 1.5         # none where the reef sinks before the rim
    return min(lace, front, gaps, rim)


def lap_height(X, d):
    return 0.06 * math.exp(-((d + 0.35) / 0.45) ** 2)


def lap_cover(X, d):
    band = 0.55 - abs(d + 0.4) / 0.55 + 0.35 * noise.noise((X / 4.0, 0.5, 10.0))
    rim = (PL.reach - 2.0 - PL.r(X, shore(X) + d)) / 1.0
    return min(band, rim)


def on_water(X, d):
    return 0.03


sheet('surf', M['gbFoam'], break_line, -1.4, 9.6, on_water, foam_height, foam_cover)
sheet('lap', M['gbLap'], shore, -1.6, 0.4, on_water, lap_height, lap_cover)


# ------------------------------------------------------------------ the resorts, set back among the palms; their pools between them
RESORTS = []
for cx, w, floors, wall, shutter, extra in ((-29.0, 14.0, 3, 'cream', 'shutGreen', 0), (0.0, 16.0, 2, 'sandWall', 'shutBlue', 1),
                                            (29.0, 14.0, 3, 'cream', 'shutGreen', 0)):
    f = (cx, shore(cx) + 25.5, facing(cx))
    RESORTS.append((f, w))
    D = 9.0
    z0 = min(H(*p) for p in rect(f, -w / 2, 0.0, w / 2, D)) - 0.3
    base = z0 + 0.7                                               # the ground floor's level
    top = base + 3.1 * floors
    K.solid(wall, rect(f, -w / 2, 0.0, w / 2, D), z0, top)
    bays = round(w / 3.5)
    bw = w / bays
    tw = 1.5 * bw                                                 # the half-width of the middle three bays
    for fl in range(floors + extra):
        fz = base + 3.1 * fl
        for k in range(bays):
            uc = -w / 2 + bw * (k + 0.5)
            if fl >= floors and abs(uc) > bw:                     # the top floor over the middle bays only
                continue
            K.solid('glass', rect(f, uc - 0.25 * bw, -0.08, uc + 0.25 * bw, 0.05), fz + 0.15, fz + 2.35)   # the glass doors
            for s in (-1.0, 1.0):                                 # their shutters folded back either side
                K.solid(shutter, rect(f, uc + s * 0.26 * bw - 0.06 * bw, -0.14, uc + s * 0.26 * bw + 0.06 * bw, 0.0), fz + 0.15, fz + 2.35)
            half = bw / 2 - 0.1
            if fl == 0:                                           # the terrace before each ground-floor suite
                K.solid('paving', rect(f, uc - half, -2.2, uc + half, 0.0), z0, base + 0.05)
                continue
            K.solid('rail', rect(f, uc - half, -1.5, uc + half, 0.0), fz - 0.1, fz + 0.12)   # the balcony
            for u0, v0, u1, v1 in ((uc - half, -1.5, uc + half, -1.42), (uc - half, -1.5, uc - half + 0.08, 0.0), (uc + half - 0.08, -1.5, uc + half, 0.0)):
                K.solid('rail', rect(f, u0, v0, u1, v1), fz + 0.95, fz + 1.05)   # its white handrails
            posts = round(2 * half / 0.45)
            for p in range(posts + 1):                            # and their uprights
                u = uc - half + 0.04 + (2 * half - 0.08) * p / posts
                K.solid('rail', rect(f, u - 0.025, -1.5, u + 0.025, -1.44), fz + 0.12, fz + 0.95)
    if extra:                                                     # a flat roof behind a parapet, the middle a storey higher under a hipped roof
        K.solid('flatRoof', rect(f, -w / 2, 0.0, w / 2, D), top, top + 0.2)
        for u0, v0, u1, v1 in ((-w / 2, 0.0, w / 2, 0.3), (-w / 2, D - 0.3, w / 2, D), (-w / 2, 0.0, -w / 2 + 0.3, D), (w / 2 - 0.3, 0.0, w / 2, D)):
            K.solid(wall, rect(f, u0, v0, u1, v1), top, top + 0.9)
            K.solid('rail', rect(f, u0 - 0.05, v0 - 0.05, u1 + 0.05, v1 + 0.05), top + 0.9, top + 1.0)
        K.solid(wall, rect(f, -tw, 0.0, tw, D), top, top + 3.1)
        K.solid('rail', rect(f, -tw - 0.6, -0.6, tw + 0.6, D + 0.6), top + 3.1, top + 3.3)
        hipped(M['gbRoof'], f, -tw - 0.6, -0.6, tw + 0.6, D + 0.6, top + 3.3, 2.2)
    else:
        K.solid('rail', rect(f, -w / 2 - 0.6, -0.6, w / 2 + 0.6, D + 0.6), top, top + 0.22)   # the eaves' white fascia
        hipped(M['gbRoof'], f, -w / 2 - 0.6, -0.6, w / 2 + 0.6, D + 0.6, top + 0.22, 2.6)


def lounger(f, u, v, s, z):
    """A white lounger at (u, v) in frame f on ground at z, lying along v, its back raised toward s (+1 or -1)."""
    K.solid('lounger', rect(f, u - 0.32, v - 0.8, u + 0.32, v + 0.8), z + 0.15, z + 0.35)
    K.solid('lounger', rect(f, u - 0.32, v + s * 0.55, u + 0.32, v + s * 0.85), z + 0.35, z + 0.8)


POOLS = []
for px in (-14.5, 14.5):                                          # a pool in each gap between the resorts, loungers along its deck
    f = (px, shore(px) + 28.5, facing(px))
    dz = max(H(*p) for p in rect(f, -4.8, -4.2, 4.8, 4.2)) + 0.25
    POOLS.append((f, dz))
    K.solid('paving', rect(f, -4.8, -4.2, 4.8, 4.2), dz - 1.0, dz)
    rim = []
    for k in range(32):                                           # the pool's rounded oblong
        c, s = math.cos(2 * math.pi * k / 32), math.sin(2 * math.pi * k / 32)
        rim.append(local(*f, 3.6 * math.copysign(abs(c) ** 0.4, c), 1.9 * math.copysign(abs(s) ** 0.4, s)))
    K.solid('pool', rim, dz - 0.3, dz + 0.03)
    for u in (-3.3, -1.1, 1.1, 3.3):
        for s in (-1.0, 1.0):
            lounger(f, u, 3.15 * s, s, dz)


# ------------------------------------------------------------------ boardwalks over the dune, one to the beach bar on its deck
BAR = (14.5, shore(14.5) + 12.0, facing(14.5))
for f, v0, v1 in ((BAR, 2.6, 12.4), ((-14.5, shore(-14.5) + 11.0, facing(-14.5)), 0.0, 13.4)):
    for k in range(round((v1 - v0) / 0.5)):
        v = v0 + 0.5 * k
        z = H(*local(*f, 0.0, v + 0.23)) + 0.35
        K.solid('deck', rect(f, -0.9, v, 0.9, v + 0.46), z - 0.7, z)
deck = max(H(*p) for p in rect(BAR, -4.5, -3.2, 4.5, 2.6)) + 0.45
K.solid('deck', rect(BAR, -4.5, -3.2, 4.5, 2.6), deck - 1.2, deck)
K.solid('deck', rect(BAR, -2.4, -0.6, 2.4, -0.1), deck, deck + 1.1)   # the bar's counter
K.solid('rail', rect(BAR, -2.5, -0.7, 2.5, 0.0), deck + 1.1, deck + 1.18)
K.solid('deck', rect(BAR, -2.4, 1.0, 2.4, 1.4), deck, deck + 2.2)      # the shelves behind it
for u, v in ((-3.0, -1.9), (3.0, -1.9), (-3.0, 2.0), (3.0, 2.0)):
    K.solid('deck', rect(BAR, u - 0.12, v - 0.12, u + 0.12, v + 0.12), deck, deck + 2.7)
hipped(M['gbThatch'], BAR, -3.8, -2.7, 3.8, 2.8, deck + 2.6, 1.7)


# ------------------------------------------------------------------ the dune: sea grape and coconut palms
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


def frame_uv(f, X, Y):
    """(X, Y) in frame f's own u, v."""
    x, y = X - f[0], Y - f[1]
    return x * math.cos(f[2]) + y * math.sin(f[2]), -x * math.sin(f[2]) + y * math.cos(f[2])


def kept_clear(X, Y, margin):
    """On or close to a resort, a pool's deck, the bar or a boardwalk."""
    for f, w in RESORTS:
        u, v = frame_uv(f, X, Y)
        if abs(u) < w / 2 + margin and -3.0 - margin < v < 9.0 + margin:
            return True
    for f in [p for p, _ in POOLS] + [BAR]:
        u, v = frame_uv(f, X, Y)
        if abs(u) < 5.0 + margin and abs(v) < 4.5 + margin:
            return True
    for bx in (-14.5, 14.5):
        u, v = frame_uv((bx, shore(bx), facing(bx)), X, Y)
        if abs(u) < 1.4 + margin and 10.0 < v < 26.0:
            return True
    return False


def before_facade(X, Y):
    """In front of a resort's facade, where a palm would hide it."""
    for f, w in RESORTS:
        u, v = frame_uv(f, X, Y)
        if abs(u) < w / 2 + 0.5 and -16.0 < v < 0.0:
            return True
    return False


grape = []
for _ in range(9000):                                             # sea grape in rounded mounds along the dune, in its two greens
    X = rng.uniform(-55.0, 55.0)
    e = rng.uniform(14.5, 22.5)
    Y = shore(X) + e
    r = rng.uniform(0.9, 1.5)
    if PL.r(X, Y) < PL.reach - 1.2 * r - 1.5 and not kept_clear(X, Y, 0.6) and noise.noise((X / 7.0, Y / 7.0, 11.0)) > -0.3 \
            and len(grape) < 300 and all(math.hypot(X - gx, Y - gy) > 1.5 * r for gx, gy, _ in grape):
        grape.append((X, Y, r))
blob_cloud('seaGrape', M['gbSeaGrape'], [(PL.p(X, Y, H(X, Y) + 0.5 * r), r * S, 0.75) for X, Y, r in grape if noise.noise((X / 5.0, Y / 5.0, 12.0)) > -0.1], subdivisions=3)
blob_cloud('seaGrape2', M['gbScrub'], [(PL.p(X, Y, H(X, Y) + 0.5 * r), r * S, 0.75) for X, Y, r in grape if noise.noise((X / 5.0, Y / 5.0, 12.0)) <= -0.1], subdivisions=3)
trees = []
for _ in range(6000):
    X = rng.uniform(-48.0, 48.0)
    Y = shore(X) + rng.uniform(12.0, 42.0)
    if len(trees) < 34 and PL.r(X, Y) < PL.reach - 5.0 and not kept_clear(X, Y, 1.0) and not before_facade(X, Y) and all(math.hypot(X - tx, Y - ty) > 4.2 for tx, ty in trees):
        trees.append((X, Y))
for k, (X, Y) in enumerate(trees):
    palm(f'palm{k}', X, Y, rng.uniform(7.5, 10.0), rng.uniform(1.0, 2.5), -math.pi / 2 + rng.uniform(-0.5, 0.5), 300 + k)
finish('fronds', FRONDS, M['gbFrond'])
finish('dryFronds', DRY, M['gbDry'])
blob_cloud('nuts', M['gbNut'], NUTS, subdivisions=2)

# ------------------------------------------------------------------ the beach: neat rows of umbrellas over loungers before each resort, kayaks and boards at the water
SETS = []
for (f, w), mat in zip(RESORTS, (M['gbCanvasY'], M['gbCanvasW'], M['gbCanvasB'])):
    n = round(w / 3.2)
    for v in (-15.5, -19.0):
        for k in range(n):
            SETS.append((*local(*f, 3.2 * k - 1.6 * (n - 1), v), f, mat))
for X, Y, f, mat in SETS:
    z = H(X, Y)
    limb(part(M['gbPole']), (X, Y, z - 0.2), (X, Y, z + 2.4), 0.04, 0.04, 6)
    shade = part(mat)
    tip = shade.verts.new(PL.p(X, Y, z + 2.75))
    ring = [shade.verts.new(PL.p(X + 1.35 * math.cos(2 * math.pi * j / 8), Y + 1.35 * math.sin(2 * math.pi * j / 8), z + 2.15)) for j in range(8)]
    for j in range(8):
        shade.faces.new((tip, ring[j], ring[(j + 1) % 8]))
    u, v = frame_uv(f, X, Y)
    for du in (-0.75, 0.75):                                      # a pair of loungers under it, their backs raised toward the resort
        lounger(f, u + du, v + 0.2, 1.0, z)


def craft(role, f, u, v, length, width, z0, z1):
    """A kayak or board lying along v, pointed at both ends."""
    right = [local(*f, u + math.sin(math.pi * k / 16) * width / 2, v - math.cos(math.pi * k / 16) * length / 2) for k in range(17)]
    left = [local(*f, u - math.sin(math.pi * k / 16) * width / 2, v + math.cos(math.pi * k / 16) * length / 2) for k in range(1, 16)]
    K.solid(role, right + left, z0, z1)


for k, (role, length, width, tall) in enumerate((('kayakY', 3.6, 0.72, 0.34), ('kayakB', 3.6, 0.72, 0.34), ('kayakY', 3.6, 0.72, 0.34),
                                                 ('board', 3.2, 0.78, 0.12), ('boardB', 3.2, 0.78, 0.12), ('board', 3.2, 0.78, 0.12))):
    X = 19.0 + 1.3 * k
    f = (X, shore(X), facing(X))
    z = H(*local(*f, 0.0, 2.4))
    craft(role, f, 0.0, 2.4, length, width, z - 0.05, z + tall)
SUP = (6.0, shore(6.0) - 7.0, facing(6.0) + 0.6)                  # a paddleboarder out in the shallows
craft('board', SUP, 0.0, 0.0, 3.2, 0.78, -0.05, 0.1)

visitors = []
for _ in range(1200):
    X = rng.uniform(-46.0, 46.0)
    e = rng.uniform(-4.0, 12.5)
    Y = shore(X) + e
    if len(visitors) < 30 and PL.r(X, Y) < PL.reach - 3.0 and all(math.hypot(X - vx, Y - vy) > 2.5 for vx, vy, _ in visitors) \
            and all(math.hypot(X - sx, Y - sy) > 2.2 for sx, sy, _, _ in SETS) and not 17.0 < X < 27.0:
        visitors.append((X, Y, H(X, Y)))
for f, dz in POOLS:                                               # by the pools
    for u, v in ((-4.2, 1.0), (4.1, -1.5), (0.6, 3.9)):
        visitors.append((*local(*f, u, v), dz))
for u in (-1.4, 0.2, 1.6):                                        # at the bar
    x, y = local(*BAR, u, -1.2)
    visitors.append((x, y, deck))
visitors.append((SUP[0], SUP[1], 0.1))
K.people(visitors, PL.people_scale(), seed=9)

# ------------------------------------------------------------------ a sailing catamaran in the bay
TX, TY, TA = -27.0, shore(-27.0) - 8.0, 0.35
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
for mat, bm in ROOFS.items():
    finish(f'{mat.name}Roofs', bm, mat, smooth_sides=False)
K.build({'cream': M['gbCream'], 'sandWall': M['gbSandWall'], 'glass': M['gbGlass'], 'rail': M['gbRail'], 'shutBlue': M['gbShutBlue'],
         'shutGreen': M['gbShutGreen'], 'flatRoof': M['gbFlatRoof'], 'paving': M['gbPath'], 'pool': M['gbPool'], 'deck': M['gbDeck'],
         'lounger': M['gbLounger'], 'kayakY': M['gbKayakY'], 'kayakB': M['gbKayakB'], 'board': M['gbHull'], 'boardB': M['gbBoardB'],
         'hull': M['gbHull'], 'net': M['gbNet']})

# turned a little, as the toon is
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [ground] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('grace-bay')
