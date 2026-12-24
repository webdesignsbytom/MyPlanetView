# The Ennedi Massif in the high-quality look (hq.py, parts.py), laid out in metres: a close group of its
# sandstone rocks on the sand of the Sahara. In the middle an arch in the Aloba Arch's style, a fin of
# rock with a tall opening; beside it a tower, a smaller arch with a window, a hoodoo on its narrow
# waist and two slender pillars. The rock is laid in beds of differing hardness, the soft ones worn back
# between harder ledges, cut by vertical joints, pitted with wind-carved hollows and undercut at the
# foot, darkened with desert varnish. Round them banks of sand, fallen blocks, a few umbrella acacias,
# a string of camels with their herder and visitors under the arch, at real size. The arch is drawn
# about 30 m high, a quarter of the Aloba Arch's height, and the rocks nearer each other than they stand.
# Run: blender -b --factory-startup -P ennedi.py -- ennedi-1024.png 1024 ennedi.blend [samples]
import os, sys, random
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
rng = random.Random(1725)
PL = Plan(0.04, origin=(0.0, 5.0))
S = PL.S

# ------------------------------------------------------------------ the plan
# Arches: the fin's middle, its turn, its ends along its line, its top, its thickness at the foot, and
# its opening (half-width, height).
ARCHES = [(-6.0, 8.0, math.radians(6.0), -16.0, 11.5, 29.5, 8.0, 6.0, 22.0),
          (25.0, 16.0, math.radians(-8.0), -7.0, 7.0, 11.5, 4.5, 2.6, 6.5)]
TOWERS = [  # (x, y, rings of (height, radius) in metres)
    (12.5, 9.0, [(-2.5, 6.2), (0.5, 5.4), (2.2, 4.6), (4.0, 5.0), (12.0, 5.1), (19.0, 4.6), (22.5, 4.3), (24.5, 3.2), (25.2, 1.5)]),
    (21.0, -4.0, [(-2.5, 3.6), (0.5, 3.2), (2.5, 2.0), (5.5, 2.3), (7.5, 2.7), (8.6, 4.4), (10.4, 4.3), (11.2, 3.0)]),
    (-28.0, -2.0, [(-2.5, 3.8), (0.5, 3.1), (2.0, 2.3), (4.0, 2.6), (12.0, 2.4), (15.0, 2.9), (16.6, 2.0)]),
    (-20.0, -11.0, [(-2.5, 3.0), (0.5, 2.5), (1.8, 1.7), (3.5, 2.1), (7.5, 2.0), (9.0, 1.3)]),
    (13.0, -13.0, [(-2.5, 2.6), (0.5, 2.2), (1.8, 1.4), (3.2, 1.6), (4.2, 2.9), (5.6, 2.8), (6.2, 2.0)]),
]


def along(cx, cy, turn):
    c, s_ = math.cos(turn), math.sin(turn)
    return lambda u, v: (cx + c * u - s_ * v, cy + s_ * u + c * v)


def apron(X, Y):
    """The sand banked against the rocks: about 1.5 m at their feet, falling away over a few metres."""
    best = 1e9
    for cx, cy, turn, u0, u1, _, thick, _, _ in ARCHES:
        c, s_ = math.cos(turn), math.sin(turn)
        u, v = (X - cx) * c + (Y - cy) * s_, -(X - cx) * s_ + (Y - cy) * c
        best = min(best, math.hypot(u - min(u1, max(u0, u)), v) - thick / 2)
    for x, y, rings in TOWERS:
        best = min(best, math.hypot(X - x, Y - y) - rings[1][1])
    return 1.5 * math.exp(-max(best, 0.0) ** 2 / 16.0)


def H(X, Y):
    return apron(X, Y) + 0.45 * math.sin(X / 8.0 + 0.6) * math.cos(Y / 10.0) + 0.2 * math.sin(X / 3.7 + Y / 5.1)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def sand():
    mat = material('enSand', '#ddb27b', 0.95)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    obj = n.new('ShaderNodeTexCoord').outputs['Object']
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0, 0.35, 1.0)
    l.new(obj, mp.inputs['Vector'])
    wave = n.new('ShaderNodeTexWave')
    wave.inputs['Scale'].default_value = 1.0 / (0.8 * S)
    wave.inputs['Distortion'].default_value = 6.0
    l.new(mp.outputs['Vector'], wave.inputs['Vector'])
    patches = n.new('ShaderNodeTexNoise')
    patches.inputs['Scale'].default_value = 1.0 / (7.0 * S)
    l.new(obj, patches.inputs['Vector'])
    rp = n.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[0].color = 0.35, lin('#dab07a')
    rp.color_ramp.elements[1].position, rp.color_ramp.elements[1].color = 0.7, lin('#e8c895')
    l.new(patches.outputs['Fac'], rp.inputs['Fac'])
    l.new(rp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.3
    bump.inputs['Distance'].default_value = 0.002
    l.new(wave.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [sand()], lambda z, nz, x, y: 0, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the rocks
# Rough solids first (the fins with their openings cut by a boolean, the towers, fallen blocks), fused
# by a voxel remesh, then worn in Python: beds, joints, hollows, the undercut foot.


def mesh_object(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def evaluated(ob, name):
    """ob's mesh with its modifiers applied, as a new object; ob goes."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    me.name = name
    bpy.data.objects.remove(ob)
    out = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(out)
    return out


def vert(bm, xy, z):
    return bm.verts.new(PL.p(*xy, z))


fins, cutters = bmesh.new(), bmesh.new()
for cx, cy, turn, u0, u1, top, thick, a, h in ARCHES:
    f = along(cx, cy, turn)
    outline = [(u0, -2.5), (u1, -2.5), (u1 - 1.0, top * 0.72), (u1 - 4.0, top * 0.95), (0.3 * u1, top), (0.4 * u0, top + 0.4), (u0 + 4.0, top * 0.93),
               (u0 + 1.0, top * 0.7)]
    half = [thick / 2 * (1.0 - 0.35 * max(z, 0.0) / top) for _, z in outline]   # the fin thinning upwards
    add_prism(fins, [vert(fins, f(u, -w), z) for (u, z), w in zip(outline, half)], [vert(fins, f(u, w), z) for (u, z), w in zip(outline, half)])
    hole = [(a * math.cos(math.pi * k / 16), h * math.sin(math.pi * k / 16) ** 0.8) for k in range(17)] + [(-a, -4.0), (a, -4.0)]
    add_prism(cutters, [vert(cutters, f(u, -thick), z) for u, z in hole], [vert(cutters, f(u, thick), z) for u, z in hole])
bmesh.ops.triangulate(fins, faces=fins.faces)
fin_ob, cut_ob = mesh_object('enFins', fins), mesh_object('enCutters', cutters)
cut = fin_ob.modifiers.new('opening', 'BOOLEAN')
cut.operation, cut.solver, cut.object = 'DIFFERENCE', 'EXACT', cut_ob
fin_ob = evaluated(fin_ob, 'enFinsCut')
bpy.data.objects.remove(cut_ob)

rough = bmesh.new()
rough.from_mesh(fin_ob.data)
bpy.data.objects.remove(fin_ob)
for x, y, rings in TOWERS:
    ph = [rng.uniform(0.0, 2 * math.pi) for _ in range(3)]
    loops = []
    for z, r in rings:
        loop = []
        for k in range(32):
            t = 2 * math.pi * k / 32
            q = r * (1.0 + 0.12 * math.sin(2 * t + ph[0]) + 0.07 * math.sin(3 * t + ph[1]) + 0.04 * math.sin(5 * t + ph[2]))
            loop.append(rough.verts.new(PL.p(x + q * math.cos(t), y + q * math.sin(t), z)))
        loops.append(loop)
    for lo, hi in zip(loops, loops[1:]):
        for k in range(32):
            rough.faces.new((lo[k], lo[(k + 1) % 32], hi[(k + 1) % 32], hi[k]))
    rough.faces.new(list(reversed(loops[0])))
    rough.faces.new(loops[-1])
BLOCKS = [(-12.0, -3.0, 1.8), (-0.5, -2.5, 1.2), (6.5, 1.0, 2.2), (17.0, 3.0, 1.6), (-24.0, -7.0, 1.4), (30.0, 9.0, 1.5), (9.0, -8.0, 1.0),
          (-31.0, 6.0, 1.7), (18.0, 22.0, 1.4)]
for x, y, size in BLOCKS:
    bmesh.ops.create_cube(rough, size=1.0,
                                matrix=Matrix.Translation(PL.p(x, y, H(x, y) + 0.3 * size)) @ Matrix.Rotation(rng.uniform(0.0, 3.0), 4, 'Z')
                                @ Matrix.Rotation(rng.uniform(-0.3, 0.3), 4, 'X') @ Matrix.Diagonal((size * S * 1.3, size * S, size * S * 0.8, 1.0)))
rocks = mesh_object('enRocksRough', rough)
fuse = rocks.modifiers.new('fuse', 'REMESH')
fuse.mode, fuse.voxel_size = 'VOXEL', 0.24 * S
rocks = evaluated(rocks, 'enRocks')

BEDS = []                                         # (bottom, top, hardness, tone) up the rock, in metres
z = -3.0
while z < 32.0:
    t = rng.uniform(0.7, 2.6)
    BEDS.append((z, z + t, rng.random(), rng.random()))
    z += t


def bed_at(zm):
    for bed in BEDS:
        if zm < bed[1]:
            return bed
    return BEDS[-1]


me = rocks.data
NV = len(me.vertices)
co, nrm = np.empty(NV * 3), np.empty(NV * 3)
me.vertices.foreach_get('co', co)
me.vertex_normals.foreach_get('vector', nrm)
co, nrm = co.reshape(-1, 3), nrm.reshape(-1, 3)
cut_in, wear, tone, hollow = np.empty(NV), np.empty(NV), np.empty(NV), np.empty(NV)
for i in range(NV):
    X, Y = co[i, 0] / S + PL.ox, co[i, 1] / S + PL.oy
    zm = (co[i, 2] - G) / S
    b0, b1, hard, shade = bed_at(zm)
    recess = (1.0 - hard) * 0.55 * math.sin(math.pi * (zm - b0) / (b1 - b0)) ** 0.35
    dist = noise.voronoi(Vector((X / 5.0, Y / 5.0, 0.3)))[0]
    groove = 0.6 * max(0.0, 1.0 - (dist[1] - dist[0]) / 0.1) ** 2
    pit = noise.noise(Vector((X, Y, zm * 1.3)) / 2.6)
    cave = 1.0 * min(1.0, max(0.0, (pit - 0.22) / 0.3)) * min(1.0, max(0.0, (16.0 - zm) / 6.0))
    block = min(math.hypot(X - bx, Y - by) - 1.6 * bs for bx, by, bs in BLOCKS) > 0.0
    notch = 0.7 * math.exp(-((zm - H(X, Y) - 1.4) / 1.3) ** 2) if block else 0.0
    cut_in[i] = min(1.3, recess + groove + cave + notch)
    bite = 0.9 * max(0.0, noise.fractal(Vector((X / 3.0, Y / 3.0, 0.7)), 1.0, 2.0, 3)) * max(0.0, nrm[i, 2])   # the tops worn uneven
    wear[i] = 0.25 * noise.fractal(Vector((X, Y, zm * 1.6)) / 4.0, 1.0, 2.0, 3) - bite
    tone[i] = 0.55 * hard + 0.45 * shade
    hollow[i] = min(1.0, (cave + groove) / 0.9)
edges = np.empty(len(me.edges) * 2, dtype=np.int64)
me.edges.foreach_get('vertices', edges)
e0, e1 = edges[0::2], edges[1::2]
count = np.bincount(e0, minlength=NV) + np.bincount(e1, minlength=NV)
for _ in range(2):                                # smoothed over neighbours, so no one point juts or sinks alone
    near = np.bincount(e0, weights=cut_in[e1], minlength=NV) + np.bincount(e1, weights=cut_in[e0], minlength=NV)
    cut_in = 0.5 * cut_in + 0.5 * near / np.maximum(count, 1)
steep = 1.0 - np.abs(nrm[:, 2])
co += nrm * ((wear - cut_in * steep) * S)[:, None]
me.vertices.foreach_set('co', co.ravel())
for name, values in (('tone', tone), ('hollow', hollow * steep), ('flat', np.maximum(nrm[:, 2], 0.0))):
    me.attributes.new(name, 'FLOAT', 'POINT')
    me.attributes[name].data.foreach_set('value', values)
me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), dtype=bool))
me.update()


def rock():
    """Sandstone coloured bed by bed from the rock's own attributes, its hollows and joints darker, its
    ledges and tops dusted with sand, streaked with desert varnish."""
    mat = material('enRock', '#b9733f', 0.9)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']

    def attr(name):
        a = n.new('ShaderNodeAttribute')
        a.attribute_name = name
        return a.outputs['Fac']

    def ramp(fac, stops):
        rp = n.new('ShaderNodeValToRGB')
        els = rp.color_ramp.elements
        els[0].position, els[0].color = stops[0][0], lin(stops[0][1])
        els[1].position, els[1].color = stops[-1][0], lin(stops[-1][1])
        for p, c in stops[1:-1]:
            els.new(p).color = lin(c)
        l.new(fac, rp.inputs['Fac'])
        return rp.outputs['Color']

    def mix(fac, a, b):
        mx = n.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        l.new(fac, mx.inputs['Factor'])
        l.new(a, mx.inputs[6])
        mx.inputs[7].default_value = lin(b)
        return mx.outputs[2]

    obj = n.new('ShaderNodeTexCoord').outputs['Object']
    streak_map = n.new('ShaderNodeMapping')
    streak_map.inputs['Scale'].default_value = (1.0, 1.0, 0.12)
    l.new(obj, streak_map.inputs['Vector'])
    streaks = n.new('ShaderNodeTexNoise')
    streaks.inputs['Scale'].default_value = 1.0 / (2.5 * S)
    streaks.inputs['Detail'].default_value = 5.0
    l.new(streak_map.outputs['Vector'], streaks.inputs['Vector'])
    grain = n.new('ShaderNodeTexNoise')
    grain.inputs['Scale'].default_value = 1.0 / (0.35 * S)
    grain.inputs['Detail'].default_value = 6.0
    l.new(obj, grain.inputs['Vector'])
    col = ramp(attr('tone'), [(0.1, '#aa683b'), (0.5, '#b6733f'), (0.9, '#c2834b')])
    patina = n.new('ShaderNodeTexNoise')
    patina.inputs['Scale'].default_value = 1.0 / (4.0 * S)
    patina.inputs['Detail'].default_value = 6.0
    l.new(obj, patina.inputs['Vector'])
    col = mix(ramp(patina.outputs['Fac'], [(0.4, '#000000'), (0.62, '#7a7a7a')]), col, '#d09a62')
    col = mix(ramp(streaks.outputs['Fac'], [(0.52, '#000000'), (0.68, '#a0a0a0')]), col, '#674028')
    col = mix(attr('hollow'), col, '#5e3822')
    col = mix(ramp(attr('flat'), [(0.75, '#000000'), (0.95, '#bdbdbd')]), col, '#d4aa72')
    l.new(col, bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.35
    bump.inputs['Distance'].default_value = 0.002
    l.new(grain.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


me.materials.append(rock())

# ------------------------------------------------------------------ umbrella acacias
BARK = material('enBark', '#4e3d30', 0.85)
LEAF = material('enAcacia', '#7c8a47', 0.85, vary='#6c7a3d', vary_scale=14)


def limb(bm, pts, radii, sides=7):
    """A tapering limb through pts (metres), radii in metres, ending in a point."""
    ps = [PL.p(*q) for q in pts]
    rings, normal = [], None
    for i, p in enumerate(ps):
        t = (ps[min(i + 1, len(ps) - 1)] - ps[max(i - 1, 0)]).normalized()
        normal = t.orthogonal().normalized() if normal is None else (normal - t * normal.dot(t)).normalized()
        side = t.cross(normal)
        rings.append([bm.verts.new(p + (normal * math.cos(2 * math.pi * j / sides) + side * math.sin(2 * math.pi * j / sides)) * radii[i] * S)
                      for j in range(sides)])
    for lo, hi in zip(rings, rings[1:]):
        for j in range(sides):
            bm.faces.new((lo[j], lo[(j + 1) % sides], hi[(j + 1) % sides], hi[j]))
    tip = bm.verts.new(ps[-1] + (ps[-1] - ps[-2]).normalized() * radii[-1] * 1.5 * S)
    for j in range(sides):
        bm.faces.new((rings[-1][j], rings[-1][(j + 1) % sides], tip))


trunks, CROWNS = bmesh.new(), []
for x, y, size in ((-25.0, -12.0, 1.0), (22.0, -14.0, 1.1), (-15.0, -20.0, 0.85), (10.0, -24.0, 0.9), (31.0, 3.0, 0.8), (-31.0, 12.0, 0.9)):
    z, lean = H(x, y), rng.uniform(0.0, 2 * math.pi)
    fork = Vector((x + 0.5 * math.cos(lean), y + 0.5 * math.sin(lean), z + 2.0 * size))
    limb(trunks, [Vector((x, y, z - 0.3)), Vector((x + 0.2 * math.cos(lean), y + 0.2 * math.sin(lean), z + 1.0 * size)), fork], [0.24 * size, 0.2 * size, 0.16 * size])
    for k in range(4):
        a = lean + 2 * math.pi * (k + rng.uniform(-0.2, 0.2)) / 4
        reach = rng.uniform(1.8, 2.8) * size
        end = fork + Vector((reach * math.cos(a), reach * math.sin(a), rng.uniform(2.2, 3.0) * size))
        mid = (fork + end) / 2 + Vector((0.0, 0.0, -0.3 * size))
        limb(trunks, [fork, mid, end], [0.12 * size, 0.08 * size, 0.05 * size], 6)
        for j in range(3):
            q = end + Vector((rng.uniform(-1.2, 1.2) * size, rng.uniform(-1.2, 1.2) * size, rng.uniform(0.2, 0.6) * size))
            CROWNS.append((PL.p(*q), rng.uniform(1.2, 1.8) * size * S, 0.42))
bark = mesh_object('enTrunks', trunks).data
bark.materials.append(BARK)
for poly in bark.polygons:
    poly.use_smooth = True
blob_cloud('enCrowns', LEAF, CROWNS, subdivisions=2)

# ------------------------------------------------------------------ camels, their herder and visitors
CAMEL = material('enCamel', '#8e6038', 0.85, vary='#a2723f', vary_scale=20)


def ell(bm, x, y, z, rx, ry, rz, yaw):
    m = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Diagonal((rx * S, ry * S, rz * S, 1.0))
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1.0, matrix=m)


def camel(x, y, a, name):
    """A camel standing, turned to a: its body and hump, neck and head, long legs."""
    z = H(x, y)
    ca, sa = math.cos(a), math.sin(a)
    f = lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v)
    bm = bmesh.new()
    ell(bm, *f(0.0, 0.0), z + 1.95, 1.15, 0.45, 0.55, a)
    ell(bm, *f(-0.1, 0.0), z + 2.5, 0.55, 0.38, 0.45, a)
    ell(bm, *f(1.85, 0.0), z + 2.75, 0.36, 0.17, 0.2, a)
    finish(name, bm, CAMEL, smooth_all=True)
    tube(f'{name}Neck', CAMEL, [PL.p(*f(0.9, 0.0), z + 2.0), PL.p(*f(1.45, 0.0), z + 2.05), PL.p(*f(1.7, 0.0), z + 2.65)], 0.17 * S)
    for u in (-0.75, 0.75):
        for v in (-0.22, 0.22):
            tube(f'{name}Leg{int(u * 10)}{int(v * 10)}', CAMEL, [PL.p(*f(u, v), z + 1.75), PL.p(*f(u + 0.05, v), z - 0.1)], 0.09 * S)


for k, (x, y, a) in enumerate(((-7.0, -18.5, 0.15), (-2.5, -19.3, 0.1), (2.0, -19.7, 0.05))):
    camel(x, y, a, f'enCamel{k}')
K.people([(6.5, -19.5), (-7.0, -1.0), (-5.6, -1.6), (9.0, -3.5), (-3.0, 3.0)], PL.people_scale(1.0), seed=1725)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the group turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('ennedi')
