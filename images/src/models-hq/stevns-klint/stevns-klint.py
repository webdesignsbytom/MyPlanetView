# Stevns Klint in the high-quality look (hq.py, parts.py, scenery.py): the chalk and limestone cliff of Stevns
# in Denmark, where the layer marking the end of the dinosaurs runs through the face, and on its brink
# Højerup old church, whose chancel fell to the beach in 1928. The cliff crosses the tile facing the viewer,
# pale chalk below and creamy limestone above, gullies and buttresses, fallen blocks at its foot; a narrow
# flint beach and the clear Baltic in front. On top, the little whitewashed church with its red tile roofs
# and crow-stepped gables, its tower to the west and its walled-up east end standing at the edge with a
# railed platform where the chancel was; the churchyard's white wall, gravestones, lime trees; a lane, beech
# woods and meadow behind. The church drawn in metres; the cliff's height cut down so the church reads.
# Run: blender -b --factory-startup -P stevns-klint.py -- stevns-klint-1024.png 1024 stevns-klint.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise, Matrix
from hq import TURF
from scenery import RIM_IN
import numpy as np

setup(base=False)
S = 0.03                                          # the church a fifth bigger than its preview, so it reads
PC = Plan(S)                                      # the church in its own metres (x east along its axis, y north), turned and set on the brink later
KC = Kit(PC)
PW = Plan(S)                                      # the churchyard round it, in the tile's metres
KW = Kit(PW)
TH = math.radians(-60.0)                          # the church's east end points to the front right, at the sea
AX, AY = math.cos(TH), math.sin(TH)

CLIFF = [(-1.42, -0.3), (-0.95, -0.52), (-0.4, -0.64), (0.15, -0.7), (0.65, -0.6), (1.05, -0.42), (1.42, -0.18)]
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
    shore = 0.1 + 0.03 * nz(x * 3.0, 0.7, 2.2)
    if s < shore:
        return 0.004 + 0.002 * nz(x * 20.0, y * 20.0, 3.3)
    return 0.004 - 0.016 * sst(shore, shore + 0.04, s) - 0.045 * sst(shore + 0.04, shore + 0.5, s)


class Shore:
    """The flint beach and the chalky sea floor."""
    order = 0

    def __init__(self, land):
        self.i_beach = land.mat(material('stFlint', '#9a988f', 0.9, vary='#b6b3a8', vary_scale=60.0, bump=0.6, bump_scale=900.0))
        self.i_bed = land.mat(material('stBed', '#d6dacb', 0.9, vary='#c6cbbb', vary_scale=12.0))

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


land = Land(base=base, grass=('#6f9a43', '#79a34a'), earth='#5d8a3a', cut='#55803a')
shore = land.add(Shore(land))
cl = cliff(land, CLIFF, height=0.4, seed=23, colours=('#f1efe8', '#e6e1d1', '#dcd5c0', '#eceadf'), talus='#e0dcd0', fade=0.18, back=None)


def behind(x, y):
    """How far behind the brink a point lies (tile units; below 0 over the edge)."""
    k, d, _ = cl.frame(x, y)
    return d - cl.bk[k]


# ------------------------------------------------------------------ the church's place: slid toward the sea until its platform's rail is at the brink
EAST, RAIL = 9.0, 12.6
Q = (0.12, -0.3)


def to_tile(u, v, ox, oy):
    return ox + (u * AX - v * AY) * S, oy + (u * AY + v * AX) * S


best = None
for i in range(160):
    t = -0.3 + 0.005 * i
    ox, oy = Q[0] + AX * t, Q[1] + AY * t
    if min(behind(*to_tile(RAIL, v, ox, oy)) for v in np.linspace(-6.0, 6.0, 13)) < 0.012:
        break
    best = (ox, oy)
OX, OY = best
print('CHURCH AT', round(OX, 3), round(OY, 3))


def tile(u, v):
    return to_tile(u, v, OX, OY)


def local(x, y):
    dx, dy = (x - OX) / S, (y - OY) / S
    return dx * AX + dy * AY, -dx * AY + dy * AX


FOOT = [(-16.8, -3.9, -9.0, 3.9), (-9.0, -4.8, 9.0, 4.8), (-6.0, -9.2, -1.5, -4.8)]   # tower, nave, porch
YU0, YV0, YV1 = -27.0, -16.0, 16.0                # the churchyard (open to the east, at the brink)
LANE = [(-3.75, -9.2), (-3.75, -19.0), (-14.0, -22.5), (-30.0, -23.5), (-52.0, -22.0)]
TREES = [(-23.0, -12.0), (-23.0, 12.0), (-14.0, 13.0)]


def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def lane_d(u, v):
    return min(seg_d(u, v, *a, *b) for a, b in zip(LANE, LANE[1:]))


def near_church(u, v, m):
    return any(x0 - m < u < x1 + m and y0 - m < v < y1 + m for x0, y0, x1, y1 in FOOT)


def in_yard(u, v, m=0.0):
    return YU0 - m < u < RAIL + 6.0 and YV0 - m < v < YV1 + m


def yard_out(x, y):
    """Metres outside the churchyard (below 0 inside)."""
    u, v = local(x, y)
    du, dv = max(YU0 - u, 0.0, u - RAIL - 6.0), max(YV0 - v, 0.0, v - YV1)
    return math.hypot(du, dv) if du or dv else -1.0


class Site:
    """The church's ground: gravel at its foot, the path to the porch, the lane, the platform at the brink."""
    order = 1

    def __init__(self, land):
        self.gravel = land.mat(material('stGravel', '#d2cab6', 0.95, vary='#c2b9a3', vary_scale=1.0 / (1.0 * S), bump=0.4, bump_scale=1.0 / (0.08 * S)))
        self.paving = land.mat(material('stPaving', '#bdb7aa', 0.9, vary='#aca598', vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.3 * S)))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        u, v = local(x, y)
        if EAST < u < RAIL + 0.6 and -6.0 < v < 6.0 and behind(x, y) > 0.006:
            return self.paving
        if near_church(u, v, 1.1) or lane_d(u, v) < 1.3 + 0.12 * math.sin(0.5 * u + 0.8 * v):
            return self.gravel
        return None

    def clear(self, x, y, r):
        u, v = local(x, y)
        R = r / S
        if in_yard(u, v, R + 1.5):
            return any(math.hypot(u - tu, v - tv) < 2.5 for tu, tv in TREES)
        return lane_d(u, v) > R + 2.0

    def dress(self):
        pass


site = land.add(Site(land))


# ------------------------------------------------------------------ the sea: clear water over the chalky shallows, its cut matte
LEVEL = -0.006


def sea_water():
    mat = bpy.data.materials.new('stSea')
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
    skin.inputs['Base Color'].default_value = lin('#5aaeb0')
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
    mat = material('stSeaCut', '#2f7c86', 1.0)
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
wmesh = bpy.data.meshes.new('stSea')
wmesh.from_pydata(wv, [], wf)
wmesh.materials.append(sea_water())
wmesh.materials.append(CUT)
wmesh.polygons.foreach_set('material_index', [0] * cut_from + [1] * (len(wf) - cut_from))
wmesh.polygons.foreach_set('use_smooth', [True] * cut_from + [False] * (len(wf) - cut_from))
bpy.context.collection.objects.link(bpy.data.objects.new('stSea', wmesh))

# ------------------------------------------------------------------ materials
WASH = cavity(material('stWash', '#f2efe7', 0.9, vary='#e6e1d4', vary_scale=1.0 / (2.5 * S), bump=0.25, bump_scale=1.0 / (0.12 * S)), 0.02, 0.5)
TRIM = cavity(material('stTrim', '#e4ddcc', 0.85, vary='#d8d0bd', vary_scale=1.0 / (1.0 * S)), 0.02, 0.5)
STONE = cavity(material('stPlinth', '#a8a296', 0.9, vary='#968f82', vary_scale=1.0 / (0.8 * S), bump=0.4, bump_scale=1.0 / (0.1 * S)), 0.02, 0.5)
TILE = material('stTile', '#a8492f', 0.75, vary='#923f2a', vary_scale=1.0 / (2.5 * S), bump=0.3, bump_scale=1.0 / (0.12 * S))
SHADE = material('stShade', '#2c2a28', 0.95)
GLASS = material('stGlass', '#3a3e44', 0.3)
DOOR = material('stDoor', '#4f3a2a', 0.7, vary='#43311f', vary_scale=1.0 / (0.3 * S))
GRAVE = material('stGrave', '#8e8b84', 0.8, vary='#7c7972', vary_scale=1.0 / (0.5 * S))
GRANITE = material('stGranite', '#4d4b48', 0.45)
RAILM = material('stRail', '#3b3e41', 0.5, metallic=0.4)

# ------------------------------------------------------------------ Højerup old church, in its own metres about the nave's middle
ZS = [land.z(*tile(u, v)) for x0, y0, x1, y1 in FOOT for u in np.linspace(x0, x1, 8) for v in np.linspace(y0, y1, 6)]
ZC = 0.5 * (min(ZS) + max(ZS))           # the walls run 1.6 m below, so neither end floats
print('CHURCH GROUND', round(ZC, 4), 'SPREAD', round(max(ZS) - ZC, 4))


def walls(x0, y0, x1, y1, h):
    KC.box('wall', x0, y0, x1, y1, -1.6, h)
    KC.plinth('stone', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], h=0.7, out=0.2)


# the nave, its roof, its crow-stepped east gable over the walled-up chancel arch
walls(-9.0, -4.8, 9.0, 4.8, 6.4)
KC.prism_x('roof', -9.0, 8.55, coursed_profile(-5.5, 5.5, 6.2, 0.0, 12.0, 7, lip=0.15))
KC.prism_x('wall', -9.3, -8.7, [(-4.8, 6.3), (4.8, 6.3), (0.0, 11.4)])
KC.box('wall', 8.55, -4.8, 9.0, 4.8, 6.0, 7.0)
KC.stepped_gable('wall', 9.0, -4.8, 9.0, 4.8, 7.0, 7.3, steps=5, d0=-0.45, d1=0.25, coping='stone')
KC.relief('stone', 9.0, 0.0, 1.0, 0.0, -0.1, 0.06, KC.arch_band(4.6, 5.4, 3.8, 4.8, 'round'))
KC.window(9.0, 0.0, 7.8, 0.7, 1.3, 1.0, 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
for x in (-7.6, 1.2, 4.6, 7.6):
    for s in (-1.0, 1.0):
        KC.window(x, s * 4.8, 3.2, 0.9, 2.0, 0.0, s, shape='round', frame='trim', glass='glass', sill=True, bars=False)

# the west tower: a saddle roof between crow-stepped gables to north and south, twin belfry openings
walls(-16.8, -3.9, -9.0, 3.9, 15.0)
KC.prism_y('roof', -3.45, 3.45, coursed_profile(-17.3, -8.5, 14.8, -12.9, 19.0, 6, lip=0.15))
for s in (-1.0, 1.0):
    KC.box('wall', -16.8, s * 3.9, -9.0, s * 3.45, 14.8, 15.5)
KC.stepped_gable('wall', -16.8, -3.9, -9.0, -3.9, 15.5, 5.3, steps=4, d0=-0.45, d1=0.25, coping='stone')
KC.stepped_gable('wall', -9.0, 3.9, -16.8, 3.9, 15.5, 5.3, steps=4, d0=-0.45, d1=0.25, coping='stone')
for nx, ny, cx, cy in ((0.0, -1.0, -12.9, -3.9), (0.0, 1.0, -12.9, 3.9), (-1.0, 0.0, -16.8, 0.0), (1.0, 0.0, -9.0, 0.0)):
    for d in (-0.75, 0.75):
        KC.opening('shade', cx - ny * d, cy + nx * d, 12.4, 0.8, 1.8, nx, ny, 'round', 0.3)
for z in (4.0, 8.2):
    KC.window(-12.9, -3.9, z, 0.45, 1.1, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=False, bars=False)
    KC.window(-16.8, 0.0, z, 0.45, 1.1, -1.0, 0.0, shape='round', frame='trim', glass='glass', sill=False, bars=False)

# the porch on the south side, its own little stepped gable and round-arched door
walls(-6.0, -9.2, -1.5, -4.8, 2.9)
KC.prism_y('roof', -8.75, -4.8, coursed_profile(-6.5, -1.0, 2.8, -3.75, 5.2, 4, lip=0.12))
KC.box('wall', -6.0, -9.2, -1.5, -8.75, 2.7, 3.4)
KC.stepped_gable('wall', -6.0, -9.2, -1.5, -9.2, 3.4, 3.2, steps=3, d0=-0.45, d1=0.25, coping='stone')
KC.opening('door', -3.75, -9.2, 0.0, 1.3, 2.3, 0.0, -1.0, 'round', 0.3)
KC.relief('trim', -3.75, -9.2, 0.0, -1.0, -0.1, 0.2, KC.arch_band(2.0, 2.75, 1.3, 2.3, 'round'))

before = set(bpy.data.objects)
KC.build({'wall': WASH, 'trim': TRIM, 'stone': STONE, 'roof': TILE, 'shade': SHADE, 'dark': SHADE, 'glass': GLASS, 'door': DOOR}, 'stChurch')
MC = Matrix.Translation((OX, OY, ZC)) @ Matrix.Rotation(TH, 4, 'Z')
for ob in set(bpy.data.objects) - before:
    ob.matrix_world = MC @ ob.matrix_world
bpy.context.view_layer.update()

# ------------------------------------------------------------------ the churchyard: its white wall, the gravestones, the rail at the brink


def at(u, v):
    """A churchyard spot in the tile's metres, standing on the ground."""
    x, y = tile(u, v)
    return x / S, y / S, land.z(x, y) / S


def wall_run(pts, step=2.0):
    for (ua, va), (ub, vb) in zip(pts, pts[1:]):
        n = max(1, int(round(math.hypot(ub - ua, vb - va) / step)))
        for i in range(n):
            u0, v0 = ua + (ub - ua) * i / n, va + (vb - va) * i / n
            u1, v1 = ua + (ub - ua) * (i + 1) / n, va + (vb - va) * (i + 1) / n
            if min(behind(*tile(u0, v0)), behind(*tile(u1, v1))) < 0.03:
                continue
            if YV0 - 0.1 < v0 < YV0 + 0.1 and -5.3 < (u0 + u1) / 2 < -2.2:
                continue                          # the gate
            x, y, z = at((u0 + u1) / 2, (v0 + v1) / 2)
            ln = math.hypot(u1 - u0, v1 - v0) + 0.04
            along = abs(u1 - u0) > abs(v1 - v0)
            a = TH if along else TH + math.pi / 2
            KW.turned_box('yardwall', x, y, ln, 0.6, z - 0.5, z + 1.1, a)
            KW.turned_box('cope', x, y, ln, 0.8, z + 1.1, z + 1.28, a)


wall_run([(RAIL + 6.0, YV0), (YU0, YV0), (YU0, YV1), (RAIL + 6.0, YV1)])
for gu in (-5.3, -2.2):                           # the gate's piers
    x, y, z = at(gu, YV0)
    KW.turned_box('yardwall', x, y, 0.8, 0.8, z - 0.5, z + 1.5, TH)
    KW.turned_box('cope', x, y, 1.0, 1.0, z + 1.5, z + 1.7, TH)

rng = random.Random(1614152)
graves = 0
for u in np.arange(-24.0, 8.0, 2.3):
    for v in list(np.arange(-14.4, -10.0, 1.5)) + list(np.arange(7.2, 14.6, 1.5)) + (list(np.arange(-8.4, 8.5, 1.5)) if u < -18.0 else []):
        uu, vv = u + rng.uniform(-0.2, 0.2), v + rng.uniform(-0.15, 0.15)
        if rng.random() < 0.3 or near_church(uu, vv, 1.6) or lane_d(uu, vv) < 2.0:
            continue
        if any(math.hypot(uu - tu, vv - tv) < 3.0 for tu, tv in TREES) or behind(*tile(uu, vv)) < 0.05:
            continue
        x, y, z = at(uu, vv)
        a = TH + rng.uniform(-0.05, 0.05)
        kind = rng.random()
        if kind < 0.2:                            # a white cross
            KW.turned_box('trim', x, y, 0.14, 0.14, z - 0.2, z + 1.15, a)
            KW.turned_box('trim', x, y, 0.14, 0.7, z + 0.7, z + 0.85, a)
        else:
            role = 'granite' if kind > 0.75 else 'grave'
            KW.turned_box(role, x, y, 0.18, rng.uniform(0.55, 0.8), z - 0.2, z + rng.uniform(0.6, 0.95), a)
        graves += 1
print('GRAVES', graves)

posts = []
for v in np.linspace(-5.6, 5.6, 9):
    x, y = tile(RAIL, v)
    posts.append((v, behind(x, y) > 0.008))
for v, ok in posts:
    if ok:
        x, y, z = at(RAIL, v)
        KW.turned_box('rail', x, y, 0.1, 0.1, z - 0.2, z + 1.05, TH)
for (va, oka), (vb, okb) in zip(posts, posts[1:]):
    if oka and okb:
        x, y, z = at(RAIL, (va + vb) / 2)
        for zr in (0.5, 0.98):
            KW.turned_box('rail', x, y, 0.06, vb - va + 0.06, z + zr, z + zr + 0.07, TH)

spots = [at(u, v) for u, v in ((11.0, -2.6), (11.4, 0.8), (10.6, 3.2), (-3.6, -12.2), (-12.0, -11.4), (-20.0, -22.6), (-7.0, -6.2))]
KW.people(spots, PW.people_scale(1.5), seed=1614152)
KW.build({'yardwall': WASH, 'cope': STONE, 'trim': TRIM, 'grave': GRAVE, 'granite': GRANITE, 'rail': RAILM, 'dark': SHADE}, 'stYard')

# ------------------------------------------------------------------ lime trees in the churchyard, beech woods and meadow behind
BEECH = ('#4f7f34', '#5d8c3b', '#43702c')
for tu, tv in TREES:
    wood(land, (*tile(tu, tv), 0.1), kind='broadleaf', size=0.07, density=1.0, cap=3, seed=int(40 + tu), colours=BEECH, gaps=0.0)
wood(land, lambda x, y: min((behind(x, y) - 0.14) / 0.3, (yard_out(x, y) - 3.0) / 12.0), kind='broadleaf', size=0.06, density=1.6,
     cap=380, seed=5, colours=BEECH, gaps=0.2)   # dense, so the trees stand in tight clumps
grass_drifts(land, lambda x, y: min((behind(x, y) - 0.06) / 0.3, (yard_out(x, y) - 1.0) / 8.0), size=0.022, cap=160, seed=9)

render('stevns-klint')
