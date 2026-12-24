# The high-quality landmark models' shared look (a pilot, 25 Nov 2026, the user's wish after the
# Pisa diorama): physically based materials rendered with Cycles, the same plinth for every model
# (a slab of bright cartoon-green turf on a wooden base, equal in depth), the same sun and sky,
# and the cartoon set's camera (../models/toon.py: orthographic, from the front left, fitted to
# the model), so a model here can go through images/src/tools/landmark-models.mjs unchanged: the
# render writes the same <id>-1024.json (the tile's middle and the scene's units per pixel).
#
# A model's script: `from hq import *`, `setup()`, build round the origin with the helpers below
# (the plinth's top is G), then `render()`.
# Run: blender -b --factory-startup -P <id>.py -- <id>-1024.png 1024 <id>.blend [samples]
import bpy, bmesh, math, random, sys, json, os
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

__all__ = ['glazed', 'elevation', 'geo', 'blob_cloud', 'scatter_on', 'bpy', 'bmesh', 'math', 'random', 'Vector', 'Matrix', 'M', 'G', 'PLINTH_R', 'setup', 'lin', 'material', 'finish',
           'box', 'box_m', 'cylinder', 'lathe', 'annulus', 'bar', 'tube', 'arch_outline', 'add_prism', 'arcade_ring',
           'arcade_path', 'column', 'gable_roof', 'hip_roof', 'pyramid', 'paving_strip', 'tree', 'cypress', 'person', 'windows', 'banded', 'boarded', 'rubble', 'striped',
           'parented', 'water_disc', 'render', 'multi', 'fir', 'spire', 'clip_to_plinth', 'slab', 'rect', 'layered', 'terrain', 'loft', 'subsurf', 'masonry', 'mosaic', 'chequer', 'import_model', 'SOURCES', 'stand_sourced',
           'sst', 'cavity', 'ashlar', 'as_ground', 'Plan', 'ground_tile', 'thatch']

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
SIZE = int(ARGV[1]) if len(ARGV) > 1 else 1024
SAMPLES = int(ARGV[3]) if len(ARGV) > 3 else 256

M = {}
G = 0.018          # the turf's top
TURF = 0.085       # the turf's depth, and the wood's under it
PLINTH_R = 1.5
RING_IN = 1.45     # the turf's top from here out is its rim, coloured as the ground that meets it
RIM_STEP = 0.01    # the turf's top has a ring every RIM_STEP in from RING_IN, down to RIM_REACH,
RIM_REACH = 1.34   # so ground cut a margin inside the edge (a slab, a sea) takes the turf out from it
COL = None
GROUND = []        # the names of the scene's ground (terrain, slabs on the turf, water): the rim takes its colour
GROUND_TOPS = []   # the tops of the ground slabs, so a slab laid on one counts as ground too
TERRAINS = []      # the terrains among them, whose edge brought down onto the turf is painted as the rim
MATTE = {}         # the matte twins of glossy tops, worn where they wrap over the base's edge (matte_twin)
rng = random.Random(1173)


# ------------------------------------------------------------------ materials
def lin(hexstr):
    h = hexstr.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


def material(name, base, rough=0.5, vary=None, vary_scale=30.0, bump=0.0, bump_scale=60.0, metallic=0.0, sss=0.0,
             coat=0.0, emission=None, transmission=0.0):
    """A Principled material; `vary` mixes in a second colour by noise, `bump` roughens the surface."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = lin(base)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metallic
    if sss:
        for key in ('Subsurface Weight', 'Subsurface'):
            if key in bsdf.inputs:
                bsdf.inputs[key].default_value = sss
                break
        if 'Subsurface Radius' in bsdf.inputs:
            bsdf.inputs['Subsurface Radius'].default_value = (0.02, 0.016, 0.012)
    if coat and 'Coat Weight' in bsdf.inputs:
        bsdf.inputs['Coat Weight'].default_value = coat
    if transmission:
        for key in ('Transmission Weight', 'Transmission'):
            if key in bsdf.inputs:
                bsdf.inputs[key].default_value = transmission
                break
    if emission:
        for key in ('Emission Color', 'Emission'):
            if key in bsdf.inputs:
                bsdf.inputs[key].default_value = lin(emission[0])
                break
        if 'Emission Strength' in bsdf.inputs:
            bsdf.inputs['Emission Strength'].default_value = emission[1]
    coord = n.new('ShaderNodeTexCoord')
    if vary:
        tex = n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = vary_scale
        tex.inputs['Detail'].default_value = 6.0
        l.new(coord.outputs['Object'], tex.inputs['Vector'])
        ramp = n.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = 0.38
        ramp.color_ramp.elements[0].color = lin(base)
        ramp.color_ramp.elements[1].position = 0.72
        ramp.color_ramp.elements[1].color = lin(vary)
        l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
        l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    if bump:
        btex = n.new('ShaderNodeTexNoise')
        btex.inputs['Scale'].default_value = bump_scale
        btex.inputs['Detail'].default_value = 10.0
        l.new(coord.outputs['Object'], btex.inputs['Vector'])
        bnode = n.new('ShaderNodeBump')
        bnode.inputs['Strength'].default_value = bump
        bnode.inputs['Distance'].default_value = 0.002
        l.new(btex.outputs['Fac'], bnode.inputs['Height'])
        l.new(bnode.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def banded(mat, axis, scale, strength=0.35, profile='SAW', wave_type='BANDS'):
    """Adds bands to a material's surface (roof seams, courses of stone, tiles)."""
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    wave = n.new('ShaderNodeTexWave')
    wave.wave_type = wave_type
    if wave_type == 'BANDS':
        wave.bands_direction = axis
    else:
        wave.rings_direction = axis
    wave.wave_profile = profile
    wave.inputs['Scale'].default_value = scale
    l.new(coord.outputs['Object'], wave.inputs['Vector'])
    bnode = n.new('ShaderNodeBump')
    bnode.inputs['Strength'].default_value = strength
    bnode.inputs['Distance'].default_value = 0.002
    l.new(wave.outputs['Fac'], bnode.inputs['Height'])
    l.new(bnode.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


def boarded(mat, period, strength=0.35, gap=0.3):
    """Upright boards on every wall, whichever way it faces (Falu red board walls): bands across x + y,
    so a wall turned to x and one turned to y both show them, each board's edge a dark line (`gap`)
    pressed in. `period` is a board's width in the tile's units."""
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    coord = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    add = n.new('ShaderNodeMath')
    add.operation = 'ADD'
    l.new(sep.outputs['X'], add.inputs[0])
    l.new(sep.outputs['Y'], add.inputs[1])
    comb = n.new('ShaderNodeCombineXYZ')
    l.new(add.outputs['Value'], comb.inputs['X'])
    wave = n.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'X'
    wave.wave_profile = 'SAW'
    wave.inputs['Scale'].default_value = math.pi / 10.0 / period
    l.new(comb.outputs['Vector'], wave.inputs['Vector'])
    edge = n.new('ShaderNodeMath')
    edge.operation = 'GREATER_THAN'
    edge.inputs[1].default_value = 0.88
    l.new(wave.outputs['Fac'], edge.inputs[0])
    dark = n.new('ShaderNodeMath')
    dark.operation = 'MULTIPLY'
    dark.inputs[1].default_value = gap
    l.new(edge.outputs['Value'], dark.inputs[0])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs['B'].default_value = (0.0, 0.0, 0.0, 1.0)
    if bsdf.inputs['Base Color'].links:
        l.new(bsdf.inputs['Base Color'].links[0].from_socket, mix.inputs['A'])
    else:
        mix.inputs['A'].default_value = bsdf.inputs['Base Color'].default_value
    l.new(dark.outputs['Value'], mix.inputs['Factor'])
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    bnode = n.new('ShaderNodeBump')
    bnode.inputs['Strength'].default_value = strength
    bnode.inputs['Distance'].default_value = 0.002
    l.new(wave.outputs['Fac'], bnode.inputs['Height'])
    if bsdf.inputs['Normal'].links:
        l.new(bsdf.inputs['Normal'].links[0].from_socket, bnode.inputs['Normal'])
    l.new(bnode.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def rubble(name, base, mortar, w, h, unit, rough=0.88, vary=None, joint=0.08):
    """Coursed rubble (schist slabs, fieldstone): flat stones about w x h metres (`unit`: metres to the
    tile's units) lying in courses, each stone its own shade between `base` and `vary`, the joints dark
    and pressed in."""
    mat = material(name, base, rough)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    coord = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (w * unit), 1.0 / (w * unit), 1.0 / (h * unit))
    l.new(coord.outputs['Object'], mp.inputs['Vector'])
    cells = n.new('ShaderNodeTexVoronoi')
    l.new(mp.outputs['Vector'], cells.inputs['Vector'])
    edges = n.new('ShaderNodeTexVoronoi')
    edges.feature = 'DISTANCE_TO_EDGE'
    l.new(mp.outputs['Vector'], edges.inputs['Vector'])
    shade = n.new('ShaderNodeMix')
    shade.data_type = 'RGBA'
    shade.inputs['A'].default_value = lin(base)
    shade.inputs['B'].default_value = lin(vary or base)
    l.new(cells.outputs['Color'], shade.inputs['Factor'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin(mortar)
    els[1].position, els[1].color = joint, (1, 1, 1, 1)
    l.new(edges.outputs['Distance'], ramp.inputs['Fac'])
    mul = n.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    l.new(shade.outputs['Result'], mul.inputs['A'])
    l.new(ramp.outputs['Color'], mul.inputs['B'])
    l.new(mul.outputs['Result'], bsdf.inputs['Base Color'])
    bnode = n.new('ShaderNodeBump')
    bnode.inputs['Strength'].default_value = 0.6
    bnode.inputs['Distance'].default_value = 0.002
    l.new(ramp.outputs['Color'], bnode.inputs['Height'])
    l.new(bnode.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def striped(name, colours, axis, scale, rough=0.45, metallic=0.0):
    """Crisp stripes of colours (onion domes), by a wave texture through a constant ramp."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metallic
    coord = n.new('ShaderNodeTexCoord')
    wave = n.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = axis
    wave.wave_profile = 'SAW'
    wave.inputs['Scale'].default_value = scale
    l.new(coord.outputs['Object'], wave.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin(colours[0])
    els[1].position, els[1].color = 1.0 / len(colours), lin(colours[1 % len(colours)])
    for i in range(2, len(colours)):
        e = els.new(i / len(colours))
        e.color = lin(colours[i])
    l.new(wave.outputs['Color'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    return mat


def thatch(name, light, dark, scale=260.0, streak=14.0, rough=0.95, bump=0.7):
    """Thatch of grass or reed: straws streaking down the slope (noise stretched along z, so the streaks
    run down a roof or a dome), between a light and a dark straw colour, bumped by the same."""
    mat = material(name, light, rough)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale / streak)
    l.new(coord.outputs['Object'], mp.inputs['Vector'])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0
    tex.inputs['Detail'].default_value = 8.0
    l.new(mp.outputs['Vector'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.32
    ramp.color_ramp.elements[0].color = lin(dark)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = lin(light)
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    bnode = n.new('ShaderNodeBump')
    bnode.inputs['Strength'].default_value = bump
    bnode.inputs['Distance'].default_value = 0.002
    l.new(tex.outputs['Fac'], bnode.inputs['Height'])
    l.new(bnode.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def wood_material(name, light, dark):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Roughness'].default_value = 0.42
    if 'Coat Weight' in bsdf.inputs:
        bsdf.inputs['Coat Weight'].default_value = 0.35
    coord = n.new('ShaderNodeTexCoord')
    mapping = n.new('ShaderNodeMapping')
    mapping.inputs['Scale'].default_value = (1.0, 1.0, 9.0)
    l.new(coord.outputs['Object'], mapping.inputs['Vector'])
    wave = n.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'Z'
    wave.inputs['Scale'].default_value = 3.0
    wave.inputs['Distortion'].default_value = 6.0
    wave.inputs['Detail'].default_value = 3.0
    l.new(mapping.outputs['Vector'], wave.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin(dark)
    ramp.color_ramp.elements[1].color = lin(light)
    l.new(wave.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    return mat


def build_materials():
    M.update({
        # stone
        'marble': material('marble', '#efe9dc', 0.38, vary='#e2d9c6', vary_scale=18, bump=0.06, bump_scale=80, sss=0.04),
        'marbleShade': material('marbleShade', '#e3dccd', 0.42, vary='#d6ccb7', vary_scale=18, bump=0.05, bump_scale=80, sss=0.03),
        'whiteMarble': material('whiteMarble', '#f6f3ec', 0.3, vary='#ebe6dc', vary_scale=14, bump=0.04, bump_scale=90, sss=0.06),
        'stripe': material('stripe', '#8f8a82', 0.45, vary='#7d786f', vary_scale=25, bump=0.05),
        'limestone': material('limestone', '#dcc38e', 0.55, vary='#cdb27b', vary_scale=16, bump=0.08, bump_scale=120),
        'limestoneLight': material('limestoneLight', '#e9d6a8', 0.55, vary='#dcc792', vary_scale=16, bump=0.06, bump_scale=120),
        'travertine': material('travertine', '#d9c7a3', 0.62, vary='#c4ae86', vary_scale=10, bump=0.18, bump_scale=160),
        'travertineDark': material('travertineDark', '#b9a47e', 0.66, vary='#a48e69', vary_scale=10, bump=0.18, bump_scale=160),
        'sandstone': material('sandstone', '#c98f5d', 0.6, vary='#b67d4f', vary_scale=12, bump=0.1, bump_scale=120),
        'redSandstone': material('redSandstone', '#b0563c', 0.6, vary='#9a4632', vary_scale=12, bump=0.1, bump_scale=120),
        'granite': material('granite', '#c7a796', 0.55, vary='#b39282', vary_scale=40, bump=0.08, bump_scale=200),
        'brick': material('brick', '#b4483a', 0.7, vary='#9c3a2f', vary_scale=20, bump=0.12, bump_scale=160),
        'whiteStone': material('whiteStone', '#f1ede4', 0.45, vary='#e3ddd0', vary_scale=14, bump=0.06, bump_scale=100),
        'rock': material('rock', '#8f8778', 0.85, vary='#6f685c', vary_scale=4, bump=0.5, bump_scale=30),
        'rockLight': material('rockLight', '#a99f8c', 0.85, vary='#8d8473', vary_scale=4, bump=0.45, bump_scale=30),
        'shadow': material('shadow', '#2b2622', 0.8),
        # window glass: matte, as a glossy pane mirrors the white sky at the camera's angle and reads as a white or black hole
        'window': material('window', '#4f6779', 0.45, vary='#5d7689', vary_scale=4),
        'glass': material('glass', '#3b4a56', 0.08, metallic=0.4, coat=0.6),
        'glassBronze': material('glassBronze', '#4a3e30', 0.1, metallic=0.5, coat=0.6),
        # roofs and metal
        'lead': material('lead', '#cdd0cf', 0.45, vary='#bcc0c0', vary_scale=10, bump=0.05, metallic=0.25),
        'slate': material('slate', '#4f5a68', 0.55, vary='#45505d', vary_scale=14, bump=0.12, bump_scale=200),
        'slateBlue': material('slateBlue', '#5c7286', 0.5, vary='#52687b', vary_scale=14, bump=0.12, bump_scale=200),
        'terracotta': material('terracotta', '#c0694a', 0.62, vary='#a9553a', vary_scale=9, bump=0.12, bump_scale=140),
        'copperGreen': material('copperGreen', '#6fa58f', 0.5, vary='#5d917c', vary_scale=10, bump=0.06, metallic=0.2),
        'bronze': material('bronze', '#9a6b33', 0.32, vary='#6e5a32', vary_scale=12, metallic=1.0),
        'gold': material('gold', '#e8b84a', 0.22, vary='#d9a43a', vary_scale=20, metallic=1.0),
        'iron': material('iron', '#6e5b45', 0.5, vary='#5f4e3b', vary_scale=20, metallic=0.6),
        'bridgeRed': material('bridgeRed', '#c4442b', 0.45, vary='#b23c25', vary_scale=20, metallic=0.2, coat=0.2),
        'steel': material('steel', '#8e9296', 0.35, metallic=0.9),
        'door': material('door', '#5a3b22', 0.55, vary='#4a3019', vary_scale=60, bump=0.08),
        # ground
        'grass': material('grass', '#6ec246', 0.82, vary='#64b83e', vary_scale=6, bump=0.12, bump_scale=420),
        'lawn': material('lawn', '#62b33e', 0.82, vary='#58a737', vary_scale=7, bump=0.12, bump_scale=420),
        'paving': material('paving', '#ddd2bd', 0.6, vary='#cfc2aa', vary_scale=14, bump=0.1, bump_scale=200),
        'pavingDark': material('pavingDark', '#cdbfa6', 0.62, vary='#beae92', vary_scale=14, bump=0.1, bump_scale=200),
        'gravel': material('gravel', '#d9ccb2', 0.9, vary='#c7b898', vary_scale=60, bump=0.3, bump_scale=600),
        'sand': material('sand', '#e6c88f', 0.9, vary='#d8b578', vary_scale=3, bump=0.2, bump_scale=300),
        'water': material('water', '#2f7fb8', 0.06, vary='#3b92c8', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8),
        'snow': material('snow', '#f6f8fb', 0.6, vary='#e4ebf3', vary_scale=8, bump=0.15, bump_scale=60, sss=0.1),
        'leaf': material('leaf', '#4f9a3a', 0.8, vary='#3f8a30', vary_scale=14, bump=0.4, bump_scale=90),
        'leafDark': material('leafDark', '#2f6e34', 0.8, vary='#275f2c', vary_scale=14, bump=0.4, bump_scale=90),
        'blossom': material('blossom', '#f2b6c8', 0.7, vary='#e89ab2', vary_scale=14, bump=0.3, bump_scale=90),
        'trunk': material('trunk', '#6b4a30', 0.8, vary='#5a3c26', vary_scale=30, bump=0.2, bump_scale=120),
        'wood': wood_material('wood', '#8a5a36', '#5e3a22'),
        # people
        'skin': material('skin', '#e0b08f', 0.6),
        'red': material('red', '#c8453a', 0.7),
        'blue': material('blue', '#3d6fb0', 0.7),
        'yellow': material('yellow', '#e2b13c', 0.7),
        'green': material('green', '#4f8a5b', 0.7),
        'denim': material('denim', '#3b4a66', 0.75),
        'hair': material('hair', '#3a2a20', 0.8),
        'white': material('white', '#f4f4f2', 0.5),
    })
    M['leadX'] = banded(material('leadX', '#cfd1d0', 0.48, vary='#bfc2c2', vary_scale=8, metallic=0.25), 'X', 9.0)
    M['leadY'] = banded(material('leadY', '#cfd1d0', 0.48, vary='#bfc2c2', vary_scale=8, metallic=0.25), 'Y', 9.0)


# ------------------------------------------------------------------ scene
def setup(top='grass', base=True):
    """An empty scene with the set's render settings, materials, and the plinth (its turf `top`)."""
    global COL
    bpy.ops.wm.read_factory_settings(use_empty=True)
    GROUND.clear()
    GROUND_TOPS.clear()
    TERRAINS.clear()
    MATTE.clear()
    scene = bpy.context.scene
    COL = scene.collection
    build_materials()
    scene.render.engine = 'CYCLES'
    cy = scene.cycles
    cy.samples = SAMPLES
    cy.use_denoising = True
    cy.max_bounces = 8
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.get_devices()
        # CUDA first: OptiX's kernel fails to load on this machine
        for kind in ('CUDA', 'OPTIX', 'HIP', 'ONEAPI', 'METAL'):
            try:
                prefs.compute_device_type = kind
            except TypeError:
                continue
            if any(d.type == kind for d in prefs.devices):
                for d in prefs.devices:
                    d.use = True
                cy.device = 'GPU'
                break
    except Exception:
        pass
    scene.render.resolution_x = SIZE
    scene.render.resolution_y = SIZE
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    try:
        scene.view_settings.view_transform = 'AgX'
        scene.view_settings.look = 'AgX - Medium High Contrast'
    except TypeError:
        pass

    world = bpy.data.worlds.new('World')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = lin('#c9d6e6')
    bg.inputs['Strength'].default_value = 0.85
    sun = bpy.data.lights.new('Sun', 'SUN')
    sun.energy = 3.6
    sun.angle = math.radians(4.0)
    sun.color = (1.0, 0.96, 0.9)
    sun_ob = bpy.data.objects.new('Sun', sun)
    COL.objects.link(sun_ob)
    sun_ob.rotation_euler = (math.radians(48), 0.0, math.radians(-52))
    fill = bpy.data.lights.new('Fill', 'AREA')
    fill.energy = 140
    fill.size = 4.0
    fill.color = (0.85, 0.9, 1.0)
    fill_ob = bpy.data.objects.new('Fill', fill)
    COL.objects.link(fill_ob)
    fill_ob.location = (4.5, -3.5, 3.0)
    fill_ob.rotation_euler = (Vector((0, 0, 0.7)) - Vector(fill_ob.location)).to_track_quat('-Z', 'Y').to_euler()

    if base:
        cylinder('plinth', M['wood'], PLINTH_R, TURF, (0, 0, G - 2 * TURF), segs=128, bevel=0.01)
        # the turf's top lies a hair under G, so ground laid at G never shares its plane (coplanar faces render black)
        top_z = TURF - 0.001
        rings = [(RING_IN - RIM_STEP * k, top_z) for k in range(round((RING_IN - RIM_REACH) / RIM_STEP) + 1)]
        turf = lathe('turf', M[top], [(PLINTH_R, 0), (PLINTH_R, TURF - 0.012), (PLINTH_R - 0.003, TURF - 0.005), (PLINTH_R - 0.01, TURF - 0.001)]
                     + rings + [(0.0, top_z)], (0, 0, G - TURF), segs=360)
        twin = matte_twin(M[top])
        if twin is not M[top]:                            # a glossy top (water) wraps over the edge matte
            turf.data.materials.append(twin)
            for poly in turf.data.polygons:
                if math.hypot(poly.center.x, poly.center.y) > PLINTH_R - 0.01:
                    poly.material_index = 1
    return scene


def render(name='model'):
    """Fits the cartoon set's orthographic camera to the model, renders, and writes the picture's
    .json (the tile's middle and the units per pixel) and, when asked, the .blend."""
    scene = bpy.context.scene
    out = ARGV[0] if ARGV else f'//{name}-1024.png'
    target = Vector((0, 0, 2.4))
    cam_data = bpy.data.cameras.new('cam')
    cam_data.type = 'ORTHO'
    cam = bpy.data.objects.new('cam', cam_data)
    COL.objects.link(cam)
    az, el, d = math.radians(32), math.radians(24), 20
    cam.location = (-d * math.cos(el) * math.sin(az), -d * math.cos(el) * math.cos(az), target.z + d * math.sin(el))
    cam.rotation_euler = (target - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam

    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    inv = cam.matrix_world.inverted()
    xs, ys = [], []
    over = {}
    for ob in scene.objects:
        if ob.type not in ('MESH', 'CURVE', 'META'):
            continue
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        if me is None:
            continue
        for v in me.vertices:
            w = ev.matrix_world @ v.co
            p = inv @ w
            xs.append(p.x)
            ys.append(p.y)
            # nothing may stick out over the base's edge (roads, paving, trees, boats)
            if ob.name not in ('plinth', 'turf') and math.hypot(w.x, w.y) > PLINTH_R * 0.997:
                over[ob.name] = max(over.get(ob.name, 0.0), math.hypot(w.x, w.y))
        ev.to_mesh_clear()
    for name, r in sorted(over.items()):
        print(f'OUT OF BOUNDS: {name} reaches {r:.3f} (the base is {PLINTH_R})')
    match_rim(scene, dg)
    if out == 'check':
        return
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    cam_data.ortho_scale = max(w, h) * 1.03
    cam_data.shift_x = (max(xs) + min(xs)) / 2 / cam_data.ortho_scale
    cam_data.shift_y = (max(ys) + min(ys)) / 2 / cam_data.ortho_scale

    if len(ARGV) > 2 and ARGV[2]:
        bpy.ops.wm.save_as_mainfile(filepath=ARGV[2])
        print('SAVED', ARGV[2])
    scene.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print('WROTE', out, 'device', scene.cycles.device)
    spot = world_to_camera_view(scene, cam, Vector((0, 0, G)))
    with open(bpy.path.abspath(out).rsplit('.', 1)[0] + '.json', 'w') as f:
        json.dump({'anchor': [round(spot.x, 5), round(1 - spot.y, 5)], 'unitsPerPixel': round(cam_data.ortho_scale / SIZE, 7)}, f)


def as_ground(*obs):
    """Marks objects as the scene's ground, so the base's rim takes their colour where they meet it
    (terrain(), slabs on the turf and water discs are marked already)."""
    GROUND.extend(ob.name for ob in obs)


def hit_material(ob, index, dg):
    """The material of face `index` of an object a ray hit."""
    ev = ob.evaluated_get(dg)
    if ev.type != 'MESH' or not ev.material_slots:
        return ev.active_material.original
    return ev.material_slots[ev.data.polygons[index].material_index].material.original


def edge_ground(scene, dg, names, x, y):
    """The ground at (x, y) by the base's edge, as (its height, the material the rim's side wears, its
    name, its top's material): the topmost ground under a ray from above; the side wears the top's own
    colour, wrapping over the edge (23 Dec 2026, the user's rule: never a cut face of soil or rock), matte
    where the top is glossy; None where no ground is there, or it lies under the turf."""
    origin, down = Vector((x, y, 20.0)), Vector((0, 0, -1))
    for _ in range(64):
        hit = scene.ray_cast(dg, origin, down)
        if not hit[0]:
            return None
        loc, index, ob = hit[1], hit[3], hit[4]
        if ob.name in names:
            break
        origin = loc + down * 1e-4
    else:
        return None
    if loc.z < G - 0.001:
        return None
    top = hit_material(ob, index, dg)
    return loc.z, matte_twin(top), ob.name, top


def rim_ground(scene, dg, names, a):
    """The ground meeting the base's edge along the bearing a: (the radius from which the turf takes
    its colour, its material), or None. Of the ground found a little way in from the edge the highest
    counts (a sea stopping just short of the edge over a shore brought down to the turf is still the
    sea); failing that, the nearest ground further in, down to RIM_REACH (a square or a sea cut a
    margin inside the edge), and the turf out from it takes its colour."""
    c, s = math.cos(a), math.sin(a)
    hits = [edge_ground(scene, dg, names, r * c, r * s) for r in (PLINTH_R * 0.99, PLINTH_R * 0.98, PLINTH_R * 0.97)]
    hits = [h for h in hits if h is not None]
    if hits:
        top = max(hits, key=lambda h: h[0])
        return RING_IN, top[1], top[0], top[2] not in TERRAINS, top[3]
    for k in range(1, round((RING_IN - RIM_REACH) / RIM_STEP) + 1):
        r = RING_IN - RIM_STEP * k
        hit = edge_ground(scene, dg, names, r * c, r * s)
        if hit is not None:
            return r, hit[1], hit[0], hit[2] not in TERRAINS, hit[3]
    return None


def paint_face(me, poly, mat):
    """Gives a face the material (adding it to the mesh); True if that changed it."""
    if mat.name not in me.materials:
        me.materials.append(mat)
    index = list(me.materials).index(mat)
    if poly.material_index == index:
        return False
    poly.material_index = index
    return True


def paint_rim(ob, by_degree, flat_only):
    """Paints an object's faces out at the rim as the ground found there (by_degree, from rim_ground):
    the turf's faces (from RIM_REACH out) beyond where the ground ends, or (flat_only) a terrain's faces
    lying on the turf from RING_IN out, where a sea stopping short of the edge would leave the seabed showing as a line.
    Returns how many faces changed."""
    if ob is None:
        return 0
    me = ob.data
    changed = 0
    for poly in me.polygons:
        corners = [ob.matrix_world @ me.vertices[v].co for v in poly.vertices]
        if min(math.hypot(v.x, v.y) for v in corners) < (RING_IN if flat_only else RIM_REACH) - 1e-4:
            continue
        if flat_only and max(v.z for v in corners) > G + 0.004:
            continue
        c = ob.matrix_world @ poly.center
        found = by_degree[int(math.degrees(math.atan2(c.y, c.x)) % 360)]
        if found is None or max(math.hypot(v.x, v.y) for v in corners) < found[0] + 1e-4:
            continue
        flat = poly.normal.z >= 0.6 and math.hypot(c.x, c.y) <= PLINTH_R - 0.01 and len(found) >= 5
        if paint_face(me, poly, found[4] if flat else found[1]):
            changed += 1
    return changed


RIM_RAISE_MAX = 0.012  # the most the rim rises to meet a ground laid on the base: a hair, so the coloured side band stays the
                       # wood's height (23 Dec 2026, the user's rule); anything higher comes down inside the rim in the model


def raise_rim(turf, by_degree):
    """Lifts the turf's top, from where the ground meeting the edge ends out over the rounded edge, to
    that ground's own top (a hair under it), a degree at a time, so a slab laid on the base (a square,
    a lawn, a sea, a moat) runs out over the rim as one level piece: no step, no lip, no groove between
    the model's ground and the base's side. A vertex on a degree's boundary takes the higher of its two
    sides. Terrains are left alone (they are brought down to the turf themselves), and so are roads
    and railways laid with ground=False (they end on the base's top). Returns how many vertices rose."""
    if turf is None:
        return 0
    lift = []
    for found in by_degree:
        if found is None or len(found) < 4 or not found[3]:
            lift.append(None)
            continue
        dz = (found[2] - 0.0005) - (G - 0.001)
        lift.append((found[0], dz) if 0.0005 < dz <= RIM_RAISE_MAX else None)
    if os.environ.get('RIM_DEBUG'):
        for k in range(360):
            print('RIMDBG', k, None if by_degree[k] is None else (round(by_degree[k][0], 3), by_degree[k][1].name, round(by_degree[k][2] - G, 4), by_degree[k][3], by_degree[k][4].name if len(by_degree[k]) > 4 else '-'),
                  None if lift[k] is None else (round(lift[k][0], 3), round(lift[k][1], 4)))
    mw = turf.matrix_world
    inv = mw.inverted()
    moved = 0
    for v in turf.data.vertices:
        w = mw @ v.co
        r = math.hypot(w.x, w.y)
        if r < RIM_REACH - 1e-4 or w.z < G - 0.02:
            continue
        deg = math.degrees(math.atan2(w.y, w.x)) % 360
        k = int(math.floor(deg + 1e-6)) % 360
        sides = [lift[k]]
        if abs(deg - round(deg)) < 1e-3:
            sides.append(lift[(k - 1) % 360])
        best = max((s for s in sides if s is not None and r >= s[0] - 1e-4), key=lambda s: s[1], default=None)
        if best is None:
            continue
        v.co = inv @ Vector((w.x, w.y, w.z + best[1]))
        moved += 1
    turf.data.update()
    me = turf.data
    for poly in me.polygons:                                  # the raised top in the ground's top colour (a walk over its bank)
        if poly.normal.z < 0.6:
            continue
        c = mw @ poly.center
        if c.z < G + 0.0001 or math.hypot(c.x, c.y) > PLINTH_R - 0.01:     # the rounded edge keeps the side's (matte) colour
            continue
        found = by_degree[int(math.degrees(math.atan2(c.y, c.x)) % 360)]
        if found is None or len(found) < 5 or math.hypot(c.x, c.y) < found[0] - 1e-4:
            continue
        paint_face(me, poly, found[4])
    return moved


def fill_rim_gaps(by_degree):
    """Fills a degree or two the rays missed between degrees that found the same ground at about the
    same height (the joint between two pieces of a square, a chord of a clipped slab), and lifts a
    single degree that found it a little lower than both its neighbours, so the rim never shows a
    notch there."""
    out = list(by_degree)
    n = len(out)

    def same(a, b):
        return a is not None and b is not None and len(a) >= 5 and len(b) >= 5 and a[1] is b[1] and abs(a[2] - b[2]) < 0.01

    for k in range(n):
        if out[k] is not None:
            continue
        for gap in (1, 2):
            a, b = by_degree[(k - 1) % n], by_degree[(k + gap) % n]
            if gap == 2 and by_degree[(k + 1) % n] is not None:
                break
            if same(a, b):
                out[k] = (max(a[0], b[0]), a[1], (a[2] + b[2]) / 2, a[3] and b[3], a[4])
                if gap == 2:
                    out[(k + 1) % n] = out[k]
                break
    for k in range(n):
        a, c, b = out[(k - 1) % n], out[k], out[(k + 1) % n]
        if same(a, b) and c is not None and len(c) >= 5 and c[1] is a[1] and c[2] < min(a[2], b[2]) - 0.0015:
            out[k] = (c[0], c[1], min(a[2], b[2]), c[3], c[4])
    return out


def match_rim(scene, dg):
    """Colours the base's rim (the turf's side, and its top out from where the ground ends) as the
    ground meeting the edge, a degree at a time: water where the sea reaches it, paving where a
    square does, the model's own grass; the turf keeps its colour where no ground comes near the
    edge (rim_ground). A terrain's flat edge on the turf is painted the same."""
    turf = bpy.data.objects.get('turf')
    if turf is None or not GROUND or turf.get('one_piece'):
        return
    names = set(GROUND)
    by_degree = fill_rim_gaps([rim_ground(scene, dg, names, math.radians(k + 0.5)) for k in range(360)])
    changed = paint_rim(turf, by_degree, False)
    for name in TERRAINS:
        changed += paint_rim(bpy.data.objects.get(name), by_degree, True)
    raised = raise_rim(turf, by_degree)
    if raised:
        print(f'RIM RAISED: {raised} of the turf\'s vertices lifted to the ground meeting the edge')
    counts = {}
    for found in by_degree:
        key = found[1].name if found else '(turf)'
        counts[key] = counts.get(key, 0) + 1
    print('RIM', changed, 'faces changed;', ', '.join(f'{n} {c}' for n, c in sorted(counts.items(), key=lambda kv: -kv[1])))


# ------------------------------------------------------------------ geometry
def finish(name, bm, mat, bevel=0.0, segments=2, smooth_sides=True, smooth_all=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if smooth_all:
        for f in bm.faces:
            f.smooth = True
    elif smooth_sides:
        for f in bm.faces:
            f.smooth = abs(f.normal.z) < 0.7 and len(f.verts) == 4
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    COL.objects.link(ob)
    me.materials.append(mat)
    if bevel:
        mod = ob.modifiers.new('bevel', 'BEVEL')
        mod.width = bevel
        mod.segments = segments
        mod.limit_method = 'ANGLE'
    return ob


def box(name, mat, center, size, rot_z=0.0, bevel=0.003):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if rot_z:
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rot_z, 3, 'Z'), verts=bm.verts)
    bmesh.ops.translate(bm, vec=center, verts=bm.verts)
    return finish(name, bm, mat, bevel, smooth_sides=False)


def box_m(name, mat, matrix, size, bevel=0.0):
    """A box of `size` placed by a matrix (rotated any way)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=matrix @ Matrix.Diagonal((*size, 1)))
    return finish(name, bm, mat, bevel, smooth_sides=False)


def cylinder(name, mat, r, h, base, segs=48, r2=None, bevel=0.0, matrix=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=h)
    m = Matrix.Translation(Vector(base) + Vector((0, 0, h / 2)))
    if matrix is not None:
        m = matrix @ m
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    return finish(name, bm, mat, bevel)


def lathe(name, mat, profile, base, segs=48, matrix=None, bevel=0.0, smooth=False, sx=1.0, sy=1.0):
    """A solid of revolution from (radius, height) pairs, bottom to top (sx, sy stretch it)."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        rings.append([bm.verts.new((base[0] + sx * r * math.cos(2 * math.pi * k / segs), base[1] + sy * r * math.sin(2 * math.pi * k / segs), base[2] + z)) for k in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
    if profile[0][0] > 1e-4:
        bm.faces.new(list(reversed(rings[0])))
    if profile[-1][0] > 1e-4:
        bm.faces.new(rings[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    if matrix is not None:
        bmesh.ops.transform(bm, matrix=matrix, verts=bm.verts)
    return finish(name, bm, mat, bevel, smooth_all=smooth)


def annulus(name, mat, r_out, r_in, z0, z1, segs=64, bevel=0.0, matrix=None, center=(0, 0)):
    bm = bmesh.new()
    pts = [(math.cos(2 * math.pi * k / segs), math.sin(2 * math.pi * k / segs)) for k in range(segs)]
    cx, cy = center
    ob_ = [bm.verts.new((cx + r_out * c, cy + r_out * s, z0)) for c, s in pts]
    ot = [bm.verts.new((cx + r_out * c, cy + r_out * s, z1)) for c, s in pts]
    ib = [bm.verts.new((cx + r_in * c, cy + r_in * s, z0)) for c, s in pts]
    it = [bm.verts.new((cx + r_in * c, cy + r_in * s, z1)) for c, s in pts]
    for k in range(segs):
        j = (k + 1) % segs
        bm.faces.new((ob_[k], ob_[j], ot[j], ot[k]))
        bm.faces.new((ib[j], ib[k], it[k], it[j]))
        bm.faces.new((ot[k], ot[j], it[j], it[k]))
        bm.faces.new((ib[k], ib[j], ob_[j], ob_[k]))
    if matrix is not None:
        bmesh.ops.transform(bm, matrix=matrix, verts=bm.verts)
    return finish(name, bm, mat, bevel)


def bar(name, mat, p0, p1, thick, bevel=0.0):
    """A square beam from p0 to p1."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    return box_m(name, mat, Matrix.Translation((p0 + p1) / 2) @ rot, (thick, thick, d.length), bevel)


def tube(name, mat, points, radius, resolution=2):
    """A round tube through points (a curve with a bevel): cables, ribs, railings."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = radius
    cu.bevel_resolution = resolution
    sp = cu.splines.new('POLY')
    sp.points.add(len(points) - 1)
    for i, q in enumerate(points):
        sp.points[i].co = (*q, 1)
    ob = bpy.data.objects.new(name, cu)
    ob.data.materials.append(mat)
    COL.objects.link(ob)
    return ob


def arch_outline(half_chord, a, z0, height, steps=12, pointed=0.0):
    """A bay's spandrel in (u, z): the band from z0 up `height` with an arch of radius a cut from its
    bottom middle (round, or `pointed` > 0 for a Gothic point)."""
    pts = [(-half_chord, z0), (-a, z0)]
    for k in range(1, steps):
        t = math.pi - math.pi * k / steps
        x = a * math.cos(t)
        zz = a * math.sin(t)
        if pointed:
            zz += pointed * a * (1 - abs(x) / a) ** 1.0 * 0.5
        pts.append((x, z0 + zz))
    pts += [(a, z0), (half_chord, z0), (half_chord, z0 + height), (-half_chord, z0 + height)]
    return pts


def add_prism(bm, front, back):
    """Joins two outlines (lists of BMVerts, same length) into a closed solid."""
    n = len(front)
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((front[j], front[k], back[k], back[j]))


def arcade_ring(name, mat, r_out, thick, z0, height, n, arch_a, phase=0.0, matrix=None, sx=1.0, sy=1.0, pointed=0.0, center=(0, 0)):
    """A ring of n arched bays (flat chords) from z0 up `height`; sx, sy stretch it to an ellipse."""
    pts = [(center[0] + sx * r_out * math.cos(phase + 2 * math.pi * i / n), center[1] + sy * r_out * math.sin(phase + 2 * math.pi * i / n)) for i in range(n)]
    return arcade_path(name, mat, pts + [pts[0]], thick, z0, height, arch_a, matrix=matrix, pointed=pointed, inward=True, closed_center=center)


def arcade_path(name, mat, pts, thick, z0, height, arch_a, matrix=None, pointed=0.0, inward=False, closed_center=None, normal_side=1):
    """Arched bays along a path of (x, y) points (one bay between each pair): a straight arcade, or a
    ring when `inward` (the wall thickness going towards closed_center)."""
    bm = bmesh.new()
    for i in range(len(pts) - 1):
        a, b = Vector((*pts[i], 0)), Vector((*pts[i + 1], 0))
        mid = (a + b) / 2
        tan = (b - a)
        half = tan.length / 2
        tan.normalize()
        nrm = Vector((-tan.y, tan.x, 0)) * normal_side
        if inward and closed_center is not None:
            to_c = Vector((closed_center[0], closed_center[1], 0)) - mid
            if nrm.dot(to_c) < 0:
                nrm = -nrm
        aa = min(arch_a, half * 0.92)
        outline = arch_outline(half, aa, z0, height, pointed=pointed)
        front = [bm.verts.new(mid + tan * u + Vector((0, 0, z))) for u, z in outline]
        back = [bm.verts.new(mid + tan * u + nrm * thick + Vector((0, 0, z))) for u, z in outline]
        add_prism(bm, front, back)
    if matrix is not None:
        bmesh.ops.transform(bm, matrix=matrix, verts=bm.verts)
    return finish(name, bm, mat, smooth_sides=False)


def window_outline(w, h, shape, steps=8):
    if shape == 'rect':
        return [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]
    if shape == 'trap':
        return [(-w / 2, 0), (w / 2, 0), (w * 0.34, h), (-w * 0.34, h)]
    if shape == 'pointed':
        return [(-w / 2, 0), (w / 2, 0), (w / 2, h - w * 0.62), (w * 0.3, h - w * 0.2), (0, h), (-w * 0.3, h - w * 0.2), (-w / 2, h - w * 0.62)]
    pts = [(-w / 2, 0), (w / 2, 0)]
    for k in range(steps + 1):
        a = math.pi * k / steps
        pts.append((w / 2 * math.cos(a), h - w / 2 + w / 2 * math.sin(a)))
    return pts


def windows(name, mat, specs, depth=0.006, matrix=None):
    """Many openings as one object: specs of (x, y, z0, w, h, normal (x, y), shape), each a thin slab
    standing on a wall whose outward normal is `normal`, its foot at z0, `shape` rect, round or pointed."""
    bm = bmesh.new()
    for x, y, z0, w, h, normal, shape in specs:
        nrm = Vector((normal[0], normal[1], 0)).normalized()
        tan = Vector((-nrm.y, nrm.x, 0))
        base = Vector((x, y, z0))
        outline = window_outline(w, h, shape)
        front = [bm.verts.new(base + tan * u + Vector((0, 0, v)) + nrm * depth / 2) for u, v in outline]
        back = [bm.verts.new(base + tan * u + Vector((0, 0, v)) - nrm * depth / 2) for u, v in outline]
        add_prism(bm, front, back)
    if matrix is not None:
        bmesh.ops.transform(bm, matrix=matrix, verts=bm.verts)
    return finish(name, bm, mat, smooth_sides=False)


def glazed(name, specs, frame, glass=None, depth=0.006, bars=True):
    """Windows that read as windows, never black holes: for each opening (as windows() takes them) a
    frame of `frame` round a pane of slate-blue glass (or `glass`: a door's wood), with a mullion and a
    transom on the square ones."""
    glass = M['window'] if glass is None else glass
    rims, panes, cross = [], [], []
    for x, y, z0, w, h, normal, shape in specs:
        m = min(w, h) * 0.16
        rims.append((x, y, z0 - m * 0.5, w + 2 * m, h + 1.5 * m, normal, shape))
        panes.append((x, y, z0, w, h, normal, shape))
        if bars and shape == 'rect' and glass is M['window']:
            cross.append((x, y, z0, w * 0.1, h, normal, 'rect'))
            cross.append((x, y, z0 + h * 0.62, w, h * 0.07, normal, 'rect'))
    windows(name + 'Frames', frame, rims, depth=depth)
    windows(name, glass, panes, depth=depth + 0.003)
    if cross:
        windows(name + 'Bars', frame, cross, depth=depth + 0.005)


def column(name, mat, x, y, z0, h, r, matrix=None, cap_mat=None, segs=12):
    objs = [cylinder(name, mat, r, h * 0.9, (x, y, z0 + h * 0.05), segs=segs, r2=r * 0.88, matrix=matrix)]
    m = matrix if matrix is not None else Matrix.Identity(4)
    bm = bmesh.new()
    for zc, w in ((z0, r * 2.6), (z0 + h * 0.95, r * 2.8)):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x, y, zc + h * 0.025)) @ Matrix.Diagonal((w, w, h * 0.05, 1)))
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    objs.append(finish(name + 'ends', bm, cap_mat or mat, smooth_sides=False))
    return objs


def gable_roof(name, mat, x0, x1, y0, y1, z0, rise, over=0.02, along='x'):
    """A pitched roof over the rectangle x0..x1, y0..y1 at height z0, its ridge `rise` above, along x or y."""
    bm = bmesh.new()
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    base = [(xa, ya), (xb, ya), (xb, yb), (xa, yb)]
    if along == 'x':
        ym = (y0 + y1) / 2
        top = [(xa, ym - 0.003), (xb, ym - 0.003), (xb, ym + 0.003), (xa, ym + 0.003)]
    else:
        xm = (x0 + x1) / 2
        top = [(xm - 0.003, ya), (xm + 0.003, ya), (xm + 0.003, yb), (xm - 0.003, yb)]
    v0 = [bm.verts.new((x, y, z0)) for x, y in base]
    v1 = [bm.verts.new((x, y, z0 + rise)) for x, y in top]
    add_prism(bm, v0, v1)
    return finish(name, bm, mat, smooth_sides=False)


def hip_roof(name, mat, cx, cy, z0, w, d, rise, over=0.02):
    """A hipped roof on a w x d rectangle (a pyramid when square)."""
    bm = bmesh.new()
    w2, d2 = w / 2 + over, d / 2 + over
    r = max(0.003, abs(w2 - d2))
    top = [(cx - r, cy - 0.003), (cx + r, cy - 0.003), (cx + r, cy + 0.003), (cx - r, cy + 0.003)] if w2 >= d2 else \
          [(cx - 0.003, cy - r), (cx + 0.003, cy - r), (cx + 0.003, cy + r), (cx - 0.003, cy + r)]
    base = [(cx - w2, cy - d2), (cx + w2, cy - d2), (cx + w2, cy + d2), (cx - w2, cy + d2)]
    v0 = [bm.verts.new((x, y, z0)) for x, y in base]
    v1 = [bm.verts.new((x, y, z0 + rise)) for x, y in top]
    add_prism(bm, v0, v1)
    return finish(name, bm, mat, smooth_sides=False)


def pyramid(name, mat, cx, cy, z0, base, height, rot=0.0, segs=4):
    return cylinder(name, mat, base / math.sqrt(2), height, (0, 0, 0), segs=segs, r2=0.0,
                    matrix=Matrix.Translation((cx, cy, z0)) @ Matrix.Rotation(math.pi / 4 + rot, 4, 'Z'))


def water_disc(name, r, depth=0.012, mat='water', center=(0, 0)):
    ob = cylinder(name, M[mat], r, depth, (center[0], center[1], G - depth + 0.004), segs=96)
    GROUND.append(ob.name)
    return ob


def paving_strip(name, x0, y0, x1, y1, width, tile=0.075, gap=0.008):
    """A path of square flagstones from (x0, y0) to (x1, y1)."""
    length = math.hypot(x1 - x0, y1 - y0)
    ang = math.atan2(y1 - y0, x1 - x0)
    nu, nv = max(1, int(length / tile)), max(1, int(width / tile))
    bms = {'paving': bmesh.new(), 'pavingDark': bmesh.new()}
    for i in range(nu):
        for j in range(nv):
            u = -length / 2 + (i + 0.5) * length / nu
            v = -width / 2 + (j + 0.5) * width / nv
            cx = (x0 + x1) / 2 + u * math.cos(ang) - v * math.sin(ang)
            cy = (y0 + y1) / 2 + u * math.sin(ang) + v * math.cos(ang)
            if math.hypot(cx, cy) + math.hypot(length / nu, width / nv) / 2 > PLINTH_R - 0.04:
                continue
            h = 0.012 + 0.003 * rng.random()
            key = 'paving' if rng.random() < 0.7 else 'pavingDark'
            bmesh.ops.create_cube(bms[key], size=1.0, matrix=Matrix.Translation((cx, cy, G + h / 2 - 0.004)) @ Matrix.Rotation(ang + rng.uniform(-0.02, 0.02), 4, 'Z') @ Matrix.Diagonal((length / nu - gap, width / nv - gap, h, 1)))
    for key, bm in bms.items():
        finish(f'{name}{key}', bm, M[key], bevel=0.002, smooth_sides=False)


def tree(name, x, y, h=0.22, r=0.1, mat='leaf', z=None):
    """A leafy tree: a trunk and a cluster of soft blobs."""
    z = G if z is None else z
    cylinder(name + 'Trunk', M['trunk'], r * 0.14, h * 0.55, (x, y, z), segs=10, r2=r * 0.09)
    bm = bmesh.new()
    lr = random.Random(hash(name) & 0xffff)
    for k in range(5):
        a = 2 * math.pi * k / 5 + lr.random()
        rr = r * (0.55 + 0.2 * lr.random())
        off = Vector((math.cos(a) * r * 0.45, math.sin(a) * r * 0.45, h * (0.62 + 0.15 * lr.random())))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rr, matrix=Matrix.Translation(Vector((x, y, z)) + off))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r * 0.7, matrix=Matrix.Translation((x, y, z + h * 0.85)))
    return finish(name, bm, M[mat], smooth_all=True)


def cypress(name, x, y, h=0.3, r=0.04, z=None):
    z = G if z is None else z
    return lathe(name, M['leafDark'], [(0.0, 0), (r * 0.9, h * 0.08), (r, h * 0.3), (r * 0.8, h * 0.65), (r * 0.35, h * 0.9), (0.0, h)], (x, y, z), segs=16, smooth=True)


def person(name, x, y, rot, shirt, pose='stand', scale=1.0, z=None):
    m = Matrix.Translation((x, y, G if z is None else z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Scale(scale, 4)
    cylinder(name + 'legs', M['denim'], 0.0085, 0.032, (0, 0, 0), segs=10, r2=0.0095, matrix=m)
    cylinder(name + 'body', M[shirt], 0.011, 0.026, (0, 0, 0.032), segs=12, r2=0.009, matrix=m)
    cylinder(name + 'head', M['skin'], 0.0075, 0.012, (0, 0, 0.059), segs=12, r2=0.007, matrix=m)
    lathe(name + 'hair', M['hair'], [(0.0078, 0), (0.0068, 0.004), (0.0, 0.006)], (0, 0, 0), segs=12, matrix=m @ Matrix.Translation((0, 0, 0.069)))
    if pose == 'push':
        for s in (-1, 1):
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.014, s * 0.01, 0.06)) @ Matrix.Rotation(-0.9, 4, 'Y') @ Matrix.Diagonal((0.005, 0.005, 0.03, 1)))
            bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
            finish(name + f'arm{s}', bm, M['skin'], smooth_sides=False)


def parented(objs, parent):
    for ob in objs:
        ob.parent = parent


def blob_cloud(name, mat, blobs, subdivisions=2):
    """Many little spheres as one mesh (a wood's crowns, a hedge, rocks), built in a single pass: adding
    them one by one to a bmesh slows with every one (thousands took minutes). blobs: (centre, radius,
    how squat)."""
    tmpl = bmesh.new()
    bmesh.ops.create_icosphere(tmpl, subdivisions=subdivisions, radius=1.0)
    tv = [v.co.copy() for v in tmpl.verts]
    tf = [[v.index for v in f.verts] for f in tmpl.faces]
    tmpl.free()
    verts, faces = [], []
    for c, r, squat in blobs:
        base = len(verts)
        verts += [(c[0] + v.x * r, c[1] + v.y * r, c[2] + v.z * r * squat) for v in tv]
        faces += [[base + i for i in f] for f in tf]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    COL.objects.link(ob)
    return ob


def scatter_on(ground, tries, area, keep, seed=7):
    """Points on a ground mesh (as terrain() makes it): `tries` random (x, y) in area (x0, x1, y0, y1),
    each kept when keep(point, face's material index) says so; returns the kept points."""
    from mathutils.bvhtree import BVHTree
    r_ = random.Random(seed)
    bm = bmesh.new()
    bm.from_mesh(ground.data)
    bm.faces.ensure_lookup_table()
    hits = BVHTree.FromBMesh(bm)
    out = []
    for _ in range(tries):
        x, y = r_.uniform(area[0], area[1]), r_.uniform(area[2], area[3])
        hit = hits.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1)), 5.0)
        if hit[0] is not None and keep(hit[0], bm.faces[hit[2]].material_index):
            out.append(hit[0].copy())
    bm.free()
    return out


def multi(name, bm, mats, smooth=True):
    """A mesh whose faces carry their own material index (domes in patterns, a rock with its forest)."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = smooth
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    COL.objects.link(ob)
    for m in mats:
        me.materials.append(m)
    return ob


def fir(name, x, y, h=0.2, r=0.05, z=None, mat='leafDark'):
    """A conifer: a short trunk and three stacked cones."""
    z = G if z is None else z
    cylinder(name + 'Trunk', M['trunk'], r * 0.16, h * 0.3, (x, y, z), segs=8)
    bm = bmesh.new()
    for k, (z0, rr, hh) in enumerate(((0.18, 1.0, 0.45), (0.42, 0.78, 0.36), (0.62, 0.55, 0.38))):
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=r * rr, radius2=0.0, depth=h * hh,
                              matrix=Matrix.Translation((x, y, z + h * z0 + h * hh / 2)))
    return finish(name, bm, M[mat], smooth_all=True)


def spire(name, mat, x, y, z0, r, h, segs=24, finial=True):
    """A pointed conical roof with a little eave and, if asked, a gold ball and spike on top."""
    lathe(name, mat, [(r * 1.1, 0), (r * 1.1, 0.008), (r * 0.98, 0.016), (r * 0.5, h * 0.55), (0.0, h)], (x, y, z0), segs=segs, smooth=False)
    if finial:
        lathe(name + 'Finial', M['gold'], [(0.0, 0), (r * 0.09, h * 0.02), (r * 0.11, h * 0.05), (0.0, h * 0.08)], (x, y, z0 + h - h * 0.01), segs=12, smooth=True)
        cylinder(name + 'Spike', M['gold'], r * 0.025, h * 0.12, (x, y, z0 + h + h * 0.05), segs=6, r2=0.0)


def clip_to_plinth(poly, margin=0.04, center=(0.0, 0.0), radius=None):
    """A polygon of (x, y) points cut to the base's circle (`margin` inside its edge), by
    Sutherland-Hodgman against a 160-gon: roads, squares and paving never run over the edge."""
    R = (PLINTH_R if radius is None else radius) - margin
    n = 160
    circle = [(center[0] + R * math.cos(2 * math.pi * k / n), center[1] + R * math.sin(2 * math.pi * k / n)) for k in range(n)]
    out = list(poly)
    for k in range(n):
        a, b = circle[k], circle[(k + 1) % n]
        inside = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= 0
        def cut(p, q):
            ax_, ay_ = q[0] - p[0], q[1] - p[1]
            bx_, by_ = b[0] - a[0], b[1] - a[1]
            den = ax_ * by_ - ay_ * bx_
            t = ((a[0] - p[0]) * by_ - (a[1] - p[1]) * bx_) / den
            return (p[0] + t * ax_, p[1] + t * ay_)
        src, out = out, []
        if not src:
            break
        prev = src[-1]
        for cur in src:
            if inside(cur):
                if not inside(prev):
                    out.append(cut(prev, cur))
                out.append(cur)
            elif inside(prev):
                out.append(cut(prev, cur))
            prev = cur
    return tidy_outline(out)


def tidy_outline(pts, tol=1e-6):
    """An outline without points on top of each other or lying on the line between their neighbours
    (clipping a shape twice leaves such points, and the face filled from them came out with holes:
    the Terracotta Army's walkway had two at the edge)."""
    out = []
    for p in pts:
        if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > tol:
            out.append(p)
    if len(out) > 1 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= tol:
        out.pop()
    changed = True
    while changed and len(out) > 3:
        changed = False
        for i in range(len(out)):
            a, b, c = out[i - 1], out[i], out[(i + 1) % len(out)]
            cross = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            if abs(cross) < tol * tol:
                out.pop(i)
                changed = True
                break
    return out


def slab(name, mat, poly, z0, z1, bevel=0.0, margin=0.04, ground=True):
    """A flat piece of ground (a road, a pavement, a square) from a polygon, cut to the base. With
    `ground` False the base's rim never takes its colour: a road or a railway crossing the edge ends
    on the base's top, the side below keeping the colour of the ground round it."""
    pts = clip_to_plinth(poly, margin)
    if len(pts) < 3:
        return None
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new((x, y, z0)) for x, y in pts], [bm.verts.new((x, y, z1)) for x, y in pts])
    ob = finish(name, bm, mat, bevel=bevel, smooth_sides=False)
    if ground and (z0 <= G + 0.02 or any(t - 0.005 <= z0 <= t + 1e-4 for t in GROUND_TOPS)):
        GROUND.append(ob.name)          # laid on the base, or on ground laid on it (a walkway on its bank)
        GROUND_TOPS.append(z1)
    return ob


def rect(cx, cy, w, h, rot=0.0):
    """The corners of a w x h rectangle about (cx, cy), turned by rot (for slab)."""
    c, s_ = math.cos(rot), math.sin(rot)
    return [(cx + c * x - s_ * y, cy + s_ * x + c * y) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]


def layered(name, colours, scale=6.0, distortion=2.0, rough=0.8, bump=0.3, bump_scale=60.0, axis='Z', detail=3.0):
    """Rock in soft layers of colour (sandstone strata): a wave texture's bands along `axis`, made
    wavy by `distortion`, through a ramp of the colours, and a noise bump."""
    mat = material(name, colours[0], rough, bump=bump, bump_scale=bump_scale)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    wave = n.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = axis
    wave.inputs['Scale'].default_value = scale
    wave.inputs['Distortion'].default_value = distortion
    wave.inputs['Detail'].default_value = detail
    l.new(coord.outputs['Object'], wave.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin(colours[0])
    els[1].position, els[1].color = 1.0, lin(colours[-1])
    for i, c in enumerate(colours[1:-1], 1):
        e = els.new(i / (len(colours) - 1))
        e.color = lin(c)
    l.new(wave.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


def base_colour(mat):
    """A material's base colour as sRGB (0-1), or None where it has none to read."""
    bsdf = mat.node_tree.nodes.get('Principled BSDF') if mat is not None and mat.use_nodes else None
    if bsdf is None:
        return None
    c = bsdf.inputs['Base Color'].default_value
    return tuple(max(c[i], 0.0) ** (1 / 2.2) for i in range(3))


def matte_twin(mat):
    """The material a glossy top (water, ice, polished paving) wears where it wraps over the base's edge
    and down its side: the same colour, matte, so the rim shows no shine or light band; any other
    material is its own."""
    bsdf = mat.node_tree.nodes.get('Principled BSDF') if mat is not None and mat.use_nodes else None
    if bsdf is None:
        return mat

    def val(key):
        sock = bsdf.inputs.get(key)
        return sock.default_value if sock is not None and not sock.is_linked else 0.0

    rough = bsdf.inputs['Roughness']
    if not ((not rough.is_linked and rough.default_value < 0.35) or val('Coat Weight') > 0.05 or val('Transmission Weight') > 0.05):
        return mat
    if mat.name not in MATTE:
        twin = mat.copy()
        twin.name = mat.name + 'Side'
        nt = twin.node_tree
        b = nt.nodes['Principled BSDF']
        for key, v in (('Roughness', 0.9), ('Coat Weight', 0.0), ('Transmission Weight', 0.0)):
            sock = b.inputs.get(key)
            if sock is not None:
                for link in list(sock.links):
                    nt.links.remove(link)
                sock.default_value = v
        out = nt.nodes.get('Material Output')
        if out is not None:
            for link in list(out.inputs['Volume'].links):
                nt.links.remove(link)
            nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
        MATTE[mat.name] = twin
    return MATTE[mat.name]


def even_cut(indices, mats, near=0.2):
    """The materials for a ground_tile's cut side under its outer faces (`indices` into mats): a
    material looking like a commoner one on the edge (two greens of a lawn's paint patches) takes that
    one's, so the side reads as one even cut and not a patchwork of segments (Tiger's Nest, 23 Dec
    2026); a river, road or beach meeting the edge keeps its own colour down the side. A material marked
    `own_cut` (a river's section) always keeps its own and takes no other's."""
    def own(m):
        return m is not None and bool(m.get('own_cut', False))

    counts = {}
    for i in indices:
        counts[i] = counts.get(i, 0) + 1
    order = sorted(counts, key=lambda i: -counts[i])
    to = {}
    for n, i in enumerate(order):
        to[i] = i
        a = base_colour(mats[i])
        if a is None or own(mats[i]):
            continue
        for j in order[:n]:
            b = base_colour(mats[j]) if to[j] == j and not own(mats[j]) else None
            if b is not None and math.dist(a, b) < near:
                to[i] = j
                break
    return [to[i] for i in indices]


def ground_tile(height, mats, pick, rings=300, segs=900, side=None, side_rows=1, side_as=None):
    """The ground and the base's turf as one piece, for a landscape (use with setup(base=False)): a
    surface over the whole base, height(x, y) above G (below G too, down to the wood), its edge
    rounded as the turf's is and dropping straight down the turf's depth to the wooden base, so no
    seam or step shows between the model and its rim. The top wraps over the edge and down the side
    to the wood (23 Dec 2026, the user's rule: never a cut face of soil, earth or rock layers): the
    rounded edge in the top's own paint, the side below it in the top's colour with similar colours on
    the edge made one (even_cut), a glossy top matte there (matte_twin). `side` is no longer used (it
    drew soil and rock bands); `side_as` maps a top material's index to the one its edge and side wear
    instead (a lake floor under ice wearing the ice's colour). Lays the wood too. Ground above G is
    brought down to G at the edge (the coloured side band the wood's height, never taller); keep
    hills, cliffs and anything placed on the ground inside that band."""
    cylinder('plinth', M['wood'], PLINTH_R, TURF, (0, 0, G - 2 * TURF), segs=128, bevel=0.01)
    rin = PLINTH_R - 0.01
    # the ground brought down to the turf's top at the edge (23 Dec 2026, the user's rule: the coloured side band is
    # the wood's height, never taller): where a bearing's ground stands above G at the edge, that height is taken off
    # over a band inside the rim, wider the higher it stands; ground already at G there, or below it (a river running
    # off the edge), is left as it is
    lift = [height(rin * math.cos(2 * math.pi * k / segs), rin * math.sin(2 * math.pi * k / segs)) for k in range(segs)]

    def lowered(r, k):
        x, y = r * math.cos(2 * math.pi * k / segs), r * math.sin(2 * math.pi * k / segs)
        h, e = height(x, y), lift[k]
        if e <= 0.0:
            return h
        t = min(1.0, max(0.0, (rin - r) / min(max(1.2 * e, 0.04), 0.3)))
        return h - e * (1.0 - t * t * (3 - 2 * t))

    bm = bmesh.new()
    centre = bm.verts.new((0, 0, G + height(0.0, 0.0)))
    ringv = []
    for i in range(1, rings + 1):
        r = rin * i / rings
        ringv.append([bm.verts.new((r * math.cos(2 * math.pi * k / segs), r * math.sin(2 * math.pi * k / segs), G + lowered(r, k)))
                      for k in range(segs)])
    top = [bm.faces.new((centre, ringv[0][k], ringv[0][(k + 1) % segs])) for k in range(segs)]
    for a, b in zip(ringv, ringv[1:]):
        for k in range(segs):
            j = (k + 1) % segs
            top.append(bm.faces.new((a[k], b[k], b[j], a[j])))
    for f in top:
        f.normal_update()
        c = f.calc_center_median()
        f.material_index = pick(c.z - G, abs(f.normal.z), c.x, c.y)
    outer = top[-segs:]
    mats = list(mats)

    def worn(i):
        """The material index the edge and side wear under top material i."""
        if side_as and i in side_as:
            return side_as[i]
        twin = matte_twin(mats[i])
        if twin is mats[i]:
            return i
        if twin not in mats:
            mats.append(twin)
        return mats.index(twin)

    cut = [worn(i) for i in even_cut([f.material_index for f in outer], mats)]
    rounded = [worn(f.material_index) for f in outer]
    edge = ringv[-1]
    # the turf's rounded top edge (as setup()'s lathe), then straight down to the wood
    prof = [(PLINTH_R - 0.003, -0.004), (PLINTH_R, -0.011)]
    rims = [edge]
    for r, dz in prof:
        rims.append([bm.verts.new((r * math.cos(2 * math.pi * k / segs), r * math.sin(2 * math.pi * k / segs), edge[k].co.z + dz)) for k in range(segs)])
    lip = rims[-1]                                        # the edge's foot, where the side goes straight down
    for row in range(1, side_rows + 1):
        rims.append([bm.verts.new((PLINTH_R * math.cos(2 * math.pi * k / segs), PLINTH_R * math.sin(2 * math.pi * k / segs),
                                   lip[k].co.z + (G - TURF - lip[k].co.z) * row / side_rows)) for k in range(segs)])
    sides = []
    for row, (a, b) in enumerate(zip(rims, rims[1:])):
        for k in range(segs):
            j = (k + 1) % segs
            f = bm.faces.new((a[k], b[k], b[j], a[j]))
            # the rounded edge in the top's own paint; the side below it one even colour of the top
            f.material_index = rounded[k] if row < len(prof) else cut[k]
            sides.append(f)
    bottom = bm.faces.new(list(reversed(rims[-1])))
    bottom.material_index = 0
    ob = multi('turf', bm, mats)
    for f in ob.data.polygons[len(top) + segs:]:          # the side flat-shaded below its rounded edge
        f.use_smooth = False
    ob['one_piece'] = True
    return ob


def terrain(name, height, mats, pick, rings=60, segs=192, r_max=None):
    """A ground surface over the whole base: height(x, y) above the turf (bring it to 0 at the edge),
    each face's material mats[pick(z, nz, x, y)] (z above the turf; nz how level the face is, 1 flat,
    0 a cliff)."""
    R = PLINTH_R * 0.995 if r_max is None else r_max
    bm = bmesh.new()
    centre = bm.verts.new((0, 0, G + height(0.0, 0.0)))
    ringv = []
    for i in range(1, rings + 1):
        r = R * i / rings
        ring = []
        for k in range(segs):
            x, y = r * math.cos(2 * math.pi * k / segs), r * math.sin(2 * math.pi * k / segs)
            ring.append(bm.verts.new((x, y, G + height(x, y))))
        ringv.append(ring)
    faces = [bm.faces.new((centre, ringv[0][k], ringv[0][(k + 1) % segs])) for k in range(segs)]
    for a, b in zip(ringv, ringv[1:]):
        for k in range(segs):
            j = (k + 1) % segs
            faces.append(bm.faces.new((a[k], b[k], b[j], a[j])))
    for f in faces:
        f.normal_update()
        c = f.calc_center_median()
        f.material_index = pick(c.z - G, abs(f.normal.z), c.x, c.y)
    ob = multi(name, bm, mats)
    GROUND.append(ob.name)
    TERRAINS.append(ob.name)
    return ob


def elevation(prefix, zoom):
    """Real ground heights from the open terrain tiles kept in _sources/dem/ (Mapzen's terrarium
    tiles on AWS: <prefix>_<zoom>_<x>_<y>.png, a height in each pixel's red, green and blue): a
    function (lat, lon) -> metres above sea level, read bilinearly; 0 off the tiles."""
    import numpy as np
    folder = os.path.join(SOURCES, 'dem')
    tiles = {}
    for f in os.listdir(folder):
        bits = f[:-4].split('_')
        if f.endswith('.png') and len(bits) == 4 and bits[0] == prefix and bits[1] == str(zoom):
            im = bpy.data.images.load(os.path.join(folder, f))
            w, h = im.size
            px = np.empty(w * h * 4, dtype=np.float32)
            im.pixels.foreach_get(px)
            rgb = np.round(px.reshape(h, w, 4)[::-1, :, :3] * 255.0)       # Blender's rows start at the bottom
            tiles[(int(bits[2]), int(bits[3]))] = rgb[:, :, 0] * 256.0 + rgb[:, :, 1] + rgb[:, :, 2] / 256.0 - 32768.0
            bpy.data.images.remove(im)
    n = 2 ** zoom * 256

    def pixel(ix, iy):
        t = tiles.get((ix // 256, iy // 256))
        return float(t[iy % 256, ix % 256]) if t is not None else 0.0

    def at(lat, lon):
        gx = (lon + 180.0) / 360.0 * n - 0.5
        gy = (1.0 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2.0 * n - 0.5
        ix, iy = int(math.floor(gx)), int(math.floor(gy))
        fx, fy = gx - ix, gy - iy
        return (pixel(ix, iy) * (1 - fx) * (1 - fy) + pixel(ix + 1, iy) * fx * (1 - fy)
                + pixel(ix, iy + 1) * (1 - fx) * fy + pixel(ix + 1, iy + 1) * fx * fy)
    return at


def geo(lat0, lon0, metres_per_unit, turn=0.0):
    """The tile's (x, y) -> (lat, lon) round (lat0, lon0): north up, or turned by `turn` degrees (180
    puts north towards the camera)."""
    c, s_ = math.cos(math.radians(turn)), math.sin(math.radians(turn))

    def to(x, y):
        east = (x * c + y * s_) * metres_per_unit
        north = (-x * s_ + y * c) * metres_per_unit
        return lat0 + north / 111320.0, lon0 + east / (111320.0 * math.cos(math.radians(lat0)))
    return to


def loft(name, mat, rings, cap=True, smooth=True):
    """A surface through rings of points (each a list of (x, y, z), all the same length, going round):
    robes, drapery, bodies; the first and last rings capped."""
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))
    if cap:
        bm.faces.new(list(reversed(vs[0])))
        bm.faces.new(vs[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    return finish(name, bm, mat, smooth_all=smooth)


def subsurf(ob, levels=2):
    """Smooths an object with a subdivision surface (organic forms from a few faces)."""
    mod = ob.modifiers.new('subsurf', 'SUBSURF')
    mod.levels = levels
    mod.render_levels = levels
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def masonry(name, base, mortar, scale=40.0, rough=0.85, vary=None):
    """Fitted stone walls: Voronoi cells for the stones, their edges dark and pressed in."""
    mat = material(name, base, rough, vary=vary or base, vary_scale=scale * 0.3)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    vor = n.new('ShaderNodeTexVoronoi')
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs['Scale'].default_value = scale
    l.new(coord.outputs['Object'], vor.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin(mortar)
    els[1].position, els[1].color = 0.06, (1, 1, 1, 1)
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    bsdf = n['Principled BSDF']
    src = bsdf.inputs['Base Color'].links[0].from_socket if bsdf.inputs['Base Color'].links else None
    if src is not None:
        l.new(src, mix.inputs['A'])
    else:
        mix.inputs['A'].default_value = lin(base)
    l.new(ramp.outputs['Color'], mix.inputs['B'])
    l.new(vor.outputs['Distance'], ramp.inputs['Fac'])
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.6
    bump.inputs['Distance'].default_value = 0.002
    l.new(vor.outputs['Distance'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def mosaic(name, palette, scale=70.0, mortar='#d8d3c6', rough=0.3):
    """Trencadís: broken tiles as Voronoi cells, each a colour from `palette` ((share, hex), ...), pale mortar between."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Roughness'].default_value = rough
    tc = n.new('ShaderNodeTexCoord')
    cells = n.new('ShaderNodeTexVoronoi')
    cells.inputs['Scale'].default_value = scale
    l.new(tc.outputs['Object'], cells.inputs['Vector'])
    edges = n.new('ShaderNodeTexVoronoi')
    edges.feature = 'DISTANCE_TO_EDGE'
    edges.inputs['Scale'].default_value = scale
    l.new(tc.outputs['Object'], edges.inputs['Vector'])
    sep = n.new('ShaderNodeSeparateColor')
    l.new(cells.outputs['Color'], sep.inputs['Color'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    els = ramp.color_ramp.elements
    total, at = sum(s for s, _ in palette), 0.0
    for k, (share, colour) in enumerate(palette):
        el = els[k] if k < 2 else els.new(at)
        el.position, el.color = at, lin(colour)
        at += share / total
    l.new(sep.outputs['Red'], ramp.inputs['Fac'])
    grout = n.new('ShaderNodeMath')
    grout.operation = 'LESS_THAN'
    grout.inputs[1].default_value = 0.07
    l.new(edges.outputs['Distance'], grout.inputs[0])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(grout.outputs['Value'], mix.inputs['Factor'])
    l.new(ramp.outputs['Color'], mix.inputs['A'])
    mix.inputs['B'].default_value = lin(mortar)
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.5
    bump.inputs['Distance'].default_value = 0.001
    l.new(edges.outputs['Distance'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def chequer(name, colour1, colour2, scale=50.0, rough=0.35):
    """Square glazed tiles in two colours (Object space): azulejo bands, chequered towers."""
    mat = material(name, colour1, rough)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    ch = n.new('ShaderNodeTexChecker')
    ch.inputs['Scale'].default_value = scale
    ch.inputs['Color1'].default_value = lin(colour1)
    ch.inputs['Color2'].default_value = lin(colour2)
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], ch.inputs['Vector'])
    l.new(ch.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


SOURCES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_sources')


def import_model(folder, name='sourced', skip=None, group=None):
    """A sourced model (_sources/<folder>/, as downloaded: glb, gltf, fbx, obj or stl) brought in as
    one mesh object, its parts' transforms baked in, Z up; None when nothing is there yet. `skip(names)`,
    given a part's material names, leaves that part out (a figure standing in for scale); `group(names)`
    gives each kept part's faces a material index (rock, stone, lettering), for the caller's slots."""
    root = os.path.join(SOURCES, folder)
    found = []
    for base, _, files in os.walk(root):
        for f in files:
            ext = os.path.splitext(f)[1].lower()
            if ext in ('.glb', '.gltf', '.fbx', '.obj', '.stl'):
                found.append((('.glb', '.gltf', '.fbx', '.obj', '.stl').index(ext), os.path.join(base, f)))
    if not found:
        return None
    path = sorted(found)[0][1]
    ext = os.path.splitext(path)[1].lower()
    before = set(bpy.data.objects)
    if ext in ('.glb', '.gltf'):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == '.fbx':
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext == '.obj':
        bpy.ops.wm.obj_import(filepath=path)
    else:
        bpy.ops.wm.stl_import(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    for o in new:
        if o.type != 'MESH':
            continue
        names = [m.name for m in o.data.materials if m is not None]
        if skip is not None and skip(names):
            continue
        ev = o.evaluated_get(dg)
        tmp = ev.to_mesh()
        part = bmesh.new()
        part.from_mesh(tmp)
        bmesh.ops.transform(part, matrix=o.matrix_world, verts=part.verts)
        if group is not None:
            index = group(names)
            for f in part.faces:
                f.material_index = index
        me = bpy.data.meshes.new('tmp')
        part.to_mesh(me)
        part.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        ev.to_mesh_clear()
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    COL.objects.link(ob)
    print('IMPORTED', path, len(me.vertices), 'vertices')
    return ob


def stand_sourced(ob, cut=0.0, turn=0.0, height=1.0, z=None, mat=None, report=True):
    """Stands an imported model on a pedestal: everything below `cut` (a share of its height: its own
    base) cut away, centred on the foot of what's left, turned by `turn` degrees about Z, scaled to
    `height` and stood at `z`, with `mat` for every face. `report` prints its size by slices, to
    choose the cut and the turn."""
    z = G if z is None else z
    me = ob.data
    zs = [v.co.z for v in me.vertices]
    zmin, zmax = min(zs), max(zs)
    if report:
        xs, ys = [v.co.x for v in me.vertices], [v.co.y for v in me.vertices]
        print('SOURCE BOUNDS x', round(min(xs), 3), round(max(xs), 3), 'y', round(min(ys), 3), round(max(ys), 3), 'z', round(zmin, 3), round(zmax, 3))
        for k in range(20):
            z0, z1 = zmin + (zmax - zmin) * k / 20, zmin + (zmax - zmin) * (k + 1) / 20
            sl = [v.co for v in me.vertices if z0 <= v.co.z < z1]
            if sl:
                print('SLICE', k, 'x', round(min(c.x for c in sl), 3), round(max(c.x for c in sl), 3), 'y', round(min(c.y for c in sl), 3), round(max(c.y for c in sl), 3))
    c = zmin + cut * (zmax - zmin)
    bm = bmesh.new()
    bm.from_mesh(me)
    if cut > 0:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, c), plane_no=(0, 0, 1), clear_inner=True)
    low = [v.co for v in bm.verts if v.co.z < c + (zmax - c) * 0.05]
    cx = (min(p.x for p in low) + max(p.x for p in low)) / 2 if low else 0.0
    cy = (min(p.y for p in low) + max(p.y for p in low)) / 2 if low else 0.0
    bm.to_mesh(me)
    bm.free()
    k_ = height / (zmax - c)
    me.transform(Matrix.Translation((0, 0, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Scale(k_, 4) @ Matrix.Translation((-cx, -cy, -c)))
    if mat is not None:
        me.materials.clear()
        me.materials.append(mat)
        for poly in me.polygons:
            poly.material_index = 0
            poly.use_smooth = True
    return ob



# ------------------------------------------------------------------ helpers the later models share
def sst(a, b, x):
    """A smooth step from 0 at a to 1 at b."""
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def cavity(mat, distance, low):
    """Darkens a material in its hollows (window reveals, between columns) by ambient occlusion, so a
    pale stone keeps its detail."""
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    ao = n.new('ShaderNodeAmbientOcclusion')
    ao.samples = 8
    ao.inputs['Distance'].default_value = distance
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (low, low, low, 1.0)
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    l.new(ao.outputs['AO'], ramp.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    base = bsdf.inputs['Base Color']
    if base.links:
        l.new(base.links[0].from_socket, mix.inputs[6])
    else:
        mix.inputs[6].default_value = base.default_value
    l.new(ramp.outputs['Color'], mix.inputs[7])
    l.new(mix.outputs[2], base)
    return mat


def ashlar(name, base, mortar, vary, w, h, unit, rough=0.82):
    """Coursed ashlar on every face: blocks w x h metres (`unit`: metres to the tile's units), laid on x and z on the faces turned to y, on
    y and z on those turned to x, and as paving on the tops."""
    mat = material(name, base, rough, vary=vary, vary_scale=12)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    cols, facs = [], []
    for a, b in (('X', 'Z'), ('Y', 'Z'), ('X', 'Y')):
        comb = n.new('ShaderNodeCombineXYZ')
        l.new(sep.outputs[a], comb.inputs['X'])
        l.new(sep.outputs[b], comb.inputs['Y'])
        br = n.new('ShaderNodeTexBrick')
        br.inputs['Color1'].default_value = (1, 1, 1, 1)
        br.inputs['Color2'].default_value = (0.86, 0.85, 0.83, 1)
        br.inputs['Mortar'].default_value = lin(mortar)
        br.inputs['Scale'].default_value = 1.0
        br.inputs['Mortar Size'].default_value = 0.07 * unit
        br.inputs['Brick Width'].default_value = w * unit
        br.inputs['Row Height'].default_value = h * unit
        l.new(comb.outputs['Vector'], br.inputs['Vector'])
        cols.append(br.outputs['Color'])
        facs.append(br.outputs['Fac'])
    nsep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Normal'], nsep.inputs['Vector'])           # the object's own normal, as the blocks are laid in its space
    pick = []
    for axis in ('X', 'Z'):
        ab = n.new('ShaderNodeMath')
        ab.operation = 'ABSOLUTE'
        l.new(nsep.outputs[axis], ab.inputs[0])
        gt = n.new('ShaderNodeMath')
        gt.operation = 'GREATER_THAN'
        gt.inputs[1].default_value = 0.5
        l.new(ab.outputs[0], gt.inputs[0])
        pick.append(gt.outputs[0])

    def choose(kind, outs):
        m1 = n.new('ShaderNodeMix')
        m1.data_type = kind
        l.new(pick[0], m1.inputs['Factor'])
        key = 'A' if kind == 'RGBA' else 2
        sa, sb = (m1.inputs['A'], m1.inputs['B']) if kind == 'RGBA' else (m1.inputs[2], m1.inputs[3])
        l.new(outs[0], sa)
        l.new(outs[1], sb)
        m2 = n.new('ShaderNodeMix')
        m2.data_type = kind
        l.new(pick[1], m2.inputs['Factor'])
        ta, tb = (m2.inputs['A'], m2.inputs['B']) if kind == 'RGBA' else (m2.inputs[2], m2.inputs[3])
        l.new(m1.outputs['Result'] if kind == 'RGBA' else m1.outputs[0], ta)
        l.new(outs[2], tb)
        return m2.outputs['Result'] if kind == 'RGBA' else m2.outputs[0]

    colour = choose('RGBA', cols)
    fac = choose('FLOAT', facs)
    mul = n.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    src = bsdf.inputs['Base Color'].links[0].from_socket
    l.new(src, mul.inputs['A'])
    l.new(colour, mul.inputs['B'])
    l.new(mul.outputs['Result'], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.invert = True
    bump.inputs['Strength'].default_value = 0.55
    bump.inputs['Distance'].default_value = 0.0015
    l.new(fac, bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


# ------------------------------------------------------------------ a model laid out in metres
class Plan:
    """A model laid out in metres about `origin`, `scale` tile units to the metre: p() is a point on the
    tile, and the helpers add solids to bmeshes and openings to lists for windows()/glazed()."""

    def __init__(self, scale, origin=(0.0, 0.0)):
        self.S = scale
        self.ox, self.oy = origin
        self.reach = (PLINTH_R - 0.006) / scale         # the base's radius in metres

    def p(self, x, y, z=0.0):
        return Vector(((x - self.ox) * self.S, (y - self.oy) * self.S, G + z * self.S))

    def xy(self, x, y):
        return ((x - self.ox) * self.S, (y - self.oy) * self.S)

    def r(self, x, y):
        return math.hypot(x - self.ox, y - self.oy)

    def solid(self, bm, outline, z0, z1):
        """A polygon of (x, y) points standing from z0 to z1."""
        add_prism(bm, [bm.verts.new(self.p(x, y, z0)) for x, y in outline], [bm.verts.new(self.p(x, y, z1)) for x, y in outline])

    def box(self, bm, x0, y0, x1, y1, z0, z1):
        self.solid(bm, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)

    def turned_box(self, bm, cx, cy, w, d, z0, z1, a):
        """A w x d box about (cx, cy), turned by a (radians)."""
        c, s_ = math.cos(a), math.sin(a)
        self.solid(bm, [(cx + c * u - s_ * v, cy + s_ * u + c * v) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))], z0, z1)

    def prism_x(self, bm, x0, x1, prof):
        """An outline of (y, z) points run along x from x0 to x1 (a roof, a vault)."""
        add_prism(bm, [bm.verts.new(self.p(x0, y, z)) for y, z in prof], [bm.verts.new(self.p(x1, y, z)) for y, z in prof])

    def prism_y(self, bm, y0, y1, prof):
        """An outline of (x, z) points run along y from y0 to y1."""
        add_prism(bm, [bm.verts.new(self.p(x, y0, z)) for x, z in prof], [bm.verts.new(self.p(x, y1, z)) for x, z in prof])

    def opening(self, lst, x, y, z, w, h, nx, ny, shape='rect'):
        """An opening (a window, a door, a painted panel) on a wall whose outward normal is (nx, ny)."""
        q = self.p(x, y, z)
        lst.append((q.x, q.y, q.z, w * self.S, h * self.S, (nx, ny), shape))

    def row(self, lst, x0, y0, x1, y1, n, z, w, h, nx, ny, shape='rect'):
        """n openings spread evenly along a wall from (x0, y0) to (x1, y1)."""
        for k in range(n):
            t = (k + 0.5) / n
            self.opening(lst, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z, w, h, nx, ny, shape)

    def people_scale(self, exaggerate=1.5):
        """person()'s scale for a 1.75 m figure, drawn a little larger so it reads."""
        return 1.75 * self.S / 0.075 * exaggerate
