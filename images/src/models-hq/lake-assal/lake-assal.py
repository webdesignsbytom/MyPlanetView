# Lake Assal in the high-quality look (hq.py, parts.py), laid out in metres, cut like a museum model:
# the salt lake in Djibouti's Afar depression, its clear water intensely turquoise over a white salt floor
# in the shallows and deepening to blue. Its shore wanders into bays, with low salt spits reaching out;
# salt mushrooms and chimneys stand in the shallows and on the bank, with cubic crystals and mounds of
# crust along the waterline and salt pearls underwater. The salt flat is crazed into polygons whose edges
# are pushed up into pressure ridges: bright wet white near the water, creamy further out, dusty in
# patches. On the left a rugged field of black basalt, piled blocks and pressure ridges with dark sand
# between, sends a long tongue out into the water, its lower edges crusted white. Behind, a low scarp of
# basalt ledges and scree rises to the rim and is cut there; the tile's side shows uneven beds. An Afar
# salt caravan crosses the flat, three dromedaries carrying bundles of salt slabs on wooden frames, led by
# their herder; a white 4x4 stands at the end of its tracks, with a few visitors beside it and at the water.
# Run: blender -b --factory-startup -P lake-assal.py -- lake-assal-1024.png 1024 lake-assal.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
rng = random.Random(1155)
PL = Plan(0.078, origin=(0.0, 0.0))
S = PL.S
ZW = 1.4                                                               # the lake's level above the base


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def nz(a, b, c):
    return noise.noise(Vector((a, b, c)))


# ------------------------------------------------------------------ materials
def depth_colour(name, level, deepest, stops, mottle):
    """The lake floor as the clear water shows it, coloured by its depth below level (stops: a depth in
    metres and its colour): white salt in the shallows, then turquoise, then blue; mottled."""
    mat = material(name, stops[0][1], 0.5, bump=0.5, bump_scale=1.0 / (0.15 * S))
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    bsdf = n['Principled BSDF']
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + (level - deepest) * S
    span.inputs['From Max'].default_value = G + level * S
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
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0 / (1.5 * S)
    tex.inputs['Detail'].default_value = 6.0
    l.new(coord.outputs['Object'], tex.inputs['Vector'])
    patches = n.new('ShaderNodeValToRGB')
    patches.color_ramp.elements[0].position, patches.color_ramp.elements[0].color = 0.35, lin(mottle)
    patches.color_ramp.elements[1].position = 0.65
    l.new(tex.outputs['Fac'], patches.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    l.new(ramp.outputs['Color'], mix.inputs['A'])
    l.new(patches.outputs['Color'], mix.inputs['B'])
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    return mat


def clear_water(name, tint, haze, opacity):
    """Crystal-clear water: see-through with a faint tint, a little turquoise haze and the sky's sheen
    growing at a glancing view; shadows pass straight through, so the floor below stays lit."""
    mat = material(name, haze, 0.04, bump=0.08, bump_scale=1.0 / (0.8 * S), coat=0.5)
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




def salted(name, rock, crust, level):
    """Black basalt, rough and pitted, crusted white with salt below level (metres) where the lake's
    brine has wetted it, the crust's edge ragged."""
    mat = material(name, rock, 0.85, vary='#2a2624', vary_scale=1.0 / (0.4 * S), bump=0.9, bump_scale=1.0 / (0.06 * S))
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    bsdf = n['Principled BSDF']
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0 / (1.2 * S)
    l.new(coord.outputs['Object'], tex.inputs['Vector'])
    ragged = n.new('ShaderNodeMath')
    ragged.operation = 'MULTIPLY_ADD'
    ragged.inputs[1].default_value = 0.1 * S
    l.new(tex.outputs['Fac'], ragged.inputs[0])
    l.new(sep.outputs['Z'], ragged.inputs[2])
    line = n.new('ShaderNodeMath')
    line.operation = 'LESS_THAN'
    line.inputs[1].default_value = G + level * S + 0.05 * S
    l.new(ragged.outputs[0], line.inputs[0])
    mx = n.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    mx.inputs['B'].default_value = lin(crust)
    l.new(line.outputs[0], mx.inputs['Factor'])
    l.new(bsdf.inputs['Base Color'].links[0].from_socket, mx.inputs['A'])
    l.new(mx.outputs['Result'], bsdf.inputs['Base Color'])
    return mat


M['laBed'] = depth_colour('laBed', ZW, 2.3, [(0.0, '#f1f6f0'), (0.22, '#d2f2ee'), (0.55, '#8de2de'), (1.1, '#3ec4cf'), (1.7, '#1fa2c7'),
                                             (2.3, '#17739f')], '#e3ece8')
M['laWater'] = clear_water('laWater', '#e6fbf8', '#33c3cc', 0.08)
M['laWet'] = material('laWet', '#fbfbf7', 0.35, vary='#eff2ee', vary_scale=1.0 / (0.6 * S), bump=0.5, bump_scale=1.0 / (0.05 * S), coat=0.3)
M['laSalt'] = material('laSalt', '#efe7d4', 0.85, vary='#cdb895', vary_scale=1.0 / (6.0 * S), bump=0.4, bump_scale=1.0 / (0.06 * S))
M['laRidge'] = material('laRidge', '#f9f6ee', 0.6, vary='#efeadf', vary_scale=1.0 / (0.2 * S), bump=0.8, bump_scale=1.0 / (0.03 * S))
M['laTrack'] = material('laTrack', '#d2c6af', 0.9, vary='#c6b9a0', vary_scale=1.0 / (0.3 * S), bump=0.4, bump_scale=1.0 / (0.05 * S))
M['laCrust'] = cavity(material('laCrust', '#fbfaf5', 0.45, vary='#efece3', vary_scale=1.0 / (0.3 * S), bump=0.9, bump_scale=1.0 / (0.04 * S), sss=0.05), 0.03, 0.8)
M['laBasalt'] = salted('laBasalt', '#47423d', '#f4f2ec', ZW + 0.15)
M['laSand'] = salted('laSand', '#45403b', '#efece4', ZW + 0.1)
M['laScree'] = cavity(material('laScree', '#6c635a', 0.95, vary='#5d554d', vary_scale=1.0 / (0.6 * S), bump=0.8, bump_scale=1.0 / (0.05 * S)), 0.05, 0.7)
M['laCutSalt'] = material('laCutSalt', '#ddd5c4', 0.9, vary='#d0c7b4', vary_scale=1.0 / (0.25 * S), bump=0.4, bump_scale=1.0 / (0.05 * S))
M['laCutSilt'] = material('laCutSilt', '#a8a092', 0.95, vary='#9a9284', vary_scale=1.0 / (0.3 * S), bump=0.4, bump_scale=1.0 / (0.06 * S))
M['laCutSand'] = material('laCutSand', '#bcb09a', 0.95, vary='#ada18b', vary_scale=1.0 / (0.25 * S), bump=0.4, bump_scale=1.0 / (0.05 * S))
M['laCutAsh'] = material('laCutAsh', '#8f8171', 0.95, vary='#827565', vary_scale=1.0 / (0.3 * S), bump=0.5, bump_scale=1.0 / (0.06 * S))
M['laCutBasalt'] = cavity(material('laCutBasalt', '#605a54', 0.9, vary='#534d48', vary_scale=1.0 / (0.3 * S), bump=0.7, bump_scale=1.0 / (0.08 * S)), 0.04, 0.75)
M['laCrystal'] = material('laCrystal', '#fbfbf8', 0.3, vary='#eef0ee', vary_scale=1.0 / (0.1 * S), sss=0.15, coat=0.4)
M['laPearl'] = material('laPearl', '#f7f6f0', 0.5)
M['laRock'] = salted('laRock', '#4d4843', '#f4f2ec', ZW + 0.2)
M['laCamel'] = material('laCamel', '#b8946a', 0.85, vary='#a7835c', vary_scale=1.0 / (0.5 * S), bump=0.2, bump_scale=1.0 / (0.03 * S))
M['laCamelDark'] = material('laCamelDark', '#5a4634', 0.8)
M['laSlab'] = material('laSlab', '#e4ddcc', 0.8, vary='#cfc5b0', vary_scale=1.0 / (0.1 * S), bump=0.4, bump_scale=1.0 / (0.03 * S))
M['laWood'] = material('laWood', '#7d6448', 0.85)
M['laRope'] = material('laRope', '#4f3f30', 0.9)
M['laCar'] = material('laCar', '#f1f1ee', 0.3, vary='#e8e8e4', vary_scale=10, coat=0.5)
M['laGlass'] = material('laGlass', '#2f3a40', 0.12, coat=0.7)
M['laTyre'] = material('laTyre', '#262626', 0.8)
M['laTrim'] = material('laTrim', '#55595c', 0.5)
M['laHub'] = material('laHub', '#a6aaae', 0.35, metallic=0.7)
M['laLamp'] = material('laLamp', '#f2efe2', 0.2, coat=0.6)


# ------------------------------------------------------------------ the ground: the lake and its shore, the salt flat, the lava field and its tongue, the scarp behind
LX, LY, LA = 1.0, 0.8, math.radians(8.0)                               # the lake's middle and its long axis
A, B = 14.0, 10.0
LAVA_X, LAVA_Y = -15.0, 3.0                                            # the middle of the lava field on the left
TONGUE = ((-11.5, 2.4), (-7.5, 0.6), (-3.8, 1.2))                      # the lava tongue's root, bend and tip, out in the water
SPITS = (((6.5, 11.5), (8.0, 6.5), 0.9), ((15.8, 3.5), (11.0, 1.8), 0.8))   # salt spits: root, tip, half-width at the root
TRACK = [(17.5, -16.0), (14.5, -13.0), (11.5, -10.5)]                   # the 4x4's way in from the rim
CELL = 1.4                                                             # the salt polygons' size


def lake_uv(x, y):
    return (x - LX) * math.cos(LA) + (y - LY) * math.sin(LA), -(x - LX) * math.sin(LA) + (y - LY) * math.cos(LA)


def lava(x, y):
    """How much of the lava field is here (0 to 1): a flow with lobed edges."""
    dx, dy = x - LAVA_X, y - LAVA_Y
    a = math.atan2(dy, dx)
    edge = 6.0 + 1.6 * nz(math.cos(a) * 1.3, math.sin(a) * 1.3, 2.0) + 0.7 * nz(math.cos(a) * 4.0, math.sin(a) * 4.0, 2.5)
    return smooth((edge - math.hypot(dx, dy)) / 2.0)


def basin(x, y):
    """How far (m) out from the lake's shore, the shore wandering into bays and pushed back by the lava field,
    and how far out from its middle on a plain oval (1 at its edge), for a deep part with smooth sides."""
    u, v = lake_uv(x, y)
    a = math.atan2(v, u)
    c, s = math.cos(a), math.sin(a)
    edge = A * B / math.hypot(B * c, A * s)
    edge *= 1.0 + 0.11 * nz(c * 1.6, s * 1.6, 1.0) + 0.06 * nz(c * 4.0, s * 4.0, 1.5) + 0.025 * nz(c * 11.0, s * 11.0, 1.7)
    out = math.hypot(u, v) + 2.4 * lava(x, y)
    return out - edge, math.hypot(u / A, v / B)


def basin_d(x, y):
    return basin(x, y)[0]


def along(x, y, a, b):
    """How far along the segment a-b (0 to 1) the point nearest (x, y) is, and how far from it."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy)))
    return t, math.hypot(x - a[0] - t * dx, y - a[1] - t * dy)


def tongue(x, y):
    """How far inside the lava tongue (m, negative outside), and how far along it from its root (0 to 1)."""
    (t1, off1), (t2, off2) = along(x, y, TONGUE[0], TONGUE[1]), along(x, y, TONGUE[1], TONGUE[2])
    t, off = (0.5 * t1, off1) if off1 < off2 else (0.5 + 0.5 * t2, off2)
    return 2.2 * (1.0 - t) + 0.7 * t + 0.6 * nz(x * 0.3, y * 0.3, 2.2) + 0.2 * nz(x * 1.0, y * 1.0, 2.3) - off, t


def spit(x, y):
    """How far inside the nearest salt spit (m, negative outside)."""
    best = -99.0
    for root, tip, half in SPITS:
        t, off = along(x, y, root, tip)
        best = max(best, half * (1.0 - t) + 0.25 * t + 0.4 * nz(x * 0.3, y * 0.3, 2.8) + 0.25 * nz(x * 0.8, y * 0.8, 2.85) - off)
    return best


def slope_start(x):
    """Where the scarp behind begins to rise."""
    return 14.5 + 1.0 * nz(x * 0.1, 0.0, 3.0) - 0.012 * x * x


def track_dist(x, y):
    return min(along(x, y, a, b)[1] for a, b in zip(TRACK, TRACK[1:]))


def hash2(i, j, k):
    h = math.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5453
    return h - math.floor(h)


def polygons(x, y):
    """The salt crust's polygons: how far (m) to the nearest crack between them."""
    x += 0.35 * nz(x * 0.4, y * 0.4, 19.0)
    y += 0.35 * nz(x * 0.4, y * 0.4, 19.5)
    ci, cj = math.floor(x / CELL), math.floor(y / CELL)
    best, second = 99.0, 99.0
    for i in range(ci - 1, ci + 2):
        for j in range(cj - 1, cj + 2):
            dd = math.hypot(x - (i + 0.15 + 0.7 * hash2(i, j, 1.0)) * CELL, y - (j + 0.15 + 0.7 * hash2(i, j, 2.0)) * CELL)
            if dd < best:
                best, second = dd, best
            elif dd < second:
                second = dd
    return (second - best) / 2


def cell(x, y, features=True):
    """The ground's height at (x, y) and what it is; without features, only the lake's basin and the flat."""
    d, q = basin(x, y)
    if d < 0.0:                                                        # the lake floor: a white shelf, then the deep
        z, kind = ZW - 0.06 - 0.22 * smooth(-d / 2.5) - 1.9 * smooth((0.85 - q) / 0.55) * smooth(-d / 3.0) + 0.04 * nz(x * 0.5, y * 0.5, 4.0), 'bed'
    else:                                                              # the bank at the waterline, then the flat's polygons and their pressure ridges
        z = ZW - 0.06 + 0.4 * smooth(d / 0.35) - 0.12 * smooth((d - 0.8) / 1.2) + 0.03 * nz(x * 0.3, y * 0.3, 7.0)
        e = polygons(x, y)
        if abs(track_dist(x, y) - 0.85) < 0.22:
            kind = 'track'
        else:
            flat = 1.0 - smooth((y - slope_start(x)) / 0.4)          # none on the scarp
            z += ((0.08 + 0.12 * (0.5 + 0.5 * nz(x * 0.7, y * 0.7, 20.0))) * smooth(1.0 - e / 0.15) - 0.03 * smooth(e / 0.6)) * flat
            if e < 0.06:
                kind = 'ridge'
            elif d < 2.2 + 0.7 * nz(x * 0.35, y * 0.35, 6.0):
                kind = 'wet'
            else:
                kind = 'salt'
    if not features:
        return z, kind
    w = lava(x, y)
    if w > 0.0 and d > 0.0:                                            # the lava field: pressure ridges, dark sand between
        ridges = 0.7 * (1.0 - abs(nz(x * 0.35, y * 0.35, 8.0))) + 0.35 * (1.0 - abs(nz(x * 0.9, y * 0.9, 8.5)))
        flow = ZW + (0.35 + 0.4 * smooth(d / 4.0) + ridges) * smooth(d / 0.6) * smooth(w / 0.6)
        if flow > z:
            z, kind = flow, 'basalt' if ridges > 0.78 else 'sand'
    inside, t = tongue(x, y)
    if inside > -5.0:                                                  # the lava tongue running out into the water, on a shelf it has built
        rough = 0.3 * (1.0 - abs(nz(x * 0.6, y * 0.6, 2.6))) + 0.1 * nz(x * 2.0, y * 2.0, 2.7)
        top = ZW - 0.1 - 2.5 * smooth(-inside / 5.0)
        if inside > -0.2:
            top = ZW + (0.15 + 0.35 * (1.0 - t) + rough) * smooth((inside + 0.2) / 0.9)
        if top > z:
            z, kind = top, ('basalt' if rough > 0.24 else 'sand') if top > ZW - 0.02 else 'bed'
    inside = spit(x, y)
    if inside > -3.5:                                                  # low spits of salt reaching into the lake, broken into islets, their sides sloping away underwater
        top = ZW - 0.06 + 0.17 * smooth((inside + 0.3) / 1.0) - 2.4 * smooth(-(inside + 0.3) / 3.0) + 0.03 * nz(x, y, 2.9) + 0.09 * nz(x * 0.9, y * 0.9, 2.95)
        if top > z:
            z, kind = top, 'wet' if top > ZW - 0.02 else 'bed'
    rise = y - slope_start(x)
    if rise > 0.0:                                                     # the low scarp behind: ledges of basalt flows, scree on their tops
        for at, tall, seed in ((1.2, 1.0, 9.0), (3.6, 0.85, 9.3)):
            shift = 1.4 * nz(x * 0.12, seed, 9.1) + 0.4 * nz(x * 0.4, seed, 9.2)
            z += tall * (1.0 + 0.25 * nz(x * 0.25, seed, 9.4)) * smooth((rise - at - shift) / 0.6)
        z += 0.1 * rise + 0.12 * nz(x * 0.8, y * 0.8, 9.5) * smooth(rise / 1.0)
        if rise > 0.5 + 0.4 * nz(x * 0.3, 0.0, 10.0):
            kind = 'scree'
    return z, kind


def g(x, y):
    return cell(x, y)[0]


KINDS = ['bed', 'wet', 'salt', 'ridge', 'track', 'basalt', 'sand', 'scree', 'cutSalt', 'cutSilt', 'cutSand', 'cutAsh', 'cutBasalt']
MATS = [M['laBed'], M['laWet'], M['laSalt'], M['laRidge'], M['laTrack'], M['laBasalt'], M['laSand'], M['laScree'], M['laCutSalt'],
        M['laCutSilt'], M['laCutSand'], M['laCutAsh'], M['laCutBasalt']]
SALTY = ('wet', 'salt', 'ridge', 'track')
BEDS = [(2.7, 'cutBasalt'), (2.1, 'cutAsh'), (1.5, 'cutBasalt'), (0.95, 'cutSilt'), (0.5, 'cutSand'), (0.1, 'cutAsh'), (-0.3, 'cutSilt'),
        (-0.65, 'cutBasalt'), (-9.0, 'cutSand')]                       # beds in the cut, top down: each above its floor (m), which wanders


def pick(_z, nzv, x, y):
    kind = cell(x / S, y / S)[1]
    if nzv < 0.7 and kind in ('scree', 'sand'):
        kind = 'basalt'
    return KINDS.index(kind)


def rim_side(z, x, y):
    """The tile's side: the salt crust under the flat or the lava under the field, then uneven beds of silt, sand, ash and basalt."""
    mx, my = x / S, y / S
    top, kind = cell(mx, my)
    zm = z / S
    a = math.atan2(my, mx)
    c, s = math.cos(a), math.sin(a)
    field = lava(mx, my) > 0.35                                        # judged by the field's smooth outline, so the cut has no teeth
    if not field and kind in SALTY and top - zm < 0.25 + 0.1 * nz(c * 5.0, s * 5.0, 12.0):
        return KINDS.index('cutSalt')
    if field and zm > ZW - 0.15 + 0.1 * nz(c * 7.0, s * 7.0, 12.5):
        return KINDS.index('cutBasalt')
    return KINDS.index(next(bed for k, (floor, bed) in enumerate(BEDS)
                            if zm > floor + 0.2 * nz(c * 2.5, s * 2.5, 14.0 + k) + 0.08 * nz(c * 9.0, s * 9.0, 15.0 + k)))


ground_tile(lambda x, y: g(x / S, y / S) * S, MATS, pick, rings=420, segs=1400, side=rim_side, side_rows=40)
K = Kit(PL)


# ------------------------------------------------------------------ the lake's surface, out to the basin's shore all round (the tongue and spits rise through it)
def shore_r(a):
    """How far from the lake's middle the basin's shore lies in the direction a."""
    r, step = 0.0, 0.25
    while cell(LX + r * math.cos(a), LY + r * math.sin(a), False)[0] < ZW - 0.02 and r < 30.0:
        r += step
    lo, hi = max(0.0, r - step), r
    for _ in range(12):
        mid = (lo + hi) / 2
        if cell(LX + mid * math.cos(a), LY + mid * math.sin(a), False)[0] < ZW:
            lo = mid
        else:
            hi = mid
    return lo


def lake():
    NS, NR = 360, 60
    radii = [shore_r(2 * math.pi * k / NS) + 0.14 for k in range(NS)]  # tucked a little into the bank
    bm = bmesh.new()
    centre = bm.verts.new(PL.p(LX, LY, ZW))
    rings = [[bm.verts.new(PL.p(LX + radii[k] * f * math.cos(2 * math.pi * k / NS), LY + radii[k] * f * math.sin(2 * math.pi * k / NS), ZW))
              for k in range(NS)] for f in (i / NR for i in range(1, NR + 1))]
    for k in range(NS):
        bm.faces.new((centre, rings[0][k], rings[0][(k + 1) % NS]))
    for a, b in zip(rings, rings[1:]):
        for k in range(NS):
            bm.faces.new((a[k], b[k], b[(k + 1) % NS], a[(k + 1) % NS]))
    finish('lake', bm, M['laWater'], smooth_sides=False)
    return radii


RADII = lake()


def shore_point(a, off):
    """A point off metres out from the basin's shore (inwards if negative) in the direction a."""
    k = int(round(a / (2 * math.pi) * 360)) % 360
    r = RADII[k] - 0.14 + off
    return LX + r * math.cos(a), LY + r * math.sin(a)


def on_lava(x, y):
    return lava(x, y) > 0.2 or tongue(x, y)[0] > -0.6


# ------------------------------------------------------------------ salt mushrooms and chimneys, crystals along the shore, mounds of crust, pearls in the shallows
CRYST = bmesh.new()


def crystal(x, y, z, size, tilt):
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=1.0)
    rot = Matrix.Rotation(rng.uniform(0, math.pi), 4, 'Z') @ Matrix.Rotation(rng.uniform(-tilt, tilt), 4, 'X') @ Matrix.Rotation(rng.uniform(-tilt, tilt), 4, 'Y')
    bmesh.ops.transform(tmp, matrix=Matrix.Translation(PL.p(x, y, z)) @ rot @ Matrix.Diagonal((size * S, size * S, size * rng.uniform(0.8, 1.4) * S, 1.0)),
                        verts=tmp.verts)
    me = bpy.data.meshes.new('crystalTmp')
    tmp.to_mesh(me)
    tmp.free()
    CRYST.from_mesh(me)
    bpy.data.meshes.remove(me)


BLOBS = []


def formation(x, y, tall, r, cap):
    """A salt mushroom (a lumpy stem under a broad cap) or chimney (a knobbly column), grown up out of the
    shallows or the bank."""
    z0 = g(x, y) - 0.1
    for k in range(6):
        t = k / 5
        BLOBS.append((PL.p(x + rng.uniform(-0.05, 0.05), y + rng.uniform(-0.05, 0.05), z0 + tall * t), r * (1.0 - 0.35 * t) * rng.uniform(0.9, 1.1) * S, 1.2))
    if cap:
        BLOBS.append((PL.p(x, y, z0 + tall), 1.9 * r * S, 0.42))
        BLOBS.append((PL.p(x + 0.3 * r, y - 0.2 * r, z0 + tall + 0.12 * r), 1.3 * r * S, 0.4))
    for _ in range(4):
        a, h = rng.uniform(0.0, 2 * math.pi), rng.uniform(0.15, 0.85)
        BLOBS.append((PL.p(x + 0.8 * r * math.cos(a), y + 0.8 * r * math.sin(a), z0 + h * tall), 0.45 * r * S, 0.9))


GROWN = []
for k in range(14):                                                    # clusters of them round the shore, out in the shallows and up on the bank
    a = 2 * math.pi * (k + rng.uniform(0.0, 0.7)) / 14
    for _ in range(rng.randint(2, 5)):
        x, y = shore_point(a + rng.uniform(-0.06, 0.06), rng.uniform(-2.2, 0.8))
        r = rng.uniform(0.16, 0.32)
        if PL.r(x, y) + 2 * r > PL.reach - 0.8 or on_lava(x, y) or any(math.hypot(x - gx, y - gy) < 2.2 * (r + gr) for gx, gy, gr in GROWN):
            continue
        GROWN.append((x, y, r))
        formation(x, y, rng.uniform(0.45, 1.3), r, rng.random() < 0.6)
for k in range(70):                                                    # clusters of cubic salt along the waterline
    a = 2 * math.pi * (k + rng.uniform(0.0, 0.8)) / 70
    cx, cy = shore_point(a, rng.uniform(-0.5, 0.7))
    if PL.r(cx, cy) > PL.reach - 1.5 or on_lava(cx, cy):
        continue
    for _ in range(rng.randint(5, 11)):
        x, y = cx + rng.uniform(-0.45, 0.45), cy + rng.uniform(-0.45, 0.45)
        size = rng.uniform(0.12, 0.34)
        crystal(x, y, max(g(x, y), ZW - 0.1) + 0.2 * size, size, 0.6)
MOUNDS = []
for _ in range(400):                                                   # low mounds of crust heaped on the bank, crystals on them
    if len(MOUNDS) >= 18:
        break
    x, y = shore_point(rng.uniform(0.0, 2 * math.pi), rng.uniform(0.2, 1.2))
    r = rng.uniform(0.5, 0.9)
    if PL.r(x, y) > PL.reach - 2.0 or on_lava(x, y) or any(math.hypot(x - mx, y - my) < r + mr + 1.5 for mx, my, mr in MOUNDS + GROWN):
        continue
    MOUNDS.append((x, y, r))
for x, y, r in MOUNDS:
    z0 = g(x, y)
    BLOBS.append((PL.p(x, y, z0 + 0.05), r * S, 0.5))
    for _ in range(3):
        a = rng.uniform(0.0, 2 * math.pi)
        BLOBS.append((PL.p(x + 0.6 * r * math.cos(a), y + 0.6 * r * math.sin(a), z0), 0.6 * r * S, 0.5))
    for _ in range(rng.randint(5, 9)):
        a, d = rng.uniform(0.0, 2 * math.pi), rng.uniform(0.0, 0.7 * r)
        crystal(x + d * math.cos(a), y + d * math.sin(a), z0 + 0.45 * r * (1.0 - d / r), rng.uniform(0.14, 0.3), 0.5)
blob_cloud('saltFormations', M['laCrust'], BLOBS, subdivisions=3)
finish('saltCrystals', CRYST, M['laCrystal'], smooth_sides=False)
PEARLS = []
for _ in range(450):                                                   # salt pearls rolled together in the shallows
    x, y = shore_point(rng.uniform(0.0, 2 * math.pi), -rng.uniform(0.1, 1.6) ** 1.3)
    if on_lava(x, y):
        continue
    r = rng.uniform(0.05, 0.12)
    PEARLS.append((PL.p(x, y, g(x, y) + 0.6 * r), r * S, 0.95))
blob_cloud('saltPearls', M['laPearl'], PEARLS, subdivisions=1)


# ------------------------------------------------------------------ black basalt blocks, piled on the lava field and its tongue, a few on the scarp and the flat
ROCKS = bmesh.new()
PLACED = []


def lava_block(x, y, r, base):
    """A block of basalt, angular: the hull of points scattered through a ball, its foot flat."""
    tmp = bmesh.new()
    for _ in range(16):
        a, b, k = rng.uniform(0.0, 2 * math.pi), math.acos(rng.uniform(-1.0, 1.0)), rng.uniform(0.75, 1.0)
        tmp.verts.new((k * math.sin(b) * math.cos(a), k * math.sin(b) * math.sin(a), max(-0.4, k * math.cos(b))))
    hull = bmesh.ops.convex_hull(tmp, input=list(tmp.verts))
    bmesh.ops.delete(tmp, geom=list({v for v in hull['geom_interior'] + hull['geom_unused'] if isinstance(v, bmesh.types.BMVert)}), context='VERTS')
    squat = rng.uniform(0.55, 0.8)
    bmesh.ops.transform(tmp, matrix=Matrix.Translation(PL.p(x, y, base + 0.15 * r)) @ Matrix.Rotation(rng.uniform(0, math.pi), 4, 'Z')
                        @ Matrix.Rotation(rng.uniform(-0.3, 0.3), 4, 'X') @ Matrix.Diagonal((r * S, r * rng.uniform(0.65, 0.9) * S, r * squat * S, 1.0)),
                        verts=tmp.verts)
    me = bpy.data.meshes.new('rockTmp')
    tmp.to_mesh(me)
    tmp.free()
    ROCKS.from_mesh(me)
    bpy.data.meshes.remove(me)
    PLACED.append((x, y, r, base + 0.15 * r + r * squat))


ZONES = (('field', 280, (0.25, 1.0), (-19.0, -6.0, -6.0, 12.0)), ('tongue', 70, (0.2, 0.7), (-13.0, -2.5, -2.5, 5.5)),
         ('scarp', 12, (0.5, 1.1), (-19.0, 19.0, 10.0, 19.0)), ('flat', 5, (0.35, 0.8), (-19.0, 19.0, -19.0, 19.0)))
for zone, count, sizes, (x0, x1, y0, y1) in ZONES:
    made = 0
    for _ in range(6000):
        if made >= count:
            break
        x, y, r = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(*sizes)
        here = {'field': lava(x, y) > 0.6 and basin_d(x, y) > 0.3, 'tongue': tongue(x, y)[0] > 0.3, 'scarp': y > slope_start(x) + 0.5,
                'flat': basin_d(x, y) > 4.0 and lava(x, y) < 0.1 and y < slope_start(x) - 1.0 and track_dist(x, y) > 2.5
                and not (-13.0 < x < 1.0 and -17.0 < y < -9.0) and not (8.0 < x < 16.0 and -14.0 < y < -7.0)}[zone]
        if not here or PL.r(x, y) + 1.1 * r > PL.reach - 0.3:
            continue
        apart = [(math.hypot(x - p[0], y - p[1]) / (r + p[2]), p[3]) for p in PLACED]   # how far from each block, in their sizes, and its top
        if min([n[0] for n in apart], default=9.0) < (0.35 if zone in ('field', 'tongue') else 1.6):
            continue
        base = min(g(x + 0.5 * r * i, y + 0.5 * r * j) for i in (-1, 0, 1) for j in (-1, 0, 1))
        piled = max([n[1] - 0.45 * r for n in apart if n[0] < 0.8], default=base)
        if piled > base + 1.6:
            continue
        lava_block(x, y, r, max(base, piled))
        made += 1
finish('lavaBlocks', ROCKS, M['laRock'], smooth_sides=False)


# ------------------------------------------------------------------ the salt caravan: three dromedaries with their loads, and the herder
def ellipsoid(bm, F, c, radii, pitch=0.0):
    """An ellipsoid at c (along, across, up in the animal's frame) with radii, pitched about its width."""
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=3, radius=1.0)
    x, y = F.at(c[0], c[1])
    bmesh.ops.transform(tmp, matrix=Matrix.Translation(PL.p(x, y, c[2])) @ Matrix.Rotation(F.a, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'Y')
                        @ Matrix.Diagonal((radii[0] * S, radii[1] * S, radii[2] * S, 1.0)), verts=tmp.verts)
    me = bpy.data.meshes.new('ellTmp')
    tmp.to_mesh(me)
    tmp.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)


class Frame:
    def __init__(self, x, y, a, z=0.0):
        self.x, self.y, self.a, self.z = x, y, a, z
        self.c, self.s = math.cos(a), math.sin(a)

    def at(self, u, v):
        return self.x + self.c * u - self.s * v, self.y + self.s * u + self.c * v


def camel(k, x, y, a, stride):
    """A dromedary walking: its deep body and single hump, the long neck curving down and up to the
    head, thin legs mid-stride with their knees; a wooden frame on the hump carrying two bundles of salt
    slabs, one each side, roped on."""
    z0 = g(x, y)
    F = Frame(x, y, a)
    bm = bmesh.new()
    for c, r, p in (((0.0, 0.0, 1.62), (0.85, 0.36, 0.38), 0.0), ((-0.05, 0.0, 1.95), (0.45, 0.3, 0.32), 0.0), ((0.55, 0.0, 1.55), (0.42, 0.33, 0.42), 0.3),
                    ((-0.62, 0.0, 1.58), (0.36, 0.33, 0.37), -0.2), ((1.75, 0.0, 2.3), (0.27, 0.12, 0.13), 0.25), ((1.97, 0.0, 2.22), (0.12, 0.1, 0.1), 0.0)):
        ellipsoid(bm, F, (c[0], c[1], z0 + c[2]), r, p)
    neck = ((0.9, 1.58, 0.21), (1.1, 1.56, 0.19), (1.3, 1.62, 0.17), (1.45, 1.78, 0.15), (1.55, 1.97, 0.14), (1.62, 2.15, 0.13))
    for (u0, h0, r0), (u1, h1, r1) in zip(neck, neck[1:]):            # the neck, close-set so it reads as one smooth curve
        for t in (0.0, 0.25, 0.5, 0.75, 1.0):
            r = r0 + (r1 - r0) * t
            ellipsoid(bm, F, (u0 + (u1 - u0) * t, 0.0, z0 + h0 + (h1 - h0) * t), (r, r * 0.9, r))
    for side in (-1.0, 1.0):                                           # the ears
        ellipsoid(bm, F, (1.62, side * 0.09, z0 + 2.42), (0.04, 0.03, 0.06))
    finish(f'camel{k}', bm, M['laCamel'], smooth_all=True)
    for (u, v, swing) in ((0.55, 0.18, stride), (0.55, -0.18, -stride), (-0.6, 0.18, -stride), (-0.6, -0.18, stride)):   # the legs
        hip = F.at(u, v)
        knee = F.at(u + 0.12 * swing + (0.06 if u > 0 else -0.08), v)
        foot = F.at(u + 0.32 * swing, v)
        tube(f'camel{k}Leg{u}{v}', M['laCamel'], [PL.p(*hip, z0 + 1.45), PL.p(*knee, z0 + 0.78), PL.p(*foot, z0 + 0.08)], 0.075 * S).data.use_fill_caps = True
        pads = bmesh.new()
        ellipsoid(pads, F, (u + 0.32 * swing + 0.05, v, z0 + 0.05), (0.13, 0.1, 0.05))
        finish(f'camel{k}Foot{u}{v}', pads, M['laCamelDark'], smooth_all=True)
    tube(f'camel{k}Tail', M['laCamelDark'], [PL.p(*F.at(-0.95, 0.0), z0 + 1.7), PL.p(*F.at(-1.02, 0.0), z0 + 1.35), PL.p(*F.at(-0.98, 0.0), z0 + 1.1)],
         0.03 * S)
    for u in (-0.25, 0.2):                                             # the wooden frame over the hump
        tube(f'camel{k}Frame{u}', M['laWood'], [PL.p(*F.at(u, -0.55), z0 + 1.3), PL.p(*F.at(u, -0.3), z0 + 2.32), PL.p(*F.at(u, 0.3), z0 + 2.32),
                                               PL.p(*F.at(u, 0.55), z0 + 1.3)], 0.035 * S)
    for side in (-1.0, 1.0):                                           # a bundle of slabs each side
        for j in range(5):
            K.turned_box('slab', *F.at(-0.02 + 0.03 * (j % 2), side * 0.66), 1.0, 0.3, z0 + 1.0 + 0.17 * j, z0 + 1.15 + 0.17 * j, a)
        for u in (-0.32, -0.02, 0.28):
            K.turned_box('rope', *F.at(u, side * 0.66), 0.05, 0.33, z0 + 0.98, z0 + 1.87, a)
    return F, z0


CARAVAN = []
for k, (x, y) in enumerate(((-10.0, -11.0), (-7.0, -12.2), (-4.0, -13.4))):
    CARAVAN.append(camel(k, x, y, math.radians(-16.0), (0.5, -0.4, 0.3)[k]))
for (Fa, za), (Fb, zb) in zip(CARAVAN, CARAVAN[1:]):                  # each tied head to tail to the one ahead
    tube(f'lead{Fa.x:.0f}', M['laRope'], [PL.p(*Fa.at(1.95, 0.0), za + 2.15), PL.p(*Fa.at(2.6, 0.0), za + 1.7), PL.p(*Fb.at(-0.6, 0.0), zb + 2.0)],
         0.02 * S)
HERDER = CARAVAN[-1][0].at(3.0, 0.25)
tube('leadRope', M['laRope'], [PL.p(*CARAVAN[-1][0].at(1.95, 0.0), CARAVAN[-1][1] + 2.15), PL.p(*CARAVAN[-1][0].at(2.5, 0.12), CARAVAN[-1][1] + 1.5),
                                PL.p(HERDER[0], HERDER[1], g(*HERDER) + 1.05)], 0.02 * S)


# ------------------------------------------------------------------ the white 4x4 at the end of its tracks
def four_by_four(x, y, a):
    """A white four-wheel drive: its body and bonnet, the glasshouse and roof with a rack, dark bumpers
    and wheel arches, lamps, four wheels and a spare on the back door."""
    F = Frame(x, y, a)
    z0 = g(x, y)
    K.turned_box('car', *F.at(0.0, 0.0), 4.7, 1.9, z0 + 0.5, z0 + 1.22, a)
    K.turned_box('glass', *F.at(-0.75, 0.0), 3.1, 1.78, z0 + 1.22, z0 + 1.72, a)
    K.turned_box('car', *F.at(-0.76, 0.0), 3.16, 1.82, z0 + 1.72, z0 + 1.82, a)
    K.turned_box('trim', *F.at(-0.8, 0.0), 2.4, 1.5, z0 + 1.85, z0 + 1.93, a)
    for u in (0.78, -0.45, -2.25):                                     # the pillars between the windows
        for v in (-0.87, 0.87):
            K.turned_box('car', *F.at(u, v), 0.1, 0.07, z0 + 1.22, z0 + 1.72, a)
    for u in (2.4, -2.4):
        K.turned_box('trim', *F.at(u, 0.0), 0.16, 1.95, z0 + 0.42, z0 + 0.72, a)
    for v in (-0.62, 0.62):
        K.turned_box('lamp', *F.at(2.36, v), 0.04, 0.3, z0 + 0.95, z0 + 1.12, a)
    for u in (1.45, -1.4):
        for v in (-0.85, 0.85):
            wx, wy = F.at(u, v)
            turn = Matrix.Translation(PL.p(wx, wy, z0 + 0.4)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
            cylinder(f'tyre{u}{v}', M['laTyre'], 0.4 * S, 0.3 * S, (0, 0, 0), segs=24, matrix=turn @ Matrix.Translation((0, 0, -0.15 * S)))
            cylinder(f'hub{u}{v}', M['laHub'], 0.2 * S, 0.32 * S, (0, 0, 0), segs=16, matrix=turn @ Matrix.Translation((0, 0, -0.16 * S)))
    sx, sy = F.at(-2.42, 0.0)
    spare = Matrix.Translation(PL.p(sx, sy, z0 + 1.0)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    cylinder('spare', M['laTyre'], 0.38 * S, 0.26 * S, (0, 0, 0), segs=24, matrix=spare @ Matrix.Translation((0, 0, -0.13 * S)))
    return F


CAR = four_by_four(11.5, -10.5, math.radians(140.0))
K.build({'car': M['laCar'], 'glass': M['laGlass'], 'trim': M['laTrim'], 'lamp': M['laLamp'], 'slab': M['laSlab'], 'rope': M['laRope']})


# ------------------------------------------------------------------ people: the herder, visitors by the 4x4 and at the water's edge
SPOTS = [(HERDER[0], HERDER[1], g(*HERDER))]
for u, v in ((0.3, 1.7), (-1.2, 1.6), (1.6, -1.6)):
    px, py = CAR.at(u, v)
    SPOTS.append((px, py, g(px, py)))
for a in (math.radians(-38.0), math.radians(-30.0)):
    px, py = shore_point(a, 0.9)
    SPOTS.append((px, py, g(px, py)))
K.people(SPOTS, PL.people_scale(1.0), seed=1155)
render('lake-assal')
