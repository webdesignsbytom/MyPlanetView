# The Perito Moreno Glacier in the high-quality look (hq.py, parts.py), laid out in metres: a block of
# the glacier cut from its front, standing in Lago Argentino. Its front is a jagged wall of ice
# columns split by deep blue crevasses, white above and bluer down towards the water, and its top a
# chaos of seracs between crevasses, streaked with grey moraine; the cut through it shows the ice's
# body. Floating ice off the front, from brash to a tabular floe. On the near shore the visitors'
# boardwalks: an upper walk, stairs down, the lower walk along the shore and two balconies facing the
# ice, on posts among lenga trees, with visitors at real size. The ice front is drawn about 30 m high,
# under half its height, the lake far narrower than it is.
# Run: blender -b --factory-startup -P perito-moreno.py -- perito-moreno-1024.png 1024 perito-moreno.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise
import numpy as np

setup(base=False)
rng = random.Random(50493)
PL = Plan(0.034, origin=(0.0, 0.0))
S = PL.S

# ------------------------------------------------------------------ the plan
def front_line(X):
    """Where (y) the front row of seracs stands at X."""
    return 14.0 + 1.2 * math.sin(X / 13.0) + 0.6 * math.sin(X / 4.1 + 1.0)


def waterline(X):
    return -12.0 + 2.0 * math.sin(X / 9.0 + 1.0)


def ice(X, Y):
    """The glacier's body at (X, Y) behind its seracs, and how high it would stand with no crevasse: rising
    from the water behind the front's seracs to a rolling surface split by crevasses (more seracs stand
    on it)."""
    t = min(1.0, max(0.0, (Y - front_line(X) - 1.0) / 8.0))
    dist = noise.voronoi(Vector((X / 7.0, Y / 4.0, 0.0)))[0]
    crev = max(0.0, 1.0 - (dist[1] - dist[0]) / 0.3)
    top = (14.0 + 0.1 * (Y - front_line(X)) + 1.5 * noise.noise(Vector((X / 9.0, Y / 9.0, 0.5)))) * t * t * (3.0 - 2.0 * t)
    return top - 3.5 * crev ** 2 * t, top


def shore(X, Y):
    t = min(1.0, max(0.0, (waterline(X) - Y) / 12.0))
    return 3.5 * t * t * (3.0 - 2.0 * t) + 0.35 * math.sin(X / 4.3 + Y / 3.1) * min(1.0, t * 3.0)


def H(X, Y):
    if Y >= front_line(X) + 1.0:
        return ice(X, Y)[0]
    if Y >= waterline(X):
        return 0.0
    return shore(X, Y)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


class Nodes:
    """Shorthand for building a material's nodes."""

    def __init__(self, mat):
        self.nt = mat.node_tree
        self.n, self.l = self.nt.nodes, self.nt.links
        self.bsdf = self.n['Principled BSDF']
        self.obj = self.n.new('ShaderNodeTexCoord').outputs['Object']

    def noise(self, metres, squash=(1.0, 1.0, 1.0), detail=4.0):
        mp = self.n.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = squash
        self.l.new(self.obj, mp.inputs['Vector'])
        tex = self.n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = 1.0 / (metres * S)
        tex.inputs['Detail'].default_value = detail
        self.l.new(mp.outputs['Vector'], tex.inputs['Vector'])
        return tex.outputs['Fac']

    def span(self, value, a, b, lo=0.0, hi=1.0):
        mr = self.n.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = a, b
        mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = lo, hi
        self.l.new(value, mr.inputs['Value'])
        return mr.outputs['Result']

    def height(self, top, bottom):
        """0 at `top` metres above the ground's level, 1 at `bottom`."""
        sep = self.n.new('ShaderNodeSeparateXYZ')
        self.l.new(self.obj, sep.inputs['Vector'])
        return self.span(sep.outputs['Z'], G + top * S, G + bottom * S)

    def upward(self):
        sep = self.n.new('ShaderNodeSeparateXYZ')
        self.l.new(self.n.new('ShaderNodeNewGeometry').outputs['Normal'], sep.inputs['Vector'])
        return sep.outputs['Z']

    def attr(self, name):
        a = self.n.new('ShaderNodeAttribute')
        a.attribute_name = name
        return a.outputs['Fac']

    def most(self, a, b):
        m = self.n.new('ShaderNodeMath')
        m.operation = 'MAXIMUM'
        self.l.new(a, m.inputs[0])
        self.l.new(b, m.inputs[1])
        return m.outputs[0]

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


BLUES = [(0.0, '#eef4f8'), (0.3, '#c4e2f3'), (0.6, '#6eb2e0'), (1.0, '#2a72bd')]


def ice_mat():
    """The glacier: white where open to the sky, deep blue down its crevasses and in the clefts between
    its seracs (its occlusion, and the ground's `deep`: how far below the ice round about a point is),
    bluer down its steep faces towards the water, streaked with grey moraine along its flow."""
    mat = material('pmIce', '#eef4f8', 0.3)
    k = Nodes(mat)
    ao = k.n.new('ShaderNodeAmbientOcclusion')
    ao.inputs['Distance'].default_value = 3.0 * S
    ao.samples = 8
    shut = k.span(ao.outputs['AO'], 1.0, 0.3)
    steep = k.span(k.upward(), 0.6, 0.15)
    low = k.times(k.span(k.height(16.0, 0.0), 0.0, 1.0, 0.0, 0.7), steep)
    blue = k.most(k.most(k.attr('deep'), shut), k.most(low, k.span(steep, 0.0, 1.0, 0.0, 0.3)))
    col = k.ramp(k.most(blue, k.span(k.noise(1.2, (1.0, 1.0, 0.15), 5.0), 0.58, 0.72, 0.0, 0.42)), BLUES)   # melt runnels down the faces
    col = k.mix(k.span(k.noise(2.5, (1.0, 0.12, 1.0)), 0.6, 0.75, 0.0, 0.4), col, '#b9bec0')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.6, detail=6.0), 0.35)
    return mat


def cut_mat():
    """The cut through the glacier: the ice's body, white near the top and deepening to blue."""
    mat = material('pmIceCut', '#dceaf3', 0.3)
    k = Nodes(mat)
    k.l.new(k.ramp(k.span(k.height(22.0, -2.0), 0.0, 1.0, 0.15, 1.0), BLUES), k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.8, (1.0, 1.0, 0.2), 5.0), 0.3)
    return mat


def lake_mat():
    mat = material('pmLake', '#4c9eac', 0.08)
    k = Nodes(mat)
    k.l.new(k.mix(k.span(k.noise(9.0), 0.45, 0.7, 0.0, 0.6), k.ramp(k.noise(3.0), [(0.3, '#4a9aa9'), (0.7, '#55a8b4')]), '#72b8bf'),
            k.bsdf.inputs['Base Color'])
    k.bump(k.noise(0.7, (1.0, 0.35, 1.0)), 0.12)
    return mat


MATS_GROUND = [lake_mat(), ice_mat(), material('pmGrass', '#68733f', 0.9, vary='#7b8248', vary_scale=40, bump=0.2),
               material('pmRock', '#7d7a73', 0.88, vary='#6a6760', vary_scale=30, bump=0.4), cut_mat(),
               material('pmEarth', '#5f5142', 0.92, vary='#6b5c4a', vary_scale=30, bump=0.3)]


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y > front_line(X) + 1.0 and z > 0.3 * S:
        return 1
    if z < 0.03 * S:
        return 0
    return 2 if nz > 0.82 and z > 0.9 * S else 3


def side(z, x, y):
    X, Y = plan_of(x, y)
    if Y > front_line(X) + 1.0:
        return 4
    if Y > waterline(X):
        return 0
    return 5 if z > 0.0 else 3


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, MATS_GROUND, pick, rings=300, segs=900, side=side)
NV = len(land.data.vertices)
co = np.empty(NV * 3)
land.data.vertices.foreach_get('co', co)
deep = np.zeros(NV)
for i in range(NV):
    X, Y = plan_of(co[3 * i], co[3 * i + 1])
    if Y >= front_line(X) + 1.0:
        deep[i] = min(1.0, max(0.0, (ice(X, Y)[1] - (co[3 * i + 2] - G) / S) / 3.5))
land.data.attributes.new('deep', 'FLOAT', 'POINT')
land.data.attributes['deep'].data.foreach_set('value', deep)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ floating ice
FLOE = material('pmFloe', '#eef5fa', 0.3)
fk = Nodes(FLOE)
fk.l.new(fk.ramp(fk.span(fk.upward(), 0.75, -0.2), BLUES), fk.bsdf.inputs['Base Color'])
floes = bmesh.new()
BITS = [(-6.0, 4.0, 7.0, 4.5, 2.0)] + [(rng.uniform(-36.0, 36.0), rng.uniform(-6.0, 8.0), *(rng.uniform(2.5, 4.5) for _ in range(2)), rng.uniform(1.0, 2.0))
                                       for _ in range(6)]
BITS += [(rng.uniform(-38.0, 38.0), 10.0 - 18.0 * rng.random() ** 1.6, *(rng.uniform(0.6, 1.8) for _ in range(2)), rng.uniform(0.4, 0.9)) for _ in range(46)]
for bx, by, sx, sy, sz in BITS:
    if math.hypot(bx, by) > PL.reach - 4.0 or by > front_line(bx) - max(sx, sy) or by < waterline(bx) + 1.5:
        continue
    part = bmesh.new()
    bmesh.ops.create_icosphere(part, subdivisions=1, radius=1.0)
    for v in part.verts:
        v.co = Vector((v.co.x * sx * rng.uniform(0.8, 1.15), v.co.y * sy * rng.uniform(0.8, 1.15), max(v.co.z, -0.6) * sz * rng.uniform(0.85, 1.15)))
    turn = rng.uniform(0.0, math.pi)
    bmesh.ops.transform(part, verts=part.verts, matrix=Matrix.Translation(PL.p(bx, by, 0.15 * sz)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(S, 4))
    me = bpy.data.meshes.new('pmFloePart')
    part.to_mesh(me)
    part.free()
    floes.from_mesh(me)
    bpy.data.meshes.remove(me)
finish('pmFloes', floes, FLOE)

# ------------------------------------------------------------------ the seracs of the front
seracs = bmesh.new()


def serac(cx, cy, r, h, tx, ty, foot=-1.5):
    """An angular block of ice: the hull of a ring at its foot, a ring part way up and a broken top of
    a few points at differing heights, leaning a little."""
    pts = []
    n = rng.randint(5, 7)
    for z, rr, jit in ((foot, r, 0.12), (foot + (h - foot) * rng.uniform(0.45, 0.65), 0.92 * r, 0.15)):
        for k in range(n):
            a = 2 * math.pi * (k + rng.uniform(-0.3, 0.3)) / n
            q = rr * rng.uniform(1.0 - jit, 1.0 + jit)
            pts.append((cx + q * math.cos(a) + tx * z, cy + q * math.sin(a) + ty * z, z))
    for _ in range(rng.randint(3, 5)):
        a, q, z = rng.uniform(0.0, 2 * math.pi), r * rng.uniform(0.45, 0.95), foot + (h - foot) * rng.uniform(0.8, 1.0)
        pts.append((cx + q * math.cos(a) + tx * z, cy + q * math.sin(a) + ty * z, z))
    hull = bmesh.ops.convex_hull(seracs, input=[seracs.verts.new(PL.p(*q)) for q in pts])
    loose = {v for v in hull['geom_interior'] + hull['geom_unused'] if isinstance(v, bmesh.types.BMVert)}
    bmesh.ops.delete(seracs, geom=list(loose), context='VERTS')


x = -44.0
while x < 44.0:                                   # two rows along the front
    w = rng.uniform(3.5, 6.5)
    for back, lo, hi in ((0.0, 11.0, 16.0), (3.5, 14.0, 19.0)):
        cx = x + w / 2 + rng.uniform(-0.6, 0.6) + (rng.uniform(-1.5, 1.5) if back else 0.0)
        cy = front_line(cx) + back + rng.uniform(-0.8, 0.8)
        if math.hypot(cx, cy) + w / 2 < PL.reach - 1.5:
            serac(cx, cy, w / 2 * rng.uniform(0.8, 1.0), rng.uniform(lo, hi), rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.03))
    x += w + rng.uniform(0.3, 1.2)
for _ in range(400):                              # and over the glacier's top
    cx, cy = rng.uniform(-42.0, 42.0), rng.uniform(20.0, 42.0)
    r = rng.uniform(2.0, 4.0)
    if math.hypot(cx, cy) + r < PL.reach - 2.0 and cy > front_line(cx) + 7.0:
        z = ice(cx, cy)[1]
        serac(cx, cy, r, z + rng.uniform(1.5, 4.5), rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), z - 1.5)
finish('pmSeracs', seracs, MATS_GROUND[1], smooth_sides=False)

# ------------------------------------------------------------------ the boardwalks and balconies
DECK = material('pmDeck', '#6b5847', 0.8)
RAIL = material('pmRail', '#3d3631', 0.6, metallic=0.3)
decks = bmesh.new()


def deck_z(x, y):
    return max(H(x, y), 0.0) + 0.8


def walk(path, name, lift, width=1.6):
    """A boardwalk along path [(x, y, deck height)], stepped where it climbs, on posts, railed both sides;
    its deck `lift` metres off the path's heights, so walks that meet never share a face."""
    rails = ([], [])
    for (x0, y0, z0), (x1, y1, z1) in zip(path, path[1:]):
        run = math.hypot(x1 - x0, y1 - y0)
        a = math.atan2(y1 - y0, x1 - x0)
        nx, ny = -math.sin(a), math.cos(a)
        steps = max(1, int(abs(z1 - z0) / 0.2)) if abs(z1 - z0) > 0.12 * run else 1
        for k in range(steps):
            t0, t1 = k / steps, (k + 1) / steps
            cx, cy = x0 + (x1 - x0) * (t0 + t1) / 2, y0 + (y1 - y0) * (t0 + t1) / 2
            zt = z0 + (z1 - z0) * (t1 if z1 > z0 else t0) + lift
            PL.turned_box(decks, cx, cy, run * (t1 - t0) + 0.05, width, zt - 0.12, zt, a)
        for k in range(int(run / 3.0) + 1):
            t = k / max(1, int(run / 3.0))
            px, py, pz = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t
            for sgn in (-1, 1):
                qx, qy = px + sgn * nx * width / 2, py + sgn * ny * width / 2
                PL.turned_box(decks, qx, qy, 0.12, 0.12, H(qx, qy) - 0.3, pz - 0.12, a)
                PL.turned_box(decks, qx, qy, 0.06, 0.06, pz, pz + 1.0, a)
        for sgn, rail in zip((-1, 1), rails):
            rail.append(PL.p(x0 + sgn * nx * width / 2, y0 + sgn * ny * width / 2, z0 + 1.0))
            if (x1, y1) == path[-1][:2]:
                rail.append(PL.p(x1 + sgn * nx * width / 2, y1 + sgn * ny * width / 2, z1 + 1.0))
    for k, rail in enumerate(rails):
        tube(f'{name}Rail{k}', RAIL, rail, 0.05 * S)


def balcony(cx, cy, w, d, z):
    """A viewing balcony facing the ice: a deck on posts, railed round its three open sides."""
    PL.turned_box(decks, cx, cy, w, d, z - 0.15, z, 0.0)
    corners = [(cx - w / 2, cy - d / 2), (cx - w / 2, cy + d / 2), (cx + w / 2, cy + d / 2), (cx + w / 2, cy - d / 2)]
    for (ax, ay), (bx, by) in zip(corners, corners[1:]):
        n = int(math.hypot(bx - ax, by - ay) / 1.5) + 1
        for k in range(n + 1):
            px, py = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
            PL.turned_box(decks, px, py, 0.07, 0.07, z, z + 1.05, 0.0)
            PL.turned_box(decks, px, py, 0.14, 0.14, -1.0, z - 0.15, 0.0)
    tube(f'pmBalcony{int(cx)}Rail', RAIL, [PL.p(x, y, z + 1.05) for x, y in corners], 0.05 * S)


def node(x, y):
    return (x, y, deck_z(x, y))


def mid(p, q, f):
    """The point a fraction f of the way along a walk from node p to node q."""
    return tuple(a + (b - a) * f for a, b in zip(p, q))


walk([node(-26.0, -31.0), node(-10.0, -29.5), node(6.0, -30.0), node(20.0, -28.5)], 'pmUpper', 0.03)
walk([node(-10.0, -29.5), node(-8.0, -17.5)], 'pmStairsW', -0.03)
walk([node(6.0, -30.0), node(5.0, -16.5)], 'pmStairsE', -0.03)
walk([node(-20.0, -17.0), node(-8.0, -17.5), node(5.0, -16.5), node(15.0, -17.0), node(22.0, -15.5)], 'pmLower', 0.03)
for bx, by, z in ((-3.0, -9.5, 1.6), (12.0, -9.8, 1.8)):
    walk([node(bx, -17.0), (bx, by - 2.4, z)], f'pmSpur{int(bx)}', -0.03)
    balcony(bx, by, 8.0, 4.6, z)
finish('pmDecks', decks, DECK)

# ------------------------------------------------------------------ lenga trees on the shore
BARK = material('pmBark', '#4a4440', 0.85)
LENGA = material('pmLenga', '#456f3a', 0.85, vary='#567f45', vary_scale=14)
PATHS = [(-26.0, -31.0, 20.0, -28.5), (-10.0, -29.5, -8.0, -17.5), (6.0, -30.0, 5.0, -16.5), (-20.0, -17.0, 22.0, -15.5), (-3.0, -17.0, -3.0, -7.0),
         (12.0, -17.0, 12.0, -7.0)]


def clear_of_paths(x, y):
    for ax, ay, bx, by in PATHS:
        dx, dy = bx - ax, by - ay
        t = min(1.0, max(0.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        if math.hypot(x - ax - t * dx, y - ay - t * dy) < 4.0:
            return False
    return True


CROWNS, planted = [], 0
for _ in range(600):
    x, y = rng.uniform(-44.0, 44.0), rng.uniform(-44.0, -14.0)
    if planted > 34 or math.hypot(x, y) > PL.reach - 4.0 or y > waterline(x) - 2.5 or not clear_of_paths(x, y):
        continue
    planted += 1
    tall = rng.uniform(6.0, 9.0) if abs(x) > 24.0 else rng.uniform(1.6, 2.6)
    z = H(x, y)
    tube(f'pmTrunk{len(CROWNS)}', BARK, [PL.p(x, y, z - 0.2), PL.p(x, y, z + tall * 0.7)], 0.18 * S * tall / 8.0)
    for j in range(4):
        a = rng.uniform(0.0, 2 * math.pi)
        q = rng.uniform(0.6, 1.4) * tall / 8.0
        CROWNS.append((PL.p(x + q * math.cos(a), y + q * math.sin(a), z + tall * rng.uniform(0.62, 0.92)), rng.uniform(1.4, 2.0) * tall / 8.0 * S, 0.8))
blob_cloud('pmLengaCrowns', LENGA, CROWNS, subdivisions=2)

# ------------------------------------------------------------------ visitors on the balconies and walks
K.people([(-5.5, -8.5, 1.6), (-4.2, -8.1, 1.6), (-1.5, -8.7, 1.6), (-0.4, -10.5, 1.6), (10.0, -8.5, 1.8), (11.4, -8.6, 1.8), (13.8, -9.2, 1.8),
          mid(node(-20.0, -17.0), node(-8.0, -17.5), 0.45), mid(node(5.0, -16.5), node(15.0, -17.0), 0.4), mid(node(-26.0, -31.0), node(-10.0, -29.5), 0.55),
          mid(node(6.0, -30.0), node(20.0, -28.5), 0.5), mid(node(6.0, -30.0), node(5.0, -16.5), 0.35)],
         PL.people_scale(1.0), seed=50493)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the front turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('perito-moreno')
