# Geirangerfjord in the high-quality look (hq.py, parts.py), laid out in metres, cut like a museum model:
# a close stretch of the fjord's deep green water, and across it the north wall bowing round the back,
# rising sheer to the forested plateau: buttresses standing out of it, gullies cut into it with scree
# fanning below them, rock roofs jutting from it, and green benches following it in and out. Down it,
# in a bay of their own, stream the Seven Sisters, seven white falls from the lip to the water, misting
# and foaming at their foot. To their right, part-way up the wall, an old farm sits on its ledge:
# turf-roofed log houses on a meadow with a few fruit trees. Towards both ends the wall steps down in
# shoulders into steep wooded slopes, so no cliff reaches the rim. Across the front corner the near shore
# rises from the water, rock and boulders under birch and spruce. A fjord ferry heads in towards the
# falls, white over a navy hull, its wake spreading behind. The water meets the rim in a clean flat cut.
# Run: blender -b --factory-startup -P geirangerfjord.py -- geirangerfjord-1024.png 1024 geirangerfjord.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
rng = random.Random(762)
PL = Plan(0.014, origin=(0.0, 0.0))
S = PL.S
ZW = 2.0                                                               # the fjord's level above the base
ZF = -1.8                                                              # the wall's foot, under the water
R_EDGE = 1.495


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def nz(a, b, c):
    return noise.noise(Vector((a, b, c)))


# ------------------------------------------------------------------ materials
def fjord_water(name, base, sheen):
    """Deep green fjord water, opaque, glossy, faintly rippled, the sky's sheen at a glancing view."""
    mat = material(name, base, 0.07, bump=0.12, bump_scale=1.0 / (2.5 * S), coat=0.4)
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
    """The water in section at the tile's edge, as in a museum model: matte, green under the surface
    darkening downwards; from within, the deep water going on beyond the edge."""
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


def falling(name, colour):
    """Falling water: white streaks running down it, the rock showing between them."""
    mat = material(name, colour, 0.45, sss=0.1)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    bsdf = n['Principled BSDF']
    stretch = n.new('ShaderNodeVectorMath')
    stretch.operation = 'MULTIPLY'
    stretch.inputs[1].default_value = (1.0 / (0.25 * S), 1.0 / (0.25 * S), 1.0 / (6.0 * S))
    l.new(coord.outputs['Object'], stretch.inputs[0])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0
    tex.inputs['Detail'].default_value = 4.0
    l.new(stretch.outputs['Vector'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.42, (0.0, 0.0, 0.0, 1.0)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.58, (1.0, 1.0, 1.0, 1.0)
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    clear = n.new('ShaderNodeBsdfTransparent')
    mix = n.new('ShaderNodeMixShader')
    l.new(ramp.outputs['Color'], mix.inputs[0])
    l.new(clear.outputs[0], mix.inputs[1])
    l.new(bsdf.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], n['Material Output'].inputs['Surface'])
    return mat


def streaked(mat, dark):
    """Rain streaks down a rock face: broad, irregular, darker runs, long up and down the wall."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    bsdf = n['Principled BSDF']
    stretch = n.new('ShaderNodeVectorMath')
    stretch.operation = 'MULTIPLY'
    stretch.inputs[1].default_value = (1.0 / (3.0 * S), 1.0 / (3.0 * S), 1.0 / (30.0 * S))
    l.new(coord.outputs['Object'], stretch.inputs[0])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0
    tex.inputs['Detail'].default_value = 3.0
    l.new(stretch.outputs['Vector'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.55, (1.0, 1.0, 1.0, 1.0)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.72, lin(dark)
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
    mat = material(name, colour, 1.0)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    clear = n.new('ShaderNodeBsdfTransparent')
    mix = n.new('ShaderNodeMixShader')
    mix.inputs[0].default_value = opacity
    l.new(clear.outputs[0], mix.inputs[1])
    l.new(n['Principled BSDF'].outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], n['Material Output'].inputs['Surface'])
    return mat


M['fjWater'] = fjord_water('fjWater', '#1d5b4f', '#4f8c86')
M['fjCut'] = water_cut('fjCut', '#2b7363', '#0f3a33', '#174b42', ZF - 4.5)
M['fjBed'] = material('fjBed', '#2c4a41', 0.9)
M['fjRock'] = cavity(streaked(material('fjRock', '#8b8881', 0.85, vary='#77756f', vary_scale=1.0 / (5.0 * S), bump=0.8, bump_scale=1.0 / (0.5 * S)), '#c4c1bb'), 0.08, 0.6)
M['fjRock2'] = cavity(streaked(material('fjRock2', '#7a7873', 0.85, vary='#686661', vary_scale=1.0 / (5.0 * S), bump=0.8, bump_scale=1.0 / (0.5 * S)), '#c4c1bb'), 0.08, 0.6)
M['fjMoss'] = material('fjMoss', '#58763b', 0.9, vary='#486430', vary_scale=1.0 / (3.0 * S), bump=0.5, bump_scale=1.0 / (0.4 * S))
M['fjGrass'] = material('fjGrass', '#7c9a42', 0.9, vary='#6a8a37', vary_scale=1.0 / (4.0 * S), bump=0.3, bump_scale=1.0 / (0.3 * S))
M['fjFloor'] = material('fjFloor', '#3f5c2e', 0.9, vary='#354f27', vary_scale=1.0 / (3.0 * S), bump=0.4, bump_scale=1.0 / (0.4 * S))
M['fjCutRock'] = cavity(material('fjCutRock', '#77746e', 0.9, vary='#6a675f', vary_scale=1.0 / (3.0 * S), bump=0.6, bump_scale=1.0 / (0.6 * S)), 0.06, 0.7)
M['fjCutRock2'] = cavity(material('fjCutRock2', '#88857e', 0.9, vary='#7a7770', vary_scale=1.0 / (3.0 * S), bump=0.6, bump_scale=1.0 / (0.6 * S)), 0.06, 0.7)
M['fjCutSoil'] = material('fjCutSoil', '#5b4a39', 0.95, vary='#4e3f31', vary_scale=1.0 / (1.0 * S), bump=0.4, bump_scale=1.0 / (0.3 * S))
M['fjFall'] = falling('fjFall', '#f5f9f9')
M['fjMist'] = misty('fjMist', '#f2f6f6', 0.45)
M['fjFoam'] = material('fjFoam', '#eef4f2', 0.6)
M['fjSpruce'] = material('fjSpruce', '#2f4e2b', 0.85, vary='#274424', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.3 * S))
M['fjBirch'] = material('fjBirch', '#62893b', 0.85, vary='#557a33', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.3 * S))
M['fjFruit'] = material('fjFruit', '#6f9440', 0.85, vary='#5f8336', vary_scale=1.0 / (1.0 * S), bump=0.4, bump_scale=1.0 / (0.2 * S))
M['fjTrunk'] = material('fjTrunk', '#4b3c2f', 0.9)
M['fjLogs'] = material('fjLogs', '#5c4939', 0.85, vary='#4d3c2f', vary_scale=1.0 / (1.5 * S))
M['fjTurf'] = material('fjTurf', '#6d8e3d', 0.95, vary='#5b7b33', vary_scale=1.0 / (1.0 * S), bump=0.6, bump_scale=1.0 / (0.1 * S))
M['fjBoard'] = material('fjBoard', '#3d3128', 0.85)
M['fjTrim'] = material('fjTrim', '#f0eee6', 0.6)
M['fjGlass'] = material('fjGlass', '#2d3a41', 0.15, coat=0.6)
M['fjStone'] = cavity(material('fjStone', '#8b8881', 0.85, vary='#77746d', vary_scale=1.0 / (0.5 * S), bump=0.6, bump_scale=1.0 / (0.1 * S)), 0.03, 0.7)
M['fjDoor'] = material('fjDoor', '#3a2e25', 0.8)
M['fjNavy'] = material('fjNavy', '#263950', 0.4, coat=0.3)
M['fjWhite'] = material('fjWhite', '#f2f2ee', 0.35, vary='#e8e8e3', vary_scale=10, coat=0.3)
M['fjDeck'] = material('fjDeck', '#8e9890', 0.8)
M['fjWin'] = material('fjWin', '#2b3843', 0.15, coat=0.6)
M['fjBoat'] = material('fjBoat', '#e2a73e', 0.5)
M['fjSteel'] = material('fjSteel', '#c3c7cb', 0.3, metallic=0.8)
M['fjCarA'] = material('fjCarA', '#5b6a78', 0.3, coat=0.5)
M['fjCarB'] = material('fjCarB', '#cfd2d4', 0.3, coat=0.5)
M['fjCarC'] = material('fjCarC', '#2f3338', 0.3, coat=0.5)
M['fjScree'] = cavity(material('fjScree', '#9c9992', 0.95, vary='#8a8780', vary_scale=1.0 / (3.0 * S), bump=0.6, bump_scale=1.0 / (0.8 * S)), 0.05, 0.7)
M['fjBoulder'] = cavity(material('fjBoulder', '#76736c', 0.85, vary='#67645d', vary_scale=1.0 / (1.5 * S), bump=0.4, bump_scale=1.0 / (0.4 * S)), 0.03, 0.7)




# ------------------------------------------------------------------ the ground: the fjord's floor; the north wall bowing round the back, standing out on its buttresses,
# set back into the falls' bay, cut by gullies with scree below, stepping down at both ends into wooded slopes; the plateau; the near shore
STEPS = ((12.0, 2.5), (2.5, 5.0), (15.0, 3.0), (2.0, 6.0), (14.0, 2.5), (3.0, 5.0), (16.0, 3.0), (1.5, 3.0))   # (rise, run) from the foot up
FARM_BENCH = 3                                                         # the bench the farm stands on
BUTTRESSES = ((-64.0, 7.0, 9.0), (-36.0, 6.0, 11.0), (24.0, 5.0, 10.0), (63.0, 6.0, 9.0), (82.0, 6.0, 7.0))   # (along the wall, half-width, how far out)
GULLIES = ((-77.0, 2.5, 7.0), (-49.0, 2.0, 6.0), (17.5, 1.8, 5.0), (72.0, 2.2, 6.0), (91.0, 2.5, 6.0))       # (along the wall, half-width, how deep)
ROOFS = ((-66.0, 0.36, 7.0), (-41.0, 0.6, 8.0), (-31.0, 0.86, 6.0), (24.5, 0.82, 6.5), (63.0, 0.62, 7.0))        # (along the wall, how high up, how long)
SHORE_A = math.radians(-95.0)                                         # the near shore's middle, on the rim at the picture's front right


def st(x, y):
    """Along the wall (s, to the right on the picture) and back from the camera (d)."""
    return x * 0.848 - y * 0.53, x * 0.53 + y * 0.848


def xy(s, d):
    return s * 0.848 + d * 0.53, -s * 0.53 + d * 0.848


def foot(s):
    """How far back the wall's foot is: bowed round the back of the fjord, set back into a bay where the
    falls come down, pushed forward on its buttresses and cut back in its gullies."""
    bow = 32.0 - 0.0035 * s * s + 3.0 * nz(s * 0.02, 0.0, 1.0) + 1.5 * nz(s * 0.07, 0.0, 1.5)
    bay = 12.0 * smooth((s + 24.0) / 6.0) * smooth((19.0 - s) / 6.0)
    out = sum(h * math.exp(-((s - c) / w) ** 2) for c, w, h in BUTTRESSES)
    cut = sum(h * math.exp(-((s - c) / w) ** 2) for c, w, h in GULLIES)
    return bow + bay - out + cut + 0.6 * nz(s * 0.3, 0.0, 3.2)


def height(s):
    """The lip's height: 62 m along the middle, stepping down in shoulders towards both ends."""
    a = abs(s)
    down = 0.3 * smooth((a - 58.0) / 8.0) + 0.27 * smooth((a - 76.0) / 7.0) + 0.22 * smooth((a - 90.0) / 7.0)
    return (62.0 + 6.0 * nz(s * 0.018, 0.0, 2.5) + 3.0 * nz(s * 0.06, 0.0, 2.6)) * (1.0 - down)


def farm_w(s):
    return smooth((s - 28.0) / 4.0) * smooth((58.0 - s) / 4.0)


def profile(s):
    """The wall's section at s: (back from the foot, height) points from the foot to the lip, its benches
    widening and pinching out along it, the farm's bench widened into a ledge; towards the ends its
    rises lean back into steep slopes."""
    top = height(s)
    lean = 1.0 + 0.6 * smooth((abs(s) - 60.0) / 30.0)
    rises, runs = [], []
    for k, (rise, run) in enumerate(STEPS):
        if rise >= 5.0:
            rises.append(rise * (1.0 + 0.5 * nz(s * 0.02, k, 3.7)))
            runs.append(run * lean * (1.0 + 0.4 * nz(s * 0.05, k, 3.5)))
        else:                                                          # a bench, wandering and pinching out
            rises.append(rise)
            runs.append(run * max(0.06, 0.2 + 1.8 * nz(s * 0.03, k, 3.4)))
    runs[FARM_BENCH] += 12.0 * farm_w(s)
    total = sum(rises)
    pts, t, z = [(0.0, ZF)], 0.0, ZF
    for rise, run in zip(rises, runs):
        t += run
        z += (top - ZF) * rise / total
        pts.append((t, z))
    return pts


def face(s, t, pts=None):
    """The wall's height t metres back from its foot, then the plateau's."""
    pts = pts or profile(s)
    t += 1.2 * nz(s * 0.2, t * 0.15, 3.6)
    for (t0, z0), (t1, z1) in zip(pts, pts[1:]):
        if t < t1:
            return z0 + (z1 - z0) * smooth((t - t0) / (t1 - t0))
    tb, top = pts[-1]
    return top + 0.06 * (t - tb) + 1.5 * nz(s * 0.05, t * 0.05, 3.8) * smooth((t - tb) / 4.0)


def wall(x, y):
    s, d = st(x, y)
    t = d - foot(s)
    if t < 0.0:                                                        # the fjord's floor, shelving up to the wall
        return -5.8 + 4.0 * smooth((t + 14.0) / 14.0) + 0.3 * nz(x * 0.1, y * 0.1, 4.0)
    return face(s, t)


SCREE = [(*xy(s0, foot(s0) + 1.0), r) for s0, r in ((-77.0, 16.0), (-49.0, 12.0), (72.0, 14.0), (91.0, 17.0))]   # below the gullies


def scree(x, y):
    """The cones of fallen rock below the gullies, as steep as scree lies."""
    return max(ZW - 2.5 + 0.72 * (r - math.hypot(x - ax, y - ay)) for ax, ay, r in SCREE)


def shore(x, y):
    """The near shore across the front corner: bare rock rising from the water to a wooded knoll, falling
    again towards the rim so that it is cut low there; under the water it shelves down to the floor."""
    a = math.atan2(y, x)
    da = math.atan2(math.sin(a - SHORE_A), math.cos(a - SHORE_A))
    w = max(1.0, smooth(1.0 - abs(da) / 0.6) * (38.0 + 5.0 * nz(a * 6.0, 0.0, 8.0) + 2.0 * nz(a * 20.0, 0.0, 8.2)))
    inland = w - (PL.reach + 0.4 - math.hypot(x, y)) + 3.0 * nz(x * 0.06, y * 0.06, 8.5) * smooth(w / 8.0)
    sink = 12.0 * (1.0 - smooth(w / 5.0))                              # its tips sink under the water
    if inland < 0.0:
        return ZW - 0.8 - 6.0 * smooth(-inland / 10.0) - sink
    peak = 4.0 + 9.0 * smooth(w / 30.0)
    rise, fall = smooth(inland / (0.45 * w)), smooth((inland - 0.45 * w) / (0.55 * w))
    bumps = 1.2 * nz(x * 0.15, y * 0.15, 8.7) * smooth(inland / 3.0) * (1.0 - fall)
    return ZW - 0.8 + peak * rise - (peak - 2.3) * fall + bumps - sink


def g(x, y):
    return max(wall(x, y), shore(x, y), scree(x, y))


KINDS = ['bed', 'rock', 'rock2', 'moss', 'grass', 'floor', 'cutRock', 'cutRock2', 'cutSoil', 'scree']
MATS = [M['fjBed'], M['fjRock'], M['fjRock2'], M['fjMoss'], M['fjGrass'], M['fjFloor'], M['fjCutRock'], M['fjCutRock2'], M['fjCutSoil'], M['fjScree']]


def pick(z, nzv, x, y):
    mx, my = x / S, y / S
    zm = z / S
    if zm < ZW - 0.3:
        return KINDS.index('bed')
    if scree(mx, my) > zm - 0.3:
        return KINDS.index('scree')
    sh = shore(mx, my)
    if sh > zm - 0.3:                                                  # the near shore: bare rock at the water and on its steep side to the fjord, moss and forest floor above
        if shore(mx * 1.01, my * 1.01) > sh and (zm < ZW + 3.0 + 1.0 * nz(mx * 0.3, my * 0.3, 5.2) or nzv < 0.8):
            return KINDS.index('rock2' if nz(mx * 0.08, my * 0.08, 5.4) > 0.0 else 'rock')
        return KINDS.index('floor' if nz(mx * 0.07, my * 0.07, 5.6) > 0.1 else 'moss')
    if nzv > 0.82:
        s, d = st(mx, my)
        return KINDS.index('floor' if d - foot(s) > profile(s)[-1][0] + 1.0 else 'grass')
    if nzv > 0.55 + 0.1 * nz(mx * 0.1, my * 0.1, 5.0):
        return KINDS.index('moss')
    s = st(mx, my)[0]
    return KINDS.index('rock2' if nz(s * 0.04, zm * 0.03, 5.5) > 0.2 else 'rock')


def rim_side(z, x, y):
    """The tile's side: under the plateau and the slopes, soil over gneiss in uneven beds; under the water, rock."""
    mx, my = x / S, y / S
    top = g(mx, my)
    zm = z / S
    a = math.atan2(my, mx)
    c, s = math.cos(a), math.sin(a)
    if top > ZW and top - zm < 1.4 + 0.5 * nz(c * 6.0, s * 6.0, 6.0):
        return KINDS.index('cutSoil')
    return KINDS.index('cutRock2' if math.floor((zm + 4.0 * nz(c * 3.0, s * 3.0, 6.5) + 2.0 * nz(c * 9.0, s * 9.0, 6.7)) / 11.0) % 2 else 'cutRock')


ground_tile(lambda x, y: g(x / S, y / S) * S, MATS, pick, rings=460, segs=1600, side=rim_side, side_rows=60)


def lip_at(s, z, pts):
    """How far back from the foot the face reaches height z at s."""
    lo, hi = 0.0, pts[-1][0]
    for _ in range(24):
        mid = (lo + hi) / 2
        if face(s, mid, pts) < z:
            lo = mid
        else:
            hi = mid
    return lo


ROOF_BM = bmesh.new()


def rock_roof(s, f, L):
    """A block of rock jutting from the face, its underside in shadow: the hull of points scattered
    through a flattened slab, its back sunk in the wall."""
    tmp = bmesh.new()
    for u in (-0.5, -0.3, -0.1, 0.1, 0.3, 0.5):
        su = s + u * L
        pts = profile(su)
        z = ZF + f * (pts[-1][1] - ZF)
        t = lip_at(su, z, pts)
        for v, w in ((-2.6, -1.0), (-2.9, 0.9), (2.5, -1.1), (2.5, 1.3)):
            out = v * (1.0 - 0.6 * abs(u) * 2.0) if v < 0.0 else v
            tmp.verts.new(PL.p(*xy(su + rng.uniform(-0.4, 0.4), foot(su) + t + out + rng.uniform(-0.4, 0.4)), z + w + rng.uniform(-0.25, 0.25)))
    hull = bmesh.ops.convex_hull(tmp, input=list(tmp.verts))
    bmesh.ops.delete(tmp, geom=list({v for v in hull['geom_interior'] + hull['geom_unused'] if isinstance(v, bmesh.types.BMVert)}), context='VERTS')
    me = bpy.data.meshes.new('roofTmp')
    tmp.to_mesh(me)
    tmp.free()
    ROOF_BM.from_mesh(me)
    bpy.data.meshes.remove(me)


for s0, f, L in ROOFS:
    rock_roof(s0, f, L)
finish('rockRoofs', ROOF_BM, M['fjRock2'], smooth_sides=False)
K = Kit(PL)


# ------------------------------------------------------------------ the fjord: its surface out to the rim, and its section at the cut
def water():
    NR, NS = 120, 720
    Rm = R_EDGE / S
    bm = bmesh.new()
    centre = bm.verts.new(PL.p(0.0, 0.0, ZW))
    rings = [[bm.verts.new(PL.p(Rm * i / NR * math.cos(2 * math.pi * k / NS), Rm * i / NR * math.sin(2 * math.pi * k / NS), ZW)) for k in range(NS)]
             for i in range(1, NR + 1)]
    for k in range(NS):
        bm.faces.new((centre, rings[0][k], rings[0][(k + 1) % NS]))
    for a, b in zip(rings, rings[1:]):
        for k in range(NS):
            bm.faces.new((a[k], b[k], b[(k + 1) % NS], a[(k + 1) % NS]))
    foot_ring = []
    for k in range(NS):
        x, y = Rm * math.cos(2 * math.pi * k / NS), Rm * math.sin(2 * math.pi * k / NS)
        foot_ring.append(bm.verts.new(PL.p(x, y, min(g(x, y) - 0.3, ZW - 0.1))))
    edge = rings[-1]
    for k in range(NS):
        f = bm.faces.new((edge[k], foot_ring[k], foot_ring[(k + 1) % NS], edge[(k + 1) % NS]))
        f.material_index = 1
    for k in range(NS):                                                # a crisp square corner where the surface meets the section
        bm.edges.get((edge[k], edge[(k + 1) % NS])).smooth = False
    multi('fjord', bm, [M['fjWater'], M['fjCut']], smooth=True)


water()


# ------------------------------------------------------------------ the Seven Sisters: seven falls from the lip to the water, braiding lower down, mist and foam at their foot
SISTERS = ((-17.0, 1.0), (-12.5, 1.8), (-6.8, 1.2), (-2.6, 2.0), (2.9, 1.3), (7.5, 1.9), (13.5, 1.0))   # where along the wall, and how wide at the lip
MIST, FOAM = [], []


def ribbon(name, s0, width, start, sway, seed):
    """A stream of falling water a little out from the wall, following it down from `start` (0 the lip,
    1 the water) and widening as it goes, swaying across it."""
    pts = profile(s0)
    T = pts[-1][0] + 0.4
    N = 110
    bm = bmesh.new()
    rows = []
    for i in range(int(start * N), N + 1):
        t = T * (1.0 - i / N)
        z = face(s0, t, pts)
        if z < ZW - 0.1:
            break
        sc = s0 + sway * nz(i * 0.04, seed, 7.0)
        w = width * (0.55 + 1.1 * i / N)
        d = foot(sc) + t - 0.6
        rows.append([bm.verts.new(PL.p(*xy(sc + v * w, d - 0.3 * (1.0 - 4.0 * v * v)), max(z, ZW - 0.1) + 0.05)) for v in (-0.5, 0.0, 0.5)])
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((a[0], b[0], b[1], a[1]))
        bm.faces.new((a[1], b[1], b[2], a[2]))
    finish(name, bm, M['fjFall'], smooth_all=True)


for k, (s0, width) in enumerate(SISTERS):
    ribbon(f'sister{k}', s0, width, rng.uniform(0.0, 0.12), 2.2, k)
    for j, side in enumerate((-1.0, 1.0)):                             # lower down each braids into strands
        if rng.random() < 0.7:
            ribbon(f'sister{k}Strand{j}', s0 + side * width * 0.9, width * 0.5, rng.uniform(0.3, 0.6), 2.0, k + 10 * j + 20)
    fx, fy = xy(s0, foot(s0) - 1.5)
    for _ in range(6):                                                 # spray where it lands
        MIST.append((PL.p(fx + rng.uniform(-2.0, 2.0), fy + rng.uniform(-2.0, 2.0), ZW + rng.uniform(0.5, 3.0)), rng.uniform(1.5, 2.8) * S, 0.7))
    for _ in range(10):                                                # and foam spreading on the water
        a, r = rng.uniform(0.0, 2 * math.pi), rng.uniform(0.0, 5.0)
        FOAM.append((PL.p(fx + r * math.cos(a), fy + r * math.sin(a), ZW), rng.uniform(0.8, 1.8) * S, 0.12))
blob_cloud('fallMist', M['fjMist'], MIST, subdivisions=2)


# ------------------------------------------------------------------ trees: forest on the plateau, birch and spruce on the wall's benches
CROWNS = {'fjSpruce': [], 'fjBirch': []}
TRUNKS = []
TREES = []
HOUSES = (33.0, 38.5, 44.5, 50.0)                                      # along the wall, the farm's houses


def tree(x, y, size, kind):
    z0 = g(x, y)
    if kind == 'fjSpruce':                                             # a spruce: stacked crowns narrowing upwards
        for k, (h, r) in enumerate(((0.28, 0.5), (0.52, 0.38), (0.74, 0.26), (0.9, 0.15))):
            CROWNS[kind].append((PL.p(x, y, z0 + h * size), r * size * 0.5 * S, 1.3 + 0.2 * k))
    else:                                                              # a birch: a rounded crown and a smaller one beside it
        CROWNS[kind].append((PL.p(x, y, z0 + 0.62 * size), 0.27 * size * S, 1.2))
        CROWNS[kind].append((PL.p(x + 0.12 * size, y - 0.08 * size, z0 + 0.48 * size), 0.18 * size * S, 1.1))
    TRUNKS.append((x, y, z0, size))
    TREES.append((x, y, 0.28 * size))


def room(x, y, r):
    return PL.r(x, y) + r < PL.reach - 1.0 and all(math.hypot(x - tx, y - ty) > 0.75 * (r + tr) for tx, ty, tr in TREES)


for i in range(-40, 41):                                               # the plateau's forest, on a jittered grid
    for j in range(0, 40):
        s, d = i * 3.0 + rng.uniform(-1.2, 1.2), j * 3.0 + rng.uniform(-1.2, 1.2)
        if d - foot(s) < profile(s)[-1][0] + 2.0 or rng.random() < 0.12:
            continue
        x, y = xy(s, d)
        size = rng.uniform(6.0, 10.0)
        if room(x, y, 0.28 * size):
            tree(x, y, size, 'fjSpruce' if rng.random() < 0.8 else 'fjBirch')
for _ in range(12000):                                                 # on the wall's benches
    s = rng.uniform(-110.0, 110.0)
    if abs(s) < 22.0 or any(abs(s - hs) < 5.0 for hs in HOUSES):
        continue                                                       # the falls' face stays bare, the houses clear
    pts = profile(s)
    k = rng.choice((1, 3, 5))
    t = pts[k][0] + rng.uniform(0.2, 0.9) * (pts[k + 1][0] - pts[k][0])
    x, y = xy(s, foot(s) + t)
    z = g(x, y)
    slope = max(abs(g(x + 1.0, y) - z), abs(g(x, y + 1.0) - z), abs(g(x - 1.0, y) - z), abs(g(x, y - 1.0) - z))
    if z < ZW + 1.0 or slope > 0.9:
        continue
    size = rng.uniform(4.0, 7.5)
    if room(x, y, 0.28 * size):
        tree(x, y, size, 'fjBirch' if rng.random() < 0.6 else 'fjSpruce')
made = 0
for _ in range(9000):                                                  # the wooded slopes where the wall steps down at its ends
    if made >= 240:
        break
    s = rng.choice((-1.0, 1.0)) * rng.uniform(60.0, 110.0)
    x, y = xy(s, foot(s) + rng.uniform(0.0, profile(s)[-1][0]))
    z = g(x, y)
    slope = max(abs(g(x + 1.0, y) - z), abs(g(x, y + 1.0) - z), abs(g(x - 1.0, y) - z), abs(g(x, y - 1.0) - z))
    size = rng.uniform(5.0, 8.5)
    if z > ZW + 1.5 and slope < 1.3 and room(x, y, 0.28 * size):
        tree(x, y, size, 'fjSpruce' if rng.random() < 0.65 else 'fjBirch')
        made += 1
BOULDERS = bmesh.new()
STONES = []


def boulder(x, y, r):
    """A rounded block of gneiss, its foot sunk in the ground."""
    tmp = bmesh.new()
    for _ in range(24):
        a, b, k = rng.uniform(0.0, 2 * math.pi), math.acos(rng.uniform(-1.0, 1.0)), rng.uniform(0.85, 1.0)
        tmp.verts.new((k * math.sin(b) * math.cos(a), k * math.sin(b) * math.sin(a), k * math.cos(b)))
    hull = bmesh.ops.convex_hull(tmp, input=list(tmp.verts))
    bmesh.ops.delete(tmp, geom=list({v for v in hull['geom_interior'] + hull['geom_unused'] if isinstance(v, bmesh.types.BMVert)}), context='VERTS')
    base = min(g(x + r * i, y + r * j) for i in (-0.7, 0.7) for j in (-0.7, 0.7))
    squat = rng.uniform(0.6, 0.85)
    bmesh.ops.transform(tmp, matrix=Matrix.Translation(PL.p(x, y, base + 0.25 * r * squat)) @ Matrix.Rotation(rng.uniform(0.0, math.pi), 4, 'Z')
                        @ Matrix.Diagonal((r * S, r * rng.uniform(0.7, 0.95) * S, r * squat * S, 1.0)), verts=tmp.verts)
    me = bpy.data.meshes.new('boulderTmp')
    tmp.to_mesh(me)
    tmp.free()
    BOULDERS.from_mesh(me)
    bpy.data.meshes.remove(me)
    STONES.append((x, y, r))


for _ in range(8000):                                                  # boulders along the near shore's waterline and below the scree
    if len(STONES) >= 70:
        break
    if rng.random() < 0.7:
        a, rr = SHORE_A + rng.uniform(-0.45, 0.45), PL.reach - rng.uniform(2.0, 36.0)
        x, y = rr * math.cos(a), rr * math.sin(a)
    else:
        ax, ay, sr = rng.choice(SCREE)
        x, y = ax + rng.uniform(-sr, sr), ay + rng.uniform(-sr, sr)
    r = rng.uniform(1.2, 3.0)
    z = g(x, y)
    if (ZW - 0.6 < z < ZW + 2.5 and PL.r(x, y) + r < PL.reach - 1.0 and all(math.hypot(x - bx, y - by) > br + r for bx, by, br in STONES)
            and all(math.hypot(x - tx, y - ty) > tr + r for tx, ty, tr in TREES)):
        boulder(x, y, r)
finish('boulders', BOULDERS, M['fjBoulder'], smooth_all=True)
made = 0
for _ in range(8000):                                                  # birch and spruce on the near shore
    if made >= 90:
        break
    a, rr = SHORE_A + rng.uniform(-0.42, 0.42), PL.reach - rng.uniform(1.0, 32.0)
    x, y = rr * math.cos(a), rr * math.sin(a)
    z = g(x, y)
    slope = max(abs(g(x + 1.0, y) - z), abs(g(x, y + 1.0) - z), abs(g(x - 1.0, y) - z), abs(g(x, y - 1.0) - z))
    size = rng.uniform(4.5, 8.0)
    if (z > ZW + 2.0 and shore(x, y) > z - 0.3 and slope < 0.8 and room(x, y, 0.28 * size)
            and all(math.hypot(x - bx, y - by) > br + 0.3 * size for bx, by, br in STONES)):
        tree(x, y, size, 'fjBirch' if rng.random() < 0.55 else 'fjSpruce')
        made += 1
for kind, blobs in CROWNS.items():
    blob_cloud(kind + 'Crowns', M[kind], blobs, subdivisions=2)
for k, (x, y, z0, size) in enumerate(TRUNKS):
    if k % 3 == 0:
        cylinder(f'trunk{k}', M['fjTrunk'], 0.03 * size * S, 0.3 * size * S, PL.p(x, y, z0 - 0.3), segs=6)


# ------------------------------------------------------------------ the farm on its ledge: turf-roofed log houses on a meadow, fruit trees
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


ALONG = math.atan2(-0.53, 0.848)                                       # the wall's line


def turf_house(x, y, L, W, H):
    """A log house: a stone footing, dark log walls with small white-framed windows and a door on the
    side towards the fjord, and a steep roof of boards under a thick green turf."""
    z0 = min(g(x + 0.5 * L * i, y + 0.5 * W * j) for i in (-1, 1) for j in (-1, 1))
    F = Frame(x, y, ALONG, z0)
    K.turned_box('stone', x, y, L + 0.4, W + 0.4, z0 - 1.5, z0 + 0.5, ALONG)
    K.turned_box('logs', x, y, L, W, z0 + 0.5, z0 + H, ALONG)
    rise = 0.36 * W
    frame_prism('logs', F, -L / 2, L / 2, [(-W / 2, H), (W / 2, H), (0.0, H + rise)])
    over = 0.5
    frame_prism('board', F, -L / 2 - over, L / 2 + over, [(-W / 2 - over, H - 0.25), (0.0, H + rise - 0.05), (W / 2 + over, H - 0.25), (W / 2 + over, H - 0.05),
                                                          (0.0, H + rise + 0.15), (-W / 2 - over, H - 0.05)])
    frame_prism('turf', F, -L / 2 - over + 0.1, L / 2 + over - 0.1, [(-W / 2 - over + 0.1, H - 0.05), (0.0, H + rise + 0.15), (W / 2 + over - 0.1, H - 0.05),
                                                                     (W / 2 + over - 0.15, H + 0.3), (0.0, H + rise + 0.6), (-W / 2 - over + 0.15, H + 0.3)])
    n = max(1, int(L / 3.0))
    for k in range(n):
        u = -L / 2 + (k + 0.5) * L / n
        if k == n // 2:
            K.turned_box('door', *F.at(u, -W / 2 - 0.05), 1.0, 0.12, z0 + 0.5, z0 + 2.4, ALONG)
            continue
        K.turned_box('trim', *F.at(u, -W / 2 - 0.06), 1.1, 0.12, z0 + 1.2, z0 + 2.3, ALONG)
        K.turned_box('glass', *F.at(u, -W / 2 - 0.1), 0.8, 0.12, z0 + 1.35, z0 + 2.15, ALONG)


def on_bench(s, f):
    """The point f of the way across the farm's bench at s."""
    pts = profile(s)
    t0, t1 = pts[FARM_BENCH][0], pts[FARM_BENCH + 1][0]
    return xy(s, foot(s) + t0 + f * (t1 - t0))


FARM = []
for s, size in zip(HOUSES, ((8.0, 5.0, 3.0), (10.0, 6.0, 3.3), (7.0, 4.5, 2.8), (6.0, 4.5, 2.6))):
    x, y = on_bench(s, 0.55)
    turf_house(x, y, *size)
    FARM.append((x, y))
for s, f in ((35.8, 0.3), (41.5, 0.85), (47.3, 0.3), (52.5, 0.8)):    # fruit trees round the houses
    x, y = on_bench(s, f)
    z0 = g(x, y)
    cylinder(f'fruitTrunk{s}', M['fjTrunk'], 0.15 * S, 2.0 * S, PL.p(x, y, z0 - 0.2), segs=8)
    blob_cloud(f'fruitCrown{s}', M['fjFruit'], [(PL.p(x, y, z0 + 3.0), 1.8 * S, 0.85), (PL.p(x + 0.8, y - 0.4, z0 + 2.6), 1.2 * S, 0.8)], subdivisions=2)


# ------------------------------------------------------------------ the ferry, white over a navy hull, its wake behind it
def ship_hull(F, L, B, D, draft):
    """A ferry's hull lofted from its sections: flat-bottomed with round bilges and upright sides, the
    bow drawn to a raked stem with the sheer rising to it, a square transom; navy below, white above."""
    z0 = ZW - draft
    N = 32
    rows = []
    bm = bmesh.new()
    for i in range(N + 1):
        s = i / N * 0.995
        u = (s - 0.5) * L
        bow = max(0.0, (s - 0.7) / 0.3)
        hb = B / 2 * max(0.02, 1.0 - bow ** 2.0) ** 0.55 * (0.95 + 0.05 * smooth(s / 0.06))
        zs = z0 + D + 1.4 * bow ** 2
        zk = z0 + 2.2 * bow ** 2.4
        r = min(1.6, 0.8 * hb)
        side = [(0.0, zk), (hb - r, zk)] + [(hb - r + r * math.sin(q), zk + r - r * math.cos(q)) for q in (0.5, 1.0, 1.4)] + [(hb, zk + r), (hb * (1.0 + 0.05 * bow), zs)]
        rows.append([bm.verts.new(PL.p(*F.at(u + 1.5 * bow * (z - z0) / D, v), z)) for v, z in [(-v, z) for v, z in reversed(side[1:])] + side])
    for a, b in zip(rows, rows[1:]):
        for j in range(len(a) - 1):
            f = bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
            f.material_index = 0 if (a[j].co.z + a[j + 1].co.z) / 2 < G + (ZW + 2.0) * S else 1
    transom = bm.faces.new(list(reversed(rows[0])))
    transom.material_index = 1
    for e in transom.edges:
        e.smooth = False
    multi('ferryHull', bm, [M['fjNavy'], M['fjWhite']], smooth=True)
    return z0 + D


def ferry(x, y, a, L):
    """A fjord ferry: the hull, an open car deck aft with cars on it, two white decks of saloons with
    bands of windows, the bridge forward with its wings, a funnel, a mast, lifeboats and rails."""
    F = Frame(x, y, a, 0.0)
    B = L * 0.2
    deck = ship_hull(F, L, B, 6.0, 3.0)
    K.turned_box('deck', *F.at(-0.05 * L, 0.0), 0.86 * L, B * 0.94, deck - 0.3, deck - 0.05, a)
    for u, v, role in ((-0.42, -0.22, 'carA'), (-0.36, 0.2, 'carB'), (-0.3, -0.2, 'carC'), (-0.42, 0.2, 'carC')):
        cu, cv = u * L, v * B
        K.turned_box(role, *F.at(cu, cv), 4.4, 1.8, deck, deck + 1.0, a)
        K.turned_box(role, *F.at(cu - 0.3, cv), 2.4, 1.6, deck + 1.0, deck + 1.5, a)
    lo, hi = -0.24 * L, 0.3 * L
    K.turned_box('white', *F.at((lo + hi) / 2, 0.0), hi - lo, B * 0.9, deck, deck + 2.8, a)
    K.turned_box('win', *F.at((lo + hi) / 2 + 0.5, 0.0), hi - lo - 3.0, B * 0.9 + 0.12, deck + 1.0, deck + 2.0, a)
    lo2, hi2 = -0.16 * L, 0.22 * L
    K.turned_box('white', *F.at((lo2 + hi2) / 2, 0.0), hi2 - lo2, B * 0.82, deck + 2.8, deck + 5.3, a)
    K.turned_box('win', *F.at((lo2 + hi2) / 2 + 0.5, 0.0), hi2 - lo2 - 3.0, B * 0.82 + 0.12, deck + 3.6, deck + 4.6, a)
    K.turned_box('white', *F.at(hi2 - 3.5, 0.0), 6.0, B * 1.02, deck + 5.3, deck + 7.6, a)
    K.turned_box('win', *F.at(hi2 - 1.0, 0.0), 1.2, B * 0.9, deck + 6.2, deck + 7.2, a)
    K.turned_box('win', *F.at(hi2 - 3.5, 0.0), 4.0, B * 1.02 + 0.12, deck + 6.2, deck + 7.2, a)
    K.turned_box('white', *F.at(hi2 - 3.5, 0.0), 6.6, B * 1.05, deck + 7.6, deck + 7.9, a)
    for side in (-1.0, 1.0):                                           # rails round the open decks, lifeboats
        K.turned_box('white', *F.at((lo + hi) / 2, side * B * 0.45), hi - lo, 0.08, deck + 2.8, deck + 3.8, a)
        K.turned_box('white', *F.at(0.3 * L + 4.0, side * B * 0.47), 8.0, 0.08, deck, deck + 1.0, a)
        K.turned_box('boat', *F.at(-0.05 * L, side * B * 0.47), 5.5, 1.6, deck + 3.0, deck + 4.2, a)
    fx, fy = F.at(-0.1 * L, 0.0)
    turn = Matrix.Translation(PL.p(fx, fy, deck + 5.3)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((1.6, 1.0, 1.0, 1.0))
    cylinder('funnel', M['fjWhite'], 1.3 * S, 4.2 * S, (0, 0, 0), segs=20, matrix=turn)
    cylinder('funnelTop', M['fjNavy'], 1.32 * S, 1.0 * S, (0, 0, 4.2 * S), segs=20, matrix=turn)
    mx, my = F.at(hi2 - 3.0, 0.0)
    cylinder('mast', M['fjSteel'], 0.15 * S, 6.0 * S, PL.p(mx, my, deck + 7.9), segs=8)
    return F, deck


FERRY, DECK = ferry(*xy(-45.0, -4.0), ALONG + 0.26, 62.0)
K.build({'stone': M['fjStone'], 'logs': M['fjLogs'], 'board': M['fjBoard'], 'turf': M['fjTurf'], 'trim': M['fjTrim'], 'glass': M['fjGlass'],
         'door': M['fjDoor'], 'deck': M['fjDeck'], 'white': M['fjWhite'], 'win': M['fjWin'], 'boat': M['fjBoat'], 'carA': M['fjCarA'],
         'carB': M['fjCarB'], 'carC': M['fjCarC']})
for k in range(40):                                                    # the wake, spreading behind, and the bow wave
    u = -31.0 - 1.6 * k
    spread = 3.0 + 0.32 * k
    for side in (-1.0, 1.0):
        wx, wy = FERRY.at(u, side * spread + rng.uniform(-0.6, 0.6))
        if PL.r(wx, wy) < PL.reach - 3.0 and g(wx, wy) < ZW - 0.5:
            FOAM.append((PL.p(wx, wy, ZW), rng.uniform(0.9, 1.6) * (1.0 - k / 50) * S, 0.12))
    wx, wy = FERRY.at(u, rng.uniform(-2.5, 2.5))
    if k < 18 and PL.r(wx, wy) < PL.reach - 3.0 and g(wx, wy) < ZW - 0.5:
        FOAM.append((PL.p(wx, wy, ZW), rng.uniform(1.0, 2.0) * S, 0.1))
for side in (-1.0, 1.0):
    for k in range(6):
        wx, wy = FERRY.at(31.0 - 1.5 * k, side * (6.4 + 0.5 * k))
        FOAM.append((PL.p(wx, wy, ZW), 0.9 * S, 0.12))
blob_cloud('foam', M['fjFoam'], FOAM, subdivisions=2)


# ------------------------------------------------------------------ people: on the ferry's decks and at the farm
SPOTS = [(*FERRY.at(u, v), DECK + 2.8) for u, v in ((-10.0, -4.0), (-6.0, -3.5), (-2.0, 4.0), (2.0, -4.2), (8.0, -3.0))]
SPOTS += [(*FERRY.at(u, v), DECK) for u, v in ((24.0, -3.0), (26.0, 1.5))]
for x, y in FARM[:2]:
    SPOTS.append((x + 3.0, y - 4.0, g(x + 3.0, y - 4.0)))
K.people(SPOTS, PL.people_scale(1.0), seed=762)
render('geirangerfjord')
