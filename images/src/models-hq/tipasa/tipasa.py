# Tipasa in the high-quality look (hq.py, parts.py, scenery.py): the Punic, Roman and early Christian town on
# the Algerian coast, its ruins among umbrella pines on a low limestone shore over the Mediterranean. The Great
# Basilica on its rise, the outline of its walls broken to every height, its seven aisles marked by rows of
# column stumps with a few columns still standing, mosaic floors down the nave and an apse at its end; the
# paved decumanus running from its door between house foundations and a row of columns; behind, the round
# mausoleum of the western necropolis among scattered stone sarcophagi. Below, a narrow beach and the clear
# sea. The ruins drawn in metres; the shore in tile units.
# Run: blender -b --factory-startup -P tipasa.py -- tipasa-1024.png 1024 tipasa.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from hq import TURF
from mathutils import noise as mnoise, Matrix
import numpy as np

setup(base=False)
S = 0.04
PW = Plan(S)
KW = Kit(PW)
TH = math.radians(-25.0)                          # the ruins' grid, turned off the camera's axes
AX, AY = math.cos(TH), math.sin(TH)
OX, OY = 0.0, -0.05                               # the Great Basilica's middle, on the shore's rise

CLIFF = [(-1.48, -0.05), (-1.12, -0.42), (-0.7, -0.75), (-0.2, -1.05), (0.4, -1.25), (0.95, -1.12)]
CX = np.array([p[0] for p in CLIFF])
CY = np.array([p[1] for p in CLIFF])


def nz(x, y, s):
    return mnoise.noise(Vector((x, y, s)))


def front(x, y):
    """How far in front of (seaward of) the shore's line a point lies."""
    return float(np.interp(x, CX, CY)) + 0.02 * nz(x * 4.0, 0.3, 1.1) - y


def base(x, y):
    s = front(x, y)
    shore = 0.08 + 0.03 * nz(x * 3.0, 0.7, 2.2)
    if s < shore:
        return 0.004 + 0.002 * nz(x * 20.0, y * 20.0, 3.3)
    return 0.004 - 0.016 * sst(shore, shore + 0.04, s) - 0.045 * sst(shore + 0.04, shore + 0.45, s)


def tile(u, v):
    return OX + (u * AX - v * AY) * S, OY + (u * AY + v * AX) * S


def local(x, y):
    dx, dy = (x - OX) / S, (y - OY) / S
    return dx * AX + dy * AY, -dx * AY + dy * AX


# the plan, in metres about the basilica's middle (u east along it, v north)
BAS = (-17.0, -13.0, 17.0, 13.0)
APSE = (17.0, 0.0, 6.5)
STREET = (-30.0, -2.4, -17.0, 2.4)
HOUSES = [(-29.5, 3.4, -23.5, 9.5), (-22.5, 3.4, -18.0, 8.5), (-29.5, -9.5, -23.5, -3.4), (-22.5, -8.5, -18.0, -3.4)]
MAUS = (-8.0, 19.0, 5.5)
MOSAICS = [(-12.0, -1.3, -4.5, 1.3), (-3.0, -1.3, 4.0, 1.3), (5.5, -1.3, 12.0, 1.3), (-14.0, -8.6, -9.0, -6.3), (2.0, 6.3, 8.0, 8.6),
           (-29.0, 3.9, -26.9, 6.2), (-29.0, -8.9, -26.9, -6.6)]


def in_rect(u, v, r, m=0.0):
    return r[0] - m < u < r[2] + m and r[1] - m < v < r[3] + m


def ruins_near(u, v, m):
    if in_rect(u, v, BAS, m) or math.hypot(u - APSE[0], v - APSE[1]) < APSE[2] + m or in_rect(u, v, STREET, m):
        return True
    if any(in_rect(u, v, h, m) for h in HOUSES):
        return True
    return math.hypot(u - MAUS[0], v - MAUS[1]) < MAUS[2] + 7.0 + m


class Shore:
    """The sand and shingle beach under the low cliff, and the sea floor."""
    order = 0

    def __init__(self, land):
        self.i_beach = land.mat(material('tpBeach', '#d6c7a0', 0.9, vary='#c4b38b', vary_scale=60.0, bump=0.5, bump_scale=900.0))
        self.i_bed = land.mat(material('tpBed', '#cfd6c2', 0.9, vary='#bcc6b0', vary_scale=12.0))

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


def mosaic():
    mat = material('tpMosaic', '#d4c49c', 0.7)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    co = n.new('ShaderNodeTexCoord')
    chk = n.new('ShaderNodeTexChecker')
    chk.inputs['Scale'].default_value = 1.0 / (1.6 * S)
    chk.inputs['Color1'].default_value = lin('#a95a3c')
    chk.inputs['Color2'].default_value = lin('#d8caa4')
    l.new(co.outputs['Object'], chk.inputs['Vector'])
    l.new(chk.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


class Site:
    """The ruins' floors: the basilica's paving, the street's flags, the houses' beaten earth."""
    order = 1

    def __init__(self, land):
        self.paving = land.mat(material('tpPaving', '#cbbb98', 0.9, vary='#b9a985', vary_scale=1.0 / (1.2 * S), bump=0.4, bump_scale=1.0 / (0.4 * S)))
        self.earth = land.mat(material('tpEarth', '#b89c74', 0.95, vary='#a88d66', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.2 * S)))
        self.mosaic = land.mat(mosaic())

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        u, v = local(x, y)
        if any(in_rect(u, v, m) for m in MOSAICS):
            return self.mosaic
        if in_rect(u, v, BAS) or math.hypot(u - APSE[0], v - APSE[1]) < APSE[2] or in_rect(u, v, STREET):
            return self.paving
        if any(in_rect(u, v, h) for h in HOUSES) or math.hypot(u - MAUS[0], v - MAUS[1]) < MAUS[2]:
            return self.earth
        return None

    def clear(self, x, y, r):
        u, v = local(x, y)
        return not ruins_near(u, v, r / S + 2.0)

    def dress(self):
        pass


land = Land(base=base, grass=('#8e9a52', '#9aa35d'), earth='#8c8a50', cut='#7f7d48')
shore = land.add(Shore(land))
cl = cliff(land, CLIFF, height=0.1, seed=31, colours=('#cdb994', '#baa47f', '#d8c8a4', '#ab9670'), talus='#bfab88', fade=0.2, back=None)
site = land.add(Site(land))

# ------------------------------------------------------------------ the sea, as at Møns Klint: clear water over the pale floor, its cut matte
LEVEL = -0.006


def sea_water():
    mat = bpy.data.materials.new('tpSea')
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
    skin.inputs['Base Color'].default_value = lin('#3f9db5')
    skin.inputs['Roughness'].default_value = 0.15
    l.new(ripple.outputs['Normal'], skin.inputs['Normal'])
    mx = n.new('ShaderNodeMixShader')
    mx.inputs[0].default_value = 0.3
    l.new(surface.outputs[0], mx.inputs[1])
    l.new(skin.outputs[0], mx.inputs[2])
    shadow = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], shadow.inputs[0])
    l.new(mx.outputs[0], shadow.inputs[1])
    l.new(n.new('ShaderNodeBsdfTransparent').outputs[0], shadow.inputs[2])
    out = n['Material Output']
    l.new(shadow.outputs[0], out.inputs['Surface'])
    soak = np.array([1.5, 0.5, 0.35]) * 18.0
    tint = n.new('ShaderNodeVolumeAbsorption')
    tint.inputs['Density'].default_value = float(soak.max())
    tint.inputs['Color'].default_value = (*(1.0 - soak / soak.max()), 1.0)
    l.new(tint.outputs[0], out.inputs['Volume'])
    return mat


def water_cut():
    mat = material('tpSeaCut', '#2a6f86', 1.0)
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
    ramp.color_ramp.elements[0].color = lin('#1b4e66')
    ramp.color_ramp.elements[1].color = lin('#33859a')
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
wmesh = bpy.data.meshes.new('tpSea')
wmesh.from_pydata(wv, [], wf)
wmesh.materials.append(sea_water())
wmesh.materials.append(CUT)
wmesh.polygons.foreach_set('material_index', [0] * cut_from + [1] * (len(wf) - cut_from))
wmesh.polygons.foreach_set('use_smooth', [True] * cut_from + [False] * (len(wf) - cut_from))
bpy.context.collection.objects.link(bpy.data.objects.new('tpSea', wmesh))

# ------------------------------------------------------------------ materials
WALL = cavity(rubble('tpRubble', '#c9b48e', '#9c8a6a', 0.5, 0.3, S, vary='#b5a07a'), 0.02, 0.5)
STONE = cavity(material('tpStone', '#d3c3a0', 0.85, vary='#c2b08b', vary_scale=1.0 / (0.6 * S), bump=0.4, bump_scale=1.0 / (0.08 * S)), 0.02, 0.5)
MARBLE = cavity(material('tpMarble', '#e2d8c4', 0.6, vary='#d2c6ae', vary_scale=1.0 / (0.5 * S), bump=0.2, bump_scale=1.0 / (0.05 * S)), 0.02, 0.5)
SHADE = material('tpShade', '#3a3129', 0.95)


# ------------------------------------------------------------------ the ruins, in their own metres, set on the ground and turned
ZS = [land.z(*tile(u, v)) for u in np.linspace(BAS[0], APSE[0] + APSE[2], 8) for v in np.linspace(BAS[1], BAS[3], 6)]
ZC = land.z(OX, OY)
print('RUINS GROUND', round(ZC, 4), 'SPREAD UNDER THE BASILICA', round(max(ZS) - min(ZS), 4))


def gz(u, v):
    """The ground's rise or fall at (u, v) from the basilica's middle, in metres: every piece stands on its own ground."""
    return (land.z(*tile(u, v)) - ZC) / S
rng = random.Random(3529269)


def broken(K, u0, v0, u1, v1, th, hmin, hmax, seed, gaps=()):
    """A ruined wall from (u0, v0) to (u1, v1), its top broken to every height, gaps where doors were."""
    L = math.hypot(u1 - u0, v1 - v0)
    n = max(1, int(L / 1.3))
    for i in range(n):
        a, b = i / n, (i + 1) / n
        if any(g0 < (a + b) / 2 * L < g1 for g0, g1 in gaps):
            continue
        h = hmin + (hmax - hmin) * min(1.0, max(0.0, 0.5 + 0.9 * nz(seed + (a + b) * L * 0.08, seed * 0.3, 7.7) + rng.uniform(-0.15, 0.15)))
        x0, y0 = u0 + (u1 - u0) * a, v0 + (v1 - v0) * a
        x1, y1 = u0 + (u1 - u0) * b, v0 + (v1 - v0) * b
        dz = min(gz(x0, y0), gz(x1, y1), gz((x0 + x1) / 2, (y0 + y1) / 2))
        if abs(u1 - u0) >= abs(v1 - v0):
            K.box('wall', x0, y0 - th / 2, x1 + 0.02, y1 + th / 2, dz - 1.4, dz + h)
        else:
            K.box('wall', x0 - th / 2, y0, x1 + th / 2, y1 + 0.02, dz - 1.4, dz + h)


def stump(name, u, v, h, r=0.34):
    """A column broken off at h metres on its square base; whole columns keep their capitals."""
    dz = gz(u, v)
    p = PW.p(u, v, dz)
    KW_local.box('stone', u - r * 1.35, v - r * 1.35, u + r * 1.35, v + r * 1.35, dz - 0.9, dz + 0.35)
    if h > 3.5:
        column(name, MARBLE, p.x, p.y, p.z + 0.35 * S, h * S, r * S, cap_mat=STONE, segs=14)
    elif h > 0.0:
        cylinder(name, MARBLE, r * S, h * S, (p.x, p.y, p.z + 0.35 * S), segs=14, r2=r * 0.95 * S)


before = set(bpy.data.objects)
KW_local = Kit(PW)
K = KW_local
# the Great Basilica: its outer walls, the doors at the west, the apse, the seven aisles' columns, the nave's mosaics
broken(K, BAS[0], BAS[1], BAS[2], BAS[1], 0.9, 0.8, 3.5, 1.0)
broken(K, BAS[0], BAS[3], BAS[2], BAS[3], 0.9, 0.8, 3.3, 2.0)
broken(K, BAS[0], BAS[1], BAS[0], BAS[3], 0.9, 0.6, 2.8, 3.0, gaps=((3.0, 5.0), (11.5, 14.5), (21.0, 23.0)))
broken(K, BAS[2], BAS[1], BAS[2], -6.5, 0.9, 1.2, 3.5, 4.0)
broken(K, BAS[2], 6.5, BAS[2], BAS[3], 0.9, 1.2, 3.5, 5.0)
for k in range(9):                                # the apse's curve
    a0, a1 = math.radians(-90.0 + 20.0 * k), math.radians(-90.0 + 20.0 * (k + 1))
    am = (a0 + a1) / 2
    cu, cv = APSE[0] + APSE[2] * math.cos(am), APSE[1] + APSE[2] * math.sin(am)
    K.turned_box('wall', cu, cv, 0.9, 2.0 * APSE[2] * math.sin(math.radians(10.0)) + 0.1, gz(cu, cv) - 1.4, gz(cu, cv) + rng.uniform(1.2, 3.2), am)
for v in (-9.3, -5.6, -1.9, 1.9, 5.6, 9.3):
    last = None
    for i, u in enumerate(np.arange(-14.0, 14.5, 3.5)):
        roll = rng.random()
        if roll < 0.12:
            last = None
            continue
        whole = roll > 0.62                       # a third of them still standing whole
        stump(f'tpCol{v}_{i}', float(u), v, 4.5 if whole else rng.uniform(0.3, 1.7))
        if whole and last is not None and abs(gz(last, v) - gz(float(u), v)) < 0.15:
            zt = max(gz(last, v), gz(float(u), v)) + 0.35 + 4.5
            K.box('stone', last - 0.5, v - 0.42, float(u) + 0.5, v + 0.42, zt, zt + 0.6)   # a lintel still across two of them
        last = float(u) if whole else None

# the decumanus: its flags, a row of columns, the houses' foundations either side
for i, u in enumerate(np.arange(-29.0, -18.0, 3.2)):
    for sv in (-1.0, 1.0):
        roll = rng.random()
        if roll < 0.25:
            continue
        stump(f'tpStreetCol{i}{int(sv)}', float(u), sv * 3.1, rng.uniform(3.8, 4.4) if roll > 0.8 else rng.uniform(0.4, 1.4), r=0.28)
for j, (u0, v0, u1, v1) in enumerate(HOUSES):
    broken(K, u0, v0, u1, v0, 0.6, 0.3, 1.5, 10.0 + j)
    broken(K, u0, v1, u1, v1, 0.6, 0.3, 1.4, 11.0 + j)
    broken(K, u0, v0, u0, v1, 0.6, 0.3, 1.3, 12.0 + j)
    broken(K, u1, v0, u1, v1, 0.6, 0.3, 1.5, 13.0 + j, gaps=((1.0, 2.6),))
    um = (u0 + u1) / 2
    broken(K, um, v0, um, v1, 0.5, 0.2, 1.1, 14.0 + j, gaps=((1.5, 2.7),))
    vm = (v0 + v1) / 2
    broken(K, u0, vm, um, vm, 0.5, 0.2, 1.0, 15.0 + j)

# the round mausoleum of the western necropolis, and the sarcophagi round it
mu, mv, mr = MAUS
for k in range(16):
    am = math.radians(22.5 * k + 11.25)
    if k == 12:
        continue                                  # its door, facing the basilica
    wu, wv = mu + mr * math.cos(am), mv + mr * math.sin(am)
    K.turned_box('wall', wu, wv, 1.3, 2.0 * mr * math.sin(math.radians(11.25)) + 0.1, gz(wu, wv) - 1.4, gz(wu, wv) + rng.uniform(1.6, 3.4), am)
for k in range(28):
    a = rng.uniform(0.0, 2.0 * math.pi)
    d = rng.uniform(mr + 1.8, mr + 6.5)
    su, sv = mu + d * math.cos(a), mv + d * math.sin(a)
    if in_rect(su, sv, BAS, 2.0) or any(in_rect(su, sv, h, 1.5) for h in HOUSES):
        continue
    turn = rng.choice((0.0, math.pi / 2)) + rng.uniform(-0.25, 0.25)
    dz = gz(su, sv)
    K.turned_box('stone', su, sv, 2.3, 0.9, dz - 0.5, dz + 0.85, turn)
    if rng.random() < 0.6:                        # its lid, on it or slid off askew
        off = 0.0 if rng.random() < 0.6 else 0.6
        K.turned_box('stone', su + off * math.cos(turn + 0.7), sv + off * math.sin(turn + 0.7), 2.4, 1.0, dz + 0.85, dz + 1.15, turn + rng.uniform(-0.2, 0.2))
K.build({'wall': WALL, 'stone': STONE, 'dark': SHADE}, 'tpRuins')
MR = Matrix.Translation((OX, OY, ZC)) @ Matrix.Rotation(TH, 4, 'Z')
for ob in set(bpy.data.objects) - before:
    ob.matrix_world = MR @ ob.matrix_world
bpy.context.view_layer.update()

# ------------------------------------------------------------------ visitors, umbrella pines, dry grass
spots = []
for u, v in ((-8.0, 0.0), (3.0, -3.8), (10.5, 3.6), (-21.0, 0.8), (-27.0, -0.9), (-1.0, 15.5), (-14.0, 22.0)):
    x, y = tile(u, v)
    spots.append((x / S, y / S, land.z(x, y) / S))
KW.people(spots, PW.people_scale(1.5), seed=3529269)
KW.build({'dark': SHADE}, 'tpPeople')


def behind(x, y):
    k, d, _ = cl.frame(x, y)
    return d - cl.bk[k]


PINES = ('#3d5f2d', '#476b33', '#32522a')
def pine_mask(x, y):
    """The umbrella pines in a few big clumps, none standing alone in the open grass."""
    return min((nz(x * 2.6, y * 2.6, 6.1) - 0.1) * 7.0, (behind(x, y) - 0.12) / 0.25)


wood(land, pine_mask, kind='broadleaf', size=0.08, density=2.0, cap=110, seed=7, colours=PINES, gaps=0.1, edge=0.0)
grass_drifts(land, lambda x, y: (behind(x, y) - 0.04) / 0.25, size=0.024, cap=200, seed=11, colours=('#a39a55', '#b3a862', '#8e9150'))

render('tipasa')
