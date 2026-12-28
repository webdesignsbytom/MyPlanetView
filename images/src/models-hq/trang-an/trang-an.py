# Tràng An (Ninh Bình, Vietnam) in the high-quality look (hq.py, parts.py), laid out in metres: the
# flooded valley of tower karst, a still lake of matte jade-green water with limestone towers rising
# straight out of it all round, of many heights; each steep-walled, fluted from top to foot by the rain,
# undercut at the waterline by a notch under an overhanging lip, with shelves jutting from its cliffs;
# clothed in dense forest, a velvety shell of small crowns that follows the rock, bare grey limestone,
# streaked dark and ochre, showing on the sheerest faces, under every overhang and in a band above the
# water, darkened where the water wets it. On the right a low arched tunnel runs into the foot of a tower
# at water level, a sampan gliding into it. In the lake the temple on its little island: a stone
# embankment with its coping, a landing of steps into the water; a three-way gate with its tiled roofs,
# lanterned pillars and lotus finials; a paved court with its bronze incense burner and potted trees;
# the hall on its stone platform up a flight between dragon rails: a veranda of round columns on stone
# bases, curved brackets out to the eave purlin, doors of panels and lattice set deep behind their
# frames, a side window of turned balusters, a clerestory, and two tiers of curved roofs of aged tiles
# with their rolls, hips and upturned corner hooks, the ridge with two dragons facing the moon. Sampans
# on the lake, slim boats with real hulls, each rowed by a woman pushing the oars with her feet, tourists
# in life jackets and conical hats. Along the left shore a grassy bank of rice paddies between their
# bunds, two farmers in them; an old banyan and other trees grouped on the island and the bank; lotus
# leaves in the shallows. The ground and the lake are one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P trang-an.py -- trang-an-1024.png 1024 trang-an.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from parts import offset_outline
from mathutils import noise
from mathutils.bvhtree import BVHTree

setup(base=False)
PL = Plan(0.018)
S = PL.S
K = Kit(PL)
TAU = 2 * math.pi
rng = random.Random(1438)

SCENE = bpy.context.scene
CAM = Vector((-math.sin(math.radians(32)), -math.cos(math.radians(32)), 0.0))     # toward the camera, in plan


# ------------------------------------------------------------------ material helpers
def node_mix(n, l, a, b, fac, blend='MIX'):
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    m.blend_type = blend
    if isinstance(fac, (int, float)):
        m.inputs['Factor'].default_value = fac
    else:
        l.new(fac, m.inputs['Factor'])
    for sock, v in ((m.inputs[6], a), (m.inputs[7], b)):
        if isinstance(v, str):
            sock.default_value = lin(v)
        elif isinstance(v, tuple):
            sock.default_value = v
        else:
            l.new(v, sock)
    return m.outputs[2]


def stretched(n, l, coord, across, down, detail=4.0):
    """Noise drawn out `down` metres tall and `across` metres wide: rain streaks, tones."""
    st = n.new('ShaderNodeVectorMath')
    st.operation = 'MULTIPLY'
    st.inputs[1].default_value = (1.0 / (across * S), 1.0 / (across * S), 1.0 / (down * S))
    l.new(coord.outputs['Object'], st.inputs[0])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0
    tex.inputs['Detail'].default_value = detail
    l.new(st.outputs['Vector'], tex.inputs['Vector'])
    return tex.outputs['Fac']


def remap(n, l, src, lo, hi, top=1.0):
    mr = n.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = lo
    mr.inputs['From Max'].default_value = hi
    mr.inputs['To Max'].default_value = top
    l.new(src, mr.inputs['Value'])
    return mr.outputs['Result']


def attribute(n, name):
    a = n.new('ShaderNodeAttribute')
    a.attribute_name = name
    return a.outputs['Fac']


def rowed(mat, axis, period, colour):
    """Rows of a crop across a field, `period` metres apart along `axis`, their plants in `colour`
    standing up from the furrows between them."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    wave = n.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = axis
    wave.wave_profile = 'SIN'
    wave.inputs['Scale'].default_value = 0.1 * TAU / (period * S)
    l.new(coord.outputs['Object'], wave.inputs['Vector'])
    bsdf = n['Principled BSDF']
    base = bsdf.inputs['Base Color']
    src = base.links[0].from_socket if base.links else tuple(base.default_value)
    l.new(node_mix(n, l, src, colour, remap(n, l, wave.outputs['Fac'], 0.55, 1.0, 0.7)), base)
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.5
    bump.inputs['Distance'].default_value = 0.002
    l.new(wave.outputs['Fac'], bump.inputs['Height'])
    if bsdf.inputs['Normal'].links:
        l.new(bsdf.inputs['Normal'].links[0].from_socket, bump.inputs['Normal'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def karst_material():
    """A tower's one material: grey limestone streaked pale, dark and ochre by the rain, darkened where
    the water wets it and deep in the tunnel; and where the mesh's 'forest' says so its forest, a velvety
    green in grouped tones, darker in the hollows between the crowns."""
    mat = material('taKarst', '#86837b', 0.9, vary='#7c7971', vary_scale=0.35 / S, bump=0.55, bump_scale=0.9 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    rock = n['Principled BSDF']
    coord = n.new('ShaderNodeTexCoord')
    col = rock.inputs['Base Color'].links[0].from_socket
    for colour, across, down, lo, hi, amount in (('#b9b5ab', 2.6, 30.0, 0.52, 0.72, 0.55), ('#4f4d48', 1.7, 34.0, 0.56, 0.74, 0.6),
                                                 ('#a07a52', 7.0, 16.0, 0.6, 0.78, 0.45)):
        col = node_mix(n, l, col, colour, remap(n, l, stretched(n, l, coord, across, down), lo, hi, amount))
    col = node_mix(n, l, col, '#424a40', remap(n, l, attribute(n, 'wet'), 0.0, 1.0, 0.8))
    col = node_mix(n, l, col, '#25231f', attribute(n, 'cave'))
    l.new(col, rock.inputs['Base Color'])
    cavity(mat, 2.2 * S, 0.5)
    wood = n.new('ShaderNodeBsdfPrincipled')
    wood.inputs['Roughness'].default_value = 0.92
    leaf = node_mix(n, l, '#36602d', '#56843c', remap(n, l, stretched(n, l, coord, 26.0, 26.0, 3.0), 0.36, 0.68))
    leaf = node_mix(n, l, leaf, '#6f9a47', remap(n, l, stretched(n, l, coord, 2.4, 2.4, 2.0), 0.52, 0.74, 0.4))
    ao = n.new('ShaderNodeAmbientOcclusion')
    ao.samples = 8
    ao.inputs['Distance'].default_value = 1.6 * S
    shade = n.new('ShaderNodeValToRGB')
    shade.color_ramp.elements[0].color = (0.48, 0.48, 0.48, 1.0)
    l.new(ao.outputs['AO'], shade.inputs['Fac'])
    leaf = node_mix(n, l, leaf, shade.outputs['Color'], 1.0, 'MULTIPLY')
    l.new(leaf, wood.inputs['Base Color'])
    btex = n.new('ShaderNodeTexNoise')
    btex.inputs['Scale'].default_value = 1.6 / S
    btex.inputs['Detail'].default_value = 8.0
    l.new(coord.outputs['Object'], btex.inputs['Vector'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.55
    bump.inputs['Distance'].default_value = 0.002
    l.new(btex.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], wood.inputs['Normal'])
    mix = n.new('ShaderNodeMixShader')
    l.new(remap(n, l, attribute(n, 'forest'), 0.45, 0.55), mix.inputs['Fac'])
    l.new(rock.outputs['BSDF'], mix.inputs[1])
    l.new(wood.outputs['BSDF'], mix.inputs[2])
    l.new(mix.outputs['Shader'], n['Material Output'].inputs['Surface'])
    return mat


def ground_material():
    """The ground's one material: the bank's grass, and where the ground's 'water' says so the lake,
    matte jade-green in one even colour, a little deeper by the towers' feet ('shade') and paler along the
    bank ('shore'); the attributes run smoothly between the ground's points, so the shore is a curve."""
    mat = material('taGround', '#7c9e52', 0.92, vary='#86a85b', vary_scale=0.12 / S, bump=0.35, bump_scale=1.2 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    water = n.new('ShaderNodeBsdfPrincipled')
    water.inputs['Roughness'].default_value = 0.62
    water.inputs['IOR'].default_value = 1.33
    if 'Specular IOR Level' in water.inputs:
        water.inputs['Specular IOR Level'].default_value = 0.35
    jade = node_mix(n, l, '#5a9784', '#3f6f5f', remap(n, l, attribute(n, 'shade'), 0.0, 1.0, 0.8))
    jade = node_mix(n, l, jade, '#78ab95', attribute(n, 'shore'))
    l.new(jade, water.inputs['Base Color'])
    mix = n.new('ShaderNodeMixShader')
    l.new(remap(n, l, attribute(n, 'water'), 0.46, 0.54), mix.inputs['Fac'])
    l.new(n['Principled BSDF'].outputs['BSDF'], mix.inputs[1])
    l.new(water.outputs['BSDF'], mix.inputs[2])
    l.new(mix.outputs['Shader'], n['Material Output'].inputs['Surface'])
    return mat


M['taKarst'] = karst_material()
M['taGround'] = ground_material()
MAT = {
    'embank': ashlar('taEmbank', '#9b9588', '#6b665d', '#8f897d', 1.3, 0.55, S),
    'coping': material('taCoping', '#bdb6a6', 0.8, vary='#aea797', vary_scale=0.5 / S, bump=0.2, bump_scale=3.0 / S),
    'plat': ashlar('taPlat', '#b9b2a3', '#8a8376', '#ada697', 1.0, 0.45, S),
    'pave': ashlar('taPave', '#a9866a', '#7b5f4b', '#9d7a5e', 0.6, 0.6, S),
    'grass': material('taGrass', '#7ea455', 0.9, vary='#88ad5d', vary_scale=0.2 / S, bump=0.3, bump_scale=2.0 / S),
    'wall': cavity(material('taWall', '#d4ae69', 0.85, vary='#c9a362', vary_scale=0.4 / S, bump=0.15, bump_scale=3.0 / S), 0.6 * S, 0.6),
    'wood': cavity(material('taWood', '#553828', 0.7, vary='#4a3123', vary_scale=0.8 / S), 0.4 * S, 0.6),
    'door': cavity(material('taDoor', '#7d5536', 0.65, vary='#6f4b30', vary_scale=1.0 / S), 0.3 * S, 0.65),
    'col': material('taCol', '#5a3c2b', 0.5, vary='#523627', vary_scale=1.0 / S),
    'shade': material('taShade', '#3d2f24', 0.9),
    'ridge': cavity(material('taRidge', '#b9af9b', 0.8, vary='#ada38f', vary_scale=0.6 / S), 0.3 * S, 0.6),
    'dragon': material('taDragon', '#7d998a', 0.55, vary='#6f8b7c', vary_scale=2.0 / S),
    'gold': material('taGold', '#d0aa55', 0.4, metallic=0.6),
    'pillar': cavity(material('taPillar', '#e2d6bb', 0.85, vary='#d6c9ac', vary_scale=0.6 / S), 0.5 * S, 0.55),
    'pillarIn': material('taPillarIn', '#bfae8c', 0.85),
    'bronze': material('taBronze', '#6b5a3a', 0.45, metallic=0.7),
    'hull': material('taHull', '#6d4d33', 0.7, vary='#7b593b', vary_scale=0.6 / S, bump=0.2, bump_scale=4.0 / S),
    'hullIn': material('taHullIn', '#96724d', 0.75),
    'oar': material('taOar', '#a8865c', 0.7),
    'vest': material('taVest', '#e8792d', 0.7),
    'hat': material('taHat', '#e9dba9', 0.8),
    'blouse': material('taBlouse', '#4b6a89', 0.75),
    'skin': M['skin'],
    'denim': M['denim'],
    'trunk': M['trunk'],
    'rice': rowed(material('taRice', '#82b83d', 0.85, vary='#72a634', vary_scale=0.9 / S, bump=0.6, bump_scale=2.6 / S), 'X', 1.2, '#4f7d2a'),
    'riceGold': rowed(material('taRiceGold', '#c9b54a', 0.85, vary='#b8a43f', vary_scale=0.9 / S, bump=0.6, bump_scale=2.6 / S), 'Y', 1.2, '#8f7f2e'),
    'paddy': rowed(material('taPaddy', '#88b9ab', 0.45, vary='#7eae95', vary_scale=0.9 / S), 'X', 1.2, '#6f9f45'),
    'bund': material('taBund', '#5f7a37', 0.9, vary='#6b843f', vary_scale=0.5 / S, bump=0.5, bump_scale=2.0 / S),
    'dao': material('taDao', '#9c8f7a', 0.8),
    'lotus': material('taLotus', '#5b8f45', 0.7, vary='#6a9c4d', vary_scale=1.0 / S),
}
TONES = [material(f'taCrown{k}', c, 0.85, vary=v, vary_scale=0.15 / S, bump=0.45, bump_scale=0.5 / S)
         for k, (c, v) in enumerate((('#3c6a32', '#447337'), ('#4d7a3b', '#55833f'), ('#628a41', '#6a9246')))]


# ------------------------------------------------------------------ the lake and the bank
SH0, SH1 = math.radians(158.0), math.radians(230.0)


def shore_r(th):
    """The bank's shoreline: its distance from the middle at bearing th (out past the rim beyond its ends)."""
    if not SH0 < th < SH1:
        return 999.0
    w = sst(SH0, SH0 + math.radians(18), th) * sst(SH1, SH1 - math.radians(18), th)
    return 86.0 - 26.0 * w + 2.0 * math.sin(th * 6.0 + 0.8) * w


def inland(X, Y):
    """How far (X, Y) lies inland of the bank's shore, in metres; below 0 in the lake."""
    return math.hypot(X, Y) - shore_r(math.atan2(Y, X) % TAU)


def H(X, Y):
    d = inland(X, Y)
    return 0.0 if d <= 0.0 else 0.55 * sst(0.0, 3.0, d)


# the massifs: x, y, foot radius, height, stretch, turn, wall (the part of the height that stands sheer), lean,
# seed, and the lesser peaks crowding round the main one (dx, dy, size, height, as parts of the main one's)
MASSIFS = [(-47.0, 30.0, 12.5, 50.0, 1.15, 0.6, 0.66, (0.02, -0.03), 11, [(9.0, -8.0, 0.55, 0.78), (-9.0, 5.0, 0.5, 0.92)]),
           (-22.0, 52.0, 14.5, 68.0, 1.2, -0.3, 0.7, (0.0, 0.03), 23, [(13.0, -3.0, 0.55, 0.86), (-11.0, -8.0, 0.5, 0.7)]),
           (10.0, 58.0, 13.5, 77.0, 1.0, 0.2, 0.72, (0.03, 0.0), 37, [(-11.0, -4.0, 0.5, 0.74), (10.0, -8.0, 0.5, 0.9)]),
           (14.0, 30.0, 8.5, 42.0, 1.15, 0.9, 0.64, (-0.03, 0.02), 41, [(6.5, 5.0, 0.6, 0.8)]),
           (44.0, 42.0, 13.5, 60.0, 1.1, 0.4, 0.68, (0.0, 0.0), 53, [(-9.0, -7.0, 0.55, 0.84), (7.0, 6.0, 0.5, 0.7)]),
           (42.0, 9.0, 13.5, 55.0, 1.05, -0.4, 0.66, (0.02, 0.02), 67, [(8.0, 9.0, 0.6, 0.9), (-3.0, 13.0, 0.5, 0.72)]),
           (58.0, -24.0, 9.0, 38.0, 1.2, 1.0, 0.62, (0.0, 0.0), 79, [(-5.0, -6.0, 0.55, 0.78)]),
           (24.0, -48.0, 5.0, 24.0, 1.1, 0.3, 0.72, (0.02, 0.0), 83, [(5.0, 3.0, 0.55, 0.62), (-3.5, 4.5, 0.5, 0.45)])]
TOWERS = []                                                 # every peak: x, y, foot radius, height, stretch, turn, wall, lean, seed
for cx, cy, R, h, ex, rot, wall, lean, seed, subs in MASSIFS:
    TOWERS.append((cx, cy, R, h, ex, rot, wall, lean, seed))
    for k, (dx, dy, f, g) in enumerate(subs):
        TOWERS.append((cx + dx, cy + dy, R * f, h * g, ex, rot + 0.9 * (k + 1), wall - 0.04, (lean[1] - 0.02 * dx / R, lean[0] - 0.02 * dy / R), seed * 7 + k))
CAVE_TOWER = [t[:2] for t in TOWERS].index((42.0, 9.0))
CAVE_DIR = Vector((0.53, 0.85, 0.0)).normalized()                  # the tunnel runs in this way, away from the camera


land = ground_tile(lambda x, y: H(x / S, y / S) * S, [M['taGround']], lambda z, nz, x, y: 0, rings=300, segs=900)
import numpy as np


def vsst(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


pos = np.empty(len(land.data.vertices) * 3)
land.data.vertices.foreach_get('co', pos)
X, Y = pos[0::3] / S, pos[1::3] / S
th = np.mod(np.arctan2(Y, X), TAU)
w = vsst(SH0, SH0 + math.radians(18), th) * vsst(SH1, SH1 - math.radians(18), th)
d = np.where((th > SH0) & (th < SH1), np.hypot(X, Y) - (86.0 - 26.0 * w + 2.0 * np.sin(th * 6.0 + 0.8) * w), -999.0)
shade = np.zeros_like(X)
for cx, cy, R, h, ex, rot in (t[:6] for t in TOWERS):
    dx, dy = X - cx, Y - cy
    c, s_ = math.cos(rot), math.sin(rot)
    q = np.maximum(0.0, np.hypot((dx * c + dy * s_) / ex, (-dx * s_ + dy * c) * ex) - R)
    towards = dx * CAM.x + dy * CAM.y                                          # deeper in front of a foot, as its reflection
    shade = np.maximum(shade, np.exp(-q / (5.0 + 6.0 * vsst(0.0, 25.0, towards))) * min(1.0, h / 45.0) * np.where(q > 0.0, 1.0, 0.4))
values = {'water': np.clip(0.5 - d, 0.0, 1.0), 'shade': shade, 'shore': np.where(d < 0.5, 0.5 * np.exp(-np.maximum(0.0, -d) / 2.5), 0.0)}
for key, vals in values.items():
    land.data.attributes.new(key, 'FLOAT', 'POINT').data.foreach_set('value', vals.astype(np.float32))


# ------------------------------------------------------------------ shared pieces
ROUND = {}


def rbm(role):
    return ROUND.setdefault(role, bmesh.new())


def limb(role, A, B, r1, r2=None, segs=12):
    """A round piece from A to B (tile units), radius r1 to r2 metres: a column, an arm, a hat."""
    A, B = Vector(A), Vector(B)
    d = B - A
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(rbm(role), cap_ends=True, cap_tris=False, segments=segs, radius1=r1 * S, radius2=(r1 if r2 is None else r2) * S,
                          depth=d.length, matrix=Matrix.Translation((A + B) / 2) @ rot)


def post(role, x, y, z0, z1, r1, r2=None, segs=20):
    limb(role, PL.p(x, y, z0), PL.p(x, y, z1), r1, r2, segs)


def rod(role, a, b, w, h=None):
    """A square beam w by h metres from a to b (points in metres)."""
    h = w if h is None else h
    A, B = Vector(a), Vector(b)
    d = (B - A).normalized()
    side = d.cross(Vector((0.0, 0.0, 1.0)))
    if side.length < 1e-3:
        side = d.cross(Vector((1.0, 0.0, 0.0)))
    side.normalize()
    up = side.cross(d).normalized()
    bm = K.bm(role)
    rim = [side * sx * w / 2 + up * sz * h / 2 for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    add_prism(bm, [bm.verts.new(PL.p(*(A + c))) for c in rim], [bm.verts.new(PL.p(*(B + c))) for c in rim])


def turn(name, role, prof, x, y, z, segs=24):
    """A turned piece from (radius, height) pairs in metres, standing at (x, y, z)."""
    return lathe(name, MAT[role], [(r * S, hh * S) for r, hh in prof], PL.p(x, y, z), segs=segs, smooth=True)


def square(x, y, r):
    return [(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)]


def rectangle(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def flight(role, x0, x1, y_top, y_bot, z_top, z_bot, n):
    """A flight of n steps along y from the top edge y_top down to y_bot, x0 to x1 wide."""
    dy, dz = (y_bot - y_top) / n, (z_top - z_bot) / n
    prof = [(y_top - 0.15 * math.copysign(1, dy), z_bot - 0.5), (y_top - 0.15 * math.copysign(1, dy), z_top - 0.03)]
    for i in range(n):
        prof += [(y_top + dy * (i + 1), z_top - 0.03 - dz * i), (y_top + dy * (i + 1), z_top - 0.03 - dz * (i + 1))]
    prof.append((y_bot, z_bot - 0.5))
    K.prism_x(role, x0, x1, prof)


def angdiff(a, b):
    return (a - b + math.pi) % TAU - math.pi


CROWNS = ([], [], [])


def crown(x, y, z, r, rnd, tone=None, squat=0.85):
    """A tree's crown r metres across at (x, y, z): a big soft blob with smaller ones round it."""
    tone = rnd.randrange(3) if tone is None else tone
    CROWNS[tone].append((PL.p(x, y, z), 0.72 * r * S, squat))
    for _ in range(rnd.randint(4, 6)):
        a, o = rnd.uniform(0, TAU), rnd.uniform(0.45, 0.75) * r
        CROWNS[(tone + rnd.choice((0, 0, 1))) % 3].append((PL.p(x + o * math.cos(a), y + o * math.sin(a), z + rnd.uniform(-0.35, 0.2) * r),
                                                           rnd.uniform(0.42, 0.6) * r * S, rnd.uniform(0.75, 0.9)))


def tree(x, y, z, h, r, rnd, tone=None):
    """A tree: its trunk forking into the grouped crown."""
    lean = (rnd.uniform(-0.12, 0.12) * r, rnd.uniform(-0.12, 0.12) * r)
    tube('taTrunk', MAT['trunk'], [PL.p(x, y, z - 0.2), PL.p(x + lean[0] * 0.5, y + lean[1] * 0.5, z + h * 0.45), PL.p(x + lean[0], y + lean[1], z + h * 0.72)],
         max(0.16, r * 0.07) * S)
    crown(x + lean[0], y + lean[1], z + h - 0.55 * r, r, rnd, tone)


# ------------------------------------------------------------------ the karst towers
def dome(X, Y, Z, cell, off):
    """A soft bump in each cell of a Voronoi grid `cell` metres across: one crown in the forest."""
    d = noise.voronoi(Vector((X / cell, Y / cell, Z / cell)) + off, distance_metric='DISTANCE')[0][0]
    return math.sqrt(max(0.0, 1.0 - (d / 0.85) ** 2))


def flutes(X, Y, Z, off, across, down):
    """1 along the upright flutes the rain has cut in the rock, falling to 0 between them."""
    v = abs(noise.noise(Vector((X / across, Y / across, Z / down)) + off))
    return (1.0 - min(1.0, v / 0.28)) ** 2


def tower_mesh(cx, cy, R, h, ex, rot, wall, lean, seed):
    """A karst tower's bare form as a closed mesh: sheer walls, lobed in plan, bulging and leaning a
    little, with shelves jutting out over the cliffs, a rounded lumpy crown, and at the waterline a notch
    cut back under an overhanging lip."""
    tr = random.Random(seed)
    off = Vector((tr.uniform(0, 90), tr.uniform(0, 90), tr.uniform(0, 90)))
    lobes = [(tr.uniform(0.05, 0.09), 2, tr.uniform(0, TAU)), (tr.uniform(0.04, 0.07), 3, tr.uniform(0, TAU)),
             (tr.uniform(0.02, 0.04), 5, tr.uniform(0, TAU)), (tr.uniform(0.01, 0.02), 9, tr.uniform(0, TAU))]
    ledges = [(tr.uniform(0, TAU), tr.uniform(0.2, 0.62) * h, tr.uniform(1.0, 2.0), tr.uniform(0.3, 0.6)) for _ in range(tr.randint(2, 4))]
    nd, pk = tr.uniform(1.3, 1.9), tr.uniform(1.5, 2.2)
    knob = h * tr.uniform(0.14, 0.22)                                         # the crown's knobs and saddles
    ribs = max(5, round(TAU * R / 8.5))                                       # upright ribs and gullies down the walls
    ca, sa = math.cos(rot), math.sin(rot)

    def lump(X, Y):
        return 0.5 + 0.5 * noise.noise(Vector((X / (0.55 * R), Y / (0.55 * R), 0.37 * seed)))

    def prof(t):
        u = max(0.0, (t - wall) / (1.0 - wall))
        return (1.0 - 0.14 * t) * max(0.0, 1.0 - u ** pk) ** 0.55

    zs = [-2.5 + 0.3 * k for k in range(22)]                                  # fine rows through the notch
    z0 = zs[-1]
    acc, pz, pr = 0.0, z0, R * prof(z0 / h)
    for k in range(1, 6001):
        z = z0 + (h - z0) * k / 6000
        r = R * prof(z / h)
        acc += math.hypot(z - pz, r - pr)
        pz, pr = z, r
        if acc >= 0.5:
            if r < 0.5:
                break
            zs.append(z)
            acc = 0.0
    na = max(96, 4 * int(TAU * R * max(ex, 1.0 / ex) * 1.15 / 0.47 / 4))
    bm = bmesh.new()
    rings = []
    for z in zs:
        t = max(0.0, z / h)
        u = max(0.0, (t - wall) / (1.0 - wall))
        ox, oy = cx + lean[0] * h * t ** 1.5, cy + lean[1] * h * t ** 1.5
        ring = []
        for j in range(na):
            a = TAU * j / na
            co, si = math.cos(a), math.sin(a)
            f = 1.0 + sum(am * math.sin(nn * a + ph + 0.7 * t) for am, nn, ph in lobes)
            f += 0.05 * noise.noise(Vector((co * R / 7.0, si * R / 7.0, z / 9.0)) + off)
            f += 0.07 * noise.noise(Vector((co * 0.8, si * 0.8, z / 22.0)) + off * 0.5)
            f += 0.2 * u * noise.noise(Vector((co * 1.3, si * 1.3, 0.37 * seed)))                          # a lumpy crown
            g = noise.noise(Vector((co * 0.9, si * 0.9, z / 30.0)) + off * 0.3)
            f += 0.07 * (0.7 + 0.5 * noise.noise(Vector((co * 2.0, si * 2.0, z / 14.0)) + off)) * math.sin(ribs * a + 2.2 * g) * (1.0 - 0.6 * u)
            r = R * prof(t) * f
            for la, lz, lamp, lw in ledges:                                                                 # shelves: a sharp underside, a sloping top
                d = z - lz
                r += lamp * sst(-0.7, 0.0, d) * (1.0 - sst(0.0, 7.0, d)) * math.exp(-(angdiff(a, la) / lw) ** 2) * (1.0 - u)
            if z < 4.5:                                                                                     # the notch at the waterline, its lip over it
                depth = nd * (0.75 + 0.5 * (0.5 + 0.5 * noise.noise(Vector((co * 2.2, si * 2.2, 3.1)) + off)))
                zc = 0.85 + 0.25 * noise.noise(Vector((co * 3.0, si * 3.0, 7.7)) + off)
                r += -depth * math.exp(-((z - zc) / 0.95) ** 2) + 0.28 * math.exp(-((z - 2.35) / 0.4) ** 2)
            lx, ly = r * co * ex, r * si / ex
            X, Y = ox + lx * ca - ly * sa, oy + lx * sa + ly * ca
            ring.append(bm.verts.new(PL.p(X, Y, z + knob * u ** 1.3 * lump(X, Y))))
        rings.append(ring)
    tx, ty = cx + lean[0] * h, cy + lean[1] * h
    top = bm.verts.new(PL.p(tx, ty, zs[-1] + 0.25 + knob * lump(tx, ty)))
    for k in range(len(rings)):
        for j in range(na):
            jj = (j + 1) % na
            if k + 1 < len(rings):
                bm.faces.new((rings[k][j], rings[k][jj], rings[k + 1][jj], rings[k + 1][j]))
            else:
                bm.faces.new((rings[k][j], rings[k][jj], top))
    bm.faces.new(list(reversed(rings[0])))
    return bm, off


def cave_cutter(mx, my, w, hgt, s0=-6.0, s1=21.0, seed=5):
    """The tunnel's void as a closed mesh: a low arch over the water, its sides upright to the springing,
    the rock of its walls and roof rough, narrowing and lowering as it runs in along CAVE_DIR from the
    mouth (mx, my)."""
    off = Vector((seed * 3.1, seed * 1.7, seed * 2.3))
    dx, dy = CAVE_DIR.x, CAVE_DIR.y
    bm = bmesh.new()
    rings = []
    ns, m = int((s1 - s0) / 0.4), 48
    for i in range(ns + 1):
        s = s0 + (s1 - s0) * i / ns
        ww = w / 2 * (1.0 - 0.3 * sst(1.0, s1, s))
        hh = hgt * (1.0 - 0.25 * sst(1.0, s1, s))
        ring = []
        for j in range(m):
            p = TAU * j / m
            c, sn = math.cos(p), math.sin(p)
            u = ww * math.copysign(abs(c) ** 0.55, c)
            v = 1.0 + (hh - 1.0) * sn ** 1.15 if sn >= 0 else 1.0 - 2.6 * abs(sn) ** 0.35
            q = Vector((s / 2.5, u / 2.5, v / 2.5)) + off
            u *= 1.0 + 0.09 * noise.noise(q)
            v += (0.3 * noise.noise(q * 1.7) if sn > 0 else 0.0)
            ring.append(bm.verts.new(PL.p(mx + s * dx - u * dy, my + s * dy + u * dx, v)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for j in range(m):
            jj = (j + 1) % m
            bm.faces.new((a[j], a[jj], b[jj], b[j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return bm


def cut(bm, cutter):
    """bm with the cutter's volume taken out (Blender's exact boolean), as a new bmesh."""
    me, mc = bpy.data.meshes.new('taTmp'), bpy.data.meshes.new('taTmpCut')
    bm.to_mesh(me)
    cutter.to_mesh(mc)
    bm.free()
    cutter.free()
    ob, co = bpy.data.objects.new('taTmp', me), bpy.data.objects.new('taTmpCut', mc)
    SCENE.collection.objects.link(ob)
    SCENE.collection.objects.link(co)
    mod = ob.modifiers.new('cave', 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.object = co
    try:
        mod.solver = 'EXACT'
    except TypeError:
        pass
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    out = bmesh.new()
    out.from_mesh(ev.to_mesh())
    ev.to_mesh_clear()
    for o in (ob, co):
        bpy.data.objects.remove(o)
    bpy.data.meshes.remove(me)
    bpy.data.meshes.remove(mc)
    return out


def clump(p, nrm, r, rnd, hang=False):
    """A clump of shrubs and small trees clinging to the rock at p (metres), facing nrm: a soft blob with
    lesser ones round it along the face, each sunk a little into the rock."""
    tone = rnd.randrange(3)
    t1 = nrm.cross(Vector((0.0, 0.0, 1.0)))
    t1 = t1.normalized() if t1.length > 0.3 else Vector((1.0, 0.0, 0.0))
    t2 = nrm.cross(t1).normalized()
    CROWNS[tone].append((PL.p(*(p + nrm * 0.22 * r)), 0.62 * r * S, 0.9))
    for _ in range(rnd.randint(4, 6)):
        a, o = rnd.uniform(0, TAU), rnd.uniform(0.4, 0.85) * r
        q = p + (t1 * math.cos(a) + t2 * math.sin(a)) * o + nrm * rnd.uniform(0.0, 0.2) * r
        CROWNS[(tone + rnd.choice((0, 0, 1))) % 3].append((PL.p(*q), rnd.uniform(0.4, 0.58) * r * S, rnd.uniform(0.8, 0.95)))
    if hang:                                                                 # on a sheer face a short broken drape below it
        for o, rr in ((0.85, 0.46), (1.5, 0.34))[:rnd.randint(1, 2)]:
            q = p + t2 * o * r + t1 * rnd.uniform(-0.2, 0.2) * r + nrm * 0.05 * r
            CROWNS[tone].append((PL.p(*q), rr * r * S, 0.95))


def clothe(bm, h, R, off, seed, cave=None):
    """Clothes a tower in what grows on it: a low velvety cover of small crowns on its tops and the tops of
    its ledges, in broken patches clinging in the cracks of the sheer walls, and clumps of shrubs and small
    trees sitting on them all; between them bare limestone, fluted by the rain, under every overhang and
    in a band over the water. With `cave` (its mouth (x, y), width, height) the tunnel's walls stay bare."""
    bm.normal_update()
    lay = {k: bm.verts.layers.float.new(k) for k in ('forest', 'wet', 'cave')}
    small = sst(11.0, 5.0, R)                                                    # slim towers show more of their rock
    sp = 4.6 - 1.2 * small                                                       # the clumps' spacing
    moves, spots = [], {}
    cr = random.Random(seed * 31 + 7)
    for v in bm.verts:
        X, Y, Z = v.co.x / S, v.co.y / S, (v.co.z - G) / S
        n = v.normal
        up = sst(0.3, 0.62, n.z)                                                 # the tops, and the ledges' tops
        summit = sst(0.84, 0.95, Z / h)
        gully = flutes(X, Y, Z, off * 1.3, 2.4, 9.0)
        patch = noise.noise(Vector((X / 4.2, Y / 4.2, Z / 6.0)) + off * 1.9) + 0.3 * gully
        cling = sst(0.16 + 0.1 * small, 0.3 + 0.1 * small, patch)              # broken patches in the cracks
        bare = 1.0 - max(up, cling, summit)
        zf = 2.8 + 4.5 * max(0.0, noise.noise(Vector((X / 11.0, Y / 11.0, 0.5)) + off))
        c = max(sst(zf + 1.2, zf - 0.3, Z), sst(-0.08, -0.35, n.z), bare)
        inside, damp = 0.0, 1.0
        if cave:
            (mx, my), w, hgt = cave
            s = (X - mx) * CAVE_DIR.x + (Y - my) * CAVE_DIR.y
            lat = -(X - mx) * CAVE_DIR.y + (Y - my) * CAVE_DIR.x
            edge = max(abs(lat) - w / 2, Z - hgt)
            if s > -2.0 and edge < 0.8:
                inside = sst(1.5, 9.0, s)
                damp = 0.0
            else:
                damp = sst(0.8, 3.5, max(edge, -s - 2.0))
            c = max(c, 1.0 - sst(3.0, 8.0, max(edge, -s)))
        forest, thick = 1.0 - sst(0.4, 0.6, c), 1.0 - sst(0.3, 0.7, c)
        crowns = 0.62 * dome(X, Y, Z, 2.6, off) + 0.38 * dome(X, Y, Z, 1.3, off * 1.7)
        rock = -0.75 * flutes(X, Y, Z, off, 2.0, 24.0) - 1.1 * flutes(X, Y, Z, off * 0.6, 5.5, 40.0)
        moves.append(n * (thick * (0.2 + 0.85 * crowns) + (1.0 - thick) * rock) * damp * S)
        v[lay['forest']] = forest
        v[lay['wet']] = sst(1.7, 0.4, Z) * (1.0 - inside)
        v[lay['cave']] = inside * 0.35
        if forest > 0.9 and max(up, summit, cling) > 0.95 and damp > 0.9 and Z > zf + 2.0:                        # one clump at most in each cell, picked at random
            key = (round(X / sp), round(Y / sp), round(Z / sp))
            cnt, _ = spots.get(key, (0, None))
            if cr.random() * (cnt + 1) < 1.0:
                spots[key] = (cnt + 1, (v, n.copy(), max(up, summit)))
            else:
                spots[key] = (cnt + 1, spots[key][1])
    for v, mv in zip(bm.verts, moves):
        v.co += mv
    for key in sorted(spots):
        v, n, flat = spots[key][1]
        if cr.random() > 0.35 + 0.3 * flat:                                    # fewer on the sheer faces than on the ledges and tops
            continue
        p = Vector((v.co.x / S, v.co.y / S, (v.co.z - G) / S))
        clump(p, n, cr.uniform(1.6, 2.6) * (1.0 - 0.3 * small), cr, hang=n.z < 0.3)


CAVE = None
for k, (cx, cy, R, h, ex, rot, wall, lean, seed) in enumerate(TOWERS):
    bm, off = tower_mesh(cx, cy, R, h, ex, rot, wall, lean, seed)
    cave = None
    if k == CAVE_TOWER:
        tree_ = BVHTree.FromBMesh(bm)
        start = Vector((cx, cy, 0.0)) - CAVE_DIR * (R * 3.0)
        hit = tree_.ray_cast(PL.p(start.x, start.y, 3.2), CAVE_DIR)[0]
        mx, my = hit.x / S - CAVE_DIR.x * 0.6, hit.y / S - CAVE_DIR.y * 0.6
        cave = ((mx, my), 11.0, 6.0)
        CAVE = cave
        bm = cut(bm, cave_cutter(mx, my, 11.0, 6.0))
    clothe(bm, h, R, off, seed, cave)
    multi(f'taTower{k}', bm, [M['taKarst']], smooth=True)


# ------------------------------------------------------------------ the temple's island
# The island and its temple are laid out in their own metres about IC and drawn 1.3 times larger about WC, their
# middle on the lake, through a plan of their own (the people on them keep the scene's size).
PS = PL.people_scale(1.5)
KG, PLG, SG = K, PL, S
ZI = 1.2                                                    # the island's top
IC, IRX, IRY = (-16.0, -21.0), 26.0, 21.0
WC, TK = (-13.0, -22.0), 1.3
PL = Plan(SG * TK, origin=(IC[0] - WC[0] / TK, IC[1] - WC[1] / TK))
S = PL.S
K = Kit(PL)


def on_island(x, y, margin=0.0):
    """Whether (x, y), in the scene's metres, lies on the island or within `margin` metres of it."""
    return abs((x - WC[0]) / (IRX * TK * 1.03 + margin)) ** 3.2 + abs((y - WC[1]) / (IRY * TK * 1.03 + margin)) ** 3.2 < 1.0


def island_outline(n=96):
    pts = []
    for k in range(n):
        a = TAU * k / n
        c, s_ = math.cos(a), math.sin(a)
        wob = 1.0 + 0.025 * math.sin(3 * a + 0.7) + 0.015 * math.sin(7 * a + 2.1)
        pts.append((IC[0] + IRX * wob * math.copysign(abs(c) ** 0.62, c), IC[1] + IRY * wob * math.copysign(abs(s_) ** 0.62, s_)))
    return pts


ISLAND = island_outline()
K.solid('grass', offset_outline(ISLAND, -0.9), -0.6, ZI)
K.band('embank', offset_outline(ISLAND, -1.0), -0.6, ZI - 0.1, 1.0)
K.band('coping', offset_outline(ISLAND, -1.1), ZI - 0.12, ZI + 0.14, 1.35)
# the landing: a flight of steps down into the water in front of the gate, a mooring post either side
flight('coping', -20.2, -11.8, -41.9, -45.8, ZI + 0.1, -0.3, 6)
for x in (-21.0, -11.0):
    K.box('coping', x - 0.35, -42.9, x + 0.35, -42.2, ZI, ZI + 1.0)
    K.box('coping', x - 0.45, -43.0, x + 0.45, -42.1, ZI + 1.0, ZI + 1.15)
# the court's paving of square bricks, round the hall and out to the gate
K.box('pave', -32.0, -38.6, 0.0, -5.0, ZI - 0.1, ZI + 0.06)


# ------------------------------------------------------------------ the hall
ZP = 2.45                                                   # the platform's top
BAYS = [-28.0, -23.2, -18.4, -13.6, -8.8, -4.0]
FRONT, FR, VER = -19.0, -20.1, -22.0                        # the hall's front wall, its frames' face, the veranda's columns
PLAT = rectangle(-30.5, -24.4, -1.5, -6.6)
K.box('plat', -30.5, -24.4, -1.5, -6.6, ZI - 0.05, ZP)
K.band('plat', PLAT, ZI - 0.05, ZI + 0.32, 0.22)
K.band('coping', PLAT, ZP - 0.22, ZP + 0.04, 0.3)
# the flight up to it between dragon rails, each sloping down to a scroll
flight('plat', -19.2, -12.8, -24.4, -28.4, ZP, ZI + 0.06, 5)
for x in (-19.75, -12.25):
    K.prism_x('coping', x - 0.32, x + 0.32, [(-24.2, ZI + 0.04), (-24.2, ZP + 0.95), (-28.3, ZI + 0.75), (-28.9, ZI + 0.75), (-28.9, ZI + 0.04)])
    tube('taRailScroll', MAT['coping'], [PL.p(x, -28.4 - 0.6 * math.sin(a), ZI + 0.75 + 0.55 * (1 - math.cos(a)) * (1 - a / 9.0))
                                         for a in [k * 0.45 for k in range(16)]], 0.2 * S)
    K.box('coping', x - 0.4, -24.6, x + 0.4, -23.9, ZP, ZP + 1.15)

# the walls: the body, its side skins (the left one with a window of turned balusters), the back
K.box('wall', -27.0, FRONT, -5.0, -10.4, ZP, 9.4)
WIN = (-16.3, -12.9, ZP + 1.5, ZP + 3.9)                    # the side window: y from, y to, z from, z to
y0w, y1w, z0w, z1w = WIN
K.box('wall', -27.9, FRONT, -27.0, -9.6, ZP, z0w)
K.box('wall', -27.9, FRONT, -27.0, -9.6, z1w, 8.0)
K.box('wall', -27.9, FRONT, -27.0, y0w, z0w, z1w)
K.box('wall', -27.9, y1w, -27.0, -9.6, z0w, z1w)
K.box('wall', -5.0, FRONT, -4.1, -9.6, ZP, 8.0)
K.box('wall', -27.0, -10.4, -5.0, -9.6, ZP, 8.0)
K.box('shade', -27.06, y0w, -26.95, y1w, z0w, z1w)
for k in range(9):
    post('col', -27.45, y0w + 0.25 + (y1w - y0w - 0.5) * k / 8, z0w, z1w, 0.11, 0.11, 10)
for yy in (y0w - 0.28, y1w):                                # its frame standing proud, the sill, the hood
    K.box('wood', -28.15, yy, -27.85, yy + 0.28, z0w - 0.15, z1w + 0.15)
K.box('wood', -28.25, y0w - 0.45, -27.85, y1w + 0.45, z0w - 0.3, z0w)
K.box('wood', -28.25, y0w - 0.45, -27.85, y1w + 0.45, z1w, z1w + 0.25)
for yy in (FRONT, -9.75):                                   # corner posts on the side walls
    K.box('wood', -28.1, yy - 0.05, -27.75, yy + 0.4, ZP, 7.83)
    K.box('wood', -4.25, yy - 0.05, -3.9, yy + 0.4, ZP, 7.83)
K.box('wood', -28.15, FRONT, -27.8, -9.6, ZP, ZP + 0.35)

# the front: the frames of five bays, set forward of the wall; three of doors, two of baluster windows
for x in BAYS:
    K.box('wood', x - 0.28, FR, x + 0.28, FRONT + 0.05, ZP, 7.85)
K.box('wood', BAYS[0], FR + 0.1, BAYS[-1], FRONT + 0.05, ZP, ZP + 0.32)
K.box('wood', BAYS[0], FR + 0.12, BAYS[-1], FRONT + 0.05, 7.45, 7.84)
K.box('door', BAYS[0], FRONT - 0.55, BAYS[-1], FRONT + 0.05, 6.85, 7.45)
for xa, xb in zip(BAYS, BAYS[1:]):
    a, b = xa + 0.28, xb - 0.28
    K.box('wood', a, FR, b, FRONT + 0.05, 6.35, 6.85)                                       # the lintel
    for t in (0.25, 0.5, 0.75):                                                             # studs of the panelled frieze over it
        xs = a + (b - a) * t
        K.box('wood', xs - 0.09, FR + 0.12, xs + 0.09, FRONT + 0.05, 6.85, 7.45)
    if xa in (BAYS[0], BAYS[-2]):                                                           # a window of turned balusters over a low wall
        K.box('wall', a, FRONT - 0.35, b, FRONT + 0.05, ZP + 0.32, ZP + 1.5)
        K.box('wood', a, FRONT - 0.5, b, FRONT - 0.3, ZP + 1.5, ZP + 1.7)
        K.box('shade', a, FRONT - 0.06, b, FRONT + 0.05, ZP + 1.7, 6.35)
        for k in range(10):
            post('col', a + 0.22 + (b - a - 0.44) * k / 9, FRONT - 0.32, ZP + 1.7, 6.0, 0.1, 0.1, 10)
        K.box('wood', a, FRONT - 0.5, b, FRONT - 0.15, 6.0, 6.35)
        continue
    lw = (b - a) / 4                                                                        # four leaves, lattice over panels
    for k in range(4):
        l0, l1 = a + lw * k + 0.02, a + lw * (k + 1) - 0.02
        zm, zt = ZP + 0.32 + 1.55, 6.35
        K.box('door', l0, FRONT - 0.22, l1, FRONT + 0.05, ZP + 0.32, zm)
        K.box('shade', l0, FRONT - 0.06, l1, FRONT + 0.05, zm, zt)
        for xx0, xx1 in ((l0, l0 + 0.13), (l1 - 0.13, l1)):                                  # stiles
            K.box('door', xx0, FRONT - 0.32, xx1, FRONT + 0.05, ZP + 0.32, zt)
        for zz in (zm - 0.06, zt - 0.13):                                                     # rails
            K.box('door', l0, FRONT - 0.32, l1, FRONT + 0.05, zz, zz + 0.13)
        K.box('door', l0 + 0.2, FRONT - 0.3, l1 - 0.2, FRONT - 0.2, ZP + 0.55, ZP + 0.65)  # the panel's raised moulding
        K.box('door', l0 + 0.2, FRONT - 0.3, l1 - 0.2, FRONT - 0.2, zm - 0.3, zm - 0.2)
        for q in (1, 2):                                                                    # the lattice
            xx = l0 + (l1 - l0) * q / 3
            K.box('door', xx - 0.045, FRONT - 0.24, xx + 0.045, FRONT - 0.08, zm, zt)
        for q in range(1, 7):
            zz = zm + (zt - zm) * q / 7
            K.box('door', l0, FRONT - 0.24, l1, FRONT - 0.08, zz - 0.045, zz + 0.045)

# the veranda: round columns on stone bases, a block on each, the architrave, tie beams back to the
# frames, curved brackets out to the eave purlin, and the same round the side
for x in BAYS:
    K.box('plat', x - 0.55, VER - 0.55, x + 0.55, VER + 0.55, ZP, ZP + 0.22)
    turn('taColBase', 'plat', [(0.4, 0.0), (0.46, 0.1), (0.42, 0.26), (0.34, 0.32), (0.0, 0.32)], x, VER, ZP + 0.2)
    post('col', x, VER, ZP + 0.45, 7.25, 0.31, 0.27, 20)
    K.box('wood', x - 0.36, VER - 0.36, x + 0.36, VER + 0.36, 7.0, 7.3)
    K.box('wood', x - 0.15, VER + 0.2, x + 0.15, FR + 0.1, 6.85, 7.2)
    tube('taBracket', MAT['wood'], [PL.p(x, VER - 0.1, 5.8), PL.p(x, VER - 0.6, 6.5), PL.p(x, VER - 1.15, 7.1), PL.p(x, VER - 1.5, 7.3)], 0.15 * S)
    K.box('wood', x - 0.2, VER - 1.7, x + 0.2, VER - 1.3, 7.2, 7.38)
K.box('wood', BAYS[0] - 0.45, VER - 0.22, BAYS[-1] + 0.45, VER + 0.22, 7.25, 7.85)
K.box('wood', BAYS[0] - 2.2, VER - 1.72, BAYS[-1] + 2.2, VER - 1.36, 7.37, 7.86)            # the eave purlin
for x, sx in ((BAYS[0], -1), (BAYS[-1], 1)):
    for y in (VER, -9.75):
        tube('taBracket', MAT['wood'], [PL.p(x + sx * 0.1, y, 5.8), PL.p(x + sx * 0.6, y, 6.5), PL.p(x + sx * 1.15, y, 7.1), PL.p(x + sx * 1.5, y, 7.3)],
             0.15 * S)
    K.box('wood', x + sx * 1.32, VER - 1.7, x + sx * 1.7, -8.0, 7.35, 7.84)                  # the side purlins

# the clerestory between the roofs, its posts and rails proud of the plaster panels
K.box('wall', -24.5, -18.2, -7.5, -12.2, 8.6, 11.95)
for k in range(11):
    x = -24.5 + 17.0 * k / 10
    K.box('wood', x - 0.14, -18.42, x + 0.14, -18.1, 9.4, 11.95)
for k in range(5):
    y = -18.2 + 6.0 * k / 4
    K.box('wood', -24.72, y - 0.14, -24.4, y + 0.14, 9.4, 11.95)
for z in (10.55, 11.6):
    K.box('wood', -24.62, -18.36, -7.5, -18.1, z, z + 0.2)
    K.box('wood', -24.66, -18.3, -24.42, -12.2, z, z + 0.2)

# the two tiers of roof: aged tiles with their rolls, hips and corners turned up
LOW = (-16.0, -15.5, 8.15, 29.5, 18.0, 13.0, 4.5, 1.8)
UP = (-16.0, -15.2, 11.95, 22.5, 10.4, 11.0, 4.4, 1.6)
TILE = cavity(material('taTile', '#89604a', 0.8, vary='#6e5a46', vary_scale=0.25 / S, bump=0.35, bump_scale=2.5 / S), 0.5 * S, 0.55)
K.east_roof('taRoofLow', TILE, *LOW, rolls=True, curve=1.5, ridge_h=1.3, roll_r=0.2, roll_step=1.05)
K.east_roof('taRoofUp', TILE, *UP, rolls=True, curve=1.6, ridge_h=1.2, roll_r=0.2, roll_step=1.05)
for cx, cy, z0, w, d, ridge, rise, kick in (LOW, UP):                                         # the corners' hooks (dao), curling up
    for sx in (-1, 1):
        for sy in (-1, 1):
            q = Vector((cx + sx * w / 2, cy + sy * d / 2, z0 + kick))
            g = Vector((sx, sy, 0.0)).normalized()
            pts = [q - g * 0.5 + Vector((0, 0, -0.15)), q, q + g * 0.45 + Vector((0, 0, 0.55)), q + g * 0.55 + Vector((0, 0, 1.15)),
                   q + g * 0.3 + Vector((0, 0, 1.6)), q + g * 0.02 + Vector((0, 0, 1.65)), q - g * 0.1 + Vector((0, 0, 1.4))]
            tube('taDao', MAT['dao'], [PL.p(*p) for p in pts], 0.17 * S)
# the main ridge's ornaments: the moon, two dragons facing it, a curl at each end
cx, cy, z0, w, d, ridge, rise, kick = UP
RT = z0 + rise + 1.2 * 0.8
limb('gold', PL.p(cx, cy - 0.15, RT + 0.95), PL.p(cx, cy + 0.15, RT + 0.95), 0.72, 0.72, 24)
limb('ridge', PL.p(cx, cy, RT - 0.1), PL.p(cx, cy, RT + 0.3), 0.55, 0.35, 12)
for sx in (-1, 1):
    pts = [PL.p(cx + sx * (0.9 + 0.25 * k), cy, RT + 0.3 + 0.32 * math.sin(k * 0.9) * (1 - k / 22.0) + (0.45 if k == 0 else 0.0)) for k in range(17)]
    tube('taRidgeDragon', MAT['dragon'], pts, 0.17 * S)
    K.blob('dragon', cx + sx * 1.05, cy, RT + 0.85, 0.34, 0.9)
    e = cx + sx * ridge / 2
    tube('taRidgeCurl', MAT['ridge'], [PL.p(e - sx * 0.3, cy, RT - 0.2), PL.p(e + sx * 0.25, cy, RT + 0.4), PL.p(e + sx * 0.3, cy, RT + 1.0),
                                       PL.p(e, cy, RT + 1.3), PL.p(e - sx * 0.3, cy, RT + 1.1), PL.p(e - sx * 0.2, cy, RT + 0.85)], 0.24 * S)


# ------------------------------------------------------------------ the gate and the court
YG = -37.2


def gate_pillar(x, y, h, name):
    """A square pillar: its stepped base, a shaft of sunk panels between corner strips and bands, a
    lantern open on four sides, a little curved roof, a lotus bud."""
    K.box('pillar', x - 0.95, y - 0.95, x + 0.95, y + 0.95, ZI - 0.05, ZI + 0.42)
    K.box('pillar', x - 0.78, y - 0.78, x + 0.78, y + 0.78, ZI + 0.42, ZI + 0.75)
    K.box('pillarIn', x - 0.42, y - 0.42, x + 0.42, y + 0.42, ZI + 0.75, h)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box('pillar', x + sx * 0.38, y + sy * 0.38, x + sx * 0.6, y + sy * 0.6, ZI + 0.75, h)
    for z in (ZI + 0.75, (ZI + h) * 0.5 + 0.4, h - 0.35):
        K.band('pillar', square(x, y, 0.42), z, z + 0.32, 0.21)
    K.box('pillar', x - 0.74, y - 0.74, x + 0.74, y + 0.74, h, h + 0.22)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box('pillar', x + sx * 0.42, y + sy * 0.42, x + sx * 0.68, y + sy * 0.68, h + 0.22, h + 1.2)
    K.box('pillarIn', x - 0.26, y - 0.26, x + 0.26, y + 0.26, h + 0.22, h + 1.2)
    K.box('pillar', x - 0.8, y - 0.8, x + 0.8, y + 0.8, h + 1.2, h + 1.42)
    K.east_roof(name + 'Cap', TILE, x, y, h + 1.55, 2.1, 2.1, 0.0, 0.9, 0.35, rolls=False, curve=1.3, ridge_h=0.3)
    turn(name + 'Bud', 'pillar', [(0.0, 0.0), (0.26, 0.0), (0.3, 0.12), (0.18, 0.28), (0.3, 0.5), (0.29, 0.75), (0.13, 1.0), (0.0, 1.15)], x, y, h + 2.3)


for sx in (-1, 1):
    gate_pillar(-16.0 + sx * 2.9, YG, ZI + 4.3, f'taGateIn{sx}')
    gate_pillar(-16.0 + sx * 7.0, YG, ZI + 3.4, f'taGateOut{sx}')
    # the side passages: a beam and a frieze over each, its own small roof
    xa, xb = sorted((-16.0 + sx * 3.5, -16.0 + sx * 6.4))
    K.box('pillar', xa - 0.3, YG - 0.3, xb + 0.3, YG + 0.3, ZI + 2.6, ZI + 3.0)
    K.box('pillarIn', xa - 0.3, YG - 0.22, xb + 0.3, YG + 0.22, ZI + 3.0, ZI + 3.4)
    K.east_roof(f'taGateSide{sx}', TILE, -16.0 + sx * 4.95, YG, ZI + 3.55, 3.4, 2.6, 1.6, 0.95, 0.4, rolls=True, roll_r=0.09, roll_step=0.55, ridge_h=0.35)
# the middle passage: its beam, frieze and the larger roof with its own corner hooks
K.box('pillar', -18.6, YG - 0.35, -13.4, YG + 0.35, ZI + 3.4, ZI + 3.85)
K.box('pillarIn', -18.6, YG - 0.25, -13.4, YG + 0.25, ZI + 3.85, ZI + 4.45)
K.east_roof('taGateRoof', TILE, -16.0, YG, ZI + 4.6, 4.4, 3.4, 2.0, 1.4, 0.55, rolls=True, roll_r=0.1, roll_step=0.55, ridge_h=0.45)
for sx in (-1, 1):
    for sy in (-1, 1):
        q = Vector((-16.0 + sx * 2.2, YG + sy * 1.7, ZI + 5.15))
        g = Vector((sx, sy, 0.0)).normalized()
        tube('taDao', MAT['dao'], [PL.p(*p) for p in (q - g * 0.3, q, q + g * 0.25 + Vector((0, 0, 0.35)), q + g * 0.2 + Vector((0, 0, 0.75)),
                                                       q + Vector((0, 0, 0.85)))], 0.1 * S)
# the bronze incense burner on its stone stand
K.box('plat', -17.0, -31.6, -15.0, -29.6, ZI, ZI + 0.25)
turn('taBurnerStand', 'plat', [(0.0, 0.0), (0.85, 0.0), (0.85, 0.15), (0.6, 0.3), (0.55, 0.9), (0.85, 1.05), (0.85, 1.2), (0.0, 1.2)], -16.0, -30.6, ZI + 0.25)
turn('taBurner', 'bronze', [(0.0, 0.0), (0.45, 0.0), (0.9, 0.35), (1.0, 0.75), (0.85, 0.95), (0.6, 1.0), (0.75, 1.3), (0.5, 1.65), (0.2, 1.9), (0.12, 2.25), (0.0, 2.3)],
     -16.0, -30.6, ZI + 1.45, 28)
# potted trees in stone planters along the court
for x, y in ((-27.5, -27.8), (-27.5, -33.8), (-4.5, -27.8), (-4.5, -33.8)):
    K.box('plat', x - 0.8, y - 0.8, x + 0.8, y + 0.8, ZI, ZI + 0.85)
    K.band('coping', square(x, y, 0.8), ZI + 0.7, ZI + 0.92, 0.12)
    tube('taTrunk', MAT['trunk'], [PL.p(x, y, ZI + 0.8), PL.p(x + 0.3, y, ZI + 1.6), PL.p(x - 0.2, y + 0.1, ZI + 2.2)], 0.14 * S)
    r_ = random.Random(int(x * 7 + y))
    for k in range(4):
        CROWNS[k % 3].append((PL.p(x + r_.uniform(-0.6, 0.6), y + r_.uniform(-0.6, 0.6), ZI + 2.0 + 0.4 * k), r_.uniform(0.55, 0.8) * S, 0.7))

# the island's trees: an old banyan behind the hall, its aerial roots, and a group at the back left
r_ = random.Random(77)
bx, by = 1.5, -8.5
for k in range(7):
    a = TAU * k / 7 + 0.3
    tube('taBanyanRoot', MAT['trunk'], [PL.p(bx + 1.5 * math.cos(a), by + 1.5 * math.sin(a), ZI - 0.1), PL.p(bx + 0.6 * math.cos(a), by + 0.6 * math.sin(a), ZI + 2.5),
                                        PL.p(bx + 0.4 * math.cos(a + 0.5), by + 0.4 * math.sin(a + 0.5), ZI + 6.5)], 0.45 * S)
for k in range(6):
    a = TAU * k / 6
    tube('taBanyanLimb', MAT['trunk'], [PL.p(bx, by, ZI + 5.5), PL.p(bx + 3.0 * math.cos(a), by + 3.0 * math.sin(a), ZI + 7.8),
                                        PL.p(bx + 5.0 * math.cos(a), by + 5.0 * math.sin(a), ZI + 8.6)], 0.28 * S)
    tube('taBanyanAerial', MAT['trunk'], [PL.p(bx + 4.2 * math.cos(a + 0.3), by + 4.2 * math.sin(a + 0.3), ZI + 8.0),
                                          PL.p(bx + 4.4 * math.cos(a + 0.3), by + 4.4 * math.sin(a + 0.3), ZI - 0.1)], 0.12 * S)
for k in range(16):
    a, o = r_.uniform(0, TAU), r_.uniform(0.0, 6.0)
    crown(bx + o * math.cos(a), by + o * math.sin(a), ZI + 9.5 + r_.uniform(-0.6, 1.2) - 0.12 * o * o / 6.0, r_.uniform(3.4, 4.6), r_, squat=0.7)
for x, y, hh, rr in ((-36.0, -5.0, 8.5, 4.2), (-31.0, -2.5, 7.0, 3.4), (-38.5, -11.0, 6.5, 3.2), (6.5, -17.0, 6.0, 3.0), (6.0, -3.0, 6.5, 3.2)):
    tree(x, y, ZI, hh, rr, r_)
# a few low shrubs along the embankment
for x, y in ((-40.0, -25.0), (-39.0, -31.0), (7.5, -28.0), (8.0, -34.0), (-34.5, -38.5), (2.5, -38.5)):
    for k in range(3):
        CROWNS[(k + int(x)) % 3].append((PL.p(x + r_.uniform(-1.0, 1.0), y + r_.uniform(-1.0, 1.0), ZI + 0.6), r_.uniform(0.8, 1.1) * S, 0.75))

# visitors in the court, on the steps and at the landing
K.people([(-21.5, -30.5, ZI + 0.06), (-10.5, -32.5, ZI + 0.06), (-14.0, -29.0, ZI + 0.06), (-23.0, -35.0, ZI + 0.06), (-9.0, -26.5, ZI + 0.06),
          (-17.5, -40.2, ZI + 0.06), (-13.5, -40.6, ZI + 0.06), (-21.0, -21.4, ZP), (-6.5, -21.0, ZP)], PS, seed=31)
TEMPLE = K
K, PL, S = KG, PLG, SG


# ------------------------------------------------------------------ the sampans
def hat(top, rr=0.66):
    """A conical hat sitting on a head whose top is at `top` (tile units)."""
    limb('hat', top - Vector((0, 0, 0.14 * S)), top + Vector((0, 0, 0.36 * S)), rr, 0.0, 18)
    limb('hat', top - Vector((0, 0, 0.16 * S)), top - Vector((0, 0, 0.12 * S)), rr + 0.04, rr + 0.04, 18)


def sampan(x, y, a, L=9.0, B=1.75, riders=3, rowing=True, seed=1):
    """A slim sampan: its hull of planks curving up to a raised bow, the gunwales, the bottom boards
    and benches; tourists seated in life jackets and conical hats; at the stern the rower on her seat,
    leaning back, pushing the two oars with her feet, their blades in the water."""
    c, s_ = math.cos(a), math.sin(a)

    def P(u, v, z):
        return PL.p(x + u * c - v * s_, y + u * s_ + v * c, z)
    N = 26
    bm = bmesh.new()
    outer, inner = [], []
    beam = []
    for i in range(N + 1):
        q = -1.0 + 2.0 * i / N
        u = q * L / 2
        b = max(0.06, B / 2 * max(0.0, 1.0 - abs(q) ** 2.3) ** 0.55)
        zt = 0.5 + 0.65 * max(0.0, q) ** 2.6 + 0.3 * max(0.0, -q) ** 2.6
        zb = -0.22 + 0.6 * abs(q) ** 3
        bi, zbi = max(0.025, b - 0.08), min(zt - 0.06, zb + 0.08)
        beam.append((u, b, zt))
        outer.append([bm.verts.new(P(u, vv, zz)) for vv, zz in ((-b, zt), (-0.93 * b, zb + 0.5 * (zt - zb)), (-0.75 * b, zb + 0.07), (-0.45 * b, zb), (0.0, zb),
                                                                (0.45 * b, zb), (0.75 * b, zb + 0.07), (0.93 * b, zb + 0.5 * (zt - zb)), (b, zt))])
        inner.append([bm.verts.new(P(u, vv, zz)) for vv, zz in ((-bi, zt), (-0.93 * bi, zbi + 0.5 * (zt - zbi)), (-0.75 * bi, zbi + 0.05), (-0.45 * bi, zbi),
                                                                (0.0, zbi), (0.45 * bi, zbi), (0.75 * bi, zbi + 0.05), (0.93 * bi, zbi + 0.5 * (zt - zbi)), (bi, zt))])
    for i in range(N):
        for k in range(8):
            bm.faces.new((outer[i][k], outer[i + 1][k], outer[i + 1][k + 1], outer[i][k + 1])).material_index = 0
            bm.faces.new((inner[i][k + 1], inner[i + 1][k + 1], inner[i + 1][k], inner[i][k])).material_index = 1
        for k in (0, 8):
            bm.faces.new((outer[i][k], inner[i][k], inner[i + 1][k], outer[i + 1][k])).material_index = 0
    for i in (0, N):
        for k in range(8):
            bm.faces.new((outer[i][k], outer[i][k + 1], inner[i][k + 1], inner[i][k])).material_index = 0
    multi(f'taSampan{seed}', bm, [MAT['hull'], MAT['hullIn']], smooth=True)

    def at(u):
        i = min(N - 1, max(0, int((u / L + 0.5) * N)))
        return beam[i]
    for u in (-L * 0.28, -L * 0.08, L * 0.12, L * 0.3):                                     # benches
        _, b, zt = at(u)
        rod('oar', Vector((x + u * c + (b - 0.05) * s_, y + u * s_ - (b - 0.05) * c, 0.12)),
            Vector((x + u * c - (b - 0.05) * s_, y + u * s_ + (b - 0.05) * c, 0.12)), 0.32, 0.07)
    # the tourists, seated, facing the bow
    for k in range(riders):
        u = L * 0.3 - k * 1.35
        hip = Vector((x + u * c, y + u * s_, 0.18))
        fwd = Vector((c, s_, 0.0))
        limb('vest', PL.p(*hip), PL.p(*(hip + Vector((0, 0, 0.85)))), 0.36, 0.3, 12)
        limb('skin', PL.p(*(hip + Vector((0, 0, 0.85)))), PL.p(*(hip + Vector((0, 0, 1.26)))), 0.25, 0.23, 12)
        for side in (-1, 1):
            lat = Vector((-s_, c, 0.0)) * 0.17 * side
            limb('denim', PL.p(*(hip + lat + Vector((0, 0, 0.12)))), PL.p(*(hip + lat + fwd * 0.6 + Vector((0, 0, 0.2)))), 0.15, 0.14, 8)
        hat(PL.p(*(hip + Vector((0, 0, 1.26)))))
    # the rower at the stern, leaning back on her seat, her feet on the oars' handles
    u = -L / 2 + 1.55
    fwd, lat = Vector((c, s_, 0.0)), Vector((-s_, c, 0.0))
    hip = Vector((x + u * c, y + u * s_, 0.5))
    rod('oar', hip - fwd * 0.3 + lat * 0.4 + Vector((0, 0, -0.08)), hip - fwd * 0.3 - lat * 0.4 + Vector((0, 0, -0.08)), 0.5, 0.12)
    shoulder = hip - fwd * 0.3 + Vector((0, 0, 0.8))
    limb('blouse', PL.p(*hip), PL.p(*shoulder), 0.34, 0.29, 12)
    head = shoulder - fwd * 0.08 + Vector((0, 0, 0.42))
    limb('skin', PL.p(*shoulder), PL.p(*head), 0.24, 0.22, 12)
    hat(PL.p(*head))
    _, b, zt = at(u + 0.6)
    for side in (-1, 1):
        ls = lat * side
        knee = hip + fwd * 0.55 + ls * 0.2 + Vector((0, 0, 0.45))
        foot = hip + fwd * (1.05 if rowing else 0.9) + ls * 0.24 + Vector((0, 0, 0.42 if rowing else 0.0))
        limb('denim', PL.p(*(hip + ls * 0.16)), PL.p(*knee), 0.15, 0.13, 8)
        limb('denim', PL.p(*knee), PL.p(*foot), 0.13, 0.11, 8)
        limb('blouse', PL.p(*(shoulder + ls * 0.3 - Vector((0, 0, 0.1)))), PL.p(*(knee + ls * 0.05 + Vector((0, 0, 0.1)))), 0.1, 0.09, 8)
        pivot = Vector((x + (u + 0.6) * c, y + (u + 0.6) * s_, zt + 0.12)) + ls * (b + 0.04)
        rod('oar', pivot - Vector((0, 0, 0.3)), pivot + Vector((0, 0, 0.12)), 0.09)          # the thole pin
        handle = foot + ls * 0.02 + Vector((0, 0, -0.05))
        if not rowing:                                                                     # shipped along the gunwale
            handle = pivot + fwd * 1.0 + Vector((0, 0, 0.1))
        d = (pivot - handle).normalized()
        if not rowing:
            d = (-fwd * 0.97 + ls * 0.12 + Vector((0, 0, -0.18))).normalized()
        end = pivot + d * 2.7
        rod('oar', handle, end, 0.1)
        rod('oar', end - d * 0.05, end + d * 0.9, 0.32, 0.05)


mx, my = CAVE[0]
sampan(mx + CAVE_DIR.x * 2.6, my + CAVE_DIR.y * 2.6, math.atan2(CAVE_DIR.y, CAVE_DIR.x), riders=3, seed=1)
sampan(27.0, -30.0, math.atan2(27.5, 7.8), riders=3, seed=2)
sampan(8.0, -58.0, 0.35, riders=2, seed=3)
sampan(-35.0, 12.0, 0.3, riders=3, seed=4)
sampan(-1.5, -51.6, math.pi, riders=2, rowing=False, seed=5)


# ------------------------------------------------------------------ the bank's rice paddies
def ridge_line(role, pts, wb, wt, z0, z1):
    """A bund along a line of (x, y) points: a low bank, wider at its foot."""
    bm = K.bm(role)
    rows = []
    for i, (px, py) in enumerate(pts):
        qx, qy = pts[min(i + 1, len(pts) - 1)]
        ox, oy = pts[max(i - 1, 0)]
        dx, dy = qx - ox, qy - oy
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        rows.append([bm.verts.new(PL.p(px + nx * o, py + ny * o, z)) for o, z in ((-wb / 2, z0), (-wt / 2, z1), (wt / 2, z1), (wb / 2, z0))])
    for a, b in zip(rows, rows[1:]):
        for k in range(3):
            bm.faces.new((a[k], b[k], b[k + 1], a[k + 1]))
        bm.faces.new((a[3], b[3], b[0], a[0]))
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[-1])))


def polar(th, r):
    return (r * math.cos(th), r * math.sin(th))


TH = [math.radians(168.5 + 6.25 * k) for k in range(9)]
pr = random.Random(9)
RW = []
for k, th in enumerate(TH):
    r0 = shore_r(th) + 2.2
    jit = [0.0, pr.uniform(-0.7, 0.7), 0.0]
    RW.append([r0, (r0 + 79.8) / 2 + jit[1], 79.8])
THJ = [[th + (math.radians(pr.uniform(-0.8, 0.8)) if 0 < k < len(TH) - 1 else 0.0) for _ in range(3)] for k, th in enumerate(TH)]


def edge_pts(k0, j0, k1, j1, n=4):
    return [polar(THJ[k0][j0] + (THJ[k1][j1] - THJ[k0][j0]) * t / n, RW[k0][j0] + (RW[k1][j1] - RW[k0][j0]) * t / n) for t in range(n + 1)]


kinds = ['rice', 'paddy', 'rice', 'riceGold', 'rice', 'rice', 'paddy', 'rice', 'riceGold', 'rice', 'paddy', 'rice', 'rice', 'riceGold']
for k in range(len(TH) - 1):
    for j in range(2):
        poly = edge_pts(k, j, k + 1, j)[:-1] + edge_pts(k + 1, j, k + 1, j + 1)[:-1] + edge_pts(k + 1, j + 1, k, j + 1)[:-1] + edge_pts(k, j + 1, k, j)[:-1]
        area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))
        K.solid(kinds[(2 * k + j) % len(kinds)], poly if area > 0 else list(reversed(poly)), 0.3, 0.64 + pr.uniform(0.0, 0.08))
for j in range(3):
    pts = []
    for k in range(len(TH) - 1):
        pts += edge_pts(k, j, k + 1, j, 6)[:-1]
    pts.append(polar(THJ[-1][j], RW[-1][j]))
    ridge_line('bund', pts, 1.2, 0.55, 0.35, 1.12)
for k in range(len(TH)):
    ridge_line('bund', edge_pts(k, 0, k, 2, 6), 1.1, 0.5, 0.35, 1.08)
# two farmers in their conical hats among the rice
for th, r in ((math.radians(186.0), 70.0), (math.radians(205.0), 73.5)):
    fx, fy = polar(th, r)
    person(f'taFarmer{r}', *PL.xy(fx, fy), th + 2.0, 'blue', scale=PS, z=PL.p(0, 0, 0.7).z)
    hat(Vector((fx * S, fy * S, PL.p(0, 0, 0.7).z + 0.071 * PS)), 0.6)
# groves at the bank's two ends
for th, r, hh, rr in ((163.5, 79.6, 7.0, 2.6), (166.5, 77.6, 6.0, 2.4), (220.5, 75.8, 7.0, 2.8), (223.0, 77.4, 6.0, 2.5)):
    x, y = polar(math.radians(th), r)
    tree(x, y, H(x, y), hh, rr, r_)

# lotus leaves in the shallows by the island and the bank
lr = random.Random(5)
for cx_, cy_, n_ in ((27.0, -14.0, 20), (-51.0, -30.0, 14), (-57.0, -6.0, 16), (-30.0, 10.0, 12)):
    for k in range(n_):
        a, o = lr.uniform(0, TAU), lr.uniform(0.0, 3.5)
        x, y = cx_ + o * math.cos(a), cy_ + o * math.sin(a)
        if inland(x, y) > -0.8 or on_island(x, y, 1.0):
            continue
        rr = lr.uniform(0.45, 0.85)
        limb('lotus', PL.p(x, y, 0.02 + lr.uniform(0, 0.04)), PL.p(x, y, 0.08 + lr.uniform(0, 0.04)), rr, rr, 14)


# ------------------------------------------------------------------ building
for kit, prefix in ((K, 'ta'), (TEMPLE, 'taTemple')):
    kit.build({role: MAT[role] for role in set(kit.solids) | {r for r, d in kit.openings} | set(kit.blobs)}, prefix)
for role, bm in ROUND.items():
    finish(f'ta{role}Round', bm, MAT[role])
for k, blobs in enumerate(CROWNS):
    if blobs:
        blob_cloud(f'taCrowns{k}', TONES[k], blobs, subdivisions=2)
if os.environ.get('TA_CROP'):  # TEMP
    SCENE.render.use_border = True  # TEMP
    SCENE.render.use_crop_to_border = True  # TEMP
    (SCENE.render.border_min_x, SCENE.render.border_min_y, SCENE.render.border_max_x, SCENE.render.border_max_y) = map(float, os.environ['TA_CROP'].split(','))  # TEMP
render('trang-an')
