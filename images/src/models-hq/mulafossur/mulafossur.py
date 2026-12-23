# Múlafossur in the high-quality look (hq.py, parts.py), laid out in metres: the waterfall at Gásadalur,
# on Vágar, pouring from a notch in a low grassy cliff straight into the North Atlantic. The cliff is
# basalt, its lava flows stepped in ledges with grass on them and cut by columnar joints; its foot is
# white with surf. On the green clifftop behind the fall the stream winds down from the few houses of
# the village, tarred black or white or of stone, under turf roofs, with dry-stone walls and sheep; the
# cliff path runs along the top to the viewpoint where visitors stand. Basalt sea stacks with grassy
# tops stand off the headlands. Visitors at real size. The cliff is drawn about 13 m high, under half
# its height, so the fall and the houses are large; the mountains behind are left out.
# Run: blender -b --factory-startup -P mulafossur.py -- mulafossur-1024.png 1024 mulafossur.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import numpy as np

setup(base=False)
rng = random.Random(62107)
PL = Plan(0.043, origin=(0.0, 0.0))
S = PL.S

# ------------------------------------------------------------------ the plan
TOP = 13.0                                        # the cliff's height at its edge, by the fall


def edge_y(X):
    """Where the cliff's top edge runs: back into a cove where the fall is, out to headlands either side."""
    return -3.0 + 7.0 * math.exp(-(X / 9.0) ** 2) + 1.2 * math.sin(X / 5.0 + 0.5)


def spread(X):
    """How far the cliff face reaches out from its edge to its foot: sheer in the cove, stepped elsewhere."""
    return 2.0 + 4.5 * (1.0 - math.exp(-(X / 6.0) ** 2))


LIP = (0.0, edge_y(0.0))
STREAM = [(7.0, 36.0), (5.0, 24.0), (-1.5, 15.0), (1.5, 7.5), (0.0, LIP[1] + 0.6)]
PATH = [(-33.0, 14.0), (-24.0, 9.0), (-16.0, 3.0), (-13.0, -1.5)]
VIEW = (-12.5, -2.5)
STACKS = [(-22.0, -17.0, 3.4, 14.0), (19.0, -17.0, 3.8, 12.0), (13.0, -24.0, 2.2, 7.0)]


def to_line(X, Y, pts):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = min(1.0, max(0.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(X - ax - t * dx, Y - ay - t * dy))
    return best


def plateau(X, Y):
    inland = max(0.0, Y - edge_y(X))
    h = TOP + 0.06 * inland + 0.5 * math.sin(X / 6.1) * math.cos(Y / 7.3) + 0.25 * math.sin(X / 2.9 + Y / 3.7)
    h -= 0.6 * (1.0 - min(1.0, inland / 2.0)) ** 2           # the turf rounding over the edge
    d = to_line(X, Y, STREAM)
    h -= 0.9 * math.exp(-(d / 1.3) ** 2) * (1.0 + 0.8 * math.exp(-(inland / 4.0) ** 2))   # the stream's bed, deeper at the notch
    return h


def H(X, Y):
    e = edge_y(X) - Y                             # how far out from the cliff's edge
    if e <= 0.0:
        return plateau(X, Y)
    w = spread(X)
    if e >= w:
        return 0.0
    phase = 0.35 * math.sin(X / 6.0) + 0.2 * math.sin(X / 2.3 + 1.0)   # the flows' ledges wandering along the cliff
    drop = e / w + (steps(4.0 * e / w + phase) - steps(phase)) / 4.0
    return plateau(X, edge_y(X)) * (1.0 - drop) + 0.3 * math.sin(X / 1.7 + Y / 2.3) * 4.0 * (e / w) * (1.0 - e / w)


def steps(k):
    """How far a run of four lava flows departs from an even slope at k: a ledge, then a steep face."""
    f = k - math.floor(k)
    s = min(1.0, max(0.0, (f - 0.25) / 0.75))
    return math.floor(k) + s * s * (3.0 - 2.0 * s) - k


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


class Nodes:
    """Shorthand for building a material's nodes."""

    def __init__(self, mat):
        self.nt = mat.node_tree
        self.n, self.l = self.nt.nodes, self.nt.links
        self.bsdf = self.n['Principled BSDF']
        self.obj = self.n.new('ShaderNodeTexCoord').outputs['Object']

    def mapped(self, squash):
        mp = self.n.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = squash
        self.l.new(self.obj, mp.inputs['Vector'])
        return mp.outputs['Vector']

    def noise(self, metres, squash=(1.0, 1.0, 1.0), detail=4.0):
        tex = self.n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = 1.0 / (metres * S)
        tex.inputs['Detail'].default_value = detail
        self.l.new(self.mapped(squash), tex.inputs['Vector'])
        return tex.outputs['Fac']

    def joints(self, metres, width):
        """1 along vertical joints between columns `metres` across."""
        tex = self.n.new('ShaderNodeTexVoronoi')
        tex.feature = 'DISTANCE_TO_EDGE'
        tex.inputs['Scale'].default_value = 1.0 / (metres * S)
        self.l.new(self.mapped((1.0, 1.0, 0.0)), tex.inputs['Vector'])
        return self.span(tex.outputs['Distance'], width, 0.0)

    def span(self, value, a, b, lo=0.0, hi=1.0):
        mr = self.n.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = a, b
        mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = lo, hi
        self.l.new(value, mr.inputs['Value'])
        return mr.outputs['Result']

    def upward(self):
        sep = self.n.new('ShaderNodeSeparateXYZ')
        self.l.new(self.n.new('ShaderNodeNewGeometry').outputs['Normal'], sep.inputs['Vector'])
        return sep.outputs['Z']

    def attr(self, name):
        a = self.n.new('ShaderNodeAttribute')
        a.attribute_name = name
        return a.outputs['Fac']

    def times(self, a, b):
        m = self.n.new('ShaderNodeMath')
        m.operation = 'MULTIPLY'
        self.l.new(a, m.inputs[0])
        self.l.new(b, m.inputs[1])
        return m.outputs[0]

    def mix(self, fac, a, b):
        mx = self.n.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        self.l.new(fac, mx.inputs['Factor'])
        self.l.new(a, mx.inputs[6])
        mx.inputs[7].default_value = lin(b)
        return mx.outputs[2]

    def ramp(self, fac, stops):
        rp = self.n.new('ShaderNodeValToRGB')
        els = rp.color_ramp.elements
        els[0].position, els[0].color = stops[0][0], lin(stops[0][1])
        els[1].position, els[1].color = stops[-1][0], lin(stops[-1][1])
        for p, c in stops[1:-1]:
            els.new(p).color = lin(c)
        self.l.new(fac, rp.inputs['Fac'])
        return rp.outputs['Color']

    def bump(self, height, strength):
        b = self.n.new('ShaderNodeBump')
        b.inputs['Strength'].default_value = strength
        b.inputs['Distance'].default_value = 0.002
        self.l.new(height, b.inputs['Height'])
        self.l.new(b.outputs['Normal'], self.bsdf.inputs['Normal'])


def basalt(name):
    """Dark basalt in lava flows: each flow's rubbly top paler, cut by columnar joints, with moss on the
    ledges and grass where the rock lies flat."""
    mat = material(name, '#57514b', 0.9)
    k = Nodes(mat)
    flows = k.n.new('ShaderNodeTexWave')
    flows.wave_type, flows.bands_direction, flows.wave_profile = 'BANDS', 'Z', 'SAW'
    flows.inputs['Scale'].default_value = 2 * math.pi / (20 * TOP / 4.0 * S)   # a band to each flow
    flows.inputs['Distortion'].default_value = 0.6
    flows.inputs['Detail Scale'].default_value = 0.3
    k.l.new(k.obj, flows.inputs['Vector'])
    col = k.ramp(flows.outputs['Fac'], [(0.0, '#4a4540'), (0.6, '#5a534c'), (0.9, '#6d665d')])
    col = k.mix(k.times(k.joints(1.4, 0.06), k.span(k.upward(), 0.5, 0.2)), col, '#2f2b29')
    col = k.mix(k.span(k.noise(3.0), 0.55, 0.7, 0.0, 0.6), col, '#5f6646')
    col = k.mix(k.span(k.upward(), 0.55, 0.8), col, '#5c8a3c')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.5, detail=6.0), 0.5)
    return mat


def sea():
    mat = material('mfSea', '#2e6b8f', 0.12)
    k = Nodes(mat)
    col = k.ramp(k.noise(8.0), [(0.3, '#2a6386'), (0.7, '#33769a')])
    surf = k.times(k.attr('foam'), k.span(k.noise(1.2, detail=6.0), 0.3, 0.6, 0.4, 1.0))
    k.l.new(k.mix(k.span(surf, 0.25, 0.55), col, '#f2f6f8'), k.bsdf.inputs['Base Color'])
    swell = k.n.new('ShaderNodeTexWave')
    swell.inputs['Scale'].default_value = 1.0 / (2.5 * S)
    swell.inputs['Distortion'].default_value = 3.0
    k.l.new(k.mapped((1.0, 0.4, 1.0)), swell.inputs['Vector'])
    k.bump(swell.outputs['Fac'], 0.2)
    return mat


GRASS = material('mfGrass', '#5d8b3c', 0.9, vary='#6e9a47', vary_scale=30, bump=0.25, bump_scale=200)
MATS_GROUND = [sea(), GRASS, basalt('mfBasalt'), material('mfPath', '#8d806b', 0.95, vary='#9a8d76', vary_scale=40, bump=0.3),
               material('mfStream', '#6a8fa3', 0.15, vary='#86a8b9', vary_scale=60), material('mfSeaCut', '#2c6789', 0.12)]


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if z < 0.05 * S:
        return 0
    if to_line(X, Y, STREAM) < 0.7 and Y > LIP[1] - 0.3:
        return 4
    if to_line(X, Y, PATH) < 0.8 or math.hypot(X - VIEW[0], Y - VIEW[1]) < 2.2:
        return 3
    return 1 if nz > 0.78 else 2


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, MATS_GROUND, pick, rings=300, segs=900,
                   side=lambda z, x, y: 5 if z < 0.0 else 2)
NV = len(land.data.vertices)
co = np.empty(NV * 3)
land.data.vertices.foreach_get('co', co)
foam = np.zeros(NV)
PLUNGE = (0.0, LIP[1] - 4.2)
for i in range(NV):
    X, Y = plan_of(co[3 * i], co[3 * i + 1])
    if co[3 * i + 2] - G < 0.05 * S:
        e = edge_y(X) - Y - spread(X)
        f = math.exp(-(max(e, 0.0) / 1.8) ** 2) if e > -0.5 else 0.0
        f = max(f, math.exp(-(math.hypot(X - PLUNGE[0], Y - PLUNGE[1]) / 4.5) ** 2))
        for sx, sy, sr, _ in STACKS:
            f = max(f, math.exp(-(max(math.hypot(X - sx, Y - sy) - sr * 1.15, 0.0) / 1.4) ** 2))
        foam[i] = f
land.data.attributes.new('foam', 'FLOAT', 'POINT')
land.data.attributes['foam'].data.foreach_set('value', foam)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the fall
FALL = material('mfFall', '#f2f7fa', 0.35)
fk = Nodes(FALL)
fk.l.new(fk.mix(fk.span(fk.noise(0.7, (1.0, 1.0, 0.1), 5.0), 0.45, 0.7), fk.ramp(fk.noise(2.0), [(0.3, '#e9f1f6'), (0.7, '#f7fafc')]), '#b9cfdc'),
         fk.bsdf.inputs['Base Color'])
lip_z = plateau(*LIP) - 0.35
bm = bmesh.new()
rings = []
for i in range(17):
    t = i / 16
    tau = t * math.sqrt(2.0 * lip_z / 9.81)
    p = Vector((LIP[0], LIP[1] + 0.4 - 2.2 * tau, lip_z - 4.905 * tau * tau))
    tangent = Vector((0.0, -2.2, -9.81 * tau)).normalized()
    across = Vector((1.0, 0.0, 0.0))
    out = tangent.cross(across)
    w, th = 1.6 + 1.2 * t, 0.35 + 0.45 * t
    rings.append([bm.verts.new(PL.p(*(p + across * w * math.cos(2 * math.pi * j / 14) * (1.0 + 0.08 * math.sin(5 * j + 3 * i))
                                     + out * th * math.sin(2 * math.pi * j / 14)))) for j in range(14)])
for lo, hi in zip(rings, rings[1:]):
    for j in range(14):
        bm.faces.new((lo[j], lo[(j + 1) % 14], hi[(j + 1) % 14], hi[j]))
bm.faces.new(rings[0])
bm.faces.new(list(reversed(rings[-1])))
finish('mfFall', bm, FALL, smooth_all=True)
SPRAY = []
for _ in range(26):
    a, q = rng.uniform(0.0, 2 * math.pi), rng.uniform(0.0, 3.2)
    SPRAY.append((PL.p(PLUNGE[0] + q * math.cos(a), PLUNGE[1] + 0.6 * q * math.sin(a), rng.uniform(0.0, 0.9)), rng.uniform(0.5, 1.2) * S, 0.55))
blob_cloud('mfSpray', FALL, SPRAY, subdivisions=2)

# ------------------------------------------------------------------ sea stacks
stacks = bmesh.new()
for sx, sy, sr, sh in STACKS:
    ph = [rng.uniform(0.0, 2 * math.pi) for _ in range(3)]
    loops = []
    for z, r in [(-1.0 + (sh + 1.0) * j / 10, sr * (1.12 - 0.3 * j / 10) * (1.0 + 0.06 * math.sin(1.7 * j + ph[0]))) for j in range(11)] \
            + [(sh + 0.5, sr * 0.62), (sh + 0.8, sr * 0.3)]:
        loop = []
        for k in range(16):
            a = 2 * math.pi * k / 16
            q = r * (1.0 + 0.14 * math.sin(2 * a + ph[0]) + 0.08 * math.sin(3 * a + ph[1]) + 0.05 * math.sin(5 * a + ph[2] + z))
            loop.append(stacks.verts.new(PL.p(sx + q * math.cos(a), sy + q * math.sin(a), z)))
        loops.append(loop)
    for lo, hi in zip(loops, loops[1:]):
        for k in range(16):
            stacks.faces.new((lo[k], lo[(k + 1) % 16], hi[(k + 1) % 16], hi[k]))
    stacks.faces.new(list(reversed(loops[0])))
    stacks.faces.new(loops[-1])
finish('mfStacks', stacks, basalt('mfStackRock'))

# ------------------------------------------------------------------ the village
MATS = {
    'tar': material('mfTar', '#2b2a2c', 0.8),
    'white': material('mfWhite', '#ecebe5', 0.75),
    'stone': material('mfStone', '#7a756c', 0.9, vary='#8a857b', vary_scale=80, bump=0.5, bump_scale=300),
    'turf': material('mfTurf', '#689a43', 0.92, vary='#7aa84e', vary_scale=60, bump=0.6, bump_scale=250),
    'frame': material('mfFrame', '#f4f2ec', 0.5),
    'door': material('mfDoor', '#2f4a3c', 0.6),
    'glass': material('mfGlass', '#36404a', 0.15),
}


def frame(x, y, z, turn):
    return Matrix.Translation((*PL.xy(x, y), G + z * S)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Translation((0.0, 0.0, -G))


def build_at(m, make):
    before = set(bpy.data.objects)
    kit = Kit(Plan(S))
    make(kit)
    kit.build(MATS)
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = m @ ob.matrix_world


def cottage(length, depth, wall):
    """A Faroese house: on a stone footing, walls of tarred boards, whitewash or stone, small white-framed
    windows, and a thick turf roof edged with white barge boards."""
    hl, hd, eaves = length / 2, depth / 2, 2.6
    ridge = eaves + 0.42 * depth

    def make(kit):
        kit.box('stone', -hl - 0.1, -hd - 0.1, hl + 0.1, hd + 0.1, -0.3, 0.45)
        kit.box(wall, -hl, -hd, hl, hd, 0.45, eaves)
        kit.prism_x(wall, -hl, hl, [(-hd, eaves - 0.05), (hd, eaves - 0.05), (0.0, ridge - 0.1)])
        kit.prism_x('turf', -hl - 0.45, hl + 0.45, [(-hd - 0.45, eaves - 0.1), (0.0, ridge + 0.3), (hd + 0.45, eaves - 0.1), (hd + 0.45, eaves - 0.45),
                                                     (0.0, ridge - 0.05), (-hd - 0.45, eaves - 0.45)])
        for x0 in (-hl - 0.55, hl + 0.45):
            kit.prism_x('frame', x0, x0 + 0.1, [(-hd - 0.5, eaves - 0.3), (0.0, ridge + 0.1), (hd + 0.5, eaves - 0.3), (hd + 0.5, eaves - 0.5),
                                                (0.0, ridge - 0.12), (-hd - 0.5, eaves - 0.5)])
        n = max(2, int(length / 2.4))
        for sgn in (-1, 1):
            for k in range(n):
                x = -hl + length * (k + 0.5) / n
                if sgn < 0 and k == n // 2:
                    kit.opening('door', x, -hd, 0.45, 0.95, 1.95, 0.0, -1.0, 'rect', 0.25)
                    continue
                kit.window(x, sgn * hd, 1.15, 0.85, 1.0, 0.0, sgn, frame='frame', depth=0.2)
        kit.window(-hl, 0.0, eaves + 0.2, 0.7, 0.8, -1.0, 0.0, frame='frame', depth=0.2)
    return make


for x, y, turn, length, depth, wall in ((-9.0, 9.0, 0.15, 7.5, 4.6, 'tar'), (8.0, 11.0, -0.2, 8.0, 4.8, 'tar'), (-4.0, 21.0, 0.1, 7.0, 4.4, 'white'),
                                       (14.0, 23.0, 0.05, 6.5, 4.2, 'stone'), (-16.0, 17.0, -0.25, 6.0, 4.0, 'tar')):
    build_at(frame(x, y, min(H(x + dx, y + dy) for dx in (-4.0, 0.0, 4.0) for dy in (-2.5, 2.5)), turn), cottage(length, depth, wall))

walls = bmesh.new()
for line in ([(-22.0, 4.0), (-17.0, 12.0), (-19.0, 24.0), (-12.0, 29.0)], [(16.0, 6.0), (22.0, 13.0), (20.0, 24.0)], [(-6.0, 26.0), (8.0, 30.0), (14.0, 28.0)]):
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        n = int(math.hypot(bx - ax, by - ay) / 1.2)
        for k in range(n):
            px, py = ax + (bx - ax) * (k + 0.5) / n, ay + (by - ay) * (k + 0.5) / n
            z = H(px, py)
            PL.turned_box(walls, px, py, 1.25, 0.6, z - 0.3, z + rng.uniform(0.75, 0.95), math.atan2(by - ay, bx - ax) + rng.uniform(-0.08, 0.08))
finish('mfWalls', walls, MATS['stone'])

# ------------------------------------------------------------------ sheep, and visitors at the viewpoint and on the path
WOOL = material('mfWool', '#ece8df', 0.95)
FACE = material('mfFace', '#2d2a2a', 0.8)
fleece, faces = bmesh.new(), bmesh.new()
for x, y in ((-20.0, 18.0), (-18.0, 20.5), (17.0, 21.0), (19.5, 19.0), (-6.0, 32.0), (10.0, 27.0), (24.0, 8.0)):
    a, z = rng.uniform(0.0, 2 * math.pi), H(x, y)
    for bm_, (u, zz, rx, ry, rz) in ((fleece, (0.0, 0.55, 0.6, 0.35, 0.33)), (faces, (0.62, 0.68, 0.2, 0.13, 0.15))):
        m = Matrix.Translation(PL.p(x + u * math.cos(a), y + u * math.sin(a), z + zz)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((rx * S, ry * S, rz * S, 1.0))
        bmesh.ops.create_uvsphere(bm_, u_segments=12, v_segments=8, radius=1.0, matrix=m)
finish('mfSheep', fleece, WOOL, smooth_all=True)
finish('mfSheepFaces', faces, FACE, smooth_all=True)
K.people([(VIEW[0] + dx, VIEW[1] + dy, H(VIEW[0] + dx, VIEW[1] + dy)) for dx, dy in ((-0.8, 0.4), (0.4, -0.6), (1.3, 0.3), (-0.2, 1.4))]
         + [(x, y, H(x, y)) for x, y in ((-22.0, 7.8), (-17.5, 4.2))], PL.people_scale(1.0), seed=62107)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the fall turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('mulafossur')
