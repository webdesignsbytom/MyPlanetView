# Stromboli in the high-quality look (hq.py, parts.py), laid out in metres, after the toon: the island
# drawn as a miniature some 190 m across, broad, its summit rising well above the shore but cut off at
# the crater terrace rather than coming to a tall cone. The volcano rises out of a clear blue sea from
# black sand beaches and rocky shores, green with scrub on its lower slopes, bare ash above, cut by a
# few broad, irregular, softened gullies and spurs, darker patches of scoria and outcrops of rock on its flanks. The
# terrace's rim is jagged with blocks; on it three vents glow in their pits, the main one throwing up an
# orange burst of spatter, bombs arcing out and splashes glowing where they land, a short plume of ash
# drifting away behind. Down one side the Sciara del Fuoco, a scar of dark ash narrow under the
# terrace and fanning out as it falls to the sea, its edges ragged where the ash meets the scrub and
# raised ridges following them, streaked down its fall line, its dark fan spreading out under the
# water at its foot; bombs lie scattered and clustered across it, a few still glowing, some bouncing
# down with little puffs of dust, and steam rises where it meets the sea. At the foot a tight cluster of small white
# flat-roofed houses along the shore with lanes between them, blue shutters and doors, roof terraces and
# low walls, a church with its bell tower over a lane down to the pier, and a small ferry coming in. The
# sea is cut clean at the tile's edge, its surface level to the rim over a matte section of water.
# Run: blender -b --factory-startup -P stromboli.py -- stromboli-1024.png 1024 stromboli.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
PL = Plan(0.012, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(9142)
R_EDGE = 1.495                                                    # the water's section at the tile's edge (units)
BED = -6.0


def water():
    """The sea: clear, turquoise over the shallows, deepening to Mediterranean blue; shadows pass."""
    mat = material('stWater', '#f4fafb', 0.05, bump=0.06, bump_scale=0.3 / S, transmission=1.0)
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
    vol.inputs['Color'].default_value = lin('#2a93d0')
    vol.inputs['Density'].default_value = 14.0
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


def water_cut():
    """The sea in section at the tile's edge, as in a museum model: matte, blue under the surface darkening
    with depth; from within, the deep sea going on beyond the edge; no shadow cast."""
    mat = material('stWaterCut', '#3a8fc2', 0.7)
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
    ramp.color_ramp.elements[0].color = lin('#0d2843')
    ramp.color_ramp.elements[1].color = lin('#1a4466')
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    beyond = n.new('ShaderNodeBsdfDiffuse')
    beyond.inputs['Color'].default_value = lin('#0d2843')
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


def glow(name, colour, strength):
    """Glowing, seen by the camera only, its base black so the sun adds nothing, its strength kept low
    enough that the view transform keeps orange orange."""
    mat = material(name, '#000000', 1.0)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Specular IOR Level'].default_value = 0.0
    bsdf.inputs['Emission Color'].default_value = lin(colour)
    cam = n.new('ShaderNodeMath')
    cam.operation = 'MULTIPLY'
    l.new(n.new('ShaderNodeLightPath').outputs['Is Camera Ray'], cam.inputs[0])
    cam.inputs[1].default_value = strength
    l.new(cam.outputs[0], bsdf.inputs['Emission Strength'])
    mat.cycles.emission_sampling = 'NONE'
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


def ash():
    """The bare ash of the upper slopes: grey-brown, in soft patches of darker scoria and paler ash, darker
    down the gullies."""
    mat = material('stAsh', '#6e645a', 0.9, bump=0.3, bump_scale=0.5 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = n.new('ShaderNodeTexCoord').outputs['Object']
    col = n.new('ShaderNodeRGB')
    col.outputs[0].default_value = lin('#6e645a')
    out = col.outputs[0]
    for f, seed, a, b, hexcol in ((24.0, 0.0, 0.55, 0.66, '#574d47'), (30.0, 7.0, 0.57, 0.68, '#7b7268')):
        tex = n.new('ShaderNodeTexNoise')
        tex.noise_dimensions = '4D'
        tex.inputs['Scale'].default_value = 1.0 / (f * S)
        tex.inputs['Detail'].default_value = 1.0
        tex.inputs['W'].default_value = seed
        l.new(coord, tex.inputs['Vector'])
        span = n.new('ShaderNodeMapRange')
        span.inputs['From Min'].default_value, span.inputs['From Max'].default_value = a, b
        l.new(tex.outputs['Fac'], span.inputs['Value'])
        mix = n.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        l.new(span.outputs['Result'], mix.inputs[0])
        l.new(out, mix.inputs[6])
        mix.inputs[7].default_value = lin(hexcol)
        out = mix.outputs[2]
    l.new(out, n['Principled BSDF'].inputs['Base Color'])
    return creased(mat, 3.0)


DX, DY = 0.82, -0.57                                              # the way the Sciara del Fuoco runs down from the terrace
PX, PY = 0.57, 0.82                                               # across it
CX0, CY0 = 0.0, 6.0                                               # the island's middle


def sciara_ash():
    """The Sciara's dark ash: finely and irregularly streaked down its fall line, rough, darker in its hollows."""
    mat = material('stSciara', '#312e2b', 0.85, bump=0.5, bump_scale=1.2 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = n.new('ShaderNodeTexCoord').outputs['Object']
    rel = n.new('ShaderNodeVectorMath')
    rel.operation = 'SUBTRACT'
    l.new(coord, rel.inputs[0])
    rel.inputs[1].default_value = PL.p(CX0 + 22.0 * DX, CY0 + 22.0 * DY, 0.0)
    axes = []
    for ax, ay in ((DX, DY), (PX, PY)):
        dot = n.new('ShaderNodeVectorMath')
        dot.operation = 'DOT_PRODUCT'
        l.new(rel.outputs['Vector'], dot.inputs[0])
        dot.inputs[1].default_value = (ax / S, ay / S, 0.0)
        axes.append(dot.outputs['Value'])
    along, across = axes
    down = n.new('ShaderNodeMath')
    down.inputs[1].default_value = 1.0 / 9.0
    down.operation = 'MULTIPLY'
    l.new(along, down.inputs[0])
    fan = n.new('ShaderNodeMath')
    fan.operation = 'DIVIDE'
    l.new(across, fan.inputs[0])
    l.new(along, fan.inputs[1])
    spread = n.new('ShaderNodeMath')
    spread.operation = 'MULTIPLY'
    spread.inputs[1].default_value = 45.0
    l.new(fan.outputs[0], spread.inputs[0])
    v = n.new('ShaderNodeCombineXYZ')
    l.new(down.outputs[0], v.inputs['X'])
    l.new(spread.outputs[0], v.inputs['Y'])
    streak = n.new('ShaderNodeTexNoise')
    streak.inputs['Scale'].default_value = 1.0
    streak.inputs['Detail'].default_value = 3.0
    streak.inputs['Distortion'].default_value = 1.5
    l.new(v.outputs['Vector'], streak.inputs['Vector'])
    patch = n.new('ShaderNodeTexNoise')
    patch.inputs['Scale'].default_value = 1.0 / (6.0 * S)
    patch.inputs['Detail'].default_value = 2.0
    l.new(coord, patch.inputs['Vector'])
    both = n.new('ShaderNodeMath')
    both.operation = 'MULTIPLY'
    l.new(streak.outputs['Fac'], both.inputs[0])
    l.new(patch.outputs['Fac'], both.inputs[1])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.12, lin('#292725')
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.4, lin('#3b3733')
    l.new(both.outputs[0], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return creased(mat, 2.0)


M['stWater'] = water()
M['stWaterCut'] = water_cut()
M['stAsh'] = ash()
M['stGreen'] = material('stGreen', '#66783f', 0.95, vary='#71834a', vary_scale=0.08 / S, bump=0.3, bump_scale=0.6 / S)
M['stSciara'] = sciara_ash()
M['stTerrace'] = creased(material('stTerrace', '#4f4640', 0.9, vary='#45403b', vary_scale=0.15 / S, bump=0.4, bump_scale=0.8 / S), 2.0)
M['stBeach'] = material('stBeach', '#3a3632', 0.9, vary='#433e39', vary_scale=0.3 / S)
M['stShallow'] = material('stShallow', '#b9ab8c', 0.9, vary='#ad9f80', vary_scale=0.1 / S)
M['stDeep'] = material('stDeep', '#9c9078', 0.9, vary='#918670', vary_scale=0.05 / S)
M['stRock'] = material('stRock', '#5a534c', 0.9, vary='#524b45', vary_scale=0.2 / S, bump=0.5, bump_scale=0.8 / S)
M['stOutcrop'] = creased(material('stOutcrop', '#57504a', 0.9, vary='#4c4641', vary_scale=0.6 / S, bump=0.6, bump_scale=1.5 / S), 1.5)
M['stCut'] = material('stCut', '#57504a', 0.95)
M['stVent'] = glow('stVent', '#ff8a14', 1.2)
M['stHot'] = glow('stHot', '#ffc24a', 1.35)
M['stSpatter'] = glow('stSpatter', '#ff8f1a', 1.1)
M['stEmber'] = glow('stEmber', '#ff7a10', 0.95)
M['stBomb'] = material('stBomb', '#2a2522', 0.8)
M['stSmoke'] = material('stSmoke', '#9a9792', 0.95)
M['stDust'] = material('stDust', '#8a827a', 0.95)
M['stFan'] = material('stFan', '#5b5650', 0.9, vary='#4f4a45', vary_scale=0.12 / S)
M['stBlock'] = creased(material('stBlock', '#5f5751', 0.85, vary='#544d47', vary_scale=0.8 / S, bump=0.5, bump_scale=3.0 / S), 0.6)
M['stSteam'] = material('stSteam', '#eceeee', 0.95)
M['stShrub'] = material('stShrub', '#55692f', 0.9, vary='#5f7536', vary_scale=0.15 / S)
M['stShrub2'] = material('stShrub2', '#6f8040', 0.9, vary='#788a47', vary_scale=0.15 / S)
M['stFoam'] = material('stFoam', '#eef3f3', 0.7)
M['stHouse'] = material('stHouse', '#f3f1ea', 0.75)
M['stWindow'] = material('stWindow', '#2b323a', 0.3, coat=0.3)
M['stShutter'] = material('stShutter', '#3f74a8', 0.6)
M['stCane'] = material('stCane', '#c9b68c', 0.85)
M['stChurch'] = material('stChurch', '#ece4d2', 0.75)
M['stPier'] = material('stPier', '#b9b4aa', 0.85)
M['stHull'] = material('stHull', '#2f5f9a', 0.5, coat=0.3)
M['stHullWhite'] = material('stHullWhite', '#f2f2ee', 0.5)
M['stDeck'] = material('stDeck', '#c9c4b8', 0.8)


# ------------------------------------------------------------------ the island: a cone cut off at its crater terrace, gullied, the Sciara down one side
TERRACE = 45.0
VA = math.radians(-125.0)                                         # the village's bearing from the island's middle


def shore(th):
    """How far out the shore lies, bearing th."""
    return 92.0 + 5.0 * noise.noise((2.0 * math.cos(th), 2.0 * math.sin(th), 1.0)) + 2.0 * noise.noise((6.0 * math.cos(th), 6.0 * math.sin(th), 2.0))


def polar(X, Y):
    dx, dy = X - CX0, Y - CY0
    return math.hypot(dx, dy), math.atan2(dy, dx)


SH = shore(math.atan2(DY, DX))                                    # how far down the Sciara the sea begins


def chute(X, Y):
    """How far down the Sciara (X, Y) lies, how far across from its middle, its half width there on that
    side, and how much (X, Y) lies in it: a scar narrow under the terrace, fanning out as it falls to the
    sea, its middle wandering, its edges ragged and wavering, its foot spreading under the water in a lobe."""
    dx, dy = X - CX0, Y - CY0
    along = dx * DX + dy * DY
    cross = dx * PX + dy * PY - 2.5 * math.sin(along / 19.0)
    side = math.copysign(3.0, cross)
    t = max(0.0, along - 24.0) / (SH - 24.0)
    half = (4.5 + 27.0 * t ** 1.8) * (1.0 + 0.2 * noise.noise((along / 11.0, side, 31.0)))
    half += 3.2 * noise.noise((along / 6.0, side, 32.0)) + 1.4 * noise.noise((along / 2.2, side, 33.0))
    lat = abs(cross)
    out = max(0.0, along - SH + 3.0) / (17.0 + 4.0 * noise.noise((cross / 9.0, 0.5, 34.0))) + 0.4 * (lat / half) * sst(SH - 10.0, SH, along)
    return along, lat, half, sst(half + 1.5, half - 1.0, lat) * sst(20.0, 28.0, along) * sst(1.0, 0.7, out)


VENTS = [(CX0 + 12.0 * DX, CY0 + 12.0 * DY, 3.0), (CX0 + 3.0 * DX + 9.0 * PX, CY0 + 3.0 * DY + 9.0 * PY, 2.2),
         (CX0 + 6.0 * DX - 8.0 * PX, CY0 + 6.0 * DY - 8.0 * PY, 2.0)]


def vent_pit(X, Y):
    """How deep the vents' pits are at (X, Y), and how near a pit's hot bottom."""
    depth, hot = 0.0, 0.0
    for vx, vy, vr in VENTS:
        q = math.hypot(X - vx, Y - vy) / vr
        depth += 2.6 * math.exp(-q * q)
        hot = max(hot, sst(0.75, 0.35, q))
    return depth, hot


def H(X, Y):
    r, th = polar(X, Y)
    r0 = shore(th)
    along, lat, half, inside = chute(X, Y)
    if r >= r0:
        base = max(BED, -0.35 * (r - r0))
        h = base
    else:
        cone = 78.5 * (1.0 - r / r0) ** 1.3
        base = min(cone, TERRACE)
        flank = sst(3.0, 10.0, cone) * sst(TERRACE, TERRACE - 4.0, cone)
        c, s = math.cos(th), math.sin(th)
        g = noise.noise((3.2 * c, 3.2 * s, r / 40.0 + 2.0))      # the gullies run where g crosses naught, wandering as they fall
        wide = 0.12 + 0.09 * (1.0 + noise.noise((1.5 * c, 1.5 * s, 41.0)))
        deep = 4.8 + 2.6 * noise.noise((2.0 * c, 2.0 * s, 42.0))
        relief = 2.2 * abs(g) - deep * math.exp(-(g / wide) ** 2) + 0.6 * noise.noise((9.0 * c, 9.0 * s, r / 15.0))
        h = min(cone + flank * relief, TERRACE + 0.4 * noise.noise((X / 5.0, Y / 5.0, 3.0)))
        dx, dy = X - CX0, Y - CY0
        facing = (dx * DX + dy * DY) / (r + 0.01)
        jag = 2.6 + 1.6 * noise.noise((7.0 * math.cos(th), 7.0 * math.sin(th), 21.0)) + 1.0 * noise.noise((19.0 * math.cos(th), 19.0 * math.sin(th), 22.0))
        h += jag * math.exp(-((r - 27.0) / 2.4) ** 2) * sst(0.95, 0.88, facing)        # the terrace's rim, jagged, open toward the Sciara
        depth, _ = vent_pit(X, Y)
        h -= depth
        rise = 3.4 + 1.2 * noise.noise((X / 9.0, Y / 9.0, 35.0))
        h += rise * math.exp(-((lat - half - 3.0) / 1.9) ** 2) * sst(28.0, 36.0, along) * sst(0.0, 4.0, h)   # the ridges following the Sciara's edges
    depth = (1.2 + 2.0 * max(0.0, 1.0 - (lat / half) ** 2)) * sst(22.0, 30.0, along) * sst(SH - 4.0, SH - 30.0, along)
    floor = base - depth + 0.7 * noise.noise((X / 3.0, Y / 3.0, 5.0)) + 0.35 * noise.noise((X / 1.2, Y / 1.2, 6.0))
    fan = -1.3 - 0.12 * max(0.0, along - SH)                      # the ash fanning out under the water
    return h + (max(floor, fan, BED) - h) * inside


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def treeline(X, Y):
    return 21.0 + 5.0 * noise.noise((X / 20.0, Y / 20.0, 6.0))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    Z = z / S
    *_, inside = chute(X, Y)
    if inside > 0.5 and Z < -0.3:
        return 10
    if inside > 0.5:
        return 2
    if Z < -0.05:
        if Z < -3.5:
            return 6
        return 5
    _, hot = vent_pit(X, Y)
    if hot > 0.3:
        return 9
    if Z > TERRACE - 1.2:
        return 3
    if Z < 1.3 and nz > 0.8:
        return 4
    if nz < 0.6 and Z < 6.0:
        return 7
    if Z < treeline(X, Y):
        return 1
    return 0


def side(z, x, y):
    return 8


ground = ground_tile(lambda x, y: H(*plan_of(x, y)) * S,
                     [M['stAsh'], M['stGreen'], M['stSciara'], M['stTerrace'], M['stBeach'], M['stShallow'], M['stDeep'], M['stRock'], M['stCut'], M['stVent'], M['stFan']],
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
    multi('sea', bm, [M['stWater'], M['stWaterCut']], smooth=False)


sea()


def local(x0, y0, a, u, v):
    """The point u ahead and v to the left of (x0, y0), facing a."""
    return x0 + u * math.cos(a) - v * math.sin(a), y0 + u * math.sin(a) + v * math.cos(a)


def boulder(bm, x0, y0, z0, rx, ry, rz, seed):
    """A rough block of rock: a ball dented and knobbed by noise, its top flattened a little."""
    m = Matrix.Translation(PL.p(x0, y0, z0)) @ Matrix.Rotation(seed, 4, 'Z') @ Matrix.Diagonal((rx * S, ry * S, rz * S, 1.0))
    made = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0, matrix=Matrix.Identity(4))
    for v in made['verts']:
        c = v.co.copy()
        k = 1.0 + 0.25 * noise.noise((c.x * 1.6 + seed, c.y * 1.6, c.z * 1.6)) + 0.1 * noise.noise((c.x * 5.0, c.y * 5.0 + seed, c.z * 5.0))
        v.co = m @ Vector((c.x * k, c.y * k, min(c.z * k, 0.7)))


SHAPES = {}


def part(mat):
    return SHAPES.setdefault(mat, bmesh.new())


# ------------------------------------------------------------------ blocks along the terrace's rim, outcrops of rock on the flanks
for k in range(60):
    th = 2 * math.pi * k / 60 + rng.uniform(-0.04, 0.04)
    if math.cos(th) * DX + math.sin(th) * DY > 0.93 or rng.random() < 0.3:     # none across the Sciara's head
        continue
    rr = 27.0 + rng.uniform(-1.5, 1.5)
    x, y = CX0 + rr * math.cos(th), CY0 + rr * math.sin(th)
    s = rng.uniform(0.8, 1.7)
    boulder(part(M['stOutcrop']), x, y, H(x, y) - 0.3 * s, s * rng.uniform(0.9, 1.3), s * rng.uniform(0.7, 1.0), s * rng.uniform(0.9, 1.4), rng.uniform(0.0, 6.0))
crags = 0
for _ in range(400):
    th, z = rng.uniform(-math.pi, math.pi), rng.uniform(14.0, 38.0)
    away = math.cos(th) * DX + math.sin(th) * DY < 0.55 and abs(math.atan2(math.sin(th - VA), math.cos(th - VA))) > 0.6
    if crags < 9 and away:
        rr = shore(th) * (1.0 - (z / 78.5) ** (1.0 / 1.3))
        for _ in range(rng.randint(5, 8)):
            x, y = CX0 + rr * math.cos(th) + rng.uniform(-3.5, 3.5), CY0 + rr * math.sin(th) + rng.uniform(-3.5, 3.5)
            s = rng.uniform(1.0, 2.2)
            boulder(part(M['stOutcrop']), x, y, H(x, y) - 0.35 * s, s * rng.uniform(0.9, 1.3), s * rng.uniform(0.7, 1.0), s, rng.uniform(0.0, 6.0))
        crags += 1

# ------------------------------------------------------------------ the main vent's burst, splashes, bombs tumbling down the Sciara, the plume, the steam
VX, VY, _ = VENTS[0]
VZ = H(VX, VY)
core, spray, embers, bombs, splash = [], [], [], [], []
for k in range(9):                                                # the hot heart of the fountain, ragged, narrowing as it rises
    core.append((PL.p(VX + 0.3 * k + rng.uniform(-0.9, 0.9), VY - 0.2 * k + rng.uniform(-0.9, 0.9), VZ + 1.2 + 1.9 * k), (2.6 - 0.2 * k) * rng.uniform(0.8, 1.1) * S, 0.9))
for _ in range(70):                                               # spatter arcing out of it
    b, apex, far = rng.uniform(0.0, 2 * math.pi), rng.uniform(12.0, 22.0), rng.uniform(4.0, 15.0)
    s = rng.uniform(0.12, 0.92)
    x, y, z = VX + far * s * math.cos(b), VY + far * s * math.sin(b), VZ + 4.0 * apex * s * (1.0 - s)
    if rng.random() < 0.12:
        bombs.append((PL.p(x, y, z), rng.uniform(0.7, 1.1) * S, 0.9))
    elif far * s > 7.0:                                           # the farthest flung already cooling to a deeper orange
        embers.append((PL.p(x, y, z), rng.uniform(0.7, 1.1) * S, 0.9))
    else:
        spray.append((PL.p(x, y, z), rng.uniform(0.8, 1.4) * S, 0.9))
for _ in range(26):                                               # splashes glowing where they land
    b, d = rng.uniform(0.0, 2 * math.pi), rng.uniform(3.0, 11.0)
    x, y = VX + d * math.cos(b), VY + d * math.sin(b)
    splash.append((PL.p(x, y, H(x, y) + 0.1), rng.uniform(0.7, 1.4) * S, 0.25))
rest = []                                                         # bombs come to rest scattered down the Sciara, here and there a few together
for _ in range(600):
    along, cross = rng.uniform(36.0, SH - 6.0), rng.uniform(-30.0, 30.0)
    x, y = CX0 + along * DX + cross * PX, CY0 + along * DY + cross * PY
    _, lat, half, inside = chute(x, y)
    if len(rest) < 12 and inside > 0.95 and lat < half - 2.0 and all(math.hypot(x - ox, y - oy) > 6.0 for ox, oy in rest):
        rest.append((x, y))
lumps = []
for x, y in rest:
    for _ in range(rng.choice((1, 1, 1, 2, 3))):
        lumps.append((x + rng.uniform(-2.4, 2.4), y + rng.uniform(-2.4, 2.4), rng.uniform(0.7, 1.5)))
hot = rng.sample(range(len(lumps)), 4)                            # the newest still glowing
dust = []
for k, (x, y, s) in enumerate(lumps):
    z = H(x, y)
    if k in hot:
        embers.append((PL.p(x, y, z + 0.6 * s), s * S, 0.85))
    elif k % 5 == 2:                                              # bouncing on down, dust puffing where it last struck
        lift = rng.uniform(1.6, 3.0)
        boulder(part(M['stBlock']), x, y, z + lift, s, 0.85 * s, 0.9 * s, rng.uniform(0.0, 6.0))
        bx, by = x - 2.6 * DX, y - 2.6 * DY
        for j in range(3):
            dx, dy = rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6)
            dust.append((PL.p(bx + dx, by + dy, H(bx + dx, by + dy) + 0.3 + 0.35 * j), rng.uniform(0.55, 0.85) * S, 0.75))
    else:
        boulder(part(M['stBlock']), x, y, z - 0.25 * s, s, 0.8 * s, 0.85 * s, rng.uniform(0.0, 6.0))
blob_cloud('bombDust', M['stDust'], dust, subdivisions=2)
blob_cloud('burstCore', M['stHot'], core, subdivisions=3)
blob_cloud('burstSpray', M['stSpatter'], spray, subdivisions=2)
blob_cloud('burstBombs', M['stBomb'], bombs, subdivisions=2)
blob_cloud('burstSplash', M['stEmber'], splash, subdivisions=2)
blob_cloud('burstEmbers', M['stEmber'], embers, subdivisions=2)
puffs = []
for k, (ox, oy, oz, r) in enumerate(((-3.0, 5.0, 12.0, 3.2), (-8.0, 10.0, 15.0, 4.2), (-14.0, 15.0, 17.0, 5.2))):   # ash drifting away behind
    for j in range(4):
        b = 2 * math.pi * j / 4 + k
        puffs.append((PL.p(VX + ox + 0.5 * r * math.cos(b), VY + oy + 0.5 * r * math.sin(b), VZ + oz + 0.3 * r * math.sin(2 * b)), 0.7 * r * S, 0.8))
blob_cloud('plume', M['stSmoke'], puffs, subdivisions=3)
steam = []
for k in range(7):                                                # steam where the Sciara's ash meets the sea
    along, lat = 89.0 + rng.uniform(-3.0, 3.0), rng.uniform(-6.0, 6.0)
    steam.append((PL.p(CX0 + along * DX + lat * PX, CY0 + along * DY + lat * PY, 1.5 + 1.1 * k), rng.uniform(2.2, 3.4) * S, 0.8))
blob_cloud('steam', M['stSteam'], steam, subdivisions=3)
light = bpy.data.lights.new('stGlow', 'POINT')
light.energy, light.color, light.shadow_soft_size = 1.2, (1.0, 0.45, 0.12), 4.0 * S
ob = bpy.data.objects.new('stGlow', light)
ob.matrix_world = Matrix.Translation(PL.p(VX, VY, VZ + 5.0))
bpy.context.scene.collection.objects.link(ob)

# ------------------------------------------------------------------ the shore's foam
foam = []
for k in range(520):
    th = 2 * math.pi * k / 520 + rng.uniform(-0.003, 0.003)
    r = shore(th) - 6.0
    while H(CX0 + r * math.cos(th), CY0 + r * math.sin(th)) > 0.0 and r < shore(th) + 10.0:
        r += 0.25
    x, y = CX0 + r * math.cos(th), CY0 + r * math.sin(th)
    if PL.r(x, y) < PL.reach - 1.0 and noise.noise((3.0 * math.cos(th), 3.0 * math.sin(th), 7.0)) > -0.15:   # the surf in patches
        foam.append((PL.p(x, y, 0.05), rng.uniform(0.5, 0.9) * S, 0.25))
blob_cloud('foam', M['stFoam'], foam, subdivisions=2)


# ------------------------------------------------------------------ the village: small white houses packed along the shore, lanes between them
def house(x, y, a, w, d, h, tr):
    """A small white flat-roofed house: windows of different sizes, some shuttered blue, a blue door, a
    parapet round its roof terrace, on some a stair head or a cane-roofed pergola."""
    corners = [H(*local(x, y, a, u, v)) for u in (-w / 2, w / 2) for v in (-d / 2, d / 2)]
    front = min(corners)
    z0, z1 = front - 0.3, max(corners) + h
    K.turned_box('house', x, y, w, d, z0, z1, a)
    K.turned_box('house', x, y, w + 0.12, d + 0.12, z1, z1 + 0.15, a)
    door = tr.uniform(-w / 2 + 0.4, w / 2 - 0.4)
    for _ in range(tr.randint(1, 3)):
        u = tr.uniform(-w / 2 + 0.35, w / 2 - 0.35)
        if abs(u - door) < 0.55:
            continue
        ww, wh = tr.uniform(0.28, 0.5), tr.uniform(0.35, 0.6)
        wz = front + 1.0 + tr.uniform(0.0, 1.0) * (z1 - 1.4 - wh - front)
        role = 'window'
        if tr.random() < 0.5:
            role = 'shutter'
        K.turned_box(role, *local(x, y, a, u, -d / 2 - 0.04), ww, 0.08, wz, wz + wh, a)
    K.turned_box('shutter', *local(x, y, a, door, -d / 2 - 0.04), 0.45, 0.08, front - 0.1, front + 1.0, a)
    cu, cv = tr.choice((-1.0, 1.0)) * (w / 2 - 0.45), tr.choice((-1.0, 1.0)) * (d / 2 - 0.45)
    top = tr.random()
    if top < 0.35:                                                # a stair head out onto the roof
        K.turned_box('house', *local(x, y, a, cu, cv), 0.8, 0.8, z1, z1 + 0.85, a)
    elif top < 0.55:                                              # a pergola, cane over posts
        for su in (-0.5, 0.5):
            for sv in (-0.5, 0.5):
                K.turned_box('house', *local(x, y, a, cu * 0.5 + su, cv * 0.5 + sv), 0.08, 0.08, z1, z1 + 0.9, a)
        K.turned_box('cane', *local(x, y, a, cu * 0.5, cv * 0.5), 1.2, 1.2, z1 + 0.9, z1 + 0.95, a)


homes = []
chx, chy = CX0 + (shore(VA) - 9.5) * math.cos(VA), CY0 + (shore(VA) - 9.5) * math.sin(VA)
for row in range(5):
    span = 0.42 - 0.07 * row
    th = VA - span + rng.uniform(0.0, 0.05)
    while th < VA + span:
        rr = shore(th) - 3.0 - 3.4 * row
        w, d, h = rng.uniform(1.9, 2.9), rng.uniform(1.8, 2.5), rng.uniform(1.1, 1.5)
        if rng.random() < 0.25:
            h += 0.8                                              # two storeys
        gap = rng.uniform(0.25, 0.6)
        if rng.random() < 0.22:
            gap += 1.3                                            # a lane up between them
        mid = th + (w / 2) / rr
        x, y = CX0 + rr * math.cos(mid), CY0 + rr * math.sin(mid)
        if abs(mid - VA) * rr > 1.6 and math.hypot(x - chx, y - chy) > 5.0 and rng.random() < 0.85:
            homes.append((x, y))
            house(x, y, mid + math.pi / 2 + rng.uniform(-0.06, 0.06), w, d, h, random.Random(len(homes)))
        th += (w + gap) / rr
walls = 0
for _ in range(600):                                              # low garden walls along the lanes between the rows
    th = VA + rng.uniform(-0.3, 0.3)
    rr = shore(th) - 4.7 - 3.4 * rng.randint(0, 3)
    x, y = CX0 + rr * math.cos(th), CY0 + rr * math.sin(th)
    if walls < 10 and all(math.hypot(x - hx, y - hy) > 1.9 for hx, hy in homes) and math.hypot(x - chx, y - chy) > 5.0 and abs(th - VA) * rr > 1.2:
        z = H(x, y)
        K.turned_box('house', x, y, rng.uniform(2.0, 3.2), 0.2, z - 0.3, z + 0.6, th + math.pi / 2)
        homes.append((x, y))
        walls += 1


def cone(bm, x, y, z0, z1, r, segs, turn):
    """A cone standing at (x, y) from z0 to z1, in metres."""
    m = Matrix.Translation(PL.p(x, y, (z0 + z1) / 2)) @ Matrix.Rotation(turn, 4, 'Z')
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r * S, radius2=0.0, depth=(z1 - z0) * S, matrix=m)


ca = VA + math.pi / 2                                             # the church of San Vincenzo, its front to the sea over the lane to the pier
zs = [H(*local(chx, chy, ca, u, v)) for u in (-3.2, 3.2) for v in (-2.0, 2.0)]
cz, ct = min(zs) - 0.3, max(zs) + 3.4
K.turned_box('church', chx, chy, 6.4, 4.0, cz, ct, ca)
K.turned_box('church', *local(chx, chy, ca, 0.0, -1.9), 4.2, 0.25, ct, ct + 0.8, ca)
K.turned_box('shutter', *local(chx, chy, ca, 0.0, -2.04), 0.8, 0.08, min(zs) - 0.1, min(zs) + 1.4, ca)
K.turned_box('window', *local(chx, chy, ca, 0.0, -2.04), 0.6, 0.08, min(zs) + 2.0, min(zs) + 2.6, ca)
tx, ty = local(chx, chy, ca, 2.6, -1.2)                           # its bell tower at one front corner
K.turned_box('church', tx, ty, 1.5, 1.5, cz, ct + 3.2, ca)
for u, v, turn in ((0.0, -0.77, 0.0), (0.77, 0.0, math.pi / 2)):  # its belfry openings, to the sea and the side
    K.turned_box('window', *local(tx, ty, ca, u, v), 0.5, 0.08, ct + 2.0, ct + 2.8, ca + turn)
cap = bmesh.new()
cone(cap, tx, ty, ct + 3.2, ct + 4.4, 1.1, 4, ca + math.pi / 4)
finish('belfryCap', cap, M['stChurch'])
P0, P1 = shore(VA) - 2.0, shore(VA) + 12.0                        # the pier out from the foot of the lane
px, py = CX0 + (P0 + P1) / 2 * math.cos(VA), CY0 + (P0 + P1) / 2 * math.sin(VA)
K.turned_box('pier', px, py, P1 - P0, 1.4, BED - 0.5, 0.6, VA)

# ------------------------------------------------------------------ the ferry coming in to the pier, its wake behind it
BA = math.radians(-104.0)
BR = shore(BA) + 15.0
bx, by = CX0 + BR * math.cos(BA), CY0 + BR * math.sin(BA)
ba = BA - math.pi / 2                                             # heading round toward the pier


def outline(points):
    return [local(bx, by, ba, u, v) for u, v in points]


K.solid('hull', outline(((-5.8, -1.25), (2.9, -1.25), (4.5, -0.9), (5.8, 0.0), (4.5, 0.9), (2.9, 1.25), (-5.8, 1.25))), -0.4, 0.5)
K.solid('hullWhite', outline(((-5.7, -1.2), (2.9, -1.2), (4.4, -0.86), (5.6, 0.0), (4.4, 0.86), (2.9, 1.2), (-5.7, 1.2))), 0.5, 1.1)
K.turned_box('hullWhite', *local(bx, by, ba, -0.7, 0.0), 6.5, 2.1, 1.1, 2.0, ba)
K.turned_box('window', *local(bx, by, ba, -0.7, 0.0), 6.55, 2.15, 1.45, 1.75, ba)
K.turned_box('hullWhite', *local(bx, by, ba, 1.8, 0.0), 1.6, 1.9, 2.0, 2.65, ba)
K.turned_box('window', *local(bx, by, ba, 1.85, 0.0), 1.65, 1.95, 2.3, 2.5, ba)
K.turned_box('hull', *local(bx, by, ba, -2.2, 0.0), 0.65, 0.5, 2.0, 2.9, ba)
K.turned_box('deck', *local(bx, by, ba, -4.7, 0.0), 1.8, 2.3, 1.1, 1.15, ba)
wake = []
for k in range(60):                                               # the two arms of the wake, and the churned water between them
    u = -6.0 - 0.45 * k
    spread = 0.9 + 0.135 * k
    fade = 1.0 - k / 70.0
    for v in (-spread, spread):
        wx, wy = local(bx, by, ba, u + rng.uniform(-0.1, 0.1), v + rng.uniform(-0.15, 0.15))
        if PL.r(wx, wy) < PL.reach - 1.0:
            wake.append((PL.p(wx, wy, 0.04), rng.uniform(0.4, 0.55) * fade * S, 0.25))
    if k < 26:
        wx, wy = local(bx, by, ba, u, rng.uniform(-0.5, 0.5))
        wake.append((PL.p(wx, wy, 0.04), rng.uniform(0.5, 0.75) * (1.0 - k / 28.0) * S, 0.2))
for v in (-1.0, 1.0):                                             # the bow wave
    for k in range(5):
        wx, wy = local(bx, by, ba, 5.6 - 0.8 * k, v * (0.3 + 0.45 * k))
        wake.append((PL.p(wx, wy, 0.04), 0.3 * S, 0.25))
blob_cloud('wake', M['stFoam'], wake, subdivisions=2)


# ------------------------------------------------------------------ scrub on the lower slopes, in two greens
def in_village(X, Y):
    r, th = polar(X, Y)
    return abs(math.atan2(math.sin(th - VA), math.cos(th - VA))) < 0.5 and r > shore(th) - 23.0


grid, crowns, crowns2 = {}, [], []
for _ in range(30000):
    X, Y = rng.uniform(-100.0, 100.0), rng.uniform(-94.0, 106.0)
    r = rng.uniform(1.6, 3.0)
    z = H(X, Y)
    *_, inside = chute(X, Y)
    if not (1.5 < z < treeline(X, Y) - 1.0) or inside > 0.02 or PL.r(X, Y) > PL.reach - 1.2 * r - 0.3 or in_village(X, Y):
        continue
    gx, gy = int(X // 6.0), int(Y // 6.0)
    near = [grid.get((gx + i, gy + j), []) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    if any(math.hypot(X - ox, Y - oy) < 0.9 * (r + orr) for cell in near for ox, oy, orr in cell):
        continue
    grid.setdefault((gx, gy), []).append((X, Y, r))
    crowns.append((PL.p(X, Y, z + 0.6 * r), r * S, 0.7))
    crowns, crowns2 = crowns2, crowns                              # the two greens in turn
blob_cloud('scrub', M['stShrub'], crowns, subdivisions=3)
blob_cloud('scrub2', M['stShrub2'], crowns2, subdivisions=3)

for mat, bm in SHAPES.items():
    finish(f'{mat.name}Shapes', bm, mat, smooth_all=True)
K.build({'house': M['stHouse'], 'window': M['stWindow'], 'shutter': M['stShutter'], 'cane': M['stCane'], 'church': M['stChurch'],
         'pier': M['stPier'], 'hull': M['stHull'], 'hullWhite': M['stHullWhite'], 'deck': M['stDeck']})

# turned a little, as the toon is
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [ground] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('stromboli')
