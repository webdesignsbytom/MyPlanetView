# Mount Pelée in the high-quality look (hq.py, parts.py), laid out in metres, cut like a museum model:
# the volcano rising from its bay, its summit wholly on the tile. The broad cone climbs from the shore:
# its lower and middle slopes in grass, its forest in big rounded crowns in groves and along the
# ravines; higher up scrub, then bare grey-brown ash and rock, cut by deep ravines running down from
# the top. At the summit the crater, breached towards the town, holds the dark lava dome, and from the
# breach the pale scar of the 1902 glowing cloud runs down towards the town. A small wisp of cloud lies
# at the summit's side. At the volcano's foot, by the shore, the ruins of old Saint-Pierre: in the
# middle the shell of the old theatre on its podium, its double stair rising to its door, its walls
# roofless and broken, the stumps of its hall's columns; to its left Cyparis's cell, the little stone
# vault with its barred door; to its right the ruined church, its façade standing to a broken gable,
# its nave and apse open. The footings of the old town's houses lie round them in lawns, palms,
# breadfruit and clumps of flowering shrubs among them, gravel paths between. A promenade and a black-
# sand beach front a strip of the bay, where yoles lie at a wooden pier and fish; a few houses of the
# new town stand at the right. The slopes come down low to the rim all round; the bay meets the rim
# in a clean flat cut.
# Run: blender -b --factory-startup -P mount-pelee.py -- mount-pelee-1024.png 1024 mount-pelee.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
rng = random.Random(1902)
DC = 80.0                                                              # the tile's middle, this far back from the town's
PL = Plan(0.0105, origin=(DC * 0.53, DC * 0.848))
S = PL.S
OX, OY = PL.ox, PL.oy
ZW = -1.0                                                              # the bay's level: the town's ground is at about 0
R_EDGE = 1.495
ALONG = math.atan2(-0.53, 0.848)                                       # to the right on the picture
BACK = math.atan2(0.848, 0.53)                                         # away from the camera
SUM = (0.0, DC + 36.0)                                                 # the summit's crater, (s, d)
H = 101.0                                                              # the cone's height over the plain
BREACH = (-0.59, -0.81)                                                # the crater's breach, towards the town
ZC = H * (1.0 - 20.0 / 105.0) ** 1.6 - 11.0                            # the crater's floor
DOME = (SUM[0] + 3.0, SUM[1] + 4.0)
SCAR = (((SUM[0] + 16.0 * BREACH[0], SUM[1] + 16.0 * BREACH[1]), (-18.0, 90.0), (-24.0, 78.0), (-34.0, 66.0), (-44.0, 54.0)),   # down a ravine,
        ((-44.0, 54.0), (-57.0, 42.0), (-66.0, 32.0), (-78.0, 22.0)), ((-44.0, 54.0), (-43.0, 42.0), (-37.0, 32.0), (-31.0, 22.0)))  # then in two lobes


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def nz(a, b, c):
    return noise.noise(Vector((a, b, c)))


def st(x, y):
    """Across the picture (s) and back from the camera (d)."""
    return x * 0.848 - y * 0.53, x * 0.53 + y * 0.848


def xy(s, d):
    return s * 0.848 + d * 0.53, -s * 0.53 + d * 0.848


# ------------------------------------------------------------------ materials
def bay_water(name, base, sheen):
    """The bay's deep blue water, opaque, glossy, faintly rippled, the sky's sheen at a glancing view."""
    mat = material(name, base, 0.07, bump=0.12, bump_scale=1.0 / (2.0 * S), coat=0.4)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    weight = n.new('ShaderNodeLayerWeight')
    weight.inputs['Blend'].default_value = 0.35
    mx = n.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    mx.inputs['A'].default_value = lin(base)
    mx.inputs['B'].default_value = lin(sheen)
    l.new(weight.outputs['Facing'], mx.inputs['Factor'])
    l.new(mx.outputs['Result'], bsdf.inputs['Base Color'])
    return mat


def water_cut(name, top_colour, bottom_colour, deep, low):
    """The water in section at the tile's edge, as in a museum model: matte, darkening downwards; from
    within, the deep water going on beyond the edge."""
    mat = material(name, top_colour, 0.6)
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
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    geo = n.new('ShaderNodeNewGeometry')
    beyond = n.new('ShaderNodeBsdfDiffuse')
    beyond.inputs['Color'].default_value = lin(deep)
    face = n.new('ShaderNodeMixShader')
    l.new(geo.outputs['Backfacing'], face.inputs[0])
    l.new(bsdf.outputs[0], face.inputs[1])
    l.new(beyond.outputs[0], face.inputs[2])
    l.new(face.outputs[0], n['Material Output'].inputs['Surface'])
    return mat


def streaked(mat, dark):
    """Rain and damp streaks down weathered stone: broad, irregular, darker runs."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    bsdf = n['Principled BSDF']
    stretch = n.new('ShaderNodeVectorMath')
    stretch.operation = 'MULTIPLY'
    stretch.inputs[1].default_value = (1.0 / (0.8 * S), 1.0 / (0.8 * S), 1.0 / (5.0 * S))
    l.new(coord.outputs['Object'], stretch.inputs[0])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0
    tex.inputs['Detail'].default_value = 3.0
    l.new(stretch.outputs['Vector'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.52, (1.0, 1.0, 1.0, 1.0)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.7, lin(dark)
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    mx = n.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    mx.blend_type = 'MULTIPLY'
    mx.inputs['Factor'].default_value = 1.0
    l.new(bsdf.inputs['Base Color'].links[0].from_socket, mx.inputs['A'])
    l.new(ramp.outputs['Color'], mx.inputs['B'])
    l.new(mx.outputs['Result'], bsdf.inputs['Base Color'])
    return mat


def misty(name, colour, opacity):
    """A soft, see-through white for the wisp of cloud."""
    mat = material(name, colour, 1.0)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    clear = n.new('ShaderNodeBsdfTransparent')
    mix = n.new('ShaderNodeMixShader')
    mix.inputs[0].default_value = opacity
    l.new(clear.outputs[0], mix.inputs[1])
    l.new(n['Principled BSDF'].outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], n['Material Output'].inputs['Surface'])
    return mat


M['mpWater'] = bay_water('mpWater', '#1d5f86', '#86b9d2')
M['mpCut'] = water_cut('mpCut', '#24719a', '#0d3550', '#164a66', ZW - 2.6)
M['mpBed'] = material('mpBed', '#30454d', 0.9)
M['mpWet'] = material('mpWet', '#2e2c2a', 0.45, vary='#262422', vary_scale=1.0 / (2.0 * S))
M['mpSand'] = material('mpSand', '#4a4541', 0.95, vary='#3e3a37', vary_scale=1.0 / (1.5 * S), bump=0.3, bump_scale=1.0 / (0.2 * S))
M['mpPave'] = cavity(material('mpPave', '#a59c8e', 0.8, vary='#978e80', vary_scale=1.0 / (2.0 * S), bump=0.2, bump_scale=1.0 / (0.4 * S)), 0.03, 0.8)
M['mpLawn'] = material('mpLawn', '#6c9a3c', 0.9, vary='#5f8a35', vary_scale=1.0 / (4.0 * S), bump=0.3, bump_scale=1.0 / (0.3 * S))
M['mpGravel'] = material('mpGravel', '#c6b799', 0.9, vary='#b7a88a', vary_scale=1.0 / (1.0 * S))
M['mpFloor'] = material('mpFloor', '#3d5f2f', 0.9, vary='#34532a', vary_scale=1.0 / (3.0 * S))
M['mpCutSoil'] = material('mpCutSoil', '#5a4636', 0.95, vary='#4d3c2f', vary_scale=1.0 / (1.0 * S), bump=0.4, bump_scale=1.0 / (0.3 * S))
M['mpCutRock'] = cavity(material('mpCutRock', '#5d5852', 0.9, vary='#524d48', vary_scale=1.0 / (3.0 * S), bump=0.6, bump_scale=1.0 / (0.5 * S)), 0.05, 0.7)
M['mpCutRock2'] = cavity(material('mpCutRock2', '#6c665f', 0.9, vary='#605a54', vary_scale=1.0 / (3.0 * S), bump=0.6, bump_scale=1.0 / (0.5 * S)), 0.05, 0.7)
M['mpStone'] = cavity(streaked(material('mpStone', '#8e877c', 0.85, vary='#7b7469', vary_scale=1.0 / (1.5 * S), bump=0.6, bump_scale=1.0 / (0.25 * S)),
                                '#a59d92'), 0.05, 0.6)
M['mpStone2'] = cavity(streaked(material('mpStone2', '#b4a283', 0.85, vary='#a39174', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.3 * S)),
                                 '#b8ad9a'), 0.05, 0.6)
M['mpPodium'] = cavity(material('mpPodium', '#9b9386', 0.85, vary='#8b8376', vary_scale=1.0 / (1.5 * S), bump=0.5, bump_scale=1.0 / (0.3 * S)), 0.04, 0.6)
M['mpTiles'] = cavity(material('mpTiles', '#a8998a', 0.8, vary='#978878', vary_scale=1.0 / (1.0 * S), bump=0.3, bump_scale=1.0 / (0.25 * S)), 0.03, 0.7)
M['mpShade'] = material('mpShade', '#2a2622', 0.9)
M['mpIron'] = material('mpIron', '#2e2f30', 0.5, metallic=0.6)
M['mpLeaf'] = material('mpLeaf', '#4a8a3a', 0.85, vary='#3f7a33', vary_scale=1.0 / (1.0 * S), bump=0.4, bump_scale=1.0 / (0.2 * S))
M['mpLeafDark'] = material('mpLeafDark', '#2f6a2f', 0.85, vary='#285c28', vary_scale=1.0 / (1.5 * S), bump=0.4, bump_scale=1.0 / (0.25 * S))
M['mpRain1'] = material('mpRain1', '#2f5a2b', 0.85, vary='#284e25', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.3 * S))
M['mpRain2'] = material('mpRain2', '#3e6e32', 0.85, vary='#35602b', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.3 * S))
M['mpRain3'] = material('mpRain3', '#55833a', 0.85, vary='#4a7533', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.3 * S))
M['mpFlowerY'] = material('mpFlowerY', '#e8c13a', 0.7)
M['mpFlowerW'] = material('mpFlowerW', '#f1ede2', 0.7)
M['mpFlowerO'] = material('mpFlowerO', '#e8892f', 0.7)
M['mpPalm'] = material('mpPalm', '#4f8c3c', 0.8, vary='#457d34', vary_scale=1.0 / (0.5 * S))
M['mpScrub'] = material('mpScrub', '#7f8b48', 0.9, vary='#717d41', vary_scale=1.0 / (6.0 * S), bump=0.3, bump_scale=1.0 / (2.0 * S))
M['mpAsh'] = cavity(material('mpAsh', '#8b8279', 0.92, vary='#7a7168', vary_scale=1.0 / (7.0 * S), bump=0.35, bump_scale=1.0 / (2.5 * S)), 0.05, 0.7)
M['mpAsh2'] = cavity(material('mpAsh2', '#6f6760', 0.92, vary='#635c56', vary_scale=1.0 / (5.0 * S), bump=0.35, bump_scale=1.0 / (2.5 * S)), 0.05, 0.7)
M['mpVRock'] = cavity(material('mpVRock', '#5f5852', 0.88, vary='#544e49', vary_scale=1.0 / (4.0 * S), bump=0.6, bump_scale=1.0 / (2.0 * S)), 0.06, 0.6)
M['mpScar'] = cavity(material('mpScar', '#aea595', 0.95, vary='#9c9384', vary_scale=1.0 / (6.0 * S), bump=0.3, bump_scale=1.0 / (2.5 * S)), 0.05, 0.75)
M['mpDome'] = cavity(material('mpDome', '#55504b', 0.88, vary='#4a4541', vary_scale=1.0 / (3.0 * S), bump=0.7, bump_scale=1.0 / (1.5 * S)), 0.06, 0.55)
M['mpBlock'] = cavity(material('mpBlock', '#625b55', 0.85, vary='#56504a', vary_scale=1.0 / (1.5 * S), bump=0.5, bump_scale=1.0 / (0.8 * S)), 0.04, 0.6)
M['mpWisp'] = misty('mpWisp', '#f5f7f9', 0.35)
M['mpBoardsDeck'] = material('mpBoardsDeck', '#7a5e44', 0.8, vary='#6b5039', vary_scale=1.0 / (0.6 * S))
M['mpPost'] = material('mpPost', '#5b4634', 0.85)
M['mpBoatIn'] = material('mpBoatIn', '#8c6c4a', 0.8)
M['mpMotor'] = material('mpMotor', '#2b2b2b', 0.4)
HULLS = [material(f'mpHull{k}', c, 0.35, coat=0.4) for k, c in enumerate(('#2d6fb0', '#efc12f', '#f1f0ea', '#3a9a5e', '#2d6fb0'))]
M['mpWallY'] = material('mpWallY', '#efd47c', 0.8)
M['mpWallB'] = material('mpWallB', '#a8d1de', 0.8)
M['mpWallW'] = material('mpWallW', '#f1eee6', 0.8)
M['mpRoof'] = material('mpRoof', '#5b6268', 0.5, vary='#525960', vary_scale=1.0 / (0.6 * S))
M['mpRoof2'] = material('mpRoof2', '#4e7a5e', 0.5, vary='#466e55', vary_scale=1.0 / (0.6 * S))
M['mpTrim'] = material('mpTrim', '#f4f2ec', 0.6)
M['mpShutter'] = material('mpShutter', '#3f8a8f', 0.6)
M['mpGlass'] = material('mpGlass', '#2d3a41', 0.15, coat=0.6)
M['mpDoor'] = material('mpDoor', '#4a3a2c', 0.8)


# ------------------------------------------------------------------ the ground: the bay's floor, the black-sand beach, the promenade, the town's lawns, the volcano
PATHS = (((-10.0, -28.0), (-10.0, -21.5)), ((26.0, -28.0), (26.0, -20.5)), ((-36.0, -28.0), (-36.0, -15.0)), ((-44.0, -24.0), (40.0, -24.0)),
         ((12.0, -24.0), (12.0, 12.0)))


def shore_d(s):
    """How far back the waterline is: a gentle bay."""
    return -38.0 + 2.0 * nz(s * 0.025, 0.0, 1.0) + 0.8 * nz(s * 0.1, 0.0, 1.5) - 3.0 * smooth(1.0 - abs(s + 10.0) / 30.0)


def plain(s, d, x, y):
    """The bay's floor, the beach and the plain the town stands on."""
    e = d - shore_d(s)
    if e < 0.0:
        return ZW - 0.5 - 1.6 * smooth(-e / 10.0) + 0.2 * nz(x * 0.1, y * 0.1, 2.0)
    return ZW - 0.6 + 1.85 * smooth(e / 8.0) + 0.012 * min(max(0.0, e - 14.0), 50.0) + 0.25 * nz(x * 0.05, y * 0.05, 2.2) * smooth((e - 14.0) / 6.0)


def scar(s, d):
    """How far into the pale scar of the 1902 cloud, down a ravine from the crater's breach and spreading
    in lobes towards the town; and how far along it."""
    s += 3.0 * nz(d * 0.03, 0.0, 8.5)                                  # its course winding a little
    best, along = 99.0, 0.0
    for n, line in enumerate(SCAR):
        for k, ((s0, d0), (s1, d1)) in enumerate(zip(line, line[1:])):
            ds, dd = s1 - s0, d1 - d0
            f = min(1.0, max(0.0, ((s - s0) * ds + (d - d0) * dd) / (ds * ds + dd * dd)))
            dist = math.hypot(s - s0 - f * ds, d - d0 - f * dd)
            if dist < best:
                best, along = dist, k + f + 4.0 * min(n, 1)
    width = 3.5 + 0.7 * along + 2.5 * smooth((along - 4.5) / 2.0) * (0.7 + 0.6 * nz(along * 1.3, 0.0, 8.7))
    edge = best + 2.2 * nz(s * 0.1, d * 0.1, 8.0) + 1.0 * nz(s * 0.3, d * 0.3, 8.2)
    return smooth(1.0 - edge / width) * smooth((7.2 - along) / 0.8), along


def cone(s, d):
    """The volcano at (s, d): its height over the plain, how far up the cone (0 at its foot, 1 at the top),
    how deep in a ravine, how far into the 1902 scar, how deep in a rill."""
    ds, dd = s - SUM[0], d - SUM[1]
    r = math.hypot(ds, dd) + 1e-6
    cs, cd = ds / r, dd / r
    rb = 1.0 / math.sqrt((cs / 150.0) ** 2 + (cd / (100.0 + 8.0 * smooth((cd + 0.3) / 0.6))) ** 2)
    t = r / rb
    if t >= 1.0:
        return 0.0, 0.0, 0.0, 0.0, 0.0
    q = (1.0 - t) ** 1.6
    a = math.atan2(dd, ds)
    ca, sa = math.cos(a), math.sin(a)
    deep = smooth((r - 22.0) / 16.0) * smooth((0.93 - t) / 0.3)
    v = nz(ca * 2.2, sa * 2.2, 9.0 + r * 0.012) + 0.5 * nz(ca * 5.0, sa * 5.0, 9.4 + r * 0.02)    # ravines at uneven spacing,
    gully = smooth(1.0 - abs(v) / (0.08 + 0.07 * (1.0 + nz(ca * 1.4, sa * 1.4, 9.7)))) * deep     # of uneven widths
    rill = smooth(1.0 - abs(nz(ca * 7.5, sa * 7.5, 13.0 + r * 0.03)) / 0.09) * deep * smooth((q - 0.3) / 0.2)
    w, along = scar(s, d)
    lobes = smooth((along - 3.5) / 2.0)
    z = H * q - (9.5 * (0.7 + 0.5 * nz(ca * 1.8, sa * 1.8, 9.9)) * gully + 1.5 * rill) * (1.0 - w) - 2.2 * w * (1.0 - lobes) + 0.7 * w * lobes
    z += smooth((q - 0.35) / 0.2) * (1.0 * nz(s * 0.1, d * 0.1, 4.0) + 0.7 * nz(s * 0.2, d * 0.2, 4.1) + 0.35 * nz(s * 0.45, d * 0.45, 4.15)) + 1.5 * nz(s * 0.025, d * 0.025, 4.2) * smooth((0.97 - t) / 0.2)
    if r < 50.0:                                                       # the crater, breached towards the town
        rr = r * (1.0 - 0.5 * smooth(1.0 - math.acos(max(-1.0, min(1.0, cs * BREACH[0] + cd * BREACH[1]))) / 0.6))
        z = min(z, ZC + 55.0 * smooth((rr - 8.0) / 14.0) ** 1.5 + 1.5 * nz(s * 0.3, d * 0.3, 3.0) * smooth((rr - 9.0) / 4.0))
        rd = math.hypot(s - DOME[0], d - DOME[1])
        if rd < 12.0:                                                  # the lava dome in it
            z = max(z, ZC + 20.0 * (1.0 - (rd / 12.0) ** 2) ** 0.55 + (2.0 * nz(s * 0.22, d * 0.22, 3.1) + 0.8 * nz(s * 0.6, d * 0.6, 3.2)) * smooth(1.0 - rd / 12.0))
    return z, q, gully, w, rill


def g(x, y):
    s, d = st(x, y)
    return plain(s, d, x, y) + cone(s, d)[0]


def path_dist(s, d):
    best = 99.0
    for (s0, d0), (s1, d1) in PATHS:
        ds, dd = s1 - s0, d1 - d0
        f = min(1.0, max(0.0, ((s - s0) * ds + (d - d0) * dd) / (ds * ds + dd * dd)))
        best = min(best, math.hypot(s - s0 - f * ds, d - d0 - f * dd))
    return best


def wood(s, d, gully):
    """Where the woods grow: woods of very different sizes, tongues of them up the ravines, open grass and
    scrub between."""
    return nz(s * 0.018, d * 0.018, 6.0) + 0.45 * nz(s * 0.05, d * 0.05, 6.3) + 0.9 * gully - 0.2


def tree_line(x, y, gully):
    """How far up the cone the forest goes: higher up the ravines, in tongues."""
    return 0.36 + 0.1 * nz(x * 0.012, y * 0.012, 5.0) + 0.04 * nz(x * 0.05, y * 0.05, 5.2) + 0.16 * gully


def scrub_top(x, y):
    return 0.1 + 0.07 * nz(x * 0.03, y * 0.03, 5.4)


KINDS = ['bed', 'wet', 'sand', 'pave', 'lawn', 'gravel', 'floor', 'scrub', 'ash', 'ash2', 'rock', 'scar', 'dome', 'cutSoil', 'cutRock', 'cutRock2']
MATS = [M['mpBed'], M['mpWet'], M['mpSand'], M['mpPave'], M['mpLawn'], M['mpGravel'], M['mpFloor'], M['mpScrub'], M['mpAsh'], M['mpAsh2'], M['mpVRock'],
        M['mpScar'], M['mpDome'], M['mpCutSoil'], M['mpCutRock'], M['mpCutRock2']]


def pick(z, nzv, x, y):
    mx, my = x / S + OX, y / S + OY
    if z / S < ZW - 0.25:
        return KINDS.index('bed')
    s, d = st(mx, my)
    e = d - shore_d(s)
    if e < 2.5 + 0.8 * nz(mx * 0.2, my * 0.2, 4.0):
        return KINDS.index('wet')
    if e < 8.0:
        return KINDS.index('sand')
    if e < 14.0 and abs(s) < 64.0:
        return KINDS.index('pave')
    c = cone(s, d)
    if math.hypot(s - DOME[0], d - DOME[1]) < 12.0 + nz(mx * 0.3, my * 0.3, 4.3):
        return KINDS.index('dome')
    if c[3] > 0.5 + 0.25 * nz(mx * 0.3, my * 0.3, 4.4):
        return KINDS.index('ash2' if nz(mx * 0.18, my * 0.18, 4.7) > 0.25 else 'scar')
    line = tree_line(mx, my, c[2])
    if c[1] > line + scrub_top(mx, my):
        if nzv < 0.4 or c[2] > 0.55:
            return KINDS.index('rock')
        return KINDS.index('ash2' if c[4] > 0.3 else 'ash')
    if c[1] > line:
        return KINDS.index('rock' if nzv < 0.5 else 'scrub')
    if abs(s) < 60.0 and d < 28.0:
        return KINDS.index('gravel' if path_dist(s, d) < 1.5 + 0.2 * nz(mx * 0.5, my * 0.5, 4.6) else 'lawn')
    if e > 18.0 and wood(s, d, c[2]) > 0.03:
        return KINDS.index('floor')
    if nz(mx * 0.035, my * 0.035, 4.8) > 0.2 or c[3] > 0.2 + 0.2 * nz(mx * 0.25, my * 0.25, 4.45):
        return KINDS.index('scrub')
    return KINDS.index('lawn')


def rim_side(z, x, y):
    """The tile's side: soil under the ground, then dark volcanic rock in uneven beds."""
    mx, my = x / S + OX, y / S + OY
    zm = z / S
    a = math.atan2(y, x)
    c, s = math.cos(a), math.sin(a)
    if g(mx, my) - zm < 1.2 + 0.4 * nz(c * 6.0, s * 6.0, 6.0):
        return KINDS.index('cutSoil')
    return KINDS.index('cutRock2' if math.floor((zm + 1.5 * nz(c * 3.0, s * 3.0, 6.5) + 0.8 * nz(c * 9.0, s * 9.0, 6.7)) / 3.0) % 2 else 'cutRock')


ground_tile(lambda x, y: g(x / S + OX, y / S + OY) * S, MATS, pick, rings=360, segs=1200, side=rim_side, side_rows=30)
K = Kit(PL)


# ------------------------------------------------------------------ the bay: its surface out to the rim, and its section at the cut
def water():
    NR, NS = 100, 640
    Rm = R_EDGE / S
    bm = bmesh.new()
    centre = bm.verts.new(PL.p(OX, OY, ZW))
    rings = [[bm.verts.new(PL.p(OX + Rm * i / NR * math.cos(2 * math.pi * k / NS), OY + Rm * i / NR * math.sin(2 * math.pi * k / NS), ZW)) for k in range(NS)]
             for i in range(1, NR + 1)]
    for k in range(NS):
        bm.faces.new((centre, rings[0][k], rings[0][(k + 1) % NS]))
    for a, b in zip(rings, rings[1:]):
        for k in range(NS):
            bm.faces.new((a[k], b[k], b[(k + 1) % NS], a[(k + 1) % NS]))
    foot_ring = []
    for k in range(NS):
        x, y = OX + Rm * math.cos(2 * math.pi * k / NS), OY + Rm * math.sin(2 * math.pi * k / NS)
        foot_ring.append(bm.verts.new(PL.p(x, y, min(g(x, y) - 0.3, ZW - 0.1))))
    edge = rings[-1]
    for k in range(NS):
        f = bm.faces.new((edge[k], foot_ring[k], foot_ring[(k + 1) % NS], edge[(k + 1) % NS]))
        f.material_index = 1
    for k in range(NS):                                                # a crisp square corner where the surface meets the section
        bm.edges.get((edge[k], edge[(k + 1) % NS])).smooth = False
    multi('bay', bm, [M['mpWater'], M['mpCut']], smooth=True)


water()


# ------------------------------------------------------------------ the ruins' walls: roofless, their tops broken in steps of fallen courses, openings through them
class Frame:
    def __init__(self, x, y, a, z):
        self.x, self.y, self.a, self.z = x, y, a, z
        self.c, self.s = math.cos(a), math.sin(a)

    def at(self, u, v):
        return self.x + self.c * u - self.s * v, self.y + self.s * u + self.c * v


def frame_prism(role, F, u0, u1, outline):
    """A solid of the outline (across, up) run along the frame from u0 to u1."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(*F.at(u0, v), F.z + z)) for v, z in outline], [bm.verts.new(PL.p(*F.at(u1, v), F.z + z)) for v, z in outline])


def ruin_wall(role, A, B, thick, height, rough, seed, openings=(), base=0.0):
    """A ruined wall from A to B, thick metres through, standing on `base`: its top broken in steps of
    fallen courses, from height(u) down by up to `rough`; openings (u, w, sill, h, shape) through it:
    'arch' and 'rect' openings from their sill, 'round' windows about their centre at `sill`; openings of
    the same width at the same place stand one above another. Where the wall has fallen below an
    opening's head, the opening stands open to the sky."""
    (ax, ay), (bx, by) = A, B
    L0 = math.hypot(bx - ax, by - ay)
    tx, ty = (bx - ax) / L0, (by - ay) / L0
    ax, ay = ax - tx * thick / 2, ay - ty * thick / 2                  # carried on round the corners
    L = L0 + thick
    seg = 0.8
    tops = []
    for k in range(int(L / seg) + 2):
        u = k * seg
        h = height(u) - rough * (0.5 + 0.5 * nz(u * 0.12, seed, 7.0)) - 0.5 * rough * abs(nz(u * 0.6, seed, 7.5))
        tops.append(max(0.6, round(h / 0.45) * 0.45))

    def top_pts(u0, u1):
        pts = []
        k = int(u0 / seg)
        while k * seg < u1 - 1e-6:
            for p in ((max(u0, k * seg), tops[k]), (min(u1, (k + 1) * seg), tops[k])):
                if not pts or abs(pts[-1][0] - p[0]) > 1e-6 or abs(pts[-1][1] - p[1]) > 1e-6:
                    pts.append(p)
            k += 1
        return pts

    def piece(bottom, top):
        if bottom[-1][0] - bottom[0][0] > 0.05:
            K.relief(role, ax, ay, ty, -tx, -thick / 2, thick / 2, [(u, base + z) for u, z in bottom + list(reversed(top))])

    stacks = {}
    for u, w, sill, h, shape in openings:
        stacks.setdefault((u + thick / 2, w), []).append((sill, h, shape))
    places = sorted(stacks)
    edges = [0.0] + [e for u, w in places for e in (u - w / 2, u + w / 2)] + [L]
    for k in range(0, len(edges), 2):
        piece([(edges[k], -0.4), (edges[k + 1], -0.4)], top_pts(edges[k], edges[k + 1]))
    for u, w in places:
        us = [u - w / 2 + w * i / 12 for i in range(13)]
        arc = [math.sqrt(max(0.0, w * w / 4 - (v - u) ** 2)) for v in us]
        below = [-0.4] * 13                                            # what stands under the next opening up
        for sill, h, shape in sorted(stacks[(u, w)]):
            if shape == 'round':
                lower, upper = [sill - a for a in arc], [sill + a for a in arc]
            elif shape == 'arch':
                lower, upper = [sill] * 13, [sill + h - w / 2 + a for a in arc]
            else:
                lower, upper = [sill] * 13, [sill + h] * 13
            if min(b - a for a, b in zip(below, lower)) > 0.05:
                piece(list(zip(us, below)), list(zip(us, lower)))
            below = upper
        if all(tops[int(v / seg)] > z + 0.35 for v, z in zip(us, below)):
            piece(list(zip(us, below)), top_pts(us[0], us[-1]))


def flat(H):
    return lambda u: H


def stump(name, x, y, z0, h, r, fallen=None):
    """A column's stump, or with `fallen` (an angle) a drum lying where it fell."""
    if fallen is None:
        cylinder(name, M['mpStone2'], r * S, h * S, PL.p(x, y, z0), segs=14)
        cylinder(name + 'Base', M['mpStone2'], (r + 0.18) * S, 0.35 * S, PL.p(x, y, z0 - 0.05), segs=14)
        return
    turn = Matrix.Translation(PL.p(x, y, z0 + r)) @ Matrix.Rotation(fallen, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    cylinder(name, M['mpStone2'], r * S, h * S, (0.0, 0.0, -h * S / 2), segs=14, matrix=turn)


# ------------------------------------------------------------------ the theatre: its podium, the double stair, the shell of its walls, the stumps of its hall's columns
def theatre(s0, d0):
    T = Frame(*xy(s0, d0), ALONG, 0.0)
    TOP = 2.8
    K.solid('podium', [T.at(-16.0, -12.0), T.at(16.0, -12.0), T.at(16.0, 14.0), T.at(-16.0, 14.0)], -0.4, TOP)
    K.solid('tiles', [T.at(-15.0, -11.0), T.at(15.0, -11.0), T.at(15.0, 13.0), T.at(-15.0, 13.0)], TOP - 0.1, TOP + 0.06)
    K.solid('podium', [T.at(-4.2, -15.0), T.at(4.2, -15.0), T.at(4.2, -12.0), T.at(-4.2, -12.0)], -0.4, TOP)   # the landing
    for side in (-1.0, 1.0):                                           # two flights rising towards each other along the podium's front
        for k in range(10):
            u0, u1 = side * (10.7 - 0.65 * k), side * (10.7 - 0.65 * (k + 1))
            K.solid('podium', [T.at(u0, -14.8), T.at(u1, -14.8), T.at(u1, -12.0), T.at(u0, -12.0)], -0.4, 0.28 * (k + 1))
            K.turned_box('podium', *T.at((u0 + u1) / 2, -15.0), 0.65, 0.35, -0.4, 0.28 * (k + 1) + 0.9, ALONG)
    K.turned_box('podium', *T.at(0.0, -14.8), 8.4, 0.35, TOP, TOP + 0.9, ALONG)
    arches = [(3.0 + 6.0 * k, 2.4, 0.0, 5.2, 'arch') for k in range(5)]
    ruin_wall('stone', T.at(-15.0, -11.0), T.at(15.0, -11.0), 0.9, flat(8.5), 3.5, 1.0, arches, TOP)
    windows = [(4.0 + 6.0 * k, 1.8, 1.4, 3.4, 'arch') for k in range(4)]
    ruin_wall('stone', T.at(-15.0, 13.0), T.at(-15.0, -11.0), 0.9, flat(7.5), 4.0, 2.0, windows, TOP)
    ruin_wall('stone2', T.at(15.0, -11.0), T.at(15.0, 13.0), 0.9, flat(6.5), 4.0, 3.0, windows, TOP)
    ruin_wall('stone', T.at(15.0, 13.0), T.at(-15.0, 13.0), 0.9, flat(4.5), 2.5, 4.0, [(15.0, 2.2, 0.0, 3.4, 'arch')], TOP)
    ruin_wall('stone', T.at(-15.0, 6.0), T.at(15.0, 6.0), 0.8, flat(5.5), 3.0, 5.0, [(15.0, 11.0, 0.0, 6.0, 'rect')], TOP)
    for k in range(11):                                                # the hall's horseshoe of columns
        a = math.radians(200.0 + 14.0 * k)
        x, y = T.at(7.5 * math.cos(a), -1.0 + 7.5 * math.sin(a))
        if k in (3, 8):
            stump(f'theatreDrum{k}', *T.at(7.5 * math.cos(a) * 0.8, -2.0 + 7.5 * math.sin(a) * 0.8), TOP, 2.2, 0.42, fallen=a + 0.6)
        else:
            stump(f'theatreColumn{k}', x, y, TOP, rng.choice((1.2, 1.8, 2.6, 3.4, 4.2)), 0.42)
    return T, TOP


# ------------------------------------------------------------------ Cyparis's cell: a little stone vault, its barred door towards the town
def cell(s0, d0):
    F = Frame(*xy(s0, d0), BACK, 0.0)
    outline = [(-1.9, -0.4), (1.9, -0.4)] + [(1.9 * math.cos(math.pi * k / 10), 2.1 + 1.9 * math.sin(math.pi * k / 10)) for k in range(11)]
    frame_prism('vault', F, -2.4, 2.4, outline)
    frame_prism('vault', F, -2.55, -2.4, [(v * 1.08, z) for v, z in outline])
    nx, ny = -math.cos(BACK), -math.sin(BACK)
    K.opening('shade', *F.at(-2.55, 0.0), 0.0, 0.95, 1.85, nx, ny, 'arch', 0.3)
    K.opening('shade', *F.at(-2.55, 0.0), 2.6, 0.22, 0.6, nx, ny, 'rect', 0.3)
    for k in range(5):                                                 # the bars over the door
        K.turned_box('iron', *F.at(-2.75, -0.36 + 0.18 * k), 0.06, 0.06, 0.0, 1.75, BACK)
    for z in (0.5, 1.2):
        K.turned_box('iron', *F.at(-2.75, 0.0), 0.06, 0.95, z, z + 0.06, BACK)
    return F


# ------------------------------------------------------------------ the church: its façade to a broken gable, the nave's walls, the apse, its columns
def church(s0, d0):
    C = Frame(*xy(s0, d0), BACK, 0.0)
    doors = [(8.0, 3.0, 0.0, 5.6, 'arch'), (8.0, 3.0, 9.2, 0.0, 'round'), (3.0, 1.6, 0.0, 3.6, 'arch'), (3.0, 1.6, 6.0, 2.6, 'arch'),
             (13.0, 1.6, 0.0, 3.6, 'arch'), (13.0, 1.6, 6.0, 2.6, 'arch')]
    ruin_wall('stone2', C.at(-18.0, 8.0), C.at(-18.0, -8.0), 1.2, lambda u: 12.0 + 5.0 * max(0.0, 1.0 - abs(u - 8.6) / 8.6), 3.0, 11.0, doors)
    nx, ny = -math.cos(BACK), -math.sin(BACK)
    for v in (-7.4, -3.6, 3.6, 7.4):                                   # pilasters on the façade, broken off
        K.relief('stone', *C.at(-18.6, v), nx, ny, 0.0, 0.45, [(-0.4, -0.4), (0.4, -0.4), (0.4, rng.uniform(5.0, 9.5)), (-0.4, rng.uniform(5.0, 9.5))])
    windows = [(5.0 + 6.0 * k, 2.0, 2.2, 4.0, 'arch') for k in range(5)]
    ruin_wall('stone', C.at(-18.0, 8.0), C.at(12.0, 8.0), 1.0, flat(8.5), 5.0, 12.0, windows)
    ruin_wall('stone', C.at(-18.0, -8.0), C.at(12.0, -8.0), 1.0, flat(7.5), 5.0, 13.0, windows)
    arc = [C.at(12.0 + 8.0 * math.cos(math.radians(a)), 8.0 * math.sin(math.radians(a))) for a in range(90, -91, -22)]
    for k, (a, b) in enumerate(zip(arc, arc[1:])):                     # the apse, in stretches round its half circle
        ruin_wall('stone', a, b, 1.0, flat(6.5), 4.0, 20.0 + k, [(1.5, 1.2, 2.4, 2.8, 'arch')] if k in (3, 4) else ())
    for row in (-4.0, 4.0):
        for k in range(6):
            u = -14.0 + 4.4 * k
            x, y = C.at(u, row)
            if (k + (row > 0)) % 4 == 1:
                stump(f'churchDrum{row}{k}', *C.at(u + 1.5, row * 0.6), 0.0, 2.4, 0.5, fallen=BACK + rng.uniform(0.5, 1.2))
            else:
                stump(f'churchColumn{row}{k}', x, y, 0.0, rng.uniform(0.8, 4.5), 0.5)
    return C


TH, TOP = theatre(-10.0, -6.0)
CELL = cell(-36.0, -12.0)
CH = church(26.0, -2.0)
FOOTINGS = (((-46.0, 4.0), 7.0, 6.0, 0.2), ((-22.0, 15.0), 8.0, 6.0, -0.1), ((4.0, 15.0), 6.0, 7.0, 0.3), ((44.0, 4.0), 7.0, 6.0, 0.0))
for k, ((s, d), w, l, a) in enumerate(FOOTINGS):                       # the old town's houses, down to their footings
    F = Frame(*xy(s, d), ALONG + a, 0.0)
    corners = [F.at(-w / 2, -l / 2), F.at(w / 2, -l / 2), F.at(w / 2, l / 2), F.at(-w / 2, l / 2)]
    for j, (p, q) in enumerate(zip(corners, corners[1:] + corners[:1])):
        gap = [(w / 2, 1.4, 0.0, 2.6, 'rect')] if j == 0 else ()
        ruin_wall('stone', p, q, 0.6, flat(rng.uniform(1.4, 2.6)), 1.2, 30.0 + 4 * k + j, gap)


# ------------------------------------------------------------------ the new town's houses at the right, the wooden pier, the yoles
for (s, d), w, l, h, wall, roof in (((43.0, -24.0), 7.0, 6.0, 6.4, 'wallY', 'roofTin'), ((51.0, -17.0), 6.5, 6.0, 3.4, 'wallB', 'roofGreen'),
                                    ((46.0, -10.0), 7.0, 6.0, 6.2, 'wallW', 'roofTin')):
    x, y = xy(s, d)
    K.house(x - w / 2, y - l / 2, x + w / 2, y + l / 2, h, wall, roof=roof, trim='trim', front=(0.0, -1.0), roof_kind='hip', shutters='shutter',
            door='door', glass='glass')
PIER = Frame(*xy(-36.0, -29.0), BACK, 0.0)
K.turned_box('deck', *PIER.at(-8.0, 0.0), 16.0, 3.0, 0.3, 0.55, BACK)
for k in range(5):
    for v in (-1.3, 1.3):
        K.turned_box('post', *PIER.at(-2.0 - 3.2 * k, v), 0.3, 0.3, ZW - 2.0, 0.3, BACK)


def yole(name, x, y, a, L, hull):
    """A yole, the island's long open fishing boat: its hull drawn to a pointed bow with the sheer rising
    to it, a narrow transom, its inside, two thwarts and an outboard."""
    F = Frame(x, y, a, 0.0)
    B = 0.2 * L
    rows = []
    bm = bmesh.new()
    for i in range(17):
        t = -1.0 + 2.0 * i / 16 * 0.995
        hb = B / 2 * max(0.03, 1.0 - max(0.0, t) ** 2) ** 0.5 * (0.75 + 0.25 * smooth((t + 1.0) / 0.4))
        zs, zk = ZW + 0.55 + 0.4 * max(0.0, t) ** 2, ZW - 0.35 + 0.3 * max(0.0, t) ** 3
        rows.append([bm.verts.new(PL.p(*F.at(t * L / 2, v), z)) for v, z in ((-hb, zs), (-hb * 0.8, zk + 0.15), (0.0, zk), (hb * 0.8, zk + 0.15), (hb, zs))])
    for p, q in zip(rows, rows[1:]):
        for j in range(4):
            bm.faces.new((p[j], q[j], q[j + 1], p[j + 1]))
        top = bm.faces.new((p[4], q[4], q[0], p[0]))
        top.material_index = 1
        for e in top.edges:
            e.smooth = False
    for end in (rows[0], list(reversed(rows[-1]))):
        bm.faces.new(end)
    multi(name, bm, [HULLS[hull], M['mpBoatIn']], smooth=True)
    for u in (-0.2, 0.15):
        K.turned_box('deck', *F.at(u * L, 0.0), 0.3, B * 0.82, ZW + 0.35, ZW + 0.5, a)
    K.turned_box('motor', *F.at(-L / 2 - 0.15, 0.0), 0.4, 0.35, ZW + 0.1, ZW + 1.1, a)
    return F


BOATS = [yole('yole0', *PIER.at(-13.0, 2.8), BACK + 0.05, 8.0, 0), yole('yole1', *PIER.at(-11.0, -2.9), BACK - 0.08, 7.5, 1),
         yole('yole2', *xy(-6.0, -50.0), ALONG - 0.5, 8.0, 2), yole('yole3', *xy(14.0, -48.0), ALONG + 2.7, 7.5, 3),
         yole('yole4', *xy(29.0, -44.0), ALONG + 0.3, 8.0, 4)]


# ------------------------------------------------------------------ the gardens: palms, breadfruit, flowering shrubs, creepers over the walls
def clear(s, d, r):
    """Whether (s, d) is clear of the ruins and the paths."""
    for (cs, cd), (hu, hv) in (((-10.0, -7.0), (18.0, 16.0)), ((-36.0, -12.0), (3.5, 4.0)), ((26.0, 0.0), (10.0, 22.0)), ((48.0, -16.0), (9.0, 11.0))):
        if abs(s - cs) < hu + r and abs(d - cd) < hv + r:
            return False
    if any(math.hypot(s - f[0][0], d - f[0][1]) < max(f[1], f[2]) / 2 + 0.8 + r for f in FOOTINGS):
        return False
    return path_dist(s, d) > 2.0 + r


n = 0
for k in range(60):                                                    # palms along the promenade and through the gardens
    s = rng.uniform(-55.0, 55.0)
    d = shore_d(s) + 15.5 if k < 22 else rng.uniform(-24.0, 20.0)
    x, y = xy(s, d)
    if PL.r(x, y) < PL.reach - 6.0 and clear(s, d, 1.5) and n < 16:
        K.palm(x, y, rng.uniform(8.0, 12.0), g(x, y) - 0.2, name=f'palm{k}')
        n += 1
SHRUBS = {'mpLeaf': [], 'mpLeafDark': [], 'mpFlowerY': [], 'mpFlowerW': [], 'mpFlowerO': []}
for k in range(40):                                                    # breadfruit trees
    s, d = rng.uniform(-55.0, 55.0), rng.uniform(-22.0, 24.0)
    x, y = xy(s, d)
    r = rng.uniform(3.0, 4.2)
    if k % 4 or PL.r(x, y) + r > PL.reach - 1.5 or not clear(s, d, r):
        continue
    z = g(x, y)
    cylinder(f'breadfruitTrunk{k}', M['trunk'], 0.3 * S, 4.5 * S, PL.p(x, y, z - 0.2), segs=8)
    for j in range(4):
        a = 2 * math.pi * j / 4 + k
        SHRUBS['mpLeafDark'].append((PL.p(x + 1.4 * math.cos(a), y + 1.4 * math.sin(a), z + 5.5 + 0.4 * j), r * 0.7 * S, 0.8))
CLUMPS = []
for _ in range(400):                                                   # clumps of shrubs in the lawns, some of them in flower, open lawn between
    if len(CLUMPS) >= 8:
        break
    s, d = rng.uniform(-55.0, 55.0), rng.uniform(-24.0, 22.0)
    if clear(s, d, 4.0) and all(math.hypot(s - c[0], d - c[1]) > 16.0 for c in CLUMPS):
        CLUMPS.append((s, d))
for cs, cd in CLUMPS:
    for _ in range(rng.randint(4, 7)):
        s, d = cs + rng.uniform(-4.0, 4.0), cd + rng.uniform(-3.0, 3.0)
        x, y = xy(s, d)
        r = rng.uniform(0.9, 1.5)
        if not clear(s, d, r):
            continue
        z = g(x, y)
        SHRUBS['mpLeaf'].append((PL.p(x, y, z + 0.6 * r), r * S, 0.75))
        SHRUBS['mpLeaf'].append((PL.p(x + 0.6 * r, y - 0.3 * r, z + 0.4 * r), 0.7 * r * S, 0.75))
        colour = rng.choice(('mpFlowerY', 'mpFlowerW', 'mpFlowerO', 'mpLeaf', 'mpLeaf', 'mpLeaf', 'mpLeaf'))
        for _ in range(5):
            a = rng.uniform(0.0, 2 * math.pi)
            SHRUBS[colour].append((PL.p(x + 0.7 * r * math.cos(a), y + 0.7 * r * math.sin(a), z + 0.6 * r + 0.55 * r), 0.24 * S, 1.0))
for _ in range(5):                                                     # shrubs grown up inside the shells
    for F, (u, v) in ((TH, (rng.uniform(-12.0, 12.0), rng.uniform(-9.0, 11.0))), (CH, (rng.uniform(-15.0, 10.0), rng.uniform(-6.0, 6.0)))):
        x, y = F.at(u, v)
        z = TOP if F is TH else g(x, y)
        SHRUBS['mpLeaf'].append((PL.p(x, y, z + 0.5), rng.uniform(0.8, 1.3) * S, 0.8))
for name, blobs in SHRUBS.items():
    blob_cloud(name + 'Blobs', M[name], blobs, subdivisions=2)


# ------------------------------------------------------------------ the volcano's forest in groves and up the ravines, the scrub above it, the dome's blocks, the wisp of cloud
FOREST = {'mpRain1': [], 'mpRain2': [], 'mpRain3': []}
GRID = {}
n = 0
for _ in range(90000):
    if n >= 950:
        break
    a, rr = rng.uniform(0.0, 2 * math.pi), PL.reach * math.sqrt(rng.random())
    x, y = OX + rr * math.cos(a), OY + rr * math.sin(a)
    s, d = st(x, y)
    r = rng.uniform(2.2, 4.0) if rng.random() < 0.55 else rng.uniform(4.0, 6.8)
    if rr + r > PL.reach - 1.0 or d - shore_d(s) < 18.0 or (abs(s) < 60.0 and d < 28.0) or not clear(s, d, r):
        continue
    c = cone(s, d)
    if c[1] > tree_line(x, y, c[2]) - 0.03 or c[3] > 0.15 or math.hypot(s - SUM[0], d - SUM[1]) < 30.0 or wood(s, d, c[2]) < 0.0:
        continue
    cell_x, cell_y = int(x // 12.0), int(y // 12.0)
    if any(math.hypot(x - p[0], y - p[1]) < 0.45 * (r + p[2]) for i in (-1, 0, 1) for j in (-1, 0, 1) for p in GRID.get((cell_x + i, cell_y + j), ())):
        continue
    GRID.setdefault((cell_x, cell_y), []).append((x, y, r))
    base = min(g(x + 0.6 * r * i, y + 0.6 * r * j) for i in (-1, 1) for j in (-1, 1))
    tone = nz(s * 0.04, d * 0.04, 6.6) + rng.uniform(-0.15, 0.15)    # each wood mostly of one green
    kind = 'mpRain1' if c[2] > 0.5 or tone > 0.12 else 'mpRain3' if tone < -0.12 else 'mpRain2'
    FOREST[kind].append((PL.p(x, y, base + 0.75 * r), r * S, 0.85))
    n += 1
for name, blobs in FOREST.items():
    blob_cloud(name + 'Forest', M[name], blobs, subdivisions=3)
BLOCKS = bmesh.new()


def block(x, y, r):
    """A block of the dome's lava, its foot sunk in the ground."""
    tmp = bmesh.new()
    for _ in range(14):
        a, b, f = rng.uniform(0.0, 2 * math.pi), math.acos(rng.uniform(-1.0, 1.0)), rng.uniform(0.8, 1.0)
        tmp.verts.new((f * math.sin(b) * math.cos(a), f * math.sin(b) * math.sin(a), f * math.cos(b)))
    hull = bmesh.ops.convex_hull(tmp, input=list(tmp.verts))
    bmesh.ops.delete(tmp, geom=list({v for v in hull['geom_interior'] + hull['geom_unused'] if isinstance(v, bmesh.types.BMVert)}), context='VERTS')
    base = min(g(x + r * i, y + r * j) for i in (-0.7, 0.7) for j in (-0.7, 0.7))
    squat = rng.uniform(0.6, 0.9)
    bmesh.ops.transform(tmp, matrix=Matrix.Translation(PL.p(x, y, base + 0.2 * r * squat)) @ Matrix.Rotation(rng.uniform(0.0, math.pi), 4, 'Z')
                        @ Matrix.Diagonal((r * S, r * rng.uniform(0.7, 0.95) * S, r * squat * S, 1.0)), verts=tmp.verts)
    me = bpy.data.meshes.new('blockTmp')
    tmp.to_mesh(me)
    tmp.free()
    BLOCKS.from_mesh(me)
    bpy.data.meshes.remove(me)


for _ in range(60):                                                    # the dome's broken surface
    a, rr = rng.uniform(0.0, 2 * math.pi), 11.0 * math.sqrt(rng.random())
    block(*xy(DOME[0] + rr * math.cos(a), DOME[1] + rr * math.sin(a)), rng.uniform(1.8, 3.8))
n = 0
for _ in range(4000):                                                  # and blocks strewn over the ash below the crater
    if n >= 40:
        break
    s, d = SUM[0] + rng.uniform(-70.0, 70.0), SUM[1] + rng.uniform(-60.0, 40.0)
    c = cone(s, d)
    x, y = xy(s, d)
    if c[1] < tree_line(x, y, c[2]) + 0.2 or math.hypot(s - DOME[0], d - DOME[1]) < 14.0:
        continue
    block(x, y, rng.uniform(0.9, 2.0))
    n += 1
n = 0
for _ in range(6000):                                                  # and debris strewn down the 1902 scar
    if n >= 45:
        break
    line = rng.choice(SCAR)
    k, f = rng.randrange(len(line) - 1), rng.random()
    s = line[k][0] + f * (line[k + 1][0] - line[k][0]) + rng.uniform(-7.0, 7.0)
    d = line[k][1] + f * (line[k + 1][1] - line[k][1]) + rng.uniform(-7.0, 7.0)
    if cone(s, d)[3] < 0.6:
        continue
    block(*xy(s, d), rng.uniform(0.6, 1.8))
    n += 1
finish('domeBlocks', BLOCKS, M['mpBlock'], smooth_sides=False)
WISP = []
for k in range(10):                                                    # a small wisp of cloud at the summit's right
    s, d = SUM[0] + 36.0 + 2.8 * k, SUM[1] - 6.0 + 1.5 * math.sin(k * 1.7)
    x, y = xy(s, d)
    WISP.append((PL.p(x, y, max(g(x, y) + 3.0, 62.0) + 0.6 * math.sin(k * 2.3)), (2.4 + 1.4 * math.sin(k * 0.35) ** 2) * S, 0.38))
blob_cloud('wisp', M['mpWisp'], WISP, subdivisions=3)


# ------------------------------------------------------------------ people: visitors in the ruins and on the promenade, fishermen in two yoles
SPOTS = [(*TH.at(u, v), TOP) for u, v in ((-1.5, -13.5), (1.2, -13.8))] + [(*TH.at(u, v), TOP + 0.06) for u, v in ((-6.0, 2.0), (4.0, -6.0))]
SPOTS += [(*TH.at(u, -13.4), 0.28 * k) for u, k in ((-8.4, 4), (7.8, 5))]
SPOTS += [(*CH.at(u, v), g(*CH.at(u, v))) for u, v in ((-21.0, 1.0), (-4.0, 0.5), (6.0, -2.0))]
SPOTS += [(*CELL.at(-5.0, v), g(*CELL.at(-5.0, v))) for v in (-0.8, 0.9)]
for s in (-24.0, -2.0, 16.0, 32.0):
    x, y = xy(s, shore_d(s) + 11.0)
    SPOTS.append((x, y, g(x, y)))
SPOTS += [(*BOATS[k].at(0.6, 0.0), ZW + 0.45) for k in (2, 4)]
K.people(SPOTS, PL.people_scale(1.0), seed=1902)
K.build({'stone': M['mpStone'], 'stone2': M['mpStone2'], 'podium': M['mpPodium'], 'tiles': M['mpTiles'], 'vault': M['mpStone'], 'shade': M['mpShade'],
         'iron': M['mpIron'], 'wallY': M['mpWallY'], 'wallB': M['mpWallB'], 'wallW': M['mpWallW'], 'roofTin': M['mpRoof'], 'roofGreen': M['mpRoof2'],
         'trim': M['mpTrim'], 'shutter': M['mpShutter'], 'glass': M['mpGlass'], 'door': M['mpDoor'], 'deck': M['mpBoardsDeck'], 'post': M['mpPost'],
         'motor': M['mpMotor'], 'palm': M['mpPalm']})
render('mount-pelee')
