# Møns Klint in the high-quality look (hq.py, scenery.py): the white chalk cliffs of the island of Møn in
# Denmark, rising more than a hundred metres straight out of the Baltic. The cliff runs across the tile
# facing the viewer, bright chalk cut by gullies and buttresses, with fans of fallen chalk at its foot; on
# top the beech forest of Klinteskoven comes right to the brink. Below, a narrow beach of grey flint, and
# the sea, milky turquoise where the chalk clouds it over the pale shallows, deepening to blue. Drawn in
# tile units; the cliff's height steepened to read.
# Run: blender -b --factory-startup -P mons-klint.py -- mons-klint-1024.png 1024 mons-klint.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from scenery import *
from mathutils import noise as mnoise
from hq import TURF
import numpy as np

setup(base=False)
CLIFF = [(-1.38, -0.05), (-0.85, -0.2), (-0.3, -0.12), (0.25, -0.24), (0.8, -0.14), (1.38, -0.02)]
CX = np.array([p[0] for p in CLIFF])
CY = np.array([p[1] for p in CLIFF])


def nz(x, y, s):
    return mnoise.noise(Vector((x, y, s)))


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def front(x, y):
    """How far in front of (seaward of) the cliff's line a point lies."""
    return float(np.interp(x, CX, CY)) + 0.02 * nz(x * 4.0, 0.3, 1.1) - y


def base(x, y):
    """The beach at the cliff's foot, then the sea floor shelving to the deep, the land behind level."""
    s = front(x, y)
    shore = 0.11 + 0.03 * nz(x * 3.0, 0.7, 2.2)
    if s < shore:
        return 0.004 + 0.002 * nz(x * 20.0, y * 20.0, 3.3)
    return 0.004 - 0.016 * sst(shore, shore + 0.04, s) - 0.045 * sst(shore + 0.04, shore + 0.5, s)


class Shore:
    """The flint beach and the chalky sea floor."""
    order = 0

    def __init__(self, land):
        self.i_beach = land.mat(material('mkFlint', '#9c9a92', 0.9, vary='#b8b5ab', vary_scale=60.0, bump=0.6, bump_scale=900.0))
        self.i_bed = land.mat(material('mkBed', '#d9dccd', 0.9, vary='#c9cdbd', vary_scale=12.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if z < -0.004:
            return self.i_bed
        if front(x, y) > 0.0:
            return self.i_beach
        return None

    def clear(self, x, y, r):
        return front(x, y) < -0.05 - r

    def dress(self):
        pass


land = Land(base=base, grass=('#6f9a43', '#79a34a'), earth='#5d8a3a', cut='#55803a')   # steep ground at the brink and the rim stays green
shore = land.add(Shore(land))
cliff(land, CLIFF, height=0.46, seed=12, colours=('#f1f0ea', '#e7e6de', '#f6f5f0', '#dddbd1'), talus='#e4e2d8', fade=0.18, back=None)

# ------------------------------------------------------------------ the sea: clear water over the chalky shallows, its cut matte
LEVEL = -0.006


def sea_water():
    mat = bpy.data.materials.new('mkSea')
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (0.0, 0.0, 0.0, 1.0)
    bsdf.inputs['Roughness'].default_value = 0.08
    bsdf.inputs['Specular IOR Level'].default_value = 0.3
    bsdf.inputs['IOR'].default_value = 1.33
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 60.0
    tex.inputs['Detail'].default_value = 3.0
    ripple = n.new('ShaderNodeBump')
    ripple.inputs['Strength'].default_value = 0.05
    ripple.inputs['Distance'].default_value = 0.002
    l.new(tex.outputs['Fac'], ripple.inputs['Height'])
    l.new(ripple.outputs['Normal'], bsdf.inputs['Normal'])
    fres = n.new('ShaderNodeFresnel')
    fres.inputs['IOR'].default_value = 1.33
    l.new(ripple.outputs['Normal'], fres.inputs['Normal'])
    through = n.new('ShaderNodeMath')
    through.operation = 'SUBTRACT'
    through.inputs[0].default_value = 1.0
    l.new(fres.outputs[0], through.inputs[1])
    clear = n.new('ShaderNodeBsdfTransparent')
    l.new(through.outputs[0], clear.inputs['Color'])
    surface = n.new('ShaderNodeAddShader')
    l.new(clear.outputs[0], surface.inputs[0])
    l.new(bsdf.outputs[0], surface.inputs[1])
    skin = n.new('ShaderNodeBsdfPrincipled')
    skin.inputs['Base Color'].default_value = lin('#5fb3b0')
    skin.inputs['Roughness'].default_value = 0.15
    l.new(ripple.outputs['Normal'], skin.inputs['Normal'])
    mx = n.new('ShaderNodeMixShader')
    mx.inputs[0].default_value = 0.28
    l.new(surface.outputs[0], mx.inputs[1])
    l.new(skin.outputs[0], mx.inputs[2])
    shadow = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], shadow.inputs[0])
    l.new(mx.outputs[0], shadow.inputs[1])
    l.new(n.new('ShaderNodeBsdfTransparent').outputs[0], shadow.inputs[2])
    out = n['Material Output']
    l.new(shadow.outputs[0], out.inputs['Surface'])
    soak = np.array([1.4, 0.45, 0.4]) * 18.0          # red soaked up first, so the shallows go turquoise and the deep blue
    tint = n.new('ShaderNodeVolumeAbsorption')
    tint.inputs['Density'].default_value = float(soak.max())
    tint.inputs['Color'].default_value = (*(1.0 - soak / soak.max()), 1.0)
    l.new(tint.outputs[0], out.inputs['Volume'])
    return mat


def water_cut():
    """The sea's section at the tile's edge: flat and matte, its blue darkening downward."""
    mat = material('mkSeaCut', '#2f7c86', 1.0)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Specular IOR Level'].default_value = 0.0
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G - TURF
    span.inputs['From Max'].default_value = G + LEVEL
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#1f5a66')
    ramp.color_ramp.elements[1].color = lin('#3a8f95')
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Emission Color'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Emission Strength'].default_value = 0.9
    return mat


CUT = water_cut()
i_cut = land.mat(CUT)
land.ob = ground_tile(land.z, land.mats, land.pick, rings=340, segs=1100, side_as={shore.i_bed: i_cut})
for f in land.feats:
    f.dress()

RINGS, SEGS = 120, 900
RW = PLINTH_R * 0.997 - 0.0002
ang = 2.0 * math.pi * np.arange(SEGS) / SEGS
rad = RW * np.arange(1, RINGS + 1) / RINGS
WZ = float(G + LEVEL)
foot_z = G - TURF + 0.002
ring = [(float(RW * math.cos(a)), float(RW * math.sin(a))) for a in ang]
wv = [(0.0, 0.0, WZ)] + [(float(r * math.cos(a)), float(r * math.sin(a)), WZ) for r in rad for a in ang] + [(x, y, WZ) for x, y in ring] + [(x, y, foot_z) for x, y in ring]
wf = [(0, 1 + k, 1 + (k + 1) % SEGS) for k in range(SEGS)]
for i in range(RINGS - 1):
    a0, b0 = 1 + i * SEGS, 1 + (i + 1) * SEGS
    wf += [(a0 + k, b0 + k, b0 + (k + 1) % SEGS, a0 + (k + 1) % SEGS) for k in range(SEGS)]
lip_, foot = 1 + RINGS * SEGS, 1 + (RINGS + 1) * SEGS
cut_from = len(wf)
wf += [(lip_ + k, foot + k, foot + (k + 1) % SEGS, lip_ + (k + 1) % SEGS) for k in range(SEGS)]
wf.append(tuple(foot + k for k in range(SEGS))[::-1])
wmesh = bpy.data.meshes.new('mkSea')
wmesh.from_pydata(wv, [], wf)
wmesh.materials.append(sea_water())
wmesh.materials.append(CUT)
wmesh.polygons.foreach_set('material_index', [0] * cut_from + [1] * (len(wf) - cut_from))
wmesh.polygons.foreach_set('use_smooth', [True] * cut_from + [False] * (len(wf) - cut_from))
bpy.context.collection.objects.link(bpy.data.objects.new('mkSea', wmesh))

# ------------------------------------------------------------------ the beech forest to the brink, rough grass where it opens
BEECH = ('#4f7f34', '#5d8c3b', '#43702c')
wood(land, lambda x, y: (-0.08 - front(x, y)) / 0.4, kind='broadleaf', size=0.055, density=1.3, cap=330, seed=5, colours=BEECH, gaps=0.15)
grass_drifts(land, lambda x, y: (-0.1 - front(x, y)) / 0.3, size=0.022, cap=160, seed=9)

render('mons-klint')
