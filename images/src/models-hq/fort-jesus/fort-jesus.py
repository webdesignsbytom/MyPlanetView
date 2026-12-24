# Fort Jesus in the high-quality look (hq.py, parts.py), laid out in metres with the sea to the east: the
# Portuguese fort of 1593 at the harbour mouth of Mombasa, its square body with an angled arrowhead bastion
# at each corner and the seaward gun platform, the ramparts of ochre coral-rag stone weathered, patched with
# lime plaster and streaked dark, parapets cut with embrasures and iron cannons on wooden carriages at
# them; the gatehouse on the landward side with its arched gate; inside, the Omani House up on the
# north-west bastion, the long arcaded barracks, the Passage of the Arches in the seaward wall, the
# chapel's ruined walls, the cistern and the stair to the walks. Below the seaward walls the coral cliff,
# the reef flat under clear water, the reef edge and the deep harbour channel with dhows, one under its
# lateen sail; to the north the edge of the Old Town, its flat-roofed and thatched houses with carved
# doors; on the landward side the road, baobabs and palms in groups, and visitors.
# Run: blender -b --factory-startup -P fort-jesus.py -- fort-jesus-1024.png 1024 fort-jesus.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
rng = random.Random(1593)
PL = Plan(0.025, origin=(0.0, 0.0))
S = PL.S
R_EDGE = 1.495
BED = -3.0                                     # the harbour channel's floor
LH = 3.0                                       # the coral ridge's top
WH = LH + 11.0                                 # the ramparts' walk
HB, T = 22.0, 5.0                              # the body's half-width, the ramparts' thickness


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def nz(a, b, c):
    return noise.noise(Vector((a, b, c)))


def st(x, y):
    return x * 0.848 - y * 0.53, x * 0.53 + y * 0.848


def xy(s, d):
    return s * 0.848 + d * 0.53, -s * 0.53 + d * 0.848


FC = (-6.0, 4.0)                               # the fort's middle (s, d); its own frame: a to the east (the sea), b to the north (the town)


def fs(a, b):
    return FC[0] + 0.8 * a + 0.6 * b, FC[1] - 0.6 * a + 0.8 * b


def FA(a, b):
    return xy(*fs(a, b))


def fl(s, d):
    ds, dd = s - FC[0], d - FC[1]
    return 0.8 * ds - 0.6 * dd, 0.6 * ds + 0.8 * dd


def FN(da, db):
    return xy(0.8 * da + 0.6 * db, -0.6 * da + 0.8 * db)


def coast(b):
    return 37.5 + 2.0 * nz(b * 0.05, 0.3, 1.0) + 0.8 * nz(b * 0.2, 0.7, 1.4)


def reef_edge(b):
    return coast(b) + 6.5 + 2.0 * nz(b * 0.05, 1.1, 2.0)


# ------------------------------------------------------------------ materials
def water():
    """The harbour: clear, pale turquoise over the reef flat, deepening to a strong blue over the channel."""
    mat = material('fjWater', '#c6eef0', 0.08, bump=0.06, bump_scale=0.5 / S, transmission=1.0)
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
    vol.inputs['Color'].default_value = lin('#3fb8de')
    vol.inputs['Density'].default_value = 0.3 / S
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


def water_cut():
    """The sea in section at the tile's edge: matte, darkening with depth; no shadow cast."""
    mat = material('fjWaterCut', '#1a5f78', 0.7)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    n['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.1
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + BED * S
    span.inputs['From Max'].default_value = G
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#0f3a4c')
    ramp.color_ramp.elements[1].color = lin('#1c6a80')
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    through = n.new('ShaderNodeBsdfTransparent')
    top = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], top.inputs[0])
    l.new(n['Principled BSDF'].outputs[0], top.inputs[1])
    l.new(through.outputs[0], top.inputs[2])
    l.new(top.outputs[0], n['Material Output'].inputs['Surface'])
    return mat


def seabed():
    """Coral sand on the reef flat, greying down the reef edge into the channel."""
    mat = material('fjBed', '#e6d9b8', 0.9)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = n.new('ShaderNodeTexCoord').outputs['Object']
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord, sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + BED * S
    span.inputs['From Max'].default_value = G
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#b9c6b4')
    ramp.color_ramp.elements[1].color = lin('#e4d6b2')
    ramp.color_ramp.elements[1].position = 0.88
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    patch = n.new('ShaderNodeTexNoise')                                # coral and weed in soft patches on the flat
    patch.inputs['Scale'].default_value = 1.0 / (5.0 * S)
    patch.inputs['Detail'].default_value = 6.0
    l.new(coord, patch.inputs['Vector'])
    soft = n.new('ShaderNodeMapRange')
    soft.inputs['From Min'].default_value = 0.5
    soft.inputs['From Max'].default_value = 0.66
    l.new(patch.outputs['Fac'], soft.inputs['Value'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(soft.outputs['Result'], mix.inputs['Factor'])
    l.new(ramp.outputs['Color'], mix.inputs['A'])
    mix.inputs['B'].default_value = lin('#a39470')
    l.new(mix.outputs['Result'], n['Principled BSDF'].inputs['Base Color'])
    wave = n.new('ShaderNodeTexWave')
    wave.inputs['Scale'].default_value = 1.0 / (1.5 * S)
    wave.inputs['Distortion'].default_value = 4.0
    l.new(coord, wave.inputs['Vector'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.2
    l.new(wave.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


M['fjWater'] = water()
M['fjWaterCut'] = water_cut()
M['fjBed'] = seabed()
M['fjCoral'] = cavity(rubble('fjCoral', '#c99a5e', '#a87d4c', 0.5, 0.3, S, vary='#b88a52'), 0.04, 0.45)
M['fjCoral2'] = cavity(rubble('fjCoral2', '#bc8d55', '#9a7146', 0.45, 0.28, S, vary='#ad8050'), 0.04, 0.45)
M['fjWalk'] = material('fjWalk', '#c9ae86', 0.9, vary='#bba07a', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.2 * S))
M['fjPlaster'] = material('fjPlaster', '#cfae80', 0.9, vary='#c9a776', vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.15 * S))
M['fjStreak'] = material('fjStreak', '#765638', 0.9, vary='#684b30', vary_scale=1.0 / (0.5 * S))
M['fjWhite'] = material('fjWhite', '#f0ebe0', 0.85, vary='#e4ddcf', vary_scale=1.0 / (1.5 * S), bump=0.15, bump_scale=1.0 / (0.2 * S))
M['fjDark'] = material('fjDark', '#3a3029', 0.9)
M['fjDoor'] = material('fjDoor', '#5b3a22', 0.7, vary='#4c3019', vary_scale=1.0 / (0.3 * S), bump=0.4, bump_scale=1.0 / (0.05 * S))
M['fjGlass'] = material('fjGlass', '#3a3f43', 0.4)
M['fjIron'] = material('fjIron', '#2d2b29', 0.5, metallic=0.6)
M['fjWood'] = material('fjWood', '#6b4a2e', 0.8, vary='#5a3d25', vary_scale=1.0 / (0.4 * S))
M['fjGrass'] = material('fjGrass', '#7d9a46', 0.9, vary='#6c8a3c', vary_scale=1.0 / (3.0 * S), bump=0.5, bump_scale=1.0 / (0.12 * S))
M['fjEarth'] = material('fjEarth', '#b2804f', 0.95, vary='#a37347', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.2 * S))
M['fjRoad'] = material('fjRoad', '#6e6a64', 0.85, vary='#65615b', vary_scale=1.0 / (3.0 * S))
M['fjCourt'] = material('fjCourt', '#d0b991', 0.95, vary='#c3ab82', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.15 * S))
M['fjRock'] = cavity(material('fjRock', '#a08766', 0.95, vary='#8c7457', vary_scale=1.0 / (1.0 * S), bump=1.0, bump_scale=1.0 / (0.25 * S)), 0.08, 0.5)
M['fjShore'] = material('fjShore', '#cdb98f', 0.7, vary='#bfaa80', vary_scale=1.0 / (1.5 * S), coat=0.1)
M['fjCut'] = material('fjCut', '#93714c', 0.95, vary='#846445', vary_scale=1.0 / (2.0 * S))
M['fjCutWet'] = material('fjCutWet', '#7c6a52', 0.95)
M['fjHull'] = material('fjHull', '#7a5434', 0.7, vary='#6a4628', vary_scale=1.0 / (0.6 * S))
M['fjHullTop'] = material('fjHullTop', '#e8dcc2', 0.8)
M['fjSail'] = material('fjSail', '#efe6cf', 0.85, vary='#e3d8bd', vary_scale=1.0 / (2.0 * S), sss=0.05)
M['fjSpar'] = material('fjSpar', '#5b4330', 0.8)
M['fjBaobab'] = material('fjBaobab', '#9b8a78', 0.85, vary='#8a7a69', vary_scale=1.0 / (1.0 * S), bump=0.5, bump_scale=1.0 / (0.2 * S))
M['fjLeaf'] = material('fjLeaf', '#5f8a37', 0.85, vary='#527a30', vary_scale=1.0 / (1.0 * S), bump=0.3, bump_scale=1.0 / (0.3 * S))
M['fjFrond'] = material('fjFrond', '#4f8a32', 0.75, vary='#5f9a3a', vary_scale=1.0 / (1.0 * S))
M['fjMakuti'] = material('fjMakuti', '#9a8462', 0.95, vary='#8a7556', vary_scale=1.0 / (0.6 * S), bump=0.8, bump_scale=1.0 / (0.08 * S))
HOUSE_MATS = [material('fjHouseW', '#efe9dc', 0.85, vary='#e3dccd', vary_scale=1.0 / (1.5 * S)),
              material('fjHouseC', '#e8d9b8', 0.85, vary='#dccca9', vary_scale=1.0 / (1.5 * S)),
              material('fjHouseO', '#d8b27a', 0.85, vary='#cba46d', vary_scale=1.0 / (1.5 * S)),
              material('fjHouseB', '#cfdbd8', 0.85, vary='#c2cfcc', vary_scale=1.0 / (1.5 * S))]
for k, m in enumerate(HOUSE_MATS):
    M[f'fjHouse{k}'] = m


# ------------------------------------------------------------------ the ground: the coral ridge, its cliff to the reef flat, the reef edge, the channel
def land(s, d):
    r = math.hypot(s, d)
    return 0.5 + (LH - 0.5) * (1.0 - smooth((r - (PL.reach - 20.0)) / 14.0))


def H(s, d):
    a, b = fl(s, d)
    e = a - coast(b)
    if e <= 0.0:
        return 0.3 + (land(s, d) - 0.3) * smooth(-e / 2.5) + 0.2 * nz(s * 0.1, d * 0.1, 1.5) * smooth(-e / 6.0)
    reef = -0.7 + 0.25 * nz(s * 0.15, d * 0.15, 2.5)
    z = 0.3 + (reef - 0.3) * smooth(e / 2.0)
    return z + (BED - reef) * smooth((a - reef_edge(b)) / 5.0)


ROAD = [(-24.0, -47.0), (-8.0, -48.5), (10.0, -47.5), (24.0, -45.0), (32.0, -42.0)]


def seg_dist(u, v, p, q):
    au, av = q[0] - p[0], q[1] - p[1]
    t = max(0.0, min(1.0, ((u - p[0]) * au + (v - p[1]) * av) / (au * au + av * av)))
    return math.hypot(u - p[0] - t * au, v - p[1] - t * av)


def road_dist(a, b):
    return min(seg_dist(a, b, ROAD[i], ROAD[i + 1]) for i in range(len(ROAD) - 1))


def in_town(a, b):
    return b > 34.0 and a < coast(b) - 5.0


KINDS = ['grass', 'earth', 'road', 'court', 'rock', 'shore', 'bed', 'cut', 'cutWet']
MATS = [M['fjGrass'], M['fjEarth'], M['fjRoad'], M['fjCourt'], M['fjRock'], M['fjShore'], M['fjBed'], M['fjCut'], M['fjCutWet']]


def pick(z, nzv, x, y):
    s, d = st(x / S, y / S)
    a, b = fl(s, d)
    zm = z / S
    if zm < -0.05:
        return KINDS.index('bed')
    if a > coast(b) - 0.5:
        return KINDS.index('shore')
    if nzv < 0.8:
        return KINDS.index('rock')
    if abs(a) < HB + 1.0 and abs(b) < HB + 1.0 or in_town(a, b):
        return KINDS.index('court')
    if road_dist(a, b) < 3.2:
        return KINDS.index('road')
    if nz(s * 0.06, d * 0.06, 5.0) > 0.45:
        return KINDS.index('earth')
    return KINDS.index('grass')


ground_tile(lambda x, y: H(*st(x / S, y / S)) * S, MATS, pick, rings=300, segs=1000,
            side=lambda z, x, y: KINDS.index('cut' if z / S > -0.3 else 'cutWet'), side_rows=5)
K = Kit(PL)


def sea():
    """The water, level to the tile's edge where the sea meets it and there cut clean down to the floor; where the land
    meets the edge it stops just inside, hidden under the ground."""
    ns = 720
    rm = R_EDGE / S
    inner = (PLINTH_R - 0.012) / S - 1.0
    bm = bmesh.new()
    rr = (PLINTH_R - 0.012) / S
    out = [rm if H(rr * math.cos(2 * math.pi * k / ns), rr * math.sin(2 * math.pi * k / ns)) < 0.05 else inner for k in range(ns)]
    rings = [[bm.verts.new(PL.p(*xy(f * out[k] * math.cos(2 * math.pi * k / ns), f * out[k] * math.sin(2 * math.pi * k / ns)), 0.0)) for k in range(ns)]
             for f in (0.25, 0.5, 0.75, 1.0)]
    centre = bm.verts.new(PL.p(0.0, 0.0, 0.0))
    for k in range(ns):
        bm.faces.new((centre, rings[0][k], rings[0][(k + 1) % ns]))
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(ns):
            bm.faces.new((a[k], b[k], b[(k + 1) % ns], a[(k + 1) % ns]))
    edge = rings[-1]
    foot = [bm.verts.new(PL.p(*xy(out[k] * math.cos(2 * math.pi * k / ns), out[k] * math.sin(2 * math.pi * k / ns)), BED - 0.1)) for k in range(ns)]
    for k in range(ns):
        bm.faces.new((edge[k], foot[k], foot[(k + 1) % ns], edge[(k + 1) % ns])).material_index = 1
    bm.faces.new(list(reversed(foot))).material_index = 1
    multi('harbour', bm, [M['fjWater'], M['fjWaterCut']], smooth=False)


sea()


def place(role, bm, matrix):
    """Adds a piece built in its own metres to a role's mesh, placed by matrix."""
    bmesh.ops.transform(bm, matrix=matrix, verts=bm.verts)
    me = bpy.data.meshes.new('tmp')
    bm.to_mesh(me)
    bm.free()
    K.bm(role).from_mesh(me)
    bpy.data.meshes.remove(me)


def at(a, b, z, yaw):
    """A matrix standing a piece built in metres at (a, b) in the fort's frame, z up, turned so its +x runs along yaw (radians, in the fort's frame)."""
    x, y = FA(a, b)
    ex, ey = FN(math.cos(yaw), math.sin(yaw))
    return Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(math.atan2(ey, ex), 4, 'Z') @ Matrix.Scale(S, 4)


def fsolid(role, pts, z0, z1):
    K.solid(role, [FA(a, b) for a, b in pts], z0, z1)


# ------------------------------------------------------------------ the ramparts: the body's four curtains, the four bastions, the seaward platform
def rot(p, q):
    a, b = p
    for _ in range(q):
        a, b = -b, a
    return a, b


BASTION = [(HB, HB - 10.0), (HB + 5.0, HB - 10.0), (HB + 13.0, HB + 13.0), (HB - 10.0, HB + 5.0), (HB - 10.0, HB)]
FILL = [(HB - T, HB - 10.0), (HB + 5.0, HB - 10.0), (HB + 13.0, HB + 13.0), (HB - 10.0, HB + 5.0), (HB - 10.0, HB - T), (HB - T, HB - T)]
OUTER = []
for q in range(4):
    OUTER += [rot(p, q) for p in BASTION]
    if q == 3:
        OUTER += [(HB, -7.0), (HB + 8.0, -7.0), (HB + 8.0, 7.0), (HB, 7.0)]
BASE = -0.6
for q in range(4):
    fsolid('coral', [rot(p, q) for p in FILL], BASE, WH)
    fsolid('walk', [rot(p, q) for p in FILL], WH, WH + 0.05)
    cur = [rot(p, q) for p in ((HB - T, -(HB - 10.0)), (HB, -(HB - 10.0)), (HB, HB - 10.0), (HB - T, HB - 10.0))]
    fsolid('coral', cur, BASE, WH)
    fsolid('walk', cur, WH, WH + 0.03)
fsolid('coral', [(HB - T, -7.0), (HB + 8.0, -7.0), (HB + 8.0, 7.0), (HB - T, 7.0)], BASE, WH - 0.01)
fsolid('walk', [(HB - T, -7.0), (HB + 8.0, -7.0), (HB + 8.0, 7.0), (HB - T, 7.0)], WH - 0.01, WH + 0.015)
K.band('coral2', [FA(a, b) for a, b in OUTER], BASE, LH + 1.4, 0.7)                  # the battered foot
K.band('plaster', [FA(a, b) for a, b in OUTER], WH - 0.45, WH - 0.1, 0.25)           # the string course under the parapet

# the parapet along the outer edge, cut with embrasures; cannons at those on the bastions
CANNONS = []
n_out = len(OUTER)
for k in range(n_out):
    (a0, b0), (a1, b1) = OUTER[k], OUTER[(k + 1) % n_out]
    L = math.hypot(a1 - a0, b1 - b0)
    ua, ub = (a1 - a0) / L, (b1 - b0) / L
    na, nb = ub, -ua                                                   # outward
    gaps = (1 / 3, 2 / 3) if L > 14.0 else ((0.5,) if L > 7.0 else ())
    cuts = [0.0] + [x for t in gaps for x in (t - 0.55 / L, t + 0.55 / L)] + [1.0]
    for t0, t1 in zip(cuts[0::2], cuts[1::2]):
        pts = [(a0 + ua * L * t0, b0 + ub * L * t0), (a0 + ua * L * t1, b0 + ub * L * t1)]
        pts += [(pts[1][0] - na * 1.4, pts[1][1] - nb * 1.4), (pts[0][0] - na * 1.4, pts[0][1] - nb * 1.4)]
        lift = 0.04 * (k % 2)                                          # neighbours' tops at different heights, so no two faces lie on each other at a corner
        fsolid('coral', pts, WH - 0.05, WH + 1.7 + lift)
        fsolid('plaster', [(p[0] + na * 0.05, p[1] + nb * 0.05) for p in pts[:2]] + [(p[0] - na * 0.05, p[1] - nb * 0.05) for p in pts[2:]], WH + 1.7 + lift, WH + 1.85 + lift)
    if L > 14.0 and k % 5 in (1, 2) and k < 20:
        CANNONS += [(a0 + ua * L * t - na * 2.6, b0 + ub * L * t - nb * 2.6, math.atan2(nb, na)) for t in gaps]
    fx, fy = FN(na, nb)                                                # weathering on the faces turned to the camera
    if fx * 0.53 + fy * 0.848 < 0.2:
        for _ in range(int(L / 16.0) + 1):
            t = rng.uniform(0.1, 0.9)
            x, y = FA(a0 + ua * L * t, b0 + ub * L * t)
            if rng.random() < 0.5:                                    # a patch of old lime plaster
                zc, rx, rz = rng.uniform(LH + 3.0, WH - 2.0), rng.uniform(1.6, 3.2), rng.uniform(1.0, 2.0)
                K.relief('plaster', x, y, fx, fy, -0.1, 0.02,
                         [(rx * rng.uniform(0.8, 1.05) * math.cos(2 * math.pi * i / 14), zc + rz * rng.uniform(0.8, 1.05) * math.sin(2 * math.pi * i / 14)) for i in range(14)])
            else:                                                     # a dark streak down from the parapet
                w, h = rng.uniform(0.9, 1.9), rng.uniform(3.5, 7.0)
                K.relief('streak', x, y, fx, fy, -0.1, 0.03, [(-w / 2, WH - 0.5), (w / 2, WH - 0.5), (w * 0.2, WH - 0.5 - h), (-w * 0.25, WH - 0.5 - h * 0.85)])


def cannon(k, a, b, yaw):
    """An iron gun on its wooden carriage: two cheeks, an axle and four small wheels, the barrel run out."""
    wood, iron = bmesh.new(), bmesh.new()
    for side in (-0.42, 0.42):
        add_prism(wood, [wood.verts.new((u, side - 0.09, z)) for u, z in ((-1.1, 0.25), (0.6, 0.25), (0.6, 0.95), (-0.2, 0.95), (-1.1, 0.6))],
                  [wood.verts.new((u, side + 0.09, z)) for u, z in ((-1.1, 0.25), (0.6, 0.25), (0.6, 0.95), (-0.2, 0.95), (-1.1, 0.6))])
        for u in (-0.8, 0.35):
            bmesh.ops.create_cone(wood, cap_ends=True, segments=10, radius1=0.26, radius2=0.26, depth=0.14,
                                  matrix=Matrix.Translation((u, side * 1.25, 0.26)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    bmesh.ops.create_cone(iron, cap_ends=True, segments=12, radius1=0.24, radius2=0.15, depth=2.5,
                          matrix=Matrix.Translation((0.7, 0.0, 1.05)) @ Matrix.Rotation(math.pi / 2 - 0.06, 4, 'Y'))
    bmesh.ops.create_icosphere(iron, subdivisions=1, radius=0.22, matrix=Matrix.Translation((-0.6, 0.0, 1.0)))
    place('carriage', wood, at(a, b, WH + 0.05, yaw))
    place('iron', iron, at(a, b, WH + 0.05, yaw))


for k, (a, b, yaw) in enumerate(CANNONS):
    cannon(k, a, b, yaw)

# the gatehouse on the landward side, its arched gate
GB = 4.0
fsolid('coral', [(-HB - 4.0, GB - 5.0), (-HB + 1.0, GB - 5.0), (-HB + 1.0, GB + 5.0), (-HB - 4.0, GB + 5.0)], BASE, WH + 2.4)
K.merlons([FA(a, b) for a, b in ((-HB - 4.0, GB - 5.0), (-HB + 1.0, GB - 5.0), (-HB + 1.0, GB + 5.0), (-HB - 4.0, GB + 5.0))], WH + 2.4,
          closed=True, w=1.1, h=1.1, step=2.0, depth=0.9, role='coral')
K.portal(*FA(-HB - 4.0, GB), LH, 3.0, 4.2, *FN(-1.0, 0.0), orders=2, shape='round', frame='plaster', inner='coral2', door='door', step=0.4)
K.relief('plaster', *FA(-HB - 4.0, GB), *FN(-1.0, 0.0), -0.1, 0.3, [(-1.4, WH - 2.6), (1.4, WH - 2.6), (1.4, WH - 0.8), (-1.4, WH - 0.8)])   # the panel over it
fsolid('walk', [(-HB - 9.0, GB - 3.0), (-HB - 4.0, GB - 3.0), (-HB - 4.0, GB + 3.0), (-HB - 9.0, GB + 3.0)], LH - 0.4, LH + 0.15)

# ------------------------------------------------------------------ inside: the barracks' arcade, the Passage of the Arches, the Omani House, the chapel ruins, the cistern, the stair
fsolid('white', [(-10.0, 10.0), (12.0, 10.0), (12.0, HB - T), (-10.0, HB - T)], LH - 0.3, LH + 6.0)
fsolid('plaster', [(-10.3, 9.7), (12.3, 9.7), (12.3, HB - T), (-10.3, HB - T)], LH + 6.0, LH + 6.4)
K.row('dark', *FA(12.0, 9.95), *FA(-10.0, 9.95), 8, LH, 1.9, 3.3, shape='round', depth=0.4)
K.row('plaster', *FA(12.0, 9.98), *FA(-10.0, 9.98), 8, LH - 0.1, 2.4, 3.7, shape='round', depth=0.25)
K.row('dark', *FA(HB + 8.0, -6.0), *FA(HB + 8.0, 6.0), 4, LH, 2.0, 3.8, shape='round', depth=0.5)     # the Passage of the Arches, out to the sea
K.row('plaster', *FA(HB + 8.02, -6.0), *FA(HB + 8.02, 6.0), 4, LH - 0.1, 2.6, 4.3, shape='round', depth=0.3)
for k in range(6):
    a0 = HB + 8.0 + 1.0 * k
    fsolid('coral2', [(a0, -3.0), (a0 + 1.05, -3.0), (a0 + 1.05, 3.0), (a0, 3.0)], BASE, LH - 0.45 * (k + 1))
OH = [(-(HB - 2.0), HB - 3.0), (-(HB + 6.0), HB - 3.0), (-(HB + 6.0), HB + 4.0), (-(HB - 2.0), HB + 4.0)]   # the Omani House, up on the north-west bastion
fsolid('white', OH, WH, WH + 5.0)
fsolid('plaster', OH, WH + 5.0, WH + 5.15)
K.merlons([FA(a, b) for a, b in OH], WH + 5.15, closed=True, w=0.6, h=0.7, step=1.1, depth=0.4, role='white')
K.opening('door', *FA(-(HB - 2.0), HB + 0.5), WH, 1.2, 2.3, *FN(1.0, 0.0), 'round', 0.3)
for b in (HB - 1.5, HB + 2.5):
    K.window(*FA(-(HB - 2.0), b), WH + 2.8, 0.8, 1.2, *FN(1.0, 0.0), shape='rect', frame='plaster', glass='door', sill=True, bars=False)
for a in (-(HB + 4.0), -HB):
    K.window(*FA(a, HB - 3.0), WH + 2.8, 0.8, 1.2, *FN(0.0, -1.0), shape='rect', frame='plaster', glass='door', sill=True, bars=False)
    K.window(*FA(a, HB - 3.0), WH + 0.4, 0.8, 1.4, *FN(0.0, -1.0), shape='round', frame='plaster', glass='door', sill=True, bars=False)
for x0, x1, y0, y1 in ((-14.0, -2.0, -14.0, -13.2), (-14.0, -2.0, -6.8, -6.0), (-14.0, -13.2, -14.0, -6.0), (-2.8, -2.0, -14.0, -6.0)):   # the chapel's ruined walls
    n = max(1, int(max(x1 - x0, y1 - y0) / 1.4))
    for k in range(n):
        if rng.random() < 0.18:
            continue
        if x1 - x0 > y1 - y0:
            pts = [(x0 + (x1 - x0) * k / n, y0), (x0 + (x1 - x0) * (k + 1) / n, y0), (x0 + (x1 - x0) * (k + 1) / n, y1), (x0 + (x1 - x0) * k / n, y1)]
        else:
            pts = [(x0, y0 + (y1 - y0) * k / n), (x1, y0 + (y1 - y0) * k / n), (x1, y0 + (y1 - y0) * (k + 1) / n), (x0, y0 + (y1 - y0) * (k + 1) / n)]
        fsolid('coral2', pts, LH - 0.3, LH + rng.uniform(0.8, 3.4))
fsolid('plaster', [(4.0, -6.0), (12.0, -6.0), (12.0, 0.0), (4.0, 0.0)], LH - 0.3, LH + 1.3)            # the cistern
fsolid('dark', [(5.0, -5.0), (11.0, -5.0), (11.0, -1.0), (5.0, -1.0)], LH + 1.3, LH + 1.32)
fsolid('plaster', [(7.2, -3.8), (8.8, -3.8), (8.8, -2.2), (7.2, -2.2)], LH + 1.3, LH + 2.3)
for k in range(10):                                                    # the stair up the inside of the west curtain to the walk
    b0 = -14.0 + 1.1 * k
    fsolid('coral2', [(-HB + T, b0), (-HB + T + 2.2, b0), (-HB + T + 2.2, b0 + 1.15), (-HB + T, b0 + 1.15)], LH - 0.3, LH + (WH - LH) * (k + 1) / 10)


# ------------------------------------------------------------------ dhows on the harbour channel: one under its lateen sail, two at anchor
def dhow(k, a, b, yaw, L, sail):
    """A dhow: a wooden hull with a sweeping sheer, a raked stem and a square transom, a pale strake along its
    top, a raked mast, and the lateen sail set on its long yard, or the yard lowered with the sail furled."""
    hull, top, spar, cloth = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    B = L * 0.16
    rings = []
    for i in range(11):
        t = i / 10
        w = B * (0.72 if t == 0.0 else max(0.04, math.sin(math.pi * (0.12 + 0.88 * t)) ** 0.6 * (1.0 - 0.75 * t ** 3)))
        zt = 1.4 + 0.9 * (2 * t - 1) ** 2 + 0.5 * t ** 4
        x = L * (t - 0.5) + 1.6 * t ** 4
        xk = L * (t - 0.5) * 0.92
        rings.append([hull.verts.new(p) for p in ((x, w, zt), (xk, w * 0.92, 0.3), (xk, w * 0.5, -0.5), (xk, 0.0, -0.8), (xk, -w * 0.5, -0.5), (xk, -w * 0.92, 0.3), (x, -w, zt))])
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(6):
            hull.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))
        hull.faces.new((r0[6], r0[0], r1[0], r1[6]))
    hull.faces.new(list(reversed(rings[0])))
    hull.faces.new(rings[-1])
    for i in range(10):                                                # the pale strake under the gunwale
        t0, t1 = i / 10, (i + 1) / 10
        for side in (-1, 1):
            p0, p1 = rings[i][0 if side > 0 else 6].co, rings[i + 1][0 if side > 0 else 6].co
            q = [top.verts.new((p.x, p.y + side * 0.04, p.z + dz)) for p, dz in ((p0, -0.35), (p1, -0.35), (p1, 0.05), (p0, 0.05))]
            top.faces.new(q)
    mx = L * 0.1
    bmesh.ops.create_cone(spar, cap_ends=True, segments=8, radius1=0.16, radius2=0.08, depth=L * 0.75,
                          matrix=Matrix.Translation((mx + 0.6, 0.0, 1.4 + L * 0.37)) @ Matrix.Rotation(0.15, 4, 'Y'))
    if sail:
        y0, y1 = (mx + L * 0.55, 0.0, 2.6), (mx - L * 0.55, 0.0, 1.4 + L * 0.95)
        clew = (-L * 0.42, 0.0, 2.4)
        dv = Vector(y1) - Vector(y0)
        bmesh.ops.create_cone(spar, cap_ends=True, segments=8, radius1=0.12, radius2=0.08, depth=dv.length,
                              matrix=Matrix.Translation((Vector(y0) + Vector(y1)) / 2) @ dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4())
        belly = Vector(((y0[0] + y1[0] + clew[0]) / 3, L * 0.09, (y0[2] + y1[2] + clew[2]) / 3))
        vs = [cloth.verts.new(p) for p in (y0, y1, clew)]
        c = cloth.verts.new(belly)
        for i in range(3):
            cloth.faces.new((vs[i], vs[(i + 1) % 3], c))
    else:
        p0, p1 = Vector((mx + L * 0.45, 0.0, 2.2)), Vector((mx - L * 0.45, 0.0, 3.4))
        dv = p1 - p0
        bmesh.ops.create_cone(spar, cap_ends=True, segments=8, radius1=0.12, radius2=0.08, depth=dv.length,
                              matrix=Matrix.Translation((p0 + p1) / 2) @ dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4())
        bmesh.ops.create_cone(cloth, cap_ends=True, segments=10, radius1=0.38, radius2=0.2, depth=dv.length * 0.8,
                              matrix=Matrix.Translation((p0 + p1) / 2 + Vector((0.0, 0.0, -0.3))) @ dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4())
    m = at(a, b, -0.35, yaw)
    for role, bm in (('hull', hull), ('hullTop', top), ('spar', spar), ('sail', cloth)):
        place(role, bm, m)


dhow(0, 50.5, -16.0, math.pi / 2 + 0.25, 15.0, True)
dhow(1, 51.0, 9.0, -math.pi / 2 + 0.2, 13.0, False)
dhow(2, 52.5, -2.0, math.pi / 2 - 0.3, 11.0, False)


# ------------------------------------------------------------------ the Old Town's edge to the north: houses of coral plastered white, cream and ochre, flat roofs and thatch
HOUSES = 0
for row in range(7):
    for col in range(7):
        x0 = -10.0 + col * 10.5 + rng.uniform(-1.0, 1.0)
        y0 = -15.0 + row * 11.0 + rng.uniform(-1.0, 1.0)
        w, dd = rng.uniform(6.5, 9.0), rng.uniform(6.5, 9.0)
        cx, cy = x0 + w / 2, y0 + dd / 2
        corners = [(x0, y0), (x0 + w, y0), (x0 + w, y0 + dd), (x0, y0 + dd)]
        if any(math.hypot(px, py) > PL.reach - 3.0 for px, py in corners):
            continue
        if not all(in_town(*fl(*st(px, py))) for px, py in corners) or any(road_dist(*fl(*st(px, py))) < 4.0 for px, py in corners):
            continue
        zg = min(H(*st(px, py)) for px, py in corners)
        h = rng.choice((6.5, 7.0, 9.5, 10.0))
        role = f'house{rng.randrange(4)}'
        K.box(role, x0, y0, x0 + w, y0 + dd, zg - 0.4, zg + h)
        K.band('plaster', corners, zg + h - 0.3, zg + h, 0.15)
        for f in range(int(h // 3.2)):                                 # windows on the faces turned to the lanes
            for k in range(2):
                K.window(x0 + w * (0.28 + 0.44 * k), y0, zg + 0.9 + 3.1 * f, 0.8, 1.3, 0.0, -1.0, shape='rect', frame='plaster', glass='door', sill=True, bars=False)
            K.window(x0, y0 + dd * 0.5, zg + 0.9 + 3.1 * f, 0.8, 1.3, -1.0, 0.0, shape='rect', frame='plaster', glass='door', sill=True, bars=False)
        K.opening('door', x0 + w * 0.5, y0, zg, 1.2, 2.3, 0.0, -1.0, 'rect', 0.3)                       # the carved door in its frame
        K.relief('wood', x0 + w * 0.5, y0, 0.0, -1.0, -0.1, 0.2, [(-0.85, zg), (0.85, zg), (0.85, zg + 2.7), (-0.85, zg + 2.7)])
        if h > 9.0 and rng.random() < 0.6:                             # a wooden balcony
            K.box('wood', x0 + w * 0.2, y0 - 1.0, x0 + w * 0.8, y0, zg + 3.6, zg + 3.8)
            K.box('wood', x0 + w * 0.2, y0 - 1.0, x0 + w * 0.8, y0 - 0.9, zg + 3.8, zg + 4.7)
        if rng.random() < 0.35:                                        # a makuti roof of palm thatch
            K.hip('makuti', x0, y0, x0 + w, y0 + dd, zg + h, min(w, dd) * 0.45, over=0.7)
        else:
            K.box('walk', x0 + 0.3, y0 + 0.3, x0 + w - 0.3, y0 + dd - 0.3, zg + h, zg + h + 0.05)
        HOUSES += 1


# ------------------------------------------------------------------ baobabs and palms in groups on the landward side and along the shore
def limb(name, mat, p0, p1, r0, r1):
    a, b = Vector(p0), Vector(p1)
    dv = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=r0 * S, radius2=r1 * S, depth=dv.length,
                          matrix=Matrix.Translation((a + b) / 2) @ dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4())
    finish(name, bm, mat)


def baobab(k, s, d, h):
    """A baobab: a vast swollen bottle of a trunk, stubby limbs spread at its top like roots, small leafy crowns on them."""
    x, y = xy(s, d)
    z = H(s, d)
    lathe(f'baobab{k}', M['fjBaobab'], [(p * S, q * S) for p, q in ((0.0, -0.5), (2.3, -0.5), (2.5, h * 0.2), (2.3, h * 0.5), (1.6, h * 0.8), (1.2, h), (0.0, h))],
          PL.p(x, y, z), segs=18)
    crowns = []
    for j in range(6):
        a = 2 * math.pi * j / 6 + rng.uniform(-0.3, 0.3)
        reach = rng.uniform(3.0, 4.5)
        tip = PL.p(x + reach * math.cos(a), y + reach * math.sin(a), z + h + rng.uniform(1.5, 3.0))
        limb(f'baobabLimb{k}{j}', M['fjBaobab'], PL.p(x, y, z + h - 0.6), tip, 0.7, 0.25)
        crowns.append((tip + Vector((0.0, 0.0, 0.6 * S)), rng.uniform(1.6, 2.2) * S, 0.6))
    blob_cloud(f'baobabCrown{k}', M['fjLeaf'], crowns, subdivisions=2)


for k, (a, b, h) in enumerate(((0.0, -39.0, 8.5), (-10.0, -37.5, 7.5), (8.0, -42.0, 9.0), (-40.0, 0.0, 8.0))):
    s, d = fs(a, b)
    baobab(k, s, d, h)
PALMS = [(25.0, -44.0), (29.0, -39.5), (21.0, -40.5), (32.0, -35.0), (33.0, 26.0), (30.0, 30.0), (34.5, 20.0), (-44.0, -12.0), (-46.0, -4.0), (-43.0, 6.0),
         (-26.0, -40.0), (-30.0, -36.0)]
for k, (a, b) in enumerate(PALMS):
    s, d = fs(a, b)
    if math.hypot(s, d) < PL.reach - 5.0:
        K.palm(*xy(s, d), rng.uniform(9.0, 13.0), z=H(s, d), name=f'palm{k}')


# ------------------------------------------------------------------ visitors in the courtyard, on the walks, at the gate; people in the town's lanes and on the road
SPOTS = [(a, b, LH) for a, b in ((-8.0, 3.0), (-4.0, 6.0), (0.0, 1.0), (3.0, 5.0), (-10.0, -2.0), (14.0, 4.0), (8.0, 4.0), (-6.0, -10.0), (6.0, -9.0), (12.0, -12.0),
                                  (-2.0, -3.0), (15.0, -5.0))]
SPOTS += [(a, b, WH + 0.05) for a, b in ((-HB + 2.5, -6.0), (-HB + 2.5, 10.0), (HB - 2.5, -12.0), (-28.0, -26.0), (27.0, 25.0), (HB + 4.0, 2.0), (-25.0, 24.0))]
SPOTS += [(a, b, H(*fs(a, b))) for a, b in ((-HB - 7.0, 3.0), (-HB - 8.0, 6.0), (-HB - 10.0, 1.0), (-4.0, -47.5), (14.0, -46.5), (-18.0, -46.0), (10.0, 37.0), (22.0, 36.5),
                                               (HB + 11.0, 1.0), (HB + 12.5, -1.5), (5.0, -35.0))]
K.people([(*FA(a, b), z) for a, b, z in SPOTS], PL.people_scale(1.5), seed=1593)

K.build({'coral': M['fjCoral'], 'coral2': M['fjCoral2'], 'walk': M['fjWalk'], 'plaster': M['fjPlaster'], 'streak': M['fjStreak'], 'white': M['fjWhite'],
         'dark': M['fjDark'], 'door': M['fjDoor'], 'glass': M['fjGlass'], 'iron': M['fjIron'], 'carriage': M['fjWood'], 'wood': M['fjWood'],
         'hull': M['fjHull'], 'hullTop': M['fjHullTop'], 'spar': M['fjSpar'], 'sail': M['fjSail'], 'makuti': M['fjMakuti'],
         'palm': M['fjFrond'], 'shade': M['fjDark'], 'house0': HOUSE_MATS[0], 'house1': HOUSE_MATS[1], 'house2': HOUSE_MATS[2], 'house3': HOUSE_MATS[3]})
render('fort-jesus')
