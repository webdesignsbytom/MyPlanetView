# Manovo-Gounda St Floris National Park in the high-quality look (hq.py, parts.py), laid out in metres,
# after the toon: the Central African Republic's savanna and floodplains under the Bongo massif. At the
# back three buttes of the massif stand over the plain in weathered sandstone: their plans rough, jutting
# in spurs and corners, bitten into bays; their walls split by joints and deep cracks into blocks and
# pillars, fluted, undercut at the foot; their bedding stepping back in broken ledges at uneven heights
# under an overhanging caprock; tan, ochre, rust and grey, streaked dark where the rain runs down. Their
# caps are bare rock with clumps of scrub and a few small trees; scree and fallen blocks lie round their
# feet. The river loops across the middle in meanders of changing width: a low earth cut bank on the
# outside of each bend, pale sand bars on the insides, soft banks with reed beds between, and on the far
# side at the left a crescent oxbow pool left by an old loop, reeds round it; the water pales over its
# shallows. Golden grass grows over the savanna in drifts of tall tussocks, thick in places and thin in
# others, the earth bare round the termite mounds and in patches along the track; it greens only by the
# water. Umbrella acacias and round broadleaf trees stand about. Elephants drink along the far bank, their
# calf on the sand bar between them; three hippos wallow in the river; two giraffes browse an acacia
# under the buttes. On the near floodplain a herd of buffalo grazes, a black rhino walks the savanna in
# front, and three lionesses lie in the shade of a broadleaf tree. At the front left a ranger post keeps
# watch: a plastered house under a tin roof, a lookout tower of poles with a roofed platform and a
# ladder, a ranger up on it and others by the door, their olive pickup on the track beside. The river is
# cut clean at both edges of the tile, its surface level to the rim over a matte section.
# Run: blender -b --factory-startup -P manovo-gounda.py -- manovo-gounda-1024.png 1024 manovo-gounda.blend [samples]
import os, sys, itertools, bisect
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise
from mathutils.kdtree import KDTree
import numpy as np

setup(base=False)
PL = Plan(0.045, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(6127)
R_EDGE = 1.495                                                    # the river's section at the tile's edge (units)
W = -0.5                                                          # the river's surface
BED = -1.6                                                        # its bed
UP = 0.9                                                          # the savanna's height over the tile's level


def river():
    """The river: muddy blue-green, paling over its shallows and sand bars toward its edges, a sheen on it."""
    mat = material('mgRiver', '#457a8b', 0.12, coat=0.3, bump=0.06, bump_scale=0.6 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    depth = n.new('ShaderNodeAttribute')
    depth.attribute_name = 'depth'
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value, span.inputs['From Max'].default_value = 0.0, 0.9
    l.new(depth.outputs['Fac'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#93ad96')
    ramp.color_ramp.elements[1].color = lin('#457a8b')
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


def river_cut():
    """The river in section at the tile's edge: matte blue-green darkening with depth; no shadow cast."""
    mat = material('mgRiverCut', '#36606b', 0.75)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Specular IOR Level'].default_value = 0.1
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + (BED - 0.1) * S
    span.inputs['From Max'].default_value = G + W * S
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#24434b')
    ramp.color_ramp.elements[1].color = lin('#3f6f7a')
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    through = n.new('ShaderNodeBsdfTransparent')
    top = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], top.inputs[0])
    l.new(bsdf.outputs[0], top.inputs[1])
    l.new(through.outputs[0], top.inputs[2])
    l.new(top.outputs[0], n['Material Output'].inputs['Surface'])
    return mat


def patches(mat, base, spots):
    """Mix broad soft patches of other colours into a material: (how wide in metres, seed, where the
    patch starts and is full, its colour) each; returns the colour, for more to go on it."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = n.new('ShaderNodeTexCoord').outputs['Object']
    out = n.new('ShaderNodeRGB')
    out.outputs[0].default_value = lin(base)
    col = out.outputs[0]
    for f, seed, a, b, hexcol in spots:
        tex = n.new('ShaderNodeTexNoise')
        tex.noise_dimensions = '4D'
        tex.inputs['Scale'].default_value = 1.0 / (f * S)
        tex.inputs['Detail'].default_value = 2.0
        tex.inputs['W'].default_value = seed
        l.new(coord, tex.inputs['Vector'])
        span = n.new('ShaderNodeMapRange')
        span.inputs['From Min'].default_value, span.inputs['From Max'].default_value = a, b
        span.inputs['To Max'].default_value = 0.85
        l.new(tex.outputs['Fac'], span.inputs['Value'])
        mix = n.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        l.new(span.outputs['Result'], mix.inputs[0])
        l.new(col, mix.inputs[6])
        mix.inputs[7].default_value = lin(hexcol)
        col = mix.outputs[2]
    return col


def savanna():
    """The savanna's grass: golden, in broad patches more tawny and paler."""
    mat = material('mgGrass', '#c4aa5c', 0.95)
    col = patches(mat, '#c4aa5c', ((11.0, 0.0, 0.5, 0.64, '#b39550'), (8.0, 5.0, 0.52, 0.66, '#d2bd7c')))
    mat.node_tree.links.new(col, mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    return mat


def sandstone():
    """The buttes' sandstone: warm tan weathered in broad patches of ochre, rust and grey, dark rain streaks
    running down its walls (not on its ledges' tops)."""
    mat = material('mgSand', '#c29a68', 0.9, bump=0.35, bump_scale=1.0 / (1.2 * S))
    n, l = mat.node_tree.nodes, mat.node_tree.links
    col = patches(mat, '#c29a68', ((3.5, 1.0, 0.44, 0.58, '#cba254'), (3.0, 4.0, 0.5, 0.62, '#a8693f'), (4.5, 7.0, 0.46, 0.6, '#958b7e')))
    stretch = n.new('ShaderNodeMapping')
    stretch.inputs['Scale'].default_value = (1.0 / (0.45 * S), 1.0 / (0.45 * S), 1.0 / (6.0 * S))
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], stretch.inputs['Vector'])
    streak = n.new('ShaderNodeTexNoise')
    streak.inputs['Scale'].default_value = 1.0
    streak.inputs['Detail'].default_value = 1.0
    l.new(stretch.outputs['Vector'], streak.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value, span.inputs['From Max'].default_value = 0.52, 0.66
    span.inputs['To Max'].default_value = 0.75
    l.new(streak.outputs['Fac'], span.inputs['Value'])
    up = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Normal'], up.inputs['Vector'])
    level = n.new('ShaderNodeMath')
    level.operation = 'ABSOLUTE'
    l.new(up.outputs['Z'], level.inputs[0])
    wall = n.new('ShaderNodeMapRange')
    wall.inputs['From Min'].default_value, wall.inputs['From Max'].default_value = 0.5, 0.85
    wall.inputs['To Min'].default_value, wall.inputs['To Max'].default_value = 1.0, 0.0
    l.new(level.outputs[0], wall.inputs['Value'])
    both = n.new('ShaderNodeMath')
    both.operation = 'MULTIPLY'
    l.new(span.outputs['Result'], both.inputs[0])
    l.new(wall.outputs['Result'], both.inputs[1])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(both.outputs[0], mix.inputs[0])
    l.new(col, mix.inputs[6])
    mix.inputs[7].default_value = lin('#5e4d40')
    l.new(mix.outputs[2], n['Principled BSDF'].inputs['Base Color'])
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


def giraffe_coat():
    """A Kordofan giraffe's coat: pale, its brown patches smaller and parted by a broad net of cream."""
    mat = material('mgGiraffe', '#9a6a3a', 0.8)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    vor = n.new('ShaderNodeTexVoronoi')
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs['Scale'].default_value = 1.0 / (0.3 * S)
    vor.inputs['Randomness'].default_value = 1.0
    warp = n.new('ShaderNodeTexNoise')
    warp.inputs['Scale'].default_value = 1.0 / (0.25 * S)
    coord = n.new('ShaderNodeTexCoord').outputs['Object']
    l.new(coord, warp.inputs['Vector'])
    jag = n.new('ShaderNodeMix')
    jag.data_type = 'VECTOR'
    jag.inputs[0].default_value = 0.04
    l.new(coord, jag.inputs[4])
    l.new(warp.outputs['Color'], jag.inputs[5])
    l.new(jag.outputs[1], vor.inputs['Vector'])
    net = n.new('ShaderNodeMapRange')
    net.inputs['From Min'].default_value, net.inputs['From Max'].default_value = 0.07, 0.11
    l.new(vor.outputs['Distance'], net.inputs['Value'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(net.outputs['Result'], mix.inputs[0])
    mix.inputs[6].default_value = lin('#ecdfc2')
    mix.inputs[7].default_value = lin('#9a6a3a')
    l.new(mix.outputs[2], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['mgRiver'] = river()
M['mgRiverCut'] = river_cut()
M['mgGrass'] = savanna()
M['mgFlood'] = material('mgFlood', '#86a94e', 0.95, vary='#94b358', vary_scale=0.15 / S)
M['mgBank'] = creased(material('mgBank', '#8f7656', 0.95, vary='#7f684b', vary_scale=0.4 / S, bump=0.2, bump_scale=1.0 / S), 1.0)
M['mgDirt'] = material('mgDirt', '#a8825e', 0.95, vary='#9a7656', vary_scale=0.3 / S)
M['mgSoil'] = material('mgSoil', '#7a644b', 0.95)
M['mgSand'] = creased(sandstone(), 1.5)
M['mgCap'] = creased(material('mgCap', '#ab9475', 0.95, vary='#978268', vary_scale=0.3 / S, bump=0.3, bump_scale=1.0 / (1.5 * S)), 1.0)
M['mgTalus'] = material('mgTalus', '#b39a78', 0.95, vary='#a58c6c', vary_scale=0.4 / S)
M['mgSandbar'] = material('mgSandbar', '#cdb88f', 0.9, vary='#bea983', vary_scale=0.4 / S)
M['mgTuftDry'] = material('mgTuftDry', '#c9b066', 0.95)
M['mgTuftPale'] = material('mgTuftPale', '#d8c486', 0.95)
M['mgTuftDark'] = material('mgTuftDark', '#ad954f', 0.95)
M['mgTuftGreen'] = material('mgTuftGreen', '#8f9c4c', 0.95)
M['mgReed'] = material('mgReed', '#6f8740', 0.9)
M['mgReedPale'] = material('mgReedPale', '#a39f5e', 0.9)
M['mgAcacia'] = material('mgAcacia', '#6b8a3a', 0.9, vary='#7c9843', vary_scale=0.3 / S)
M['mgBroadleaf'] = material('mgBroadleaf', '#557a34', 0.9, vary='#628540', vary_scale=0.3 / S)
M['mgScrub'] = material('mgScrub', '#677d38', 0.9, vary='#5a7232', vary_scale=0.5 / S)
M['mgCapTree'] = material('mgCapTree', '#557535', 0.9)
M['mgBark'] = material('mgBark', '#5e5143', 0.9)
M['mgMound'] = creased(material('mgMound', '#a5714a', 0.95, vary='#966645', vary_scale=0.5 / S, bump=0.5, bump_scale=4.0 / S), 0.6)
M['mgElephant'] = creased(material('mgElephant', '#7f7a73', 0.9, vary='#75706a', vary_scale=0.6 / S, bump=0.4, bump_scale=6.0 / S), 0.4)
M['mgIvory'] = material('mgIvory', '#ece4cf', 0.5)
M['mgGiraffe'] = giraffe_coat()
M['mgGiraffeLeg'] = material('mgGiraffeLeg', '#e6d8b8', 0.8)
M['mgBuffalo'] = material('mgBuffalo', '#302a27', 0.8)
M['mgHorn'] = material('mgHorn', '#4a443d', 0.6)
M['mgRhino'] = creased(material('mgRhino', '#78726d', 0.9, vary='#6f6964', vary_scale=0.6 / S), 0.4)
M['mgRhinoHorn'] = material('mgRhinoHorn', '#a39a88', 0.7)
M['mgHippo'] = material('mgHippo', '#6c6262', 0.45, coat=0.3)
M['mgLion'] = material('mgLion', '#c49a5c', 0.85)
M['mgLionDark'] = material('mgLionDark', '#5e4633', 0.85)
M['mgDark'] = material('mgDark', '#2a2826', 0.8)
M['mgPlaster'] = material('mgPlaster', '#ddd1b2', 0.9)
M['mgTin'] = material('mgTin', '#8f9499', 0.45, metallic=0.6)
M['mgWood'] = material('mgWood', '#6e5a45', 0.9)
M['mgDoor'] = material('mgDoor', '#3d3229', 0.8)
M['mgTruck'] = material('mgTruck', '#5d6542', 0.5, coat=0.3)
M['mgTruckDark'] = material('mgTruckDark', '#33352f', 0.6)
M['mgGlass'] = material('mgGlass', '#2c353b', 0.15, coat=0.5)
M['mgTyre'] = material('mgTyre', '#232323', 0.8)


# ------------------------------------------------------------------ the river looping across the plain, the floodplain along it, the buttes at the back
def turning(s):
    """How sharply the river turns s metres along from where it comes in at the left: in loops across the plain."""
    return sum(math.radians(deg) * math.exp(-((s - c) / w) ** 2) / (w * math.sqrt(math.pi))
               for deg, c, w in ((-60.0, 6.0, 3.5), (125.0, 18.0, 5.0), (-130.0, 32.0, 5.5), (130.0, 47.0, 5.5), (-115.0, 62.0, 5.5), (55.0, 75.0, 4.0)))


DS, NF = 0.05, 2000                                               # the river's line, a point every DS metres
FRAME = []                                                        # each point, its left-hand normal, how far along, how sharply it turns
TREE = KDTree(NF)
px, py, head = -37.0, -0.5, math.radians(5.0)
for k in range(NF):
    bend = turning(DS * k)
    FRAME.append((px, py, -math.sin(head), math.cos(head), DS * k, bend))
    TREE.insert((px, py, 0.0), k)
    head += bend * DS
    px, py = px + DS * math.cos(head), py + DS * math.sin(head)
TREE.balance()

EXTENT, STEP = 38.0, 0.25                                         # which side of a bend, and how wide the river, on a grid over the
GRID = round(2 * EXTENT / STEP) + 1                               # tile, smoothed so the banks run on unbroken where two bends meet
side = np.zeros((GRID, GRID))
width = np.zeros((GRID, GRID))
for i in range(GRID):
    for j in range(GRID):
        X, Y = STEP * i - EXTENT, STEP * j - EXTENT
        _, k, _ = TREE.find((X, Y, 0.0))
        fx, fy, nx, ny, s, bend = FRAME[k]
        curl = math.tanh(5.0 * bend)
        side[i, j] = curl * math.tanh((X - fx) * nx + (Y - fy) * ny)
        width[i, j] = 3.0 + 0.5 * noise.noise((s / 9.0, 0.5, 2.0)) + 0.7 * abs(curl)


def blurred(a, sigma):
    """A grid smoothed by a Gaussian sigma metres wide."""
    r = round(3.0 * sigma / STEP)
    kern = [math.exp(-0.5 * (j * STEP / sigma) ** 2) for j in range(-r, r + 1)]
    for axis in (0, 1):
        a = sum(w * np.roll(a, j - r, axis=axis) for j, w in enumerate(kern)) / sum(kern)
    return a.tolist()


SIDE, WIDTH = blurred(side, 1.2), blurred(width, 1.2)


def on_grid(g, X, Y):
    """A value from a grid, between its points."""
    u, v = (X + EXTENT) / STEP, (Y + EXTENT) / STEP
    i, j = int(u), int(v)
    fu, fv = u - i, v - j
    return (g[i][j] * (1 - fu) + g[i + 1][j] * fu) * (1 - fv) + (g[i][j + 1] * (1 - fu) + g[i + 1][j + 1] * fu) * fv


def section(X, Y):
    """Where (X, Y) lies across the river: how far out from its water's edge (− in the water), how much on the
    inside of a bend, where the sand bars build, and on the outside, where the current cuts its bank. The
    channel shifts to the outside of each bend."""
    _, _, d = TREE.find((X, Y, 0.0))
    hw = on_grid(WIDTH, X, Y)
    inner, outer = sst(0.1, 0.6, on_grid(SIDE, X, Y)), sst(-0.1, -0.6, on_grid(SIDE, X, Y))
    return d - hw * (1.0 - 0.35 * inner + 0.1 * outer), inner, outer


OX, OY, OR = -25.5, 1.6, 3.6                                      # the oxbow pool, a crescent left by an old loop of the river


def oxbow(X, Y):
    """How far (X, Y) lies out from the oxbow pool's water (− in it)."""
    m = abs(math.atan2(Y - OY, X - OX) - 1.57) / 1.2
    return abs(math.hypot(X - OX, Y - OY) - OR) - 1.35 * sst(1.05, 0.5, m) + 3.0 * sst(1.0, 1.6, m)


def wet(X, Y):
    """How far (X, Y) lies from open water, the river's or the oxbow pool's."""
    _, _, d = TREE.find((X, Y, 0.0))
    return min(d - on_grid(WIDTH, X, Y), oxbow(X, Y))


def track(X):
    return -13.0 + 2.5 * math.sin(X / 12.0)


def plain(X, Y, e):
    """The savanna e metres from the river, a step lower over the floodplain along it, the ground rising a
    little toward the massif."""
    return (UP - 0.45 * sst(9.0, 6.0, e + 1.5 * noise.noise((X / 8.0, Y / 8.0, 7.0))) + 0.5 * sst(6.0, 30.0, Y)
            + 0.2 * noise.noise((X / 12.0, Y / 12.0, 2.0)) + 0.06 * noise.noise((X / 2.5, Y / 2.5, 3.0)))


MESAS = ((-16.0, 15.5, 6.2, 5.0, 9.0, 11.0), (1.5, 21.0, 7.2, 5.4, 11.0, 12.0), (17.0, 17.0, 5.2, 4.4, 8.5, 13.0))   # x, y, half length, half width, height, seed
NA = 520                                                          # points round each butte


def outline(seed):
    """A butte's plan: its radius (1 its mean) at NA angles round it, a rough polygon whose corners jut as
    spurs, bays bitten into its sides, the corners softened a little."""
    br = random.Random(int(seed))
    corners = [(2 * math.pi * (k + br.uniform(-0.3, 0.3)) / 7, br.uniform(0.92, 1.14)) for k in range(7)]
    bays = [(br.uniform(0.0, 2 * math.pi), br.uniform(0.08, 0.16), br.uniform(0.2, 0.35)) for _ in range(3)]
    raw = []
    for i in range(NA):
        a = 2 * math.pi * i / NA
        for k in range(7):
            (a0, r0), (a1, r1) = corners[k], corners[(k + 1) % 7]
            if (a - a0) % (2 * math.pi) < (a1 - a0) % (2 * math.pi):
                ux, uy, wx, wy = r0 * math.cos(a0), r0 * math.sin(a0), r1 * math.cos(a1), r1 * math.sin(a1)
                r = (ux * wy - uy * wx) / (math.cos(a) * (wy - uy) - math.sin(a) * (wx - ux))
        for ab, depth, spread in bays:
            r -= depth * math.exp(-((((a - ab + math.pi) % (2 * math.pi)) - math.pi) / spread) ** 2)
        raw.append(r * (1.0 + 0.04 * noise.noise((math.cos(a) * 3.0, math.sin(a) * 3.0, seed))))
    return [sum(raw[(i + j) % NA] for j in range(-4, 5)) / 9 for i in range(NA)]


OUTLINE = {seed: outline(seed) for *_, seed in MESAS}


def rad(R, a):
    """A butte's plan radius at angle a, between its points."""
    t = (a % (2 * math.pi)) / (2 * math.pi) * NA
    i = int(t)
    return R[i % NA] + (R[(i + 1) % NA] - R[i % NA]) * (t - i)


def butte(X, Y, cx, cy, rx, ry, h, R):
    """How high the scree round a butte's foot stands over the plain at (X, Y); the butte itself is built on it."""
    u, v = (X - cx) / rx, (Y - cy) / ry
    return 0.3 * h * sst(1.6, 1.0, math.hypot(u, v) / rad(R, math.atan2(v, u))) ** 1.5


def mesa(X, Y):
    return max(butte(X, Y, cx, cy, rx, ry, h, OUTLINE[seed]) for cx, cy, rx, ry, h, seed in MESAS)


def H(X, Y):
    """The ground: the river's bed rising to its banks (steep under a cut bank, in a long low sand bar on the
    inside of a bend, soft along the straights, easing to slopes at the rim), the oxbow pool sunk in the
    floodplain, the plain, the scree round the buttes."""
    e, inner, outer = section(X, Y)
    hw = on_grid(WIDTH, X, Y)
    F = plain(X, Y, e)
    ease = sst(PL.reach - 12.0, PL.reach - 2.0, PL.r(X, Y))
    inner, outer = inner * (1.0 - ease), outer * (1.0 - ease)
    if e < 0.0:
        z = (W - (W - BED) * sst(0.0, 1.4 + inner * (1.2 * hw - 1.4) - 0.8 * outer, -e)
             + 0.1 * noise.noise((X / 4.0, Y / 4.0, 5.0)) * sst(0.0, 1.5, -e))
    else:
        z = W + (F - W) * ((1.0 - inner) * sst(0.0, 2.2 - 1.5 * outer + 6.0 * ease, e) + inner * (0.3 * sst(0.0, 2.5, e) + 0.7 * sst(2.5, 7.0, e)))
    q = oxbow(X, Y)
    return z - (F - W) * sst(2.0, 0.0, q) - 0.7 * sst(0.0, -0.8, q) + mesa(X, Y)


MOUNDS = ((-8.0, -10.5, 2.2, 1.3), (20.0, -22.5, 1.8, 1.1), (-27.0, 10.5, 2.4, 1.4), (11.0, -15.5, 1.6, 1.0))   # termite mounds: x, y, height, radius


def bare(X, Y):
    """Bare earth: trodden round the termite mounds, in patches along the track."""
    rough = 0.6 * noise.noise((X / 2.0, Y / 2.0, 12.0))
    return (any(math.hypot(X - mx, Y - my) < 1.7 * r + 0.7 + rough for mx, my, _, r in MOUNDS)
            or (abs(Y - track(X)) < 2.4 and noise.noise((X / 3.5, Y / 3.5, 13.0)) > 0.15))


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    Z = z / S
    if mesa(X, Y) > 0.3:
        return 5
    e, inner, _ = section(X, Y)
    if inner > 0.3 and e < 2.6 + 0.8 * noise.noise((X / 3.0, Y / 3.0, 6.0)) and Z > W - 0.2:
        return 6
    if Z < W + 0.3 or (nz < 0.8 and e < 4.0):
        return 2
    if abs(abs(Y - track(X)) - 0.75) < 0.35:                      # the track's two wheel ruts
        return 3
    if bare(X, Y):
        return 3
    if wet(X, Y) < 4.5 + 1.5 * noise.noise((X / 6.0, Y / 6.0, 7.0)):
        return 1
    return 0


def side_of(z, x, y):
    return 4


ground = ground_tile(lambda x, y: H(*plan_of(x, y)) * S,
                     [M['mgGrass'], M['mgFlood'], M['mgBank'], M['mgDirt'], M['mgSoil'], M['mgTalus'], M['mgSandbar']],
                     pick, rings=330, segs=1050, side=side_of, side_rows=8)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def water():
    """The river and the oxbow pool: one surface level right to the tile's edge (the ground rises over it
    everywhere else), carrying how deep the water is over each point so its shallows pale; at the edge its
    section down to below its bed, a crisp square corner between the two."""
    NS, NR = 720, 110
    Rm = R_EDGE / S
    bm = bmesh.new()
    deep = []
    rings = []
    for i in range(1, NR + 1):
        ring = []
        for k in range(NS):
            X, Y = Rm * i / NR * math.cos(2 * math.pi * k / NS), Rm * i / NR * math.sin(2 * math.pi * k / NS)
            ring.append(bm.verts.new(PL.p(X, Y, W)))
            deep.append(W - H(X, Y))
        rings.append(ring)
    centre = bm.verts.new(PL.p(0.0, 0.0, W))
    deep.append(W - H(0.0, 0.0))
    for k in range(NS):
        bm.faces.new((centre, rings[0][k], rings[0][(k + 1) % NS]))
    for i in range(NR - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(NS):
            bm.faces.new((a[k], b[k], b[(k + 1) % NS], a[(k + 1) % NS]))
    edge = rings[-1]
    foot = []
    for k in range(NS):
        foot.append(bm.verts.new(PL.p(Rm * math.cos(2 * math.pi * k / NS), Rm * math.sin(2 * math.pi * k / NS), BED - 0.1)))
        deep.append(W - BED)
    for k in range(NS):
        bm.faces.new((edge[k], foot[k], foot[(k + 1) % NS], edge[(k + 1) % NS])).material_index = 1
    bm.faces.new(list(reversed(foot))).material_index = 1
    ob = multi('river', bm, [M['mgRiver'], M['mgRiverCut']], smooth=False)
    ob.data.attributes.new('depth', 'FLOAT', 'POINT').data.foreach_set('value', deep)


water()


# ------------------------------------------------------------------ sculpted shapes, placed in metres
def ellipsoid(bm, cx, cy, cz, rx, ry, rz, heading, pitch, roll, segs):
    m = (Matrix.Translation(PL.p(cx, cy, cz)) @ Matrix.Rotation(heading, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'Y') @ Matrix.Rotation(roll, 4, 'X')
         @ Matrix.Diagonal((rx * S, ry * S, rz * S, 1.0)))
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=max(8, segs // 2), radius=1.0, matrix=m)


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


def dense(line, n):
    """The stations (u ahead, w up, half width, half height) filled in to n, evenly along u."""
    (u0, *_), (u1, *_) = line[0], line[-1]
    out = []
    j = 0
    for k in range(n):
        u = u0 + (u1 - u0) * k / (n - 1)
        while j < len(line) - 2 and line[j + 1][0] < u:
            j += 1
        (pu, pw, pr, ph), (qu, qw, qr, qh) = line[j], line[j + 1]
        t = (u - pu) / (qu - pu)
        out.append((u, pw + (qw - pw) * t, pr + (qr - pr) * t, ph + (qh - ph) * t))
    return out


def body(mats, x0, y0, z0, a, line, segs):
    """A smooth body along its stations (u ahead, w up, half width, half height), turned to face a at (x0, y0,
    z0); its bands between stations taking the materials in turn, its ends closed."""
    n = len(line)

    def ring(bm, i):
        u, w, rw, rh = line[i]
        pu, pw, *_ = line[max(0, i - 1)]
        qu, qw, *_ = line[min(n - 1, i + 1)]
        L = math.hypot(qu - pu, qw - pw)
        tu, tw = (qu - pu) / L, (qw - pw) / L
        pts = []
        for k in range(segs):
            f = 2 * math.pi * k / segs
            x, y = local(x0, y0, a, u - rh * math.sin(f) * tw, rw * math.cos(f))
            pts.append(bm.verts.new(PL.p(x, y, z0 + w + rh * math.sin(f) * tu)))
        return pts

    bands = itertools.cycle(mats)
    for i in range(n - 1):
        bm = part(next(bands))
        r0, r1 = ring(bm, i), ring(bm, i + 1)
        for k in range(segs):
            bm.faces.new((r0[k], r0[(k + 1) % segs], r1[(k + 1) % segs], r1[k]))
    for i, d in ((0, -1.0), (n - 1, 1.0)):
        bm = part(mats[0])
        rr = ring(bm, i)
        u, w, rw, rh = line[i]
        tx, ty = local(x0, y0, a, u + d * 0.6 * min(rw, rh), 0.0)
        tip = bm.verts.new(PL.p(tx, ty, z0 + w))
        for k in range(segs):
            bm.faces.new((rr[k], rr[(k + 1) % segs], tip))


def legs(mat, hoof, x0, y0, z0, a, front, back, spread, top, r0, r1):
    """Four legs, each reaching down to the ground under it, so a beast stands true on a slope."""
    for u in (front, back):
        for v in (-spread, spread):
            x, y = local(x0, y0, a, u, v)
            g = H(x, y)
            limb(part(mat), (x, y, z0 + top), (x, y, g), r0, r1, 8)
            ellipsoid(part(hoof), x, y, g + 0.04, r1 * 1.2, r1 * 1.2, 0.05, a, 0.0, 0.0, 8)


ELEPHANT = ((-1.7, 2.0, 0.3, 0.35), (-1.5, 2.0, 0.85, 0.95), (-0.7, 2.15, 1.0, 1.08), (0.3, 2.3, 0.98, 1.08), (0.95, 2.4, 0.78, 0.92), (1.25, 2.45, 0.3, 0.4))


def elephant(x0, y0, a, s):
    """An African elephant drawn s of its size, drinking: its great body on pillar legs, the high domed head,
    wide ears spread, tusks curving forward, its trunk reaching down to the water and curling in it."""
    z0 = H(x0, y0)
    body((M['mgElephant'],), x0, y0, z0, a, dense(tuple((u * s, w * s, rw * s, rh * s) for u, w, rw, rh in ELEPHANT), 12), 20)
    for u in (0.75, -1.05):
        for v in (-0.5, 0.5):
            x, y = local(x0, y0, a, u * s, v * s)
            limb(part(M['mgElephant']), (x, y, z0 + 2.0 * s), (x, y, H(x, y)), 0.34 * s, 0.3 * s, 14)
    hx, hy = local(x0, y0, a, 1.55 * s, 0.0)
    ellipsoid(part(M['mgElephant']), hx, hy, z0 + 2.65 * s, 0.62 * s, 0.56 * s, 0.68 * s, a, 0.0, 0.0, 18)
    for v in (-1.0, 1.0):                                          # the ears, spread, and the tusks
        ex, ey = local(x0, y0, a, 1.3 * s, 0.72 * v * s)
        ellipsoid(part(M['mgElephant']), ex, ey, z0 + 2.55 * s, 0.1 * s, 0.62 * s, 0.78 * s, a + 0.35 * v, 0.0, -0.1 * v, 14)
        bx, by = local(x0, y0, a, 1.85 * s, 0.24 * v * s)
        ox, oy = local(x0, y0, a, 2.35 * s, 0.3 * v * s)
        limb(part(M['mgIvory']), (bx, by, z0 + 2.1 * s), (ox, oy, z0 + 1.75 * s), 0.075 * s, 0.025 * s, 8)
    pts = []
    top = z0 + 2.35 * s
    for t in (0.0, 0.25, 0.5, 0.75, 1.0):
        u = (2.0 + 0.15 * t + 0.35 * t ** 4) * s
        pts.append((*local(x0, y0, a, u, 0.0), top + (W + 0.05 - top) * t ** 1.3))
    for i in range(4):
        limb(part(M['mgElephant']), pts[i], pts[i + 1], (0.24 - 0.04 * i) * s, (0.2 - 0.04 * i) * s, 12)
    tx, ty = local(x0, y0, a, -1.72 * s, 0.0)
    ex, ey = local(x0, y0, a, -1.85 * s, 0.0)
    limb(part(M['mgElephant']), (tx, ty, z0 + 2.1 * s), (ex, ey, z0 + 1.1 * s), 0.05 * s, 0.03 * s, 6)


def giraffe(x0, y0, a, browse):
    """A Kordofan giraffe: long legs, sloping back, its long neck reaching up (browse 1 stretching up and
    forward into a crown), the small head with its ossicones; its coat in pale patches."""
    z0 = H(x0, y0)
    body((M['mgGiraffe'],), x0, y0, z0, a, ((-0.95, 2.0, 0.1, 0.12), (-0.82, 2.02, 0.32, 0.4), (-0.3, 2.12, 0.38, 0.48), (0.3, 2.3, 0.4, 0.55),
                                            (0.72, 2.45, 0.3, 0.44), (0.88, 2.55, 0.12, 0.16)), 16)
    for u, top in ((0.5, 2.2), (-0.65, 2.0)):
        for v in (-0.2, 0.2):
            x, y = local(x0, y0, a, u, v)
            g = H(x, y)
            limb(part(M['mgGiraffe']), (x, y, z0 + top), (x, y, g + 1.0), 0.11, 0.07, 8)
            limb(part(M['mgGiraffeLeg']), (x, y, g + 1.02), (x, y, g), 0.07, 0.055, 8)
    nx, ny = local(x0, y0, a, 0.62, 0.0)
    hx, hy = local(x0, y0, a, 1.25 + 0.5 * browse, 0.0)
    hz = 4.6 + 0.2 * browse
    limb(part(M['mgGiraffe']), (nx, ny, z0 + 2.55), (hx, hy, z0 + hz - 0.1), 0.26, 0.12, 12)
    fx, fy = local(x0, y0, a, 1.42 + 0.5 * browse, 0.0)
    ellipsoid(part(M['mgGiraffe']), fx, fy, z0 + hz, 0.32, 0.12, 0.14, a, 0.45 - 0.3 * browse, 0.0, 12)
    for v in (-1.0, 1.0):
        ox, oy = local(x0, y0, a, 1.28 + 0.5 * browse, 0.07 * v)
        limb(part(M['mgGiraffeLeg']), (ox, oy, z0 + hz + 0.1), (ox, oy, z0 + hz + 0.32), 0.03, 0.025, 6)   # ossicones
        ex, ey = local(x0, y0, a, 1.22 + 0.5 * browse, 0.17 * v)
        ellipsoid(part(M['mgGiraffe']), ex, ey, z0 + hz + 0.08, 0.05, 0.12, 0.04, a, 0.0, 0.0, 8)
    tx, ty = local(x0, y0, a, -0.97, 0.0)
    ex, ey = local(x0, y0, a, -1.05, 0.0)
    limb(part(M['mgGiraffe']), (tx, ty, z0 + 2.0), (ex, ey, z0 + 1.1), 0.03, 0.02, 6)
    ellipsoid(part(M['mgDark']), ex, ey, z0 + 1.0, 0.05, 0.05, 0.14, a, 0.0, 0.0, 8)


def buffalo(x0, y0, a, graze):
    """An African buffalo: heavy and near black, deep in the chest, its horns meeting in a boss on its brow,
    sweeping down and out and curling up at their tips; graze 1 with its head down to the grass."""
    z0 = H(x0, y0)
    body((M['mgBuffalo'],), x0, y0, z0, a, ((-1.2, 0.98, 0.14, 0.16), (-1.05, 0.98, 0.42, 0.45), (-0.4, 1.0, 0.5, 0.5), (0.3, 1.05, 0.52, 0.55),
                                            (0.75, 1.08, 0.42, 0.52), (0.92, 1.1, 0.18, 0.26)), 14)
    legs(M['mgBuffalo'], M['mgDark'], x0, y0, z0, a, 0.6, -0.8, 0.25, 0.95, 0.12, 0.08)
    hz = 1.15 - 0.65 * graze
    nx, ny = local(x0, y0, a, 0.8, 0.0)
    hx, hy = local(x0, y0, a, 1.3, 0.0)
    limb(part(M['mgBuffalo']), (nx, ny, z0 + 1.25), (hx, hy, z0 + hz + 0.1), 0.3, 0.22, 10)
    ellipsoid(part(M['mgBuffalo']), hx + 0.12 * math.cos(a), hy + 0.12 * math.sin(a), z0 + hz, 0.36, 0.2, 0.22, a, 0.9 + 0.4 * graze, 0.0, 12)
    bx, by = local(x0, y0, a, 1.25, 0.0)
    ellipsoid(part(M['mgHorn']), bx, by, z0 + hz + 0.2, 0.14, 0.24, 0.07, a, 0.0, 0.0, 10)   # the boss
    for v in (-1.0, 1.0):
        ox, oy = local(x0, y0, a, 1.22, 0.5 * v)
        tx, ty = local(x0, y0, a, 1.32, 0.6 * v)
        limb(part(M['mgHorn']), (bx, by, z0 + hz + 0.2), (ox, oy, z0 + hz + 0.02), 0.07, 0.05, 8)
        limb(part(M['mgHorn']), (ox, oy, z0 + hz + 0.02), (tx, ty, z0 + hz + 0.28), 0.05, 0.015, 8)
        ex, ey = local(x0, y0, a, 1.1, 0.3 * v)
        ellipsoid(part(M['mgBuffalo']), ex, ey, z0 + hz + 0.05, 0.06, 0.16, 0.1, a, 0.0, 0.0, 8)   # its drooping ears
    tx, ty = local(x0, y0, a, -1.22, 0.0)
    ex, ey = local(x0, y0, a, -1.3, 0.0)
    limb(part(M['mgBuffalo']), (tx, ty, z0 + 1.05), (ex, ey, z0 + 0.4), 0.04, 0.05, 6)


def rhino(x0, y0, a):
    """A black rhino: a heavy grey barrel on short thick legs, its head held low, two horns on its snout, the
    longer in front, its pointed upper lip, its ears up."""
    z0 = H(x0, y0)
    body((M['mgRhino'],), x0, y0, z0, a, ((-1.4, 0.95, 0.15, 0.18), (-1.25, 0.95, 0.55, 0.55), (-0.5, 0.97, 0.65, 0.62), (0.3, 1.0, 0.63, 0.62),
                                          (0.85, 1.0, 0.5, 0.55), (1.05, 0.98, 0.25, 0.3)), 16)
    legs(M['mgRhino'], M['mgDark'], x0, y0, z0, a, 0.65, -0.9, 0.33, 0.7, 0.2, 0.16)
    hx, hy = local(x0, y0, a, 1.55, 0.0)
    ellipsoid(part(M['mgRhino']), hx, hy, z0 + 0.85, 0.6, 0.3, 0.32, a, 0.35, 0.0, 14)
    lx, ly = local(x0, y0, a, 2.1, 0.0)
    ellipsoid(part(M['mgRhino']), lx, ly, z0 + 0.62, 0.12, 0.1, 0.1, a, 0.0, 0.0, 8)
    fx, fy = local(x0, y0, a, 1.98, 0.0)
    gx, gy = local(x0, y0, a, 2.12, 0.0)
    limb(part(M['mgRhinoHorn']), (fx, fy, z0 + 0.86), (gx, gy, z0 + 1.45), 0.11, 0.02, 10)
    fx, fy = local(x0, y0, a, 1.72, 0.0)
    gx, gy = local(x0, y0, a, 1.74, 0.0)
    limb(part(M['mgRhinoHorn']), (fx, fy, z0 + 1.0), (gx, gy, z0 + 1.28), 0.08, 0.02, 8)
    for v in (-1.0, 1.0):
        ex, ey = local(x0, y0, a, 1.18, 0.2 * v)
        ellipsoid(part(M['mgRhino']), ex, ey, z0 + 1.28, 0.05, 0.08, 0.14, a, 0.0, 0.0, 8)
    tx, ty = local(x0, y0, a, -1.42, 0.0)
    ex, ey = local(x0, y0, a, -1.5, 0.0)
    limb(part(M['mgRhino']), (tx, ty, z0 + 1.1), (ex, ey, z0 + 0.6), 0.04, 0.03, 6)


def lioness(x0, y0, a, turn):
    """A lioness lying in the shade, her forelegs stretched out before her, her head up and turned by turn,
    her tail along the ground to its dark tuft."""
    z0 = H(x0, y0)
    body((M['mgLion'],), x0, y0, z0, a, ((-0.85, 0.34, 0.12, 0.12), (-0.75, 0.36, 0.3, 0.27), (-0.2, 0.4, 0.33, 0.3), (0.35, 0.45, 0.3, 0.33),
                                         (0.6, 0.5, 0.2, 0.25)), 14)
    for v in (-0.15, 0.15):
        sx, sy = local(x0, y0, a, 0.5, v)
        fx, fy = local(x0, y0, a, 1.15, v)
        limb(part(M['mgLion']), (sx, sy, z0 + 0.2), (fx, fy, z0 + 0.08), 0.09, 0.07, 8)
    hx, hy = local(x0, y0, a, 0.85, 0.0)
    ellipsoid(part(M['mgLion']), hx, hy, z0 + 0.82, 0.27, 0.2, 0.2, a + turn, 0.0, 0.0, 12)
    mx, my = local(hx, hy, a + turn, 0.24, 0.0)
    ellipsoid(part(M['mgLion']), mx, my, z0 + 0.75, 0.13, 0.11, 0.1, a + turn, 0.0, 0.0, 10)
    nx, ny = local(hx, hy, a + turn, 0.36, 0.0)
    ellipsoid(part(M['mgLionDark']), nx, ny, z0 + 0.78, 0.04, 0.05, 0.035, a + turn, 0.0, 0.0, 6)
    for v in (-1.0, 1.0):
        ex, ey = local(hx, hy, a + turn, -0.05, 0.14 * v)
        ellipsoid(part(M['mgLion']), ex, ey, z0 + 1.0, 0.04, 0.06, 0.07, a + turn, 0.0, 0.0, 6)
    tx, ty = local(x0, y0, a, -0.85, 0.0)
    ex, ey = local(x0, y0, a, -1.5, 0.45)
    limb(part(M['mgLion']), (tx, ty, z0 + 0.3), (ex, ey, z0 + 0.05), 0.05, 0.035, 6)
    ellipsoid(part(M['mgLionDark']), ex, ey, z0 + 0.06, 0.12, 0.06, 0.06, a + 0.6, 0.0, 0.0, 8)


def hippo(x0, y0, a):
    """A hippopotamus wallowing: only its broad back, the top of its head, its eyes, ears and nostrils
    out of the water."""
    ellipsoid(part(M['mgHippo']), x0, y0, W - 0.35, 1.6, 0.8, 0.6, a, 0.0, 0.0, 18)
    hx, hy = local(x0, y0, a, 1.65, 0.0)
    ellipsoid(part(M['mgHippo']), hx, hy, W - 0.12, 0.7, 0.5, 0.36, a, 0.0, 0.0, 14)
    mx, my = local(x0, y0, a, 2.2, 0.0)
    ellipsoid(part(M['mgHippo']), mx, my, W - 0.05, 0.4, 0.46, 0.26, a, 0.0, 0.0, 12)
    for v in (-1.0, 1.0):
        ex, ey = local(x0, y0, a, 1.4, 0.3 * v)
        ellipsoid(part(M['mgHippo']), ex, ey, W + 0.3, 0.06, 0.07, 0.1, a, 0.0, 0.0, 8)
        ox, oy = local(x0, y0, a, 1.75, 0.24 * v)
        ellipsoid(part(M['mgHippo']), ox, oy, W + 0.2, 0.09, 0.08, 0.08, a, 0.0, 0.0, 8)
        nx, ny = local(x0, y0, a, 2.42, 0.15 * v)
        ellipsoid(part(M['mgHippo']), nx, ny, W + 0.17, 0.07, 0.07, 0.06, a, 0.0, 0.0, 8)


def acacia(x0, y0, h, r, seed):
    """An umbrella thorn: a slim trunk forking into a few rising limbs under a broad flat crown."""
    tr = random.Random(seed)
    z0 = H(x0, y0)
    fx, fy, fz = x0 + tr.uniform(-0.3, 0.3), y0 + tr.uniform(-0.3, 0.3), z0 + 0.45 * h
    limb(part(M['mgBark']), (x0, y0, z0 - 0.2), (fx, fy, fz), 0.24, 0.17, 10)
    for k in range(4):
        b = 2 * math.pi * k / 4 + tr.uniform(-0.3, 0.3)
        limb(part(M['mgBark']), (fx, fy, fz), (fx + 0.45 * r * math.cos(b), fy + 0.45 * r * math.sin(b), z0 + 0.88 * h), 0.14, 0.07, 8)
    blobs = []
    for _ in range(11):
        b, dd = tr.uniform(0.0, 2 * math.pi), r * math.sqrt(tr.uniform(0.0, 0.7))
        blobs.append((PL.p(x0 + dd * math.cos(b), y0 + dd * math.sin(b), z0 + h + tr.uniform(-0.15, 0.15)), r * tr.uniform(0.38, 0.5) * S, 0.32))
    blob_cloud(f'acacia{seed}', M['mgAcacia'], blobs, subdivisions=3)


def broadleaf(x0, y0, h, r, seed):
    """A broadleaf tree of the wooded savanna: a short stout trunk under a broad rounded crown."""
    tr = random.Random(seed)
    z0 = H(x0, y0)
    limb(part(M['mgBark']), (x0, y0, z0 - 0.2), (x0, y0, z0 + 0.6 * h), 0.3, 0.2, 10)
    for k in range(3):
        b = 2 * math.pi * k / 3 + tr.uniform(-0.4, 0.4)
        limb(part(M['mgBark']), (x0, y0, z0 + 0.5 * h), (x0 + 0.35 * r * math.cos(b), y0 + 0.35 * r * math.sin(b), z0 + 0.8 * h), 0.16, 0.08, 8)
    blobs = [(PL.p(x0, y0, z0 + 0.88 * h), 0.75 * r * S, 0.72)]
    for k in range(6):
        b = 2 * math.pi * k / 6 + tr.uniform(-0.3, 0.3)
        dd = r * tr.uniform(0.4, 0.5)
        blobs.append((PL.p(x0 + dd * math.cos(b), y0 + dd * math.sin(b), z0 + 0.8 * h + tr.uniform(-0.2, 0.3)), r * tr.uniform(0.5, 0.6) * S, 0.7))
    blob_cloud(f'broadleaf{seed}', M['mgBroadleaf'], blobs, subdivisions=3)


def mound(x0, y0, h, r, seed):
    """A termite mound of red-brown earth: a lumpy cone, a turret or two on its shoulder."""
    bm = part(M['mgMound'])
    made = bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=r, radius2=0.3 * r, depth=h, matrix=Matrix.Translation((0.0, 0.0, 0.5 * h)))
    z0 = H(x0, y0) - 0.15
    for v in made['verts']:
        c = v.co
        k = 1.0 + 0.16 * noise.noise((c.x * 1.5 + seed, c.y * 1.5, c.z * 1.5))
        v.co = PL.p(x0 + c.x * k, y0 + c.y * k, z0 + c.z)
    tx, ty = local(x0, y0, seed, 0.45 * r, 0.0)
    limb(bm, (tx, ty, z0 + 0.4 * h), (tx, ty, z0 + 0.95 * h), 0.3 * r, 0.12 * r, 10)


# ------------------------------------------------------------------ the buttes: weathered sandstone on their scree, scrub and small trees on their bare caps
def profile(br):
    """One block of a butte's wall from its foot up, as (how far in from the plan's outline in metres, how
    high as a share of the butte's height): its own undercut at the foot, ledges where its beds step back
    at their own heights, and its caprock overhanging."""
    po = br.uniform(-0.6, 0.35)                                   # the whole block standing out as a pillar, or set back
    u0 = br.uniform(0.25, 0.6)
    f1, f2, f3, fc = br.uniform(0.36, 0.42), br.uniform(0.5, 0.64), br.uniform(0.72, 0.82), br.uniform(0.89, 0.93)
    s2, s3, oc = br.uniform(0.1, 0.8), br.uniform(0.0, 0.45), br.uniform(0.05, 0.4)
    ft = br.uniform(0.97, 1.02)
    return ((po + 0.35, 0.2), (po + u0, 0.31), (po + u0, f1 - 0.03), (po, f1), (po + 0.15, f2 - 0.005),
            (po + 0.15 + s2, f2 + 0.005), (po + 0.3 + s2, f3 - 0.005), (po + 0.3 + s2 + s3, f3 + 0.005),
            (po + 0.42 + s2 + s3, fc - 0.004), (po + 0.42 + s2 + s3 - oc, fc + 0.004), (po + 0.5 + s2 + s3 - oc, ft - 0.02),
            (po + 0.7 + s2 + s3 - oc, ft))


def cap(X, Y, base, h, seed):
    """How high a butte's bare cap stands at (X, Y), gently uneven."""
    return base + 1.005 * h + 0.25 * noise.noise((X / 3.0, Y / 3.0, seed))


ROCKS = bmesh.new()


def fallen(x0, y0, size, br):
    """A block fallen from the walls: a rough box tipped where it landed, half sunk in the scree."""
    made = bmesh.ops.create_cube(ROCKS, size=1.0)
    m = (Matrix.Translation(PL.p(x0, y0, H(x0, y0) + 0.05 * size)) @ Matrix.Rotation(br.uniform(0.0, math.pi), 4, 'Z')
         @ Matrix.Rotation(br.uniform(-0.35, 0.35), 4, 'X') @ Matrix.Diagonal((1.5 * size * S, size * S, 0.7 * size * S, 1.0)))
    for v in made['verts']:
        v.co = m @ (v.co + Vector((br.uniform(-0.1, 0.1), br.uniform(-0.1, 0.1), br.uniform(-0.1, 0.1))))


for cx, cy, rx, ry, h, seed in MESAS:
    R = OUTLINE[seed]
    br = random.Random(int(seed) + 50)
    base = H(cx, cy) - mesa(cx, cy)                               # the plain under the butte
    pts, dirs = [], []
    for i in range(NA):
        a = 2 * math.pi * i / NA
        ox, oy = rx * R[i] * math.cos(a), ry * R[i] * math.sin(a)
        pts.append((cx + ox, cy + oy))
        dirs.append((ox / math.hypot(ox, oy), oy / math.hypot(ox, oy)))
    run = list(itertools.accumulate(math.dist(pts[i - 1], pts[i]) for i in range(NA)))   # how far round the foot
    P = run[-1]
    joints, u = [], br.uniform(0.8, 2.0)                          # the vertical joints splitting the walls into blocks
    while u < P - 1.4:
        joints.append(u)
        u += br.uniform(1.4, 4.2)
    cracks = [(br.uniform(0.3, 1.1), br.uniform(0.18, 0.45), br.choice((0.2, 0.2, 0.4, 0.55, 0.7))) for _ in joints]   # each joint's crack: how deep, how wide, how low it reaches
    blocks = [profile(br) for _ in joints]
    bm = bmesh.new()
    rings, lips = [], []
    for i in range(NA):
        x0, y0 = pts[i]
        dx, dy = dirs[i]
        u = run[i]
        g, depth, wide, low = min((min(abs(u - ju), P - abs(u - ju)), depth, wide, low) for ju, (depth, wide, low) in zip(joints, cracks))
        fx, fy = cx + 1.07 * (x0 - cx), cy + 1.07 * (y0 - cy)
        ring = [bm.verts.new(PL.p(fx, fy, H(fx, fy) - 0.6))]       # sunk in the scree
        for inset, f in blocks[bisect.bisect_right(joints, u) % len(joints)]:
            z = f * h
            inset += (depth * sst(wide, 0.0, g) * sst(low, low + 0.08, f)
                      + 0.18 * noise.noise((u / 0.45, z / 2.5, seed)) + 0.35 * noise.noise((u / 2.2, z / 6.0, seed + 0.5)))
            ring.append(bm.verts.new(PL.p(x0 - inset * dx, y0 - inset * dy, base + z)))
        lx, ly = x0 - inset * dx, y0 - inset * dy                 # the cap's lip, the last of the wall's stations
        lips.append((lx, ly))
        for t in (0.82, 0.55, 0.25):                              # the cap, bare rock
            X, Y = cx + t * (lx - cx), cy + t * (ly - cy)
            ring.append(bm.verts.new(PL.p(X, Y, cap(X, Y, base, h, seed))))
        rings.append(ring)
    top = bm.verts.new(PL.p(cx, cy, cap(cx, cy, base, h, seed)))
    LIP = 12
    for i in range(NA):
        ra, rb = rings[i], rings[(i + 1) % NA]
        for j in range(LIP):
            bm.faces.new((ra[j], rb[j], rb[j + 1], ra[j + 1]))
        for j in range(LIP, len(ra) - 1):
            bm.faces.new((ra[j], rb[j], rb[j + 1], ra[j + 1])).material_index = 1
        bm.faces.new((ra[-1], rb[-1], top)).material_index = 1
    multi(f'butte{int(seed)}', bm, [M['mgSand'], M['mgCap']], smooth=True).data.set_sharp_from_angle(angle=math.radians(40.0))
    for _ in range(8):                                            # blocks fallen from the walls, lying in the scree
        (ox, oy), t = pts[br.randrange(NA)], br.uniform(1.1, 1.5)
        X, Y = cx + t * (ox - cx), cy + t * (oy - cy)
        size = br.uniform(0.5, 1.2)
        if PL.r(X, Y) < PL.reach - 2.0 * size:
            fallen(X, Y, size, br)
    scrub, crowns = [], []
    for _ in range(7):                                            # scrub in low clumps on the cap, bare rock between
        lx, ly = lips[br.randrange(NA)]
        t = br.uniform(0.1, 0.72)
        X, Y = cx + t * (lx - cx), cy + t * (ly - cy)
        for _ in range(br.randint(5, 7)):
            sx, sy = X + br.uniform(-0.8, 0.8), Y + br.uniform(-0.8, 0.8)
            scrub.append((PL.p(sx, sy, cap(sx, sy, base, h, seed) + 0.15), br.uniform(0.45, 0.7) * S, 0.85))
    for _ in range(3):                                            # and a few small trees
        lx, ly = lips[br.randrange(NA)]
        t = br.uniform(0.1, 0.6)
        X, Y = cx + t * (lx - cx), cy + t * (ly - cy)
        z0 = cap(X, Y, base, h, seed)
        limb(part(M['mgBark']), (X, Y, z0 - 0.1), (X, Y, z0 + 1.6), 0.13, 0.08, 8)
        b = br.uniform(0.0, 2 * math.pi)
        crowns.append((PL.p(X, Y, z0 + 2.2), br.uniform(1.2, 1.4) * S, 0.7))
        crowns.append((PL.p(X + 0.7 * math.cos(b), Y + 0.7 * math.sin(b), z0 + 1.95), 0.8 * S, 0.75))
    blob_cloud(f'scrub{int(seed)}', M['mgScrub'], scrub, subdivisions=3)
    blob_cloud(f'capTrees{int(seed)}', M['mgCapTree'], crowns, subdivisions=3)
finish('fallenBlocks', ROCKS, M['mgSand'], bevel=0.12 * S, segments=2, smooth_sides=False)

# ------------------------------------------------------------------ trees and termite mounds over the savanna
ACACIAS = ((8.2, 13.5, 6.0, 3.6), (-28.5, 8.0, 5.0, 2.8), (25.0, 9.0, 5.0, 3.0), (-7.0, -24.0, 5.5, 3.4), (5.0, -26.5, 4.8, 3.0))
for k, (x, y, h, r) in enumerate(ACACIAS):
    acacia(x, y, h, r, 60 + k)
SHADE = (16.0, -19.0)                                             # the lionesses' tree
for k, (x, y, h, r) in enumerate((SHADE + (6.5, 3.2), (-4.0, 9.5, 6.8, 3.0), (26.0, -8.0, 5.8, 2.7), (-14.0, 9.5, 6.2, 2.8))):
    broadleaf(x, y, h, r, 80 + k)
for k, (x, y, h, r) in enumerate(MOUNDS):
    mound(x, y, h, r, 3.0 + k)

# ------------------------------------------------------------------ the ranger post: a plastered house under a tin roof, the lookout tower, the pickup
PX, PY, PA = -18.0, -20.5, 0.35
pz = max(H(*local(PX, PY, PA, u, v)) for u in (-2.6, 2.6) for v in (-1.9, 1.9)) + 0.1
K.turned_box('plaster', PX, PY, 5.0, 3.6, pz - 0.6, pz + 2.6, PA)
for u, w in ((-1.4, 0.9), (1.4, 0.9)):                            # the windows on its front, the door between
    wx, wy = local(PX, PY, PA, u, -1.82)
    K.turned_box('door', wx, wy, w, 0.08, pz + 1.0, pz + 1.8, PA)
dx, dy = local(PX, PY, PA, 0.0, -1.82)
K.turned_box('door', dx, dy, 0.95, 0.08, pz, pz + 2.0, PA)


def gable(cx, cy, a, L, D, z0, rise):
    """A tin gable roof, L long and D deep under its eaves at z0, its ridge along its length; the gable ends plastered."""
    tin, wall = TIN, part(M['mgPlaster'])
    e = [tin.verts.new(PL.p(*local(cx, cy, a, u, v), z0)) for u, v in ((-L / 2, -D / 2), (L / 2, -D / 2), (L / 2, D / 2), (-L / 2, D / 2))]
    r = [tin.verts.new(PL.p(*local(cx, cy, a, u, 0.0), z0 + rise)) for u in (-L / 2, L / 2)]
    tin.faces.new((e[0], e[1], r[1], r[0]))
    tin.faces.new((e[2], e[3], r[0], r[1]))
    for u in (0.4 - 0.5 * L, 0.5 * L - 0.4):
        g = [wall.verts.new(PL.p(*local(cx, cy, a, u, v), z)) for v, z in ((-D / 2 + 0.55, z0 + 0.1), (D / 2 - 0.55, z0 + 0.1), (0.0, z0 + rise - 0.1))]
        wall.faces.new(g)


TIN = bmesh.new()                                                 # the tin roofs, their planes kept flat
gable(PX, PY, PA, 5.8, 4.6, pz + 2.5, 1.1)
TX, TY = local(PX, PY, PA, 4.6, 1.2)                              # the lookout tower
TOP = 6.0
tz = H(TX, TY)
for u in (-1.0, 1.0):
    for v in (-1.0, 1.0):
        bx, by = local(TX, TY, PA, u * 1.15, v * 1.15)
        ox, oy = local(TX, TY, PA, u, v)
        limb(part(M['mgWood']), (bx, by, H(bx, by) - 0.2), (ox, oy, tz + TOP + 1.2), 0.1, 0.08, 8)
for u, v, p, q in ((-1.0, -1.0, 1.0, -1.0), (1.0, -1.0, 1.0, 1.0), (1.0, 1.0, -1.0, 1.0), (-1.0, 1.0, -1.0, -1.0)):   # cross braces on each side
    ax, ay = local(TX, TY, PA, u * 1.1, v * 1.1)
    bx, by = local(TX, TY, PA, p * 1.05, q * 1.05)
    limb(part(M['mgWood']), (ax, ay, tz + 0.6), (bx, by, tz + TOP - 0.4), 0.05, 0.05, 6)
K.turned_box('wood', TX, TY, 2.6, 2.6, tz + TOP - 0.15, tz + TOP, PA)
for u, v, w, d in ((0.0, -1.25, 2.6, 0.08), (0.0, 1.25, 2.6, 0.08), (-1.25, 0.0, 0.08, 2.6)):   # the platform's rails, open at the ladder
    rx, ry = local(TX, TY, PA, u, v)
    K.turned_box('wood', rx, ry, w, d, tz + TOP + 0.85, tz + TOP + 0.95, PA)
eaves = [TIN.verts.new(PL.p(*local(TX, TY, PA, u, v), tz + TOP + 1.9)) for u, v in ((-1.6, -1.6), (1.6, -1.6), (1.6, 1.6), (-1.6, 1.6))]
apex = TIN.verts.new(PL.p(TX, TY, tz + TOP + 2.8))          # its pyramid roof
for k in range(4):
    TIN.faces.new((eaves[k], eaves[(k + 1) % 4], apex))
finish('tinRoofs', TIN, M['mgTin'], smooth_sides=False)
for u, v in ((-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)):
    ox, oy = local(TX, TY, PA, u, v)
    limb(part(M['mgWood']), (ox, oy, tz + TOP + 1.1), (ox, oy, tz + TOP + 1.95), 0.06, 0.06, 6)
lz = H(*local(TX, TY, PA, 1.9, 0.0))                              # the ladder up its far side from the house, leaning in to the platform
for v in (-0.35, 0.35):
    lx, ly = local(TX, TY, PA, 1.9, v)
    ox, oy = local(TX, TY, PA, 1.3, v)
    limb(part(M['mgWood']), (lx, ly, lz - 0.1), (ox, oy, tz + TOP + 0.4), 0.05, 0.05, 6)
for k in range(1, 12):
    t = k / 12
    cx, cy = local(TX, TY, PA, 1.9 - 0.6 * t, 0.0)
    rz = lz + (tz + TOP + 0.4 - lz) * t
    K.turned_box('wood', cx, cy, 0.05, 0.75, rz - 0.03, rz + 0.03, PA)

CX = -23.0                                                        # the rangers' olive pickup on the track
CY, CA = track(CX), math.atan(2.5 / 12.0 * math.cos(CX / 12.0)) + 0.1
cz = H(CX, CY)
K.turned_box('truck', CX, CY, 5.0, 1.9, cz + 0.55, cz + 1.25, CA)
fx, fy = local(CX, CY, CA, 0.85, 0.0)
K.turned_box('truck', fx, fy, 1.6, 1.86, cz + 1.25, cz + 1.95, CA)
K.turned_box('glass', fx, fy, 1.4, 1.9, cz + 1.35, cz + 1.85, CA)
gx, gy = local(CX, CY, CA, 1.55, 0.0)
K.turned_box('glass', gx, gy, 0.12, 1.7, cz + 1.3, cz + 1.85, CA)
for v in (-0.9, 0.9):                                             # the load bed's sides
    sx, sy = local(CX, CY, CA, -1.3, v)
    K.turned_box('truck', sx, sy, 2.3, 0.08, cz + 1.25, cz + 1.65, CA)
bx, by = local(CX, CY, CA, -2.45, 0.0)
K.turned_box('truck', bx, by, 0.08, 1.88, cz + 1.25, cz + 1.65, CA)
gx, gy = local(CX, CY, CA, 2.52, 0.0)
K.turned_box('dark', gx, gy, 0.1, 1.9, cz + 0.5, cz + 1.15, CA)  # the bull bar
for u in (1.6, -1.6):
    for v in (-0.88, 0.88):
        wx, wy = local(CX, CY, CA, u, v)
        ox, oy = local(CX, CY, CA, u, v + math.copysign(0.25, v))
        limb(part(M['mgTyre']), (wx, wy, cz + 0.42), (ox, oy, cz + 0.42), 0.42, 0.42, 16)

# ------------------------------------------------------------------ the animals
def spot(s, v):
    """The point v metres to the left of the river's line s metres along it, and the heading from there back
    toward the line."""
    fx, fy, nx, ny, _, _ = FRAME[round(s / DS)]
    return fx + v * nx, fy + v * ny, math.atan2(-v * ny, -v * nx)


def shore(s, way):
    """How far out from the river's line its water's edge lies s metres along it, to its left (way 1) or right (−1)."""
    fx, fy, nx, ny, _, _ = FRAME[round(s / DS)]
    v = 0.5
    while H(fx + way * v * nx, fy + way * v * ny) < W:
        v += 0.05
    return v


CLEAR = [(PX, PY, 5.0), (TX, TY, 2.2), (CX, CY, 3.5), (*SHADE, 3.5), (-2.0, -18.5, 2.2)]   # where nothing grows over the animals and the post


def clear(X, Y):
    return all(math.hypot(X - qx, Y - qy) > r for qx, qy, r in CLEAR)


for s, size, turn in ((40.0, 1.0, 0.3), (53.0, 0.95, -0.4), (46.5, 0.55, 0.3)):   # elephants drinking at the sand bar on the far bank, their calf between them
    x, y, a = spot(s, shore(s, 1.0) + 2.3 * size)
    elephant(x, y, a + turn, size)
    CLEAR.append((x, y, 3.5))
for s, v, a in ((60.5, -0.6, 0.4), (63.5, 0.5, 3.3), (66.0, -1.3, 2.6)):   # hippos wallowing in the bend
    x, y, _ = spot(s, v)
    hippo(x, y, a)
    CLEAR.append((x, y, 2.5))
giraffe(10.6, 11.4, math.atan2(13.5 - 11.4, 8.2 - 10.6), 1.0)     # browsing the acacia under the buttes
giraffe(14.2, 10.8, 2.9, 0.0)
herd = []
for _ in range(4000):                                             # buffalo grazing across the near floodplain
    X, Y = rng.uniform(4.0, 21.0), rng.uniform(-12.0, -3.0)
    if len(herd) < 9 and Y > track(X) + 2.2 and wet(X, Y) > 3.0 and all(math.hypot(X - mx, Y - my) > 3.0 for mx, my, _, _ in MOUNDS) \
            and all(math.hypot(X - hx, Y - hy) > 2.8 for hx, hy in herd):
        herd.append((X, Y))
for X, Y in herd:
    buffalo(X, Y, 2.6 + rng.uniform(-0.6, 0.6), rng.choice((0.0, 1.0, 1.0)))
    CLEAR.append((X, Y, 1.6))
rhino(-2.0, -18.5, -0.4)
for (u, v), a, turn in (((-1.4, -1.6), 0.4, 0.3), ((1.5, -1.2), 2.4, -0.4), ((0.3, 1.9), -1.1, 0.5)):   # lionesses resting about the shade tree's trunk
    lioness(SHADE[0] + u, SHADE[1] + v, a, turn)

rangers = [(*local(PX, PY, PA, 0.9, -2.6), pz - 0.05), (*local(PX, PY, PA, -0.6, -2.9), pz - 0.05), (TX, TY, tz + TOP), (*local(CX, CY, CA, 0.4, -1.6), cz)]
K.people(rangers, PL.people_scale(), seed=7)


# ------------------------------------------------------------------ reed beds on the soft banks and round the oxbow pool, the golden grass in drifts of tussocks
def reeds(X, Y, n, seed):
    """A clump of reeds: tall blades fanning up out of the shallows."""
    tr = random.Random(seed)
    z0 = H(X, Y)
    if z0 < W:
        z0 = W
    for _ in range(n):
        b, lean, h = tr.uniform(0.0, 2 * math.pi), tr.uniform(0.15, 0.5), tr.uniform(1.5, 2.2)
        limb(part(tr.choice((M['mgReed'], M['mgReed'], M['mgReedPale']))), (X + 0.15 * math.cos(b), Y + 0.15 * math.sin(b), z0 - 0.1),
             (X + lean * math.cos(b), Y + lean * math.sin(b), z0 + h), 0.045, 0.006, 4)


beds = 0
for _ in range(8000):                                             # along the river's soft banks, in places
    k, v = rng.randrange(NF), rng.uniform(1.5, 5.5) * rng.choice((-1.0, 1.0))
    fx, fy, nx, ny, _, _ = FRAME[k]
    X, Y = fx + v * nx, fy + v * ny
    if beds == 45 or PL.r(X, Y) > PL.reach - 2.5:
        continue
    e, inner, outer = section(X, Y)
    if -0.4 < e < 0.6 and inner < 0.3 and outer < 0.3 and noise.noise((X / 6.0, Y / 6.0, 3.0)) > 0.15 and clear(X, Y):
        reeds(X, Y, 12, k)
        beds += 1
for _ in range(3000):                                             # along the oxbow pool's far shore, leaving its water in sight
    b, rr = rng.uniform(0.9, 2.25), OR + rng.uniform(0.6, 1.8)
    X, Y = OX + rr * math.cos(b), OY + rr * math.sin(b)
    if beds < 52 and -0.2 < oxbow(X, Y) < 0.5 and noise.noise((X / 3.0, Y / 3.0, 4.0)) > -0.1:
        reeds(X, Y, 10, 900 + beds)
        beds += 1

TUFTS = (M['mgTuftDry'], M['mgTuftDry'], M['mgTuftPale'], M['mgTuftDark'])
made = 0
for _ in range(40000):                                            # thick in drifts, thin between, green only by the water
    X, Y = rng.uniform(-33.0, 33.0), rng.uniform(-33.0, 33.0)
    drift = noise.noise((X / 7.0, Y / 7.0, 8.0)) + 0.4 * noise.noise((X / 2.5, Y / 2.5, 9.0))
    if made < 1000 and (drift > 0.05 or rng.random() < 0.05) and PL.r(X, Y) < PL.reach - 0.8 and mesa(X, Y) < 0.2 \
            and abs(Y - track(X)) > 1.6 and wet(X, Y) > 2.0 and not bare(X, Y) and clear(X, Y):
        mat = rng.choice(TUFTS)
        if wet(X, Y) < 5.5:
            mat = M['mgTuftGreen']
        z0, h = H(X, Y), rng.uniform(0.8, 1.3)
        for k in range(9):                                         # a tussock: its blades fanning out
            b = 2 * math.pi * k / 9 + rng.uniform(-0.35, 0.35)
            lean = rng.uniform(0.2, 0.45) * h
            limb(part(mat), (X + 0.08 * math.cos(b), Y + 0.08 * math.sin(b), z0 - 0.03),
                 (X + lean * math.cos(b), Y + lean * math.sin(b), z0 + h * rng.uniform(0.65, 1.0)), 0.09, 0.008, 4)
        made += 1

for mat, bm in SHAPES.items():
    finish(f'{mat.name}Shapes', bm, mat, smooth_all=True)
K.build({'plaster': M['mgPlaster'], 'door': M['mgDoor'], 'wood': M['mgWood'], 'truck': M['mgTruck'], 'glass': M['mgGlass'], 'dark': M['mgTruckDark']})

# turned a little, as the toon is
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [ground] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('manovo-gounda')
