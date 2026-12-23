# Deadvlei in the high-quality look (hq.py, parts.py), laid out in metres: the white clay pan in the
# Namib, cracked into curling plates, with the dead camel-thorn trees standing black on it, gnarled
# trunks splitting low into spreading limbs and a lace of bare twigs, one fallen on the clay. Behind
# and round the pan the feet of the orange dunes rise in smooth ridges with crisp crests, steep slip
# faces to the pan and gentle backs, rippled by the wind, the sand drifting out over the clay at their
# feet; a few grey-green tufts of salsola at the edge and visitors among the trees, at real size. The
# dunes are cut low at the edge, the pan is drawn a part of its whole and the trees nearer each other
# than they stand.
# Run: blender -b --factory-startup -P deadvlei.py -- deadvlei-1024.png 1024 deadvlei.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(24885)
PL = Plan(0.062, origin=(0.0, 0.0))
S = PL.S

# ------------------------------------------------------------------ the plan: the pan and the dunes
# Each dune ridge is a crest line of (x, y, height), the pan on its right: a steep slip face down to
# the pan and a gentle back. The main crest curves round the back a few metres in from the edge,
# lowest at its ends; two arms run down from it towards the pan.
BACK = [((18.5 + 1.2 * math.sin(3 * a + 0.5)) * math.cos(a), (18.5 + 1.2 * math.sin(3 * a + 0.5)) * math.sin(a), 4.6 * math.sin(a) ** 0.6 + 0.6 * math.sin(5 * a))
        for a in (math.radians(d) for d in range(178, 0, -2))]
RIDGES = [
    (BACK, 0.62, 0.36),
    ([(10.5, 17.5, 4.6), (13.5, 12.0, 3.0), (16.5, 6.5, 1.2)], 0.55, 0.42),
    ([(-14.0, 11.0, 2.2), (-11.0, 16.5, 4.2)], 0.55, 0.42),
]


def smax(a, b, k):
    """The larger of a and b, rounded where they meet (k metres)."""
    h = max(k - abs(a - b), 0.0) / k
    return max(a, b) + h * h * k / 4.0


def ridge(X, Y, pts, steep, gentle):
    best, crest, side = 1e9, 0.0, 1.0
    for (ax, ay, ah), (bx, by, bh) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = min(1.0, max(0.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
        d = math.hypot(X - ax - t * dx, Y - ay - t * dy)
        if d < best:
            best, crest, side = d, ah + (bh - ah) * t, dx * (Y - ay) - dy * (X - ax)
    slope = steep if side < 0 else gentle
    return crest - slope * (math.sqrt(best * best + 0.05) - 0.22)


def dune(X, Y):
    """The sand's height above the pan (negative out on the pan)."""
    h = ridge(X, Y, *RIDGES[0])
    for pts, steep, gentle in RIDGES[1:]:
        h = smax(h, ridge(X, Y, pts, steep, gentle), 2.0)
    return h


def H(X, Y):
    d = dune(X, Y)
    swell = 0.3 * math.sin(X / 3.7 + Y / 5.3) * math.sin(Y / 4.1) * min(1.0, max(0.0, d / 2.0))
    return smax(0.0, d, 1.0) + swell + 0.03 * math.sin(X / 2.3) * math.cos(Y / 3.1)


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

    def noise(self, metres, detail=4.0):
        tex = self.n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = 1.0 / (metres * S)
        tex.inputs['Detail'].default_value = detail
        self.l.new(self.obj, tex.inputs['Vector'])
        return tex.outputs['Fac']

    def cells(self, metres):
        """A Voronoi of cells `metres` across, their edges wavering: its node, for the cells' colours and edges."""
        wobble = self.n.new('ShaderNodeTexNoise')
        wobble.inputs['Scale'].default_value = 1.0 / (metres * 1.5 * S)
        wobble.inputs['Detail'].default_value = 3.0
        shift = self.n.new('ShaderNodeVectorMath')
        shift.operation = 'MULTIPLY_ADD'
        shift.inputs[1].default_value = (0.35 * metres * S, 0.35 * metres * S, 0.0)
        self.l.new(wobble.outputs['Color'], shift.inputs[0])
        self.l.new(self.obj, shift.inputs[2])
        tex = self.n.new('ShaderNodeTexVoronoi')
        tex.inputs['Scale'].default_value = 1.0 / (metres * S)
        self.l.new(shift.outputs[0], tex.inputs['Vector'])
        return tex

    def cracks(self, metres, width):
        """1 along the edges of the cells `metres` across, falling to 0 `width` (of a cell) in."""
        tex = self.cells(metres)
        tex.feature = 'DISTANCE_TO_EDGE'
        return self.span(tex.outputs['Distance'], width, 0.0)

    def span(self, value, a, b, lo=0.0, hi=1.0):
        mr = self.n.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = a, b
        mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = lo, hi
        self.l.new(value, mr.inputs['Value'])
        return mr.outputs['Result']

    def mix(self, fac, a, b):
        mx = self.n.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        self.l.new(fac, mx.inputs['Factor'])
        self.l.new(a, mx.inputs[6])
        if isinstance(b, str):
            mx.inputs[7].default_value = lin(b)
        else:
            self.l.new(b, mx.inputs[7])
        return mx.outputs[2]

    def math(self, op, a, b):
        m = self.n.new('ShaderNodeMath')
        m.operation = op
        self.l.new(a, m.inputs[0])
        if isinstance(b, float):
            m.inputs[1].default_value = b
        else:
            self.l.new(b, m.inputs[1])
        return m.outputs[0]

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


def ground():
    """The pan's white clay, cracked into plates, and the dunes' rippled orange sand, blended by the
    ground's `sandy` attribute (how far up the dunes a point is) broken up by noise."""
    mat = material('dlGround', '#ece4d6', 0.92)
    k = Nodes(mat)
    attr = k.n.new('ShaderNodeAttribute')
    attr.attribute_name = 'sandy'
    plates = k.cells(1.1)
    tone = k.n.new('ShaderNodeSeparateColor')
    k.l.new(plates.outputs['Color'], tone.inputs['Color'])
    clay = k.ramp(tone.outputs[0], [(0.1, '#efe6d4'), (0.9, '#f5eee2')])
    clay = k.mix(k.span(k.noise(6.0), 0.4, 0.7, 0.0, 0.5), clay, '#e3d5bc')
    seams = k.math('MULTIPLY', k.cracks(1.1, 0.05), k.span(k.noise(2.5), 0.35, 0.6, 0.35, 1.0))
    curl = k.cracks(1.1, 0.2)
    fine = k.cracks(0.4, 0.06)
    clay = k.mix(k.math('MULTIPLY', curl, 0.18), clay, '#e0d3bd')
    clay = k.mix(k.math('MULTIPLY', fine, 0.4), clay, '#cdc1ae')
    clay = k.mix(seams, clay, '#958979')
    wave = k.n.new('ShaderNodeTexWave')
    wave.inputs['Scale'].default_value = 1.0 / (0.55 * S)
    wave.inputs['Distortion'].default_value = 5.0
    k.l.new(k.mapped((1.0, 0.3, 1.0)), wave.inputs['Vector'])
    sand = k.mix(k.span(k.noise(5.0), 0.35, 0.7), k.ramp(wave.outputs['Fac'], [(0.3, '#cf6f22'), (0.7, '#db8330')]), '#c6661e')
    facing = k.n.new('ShaderNodeVectorMath')     # faces turned to a low light from the front left brighter, the lee faces deeper
    facing.operation = 'DOT_PRODUCT'
    k.l.new(k.n.new('ShaderNodeNewGeometry').outputs['Normal'], facing.inputs[0])
    facing.inputs[1].default_value = (-0.6, -0.6, 0.5)
    sand = k.mix(k.span(facing.outputs['Value'], 0.6, 0.85, 0.0, 0.35), sand, '#e48a35')
    sand = k.mix(k.span(facing.outputs['Value'], 0.5, 0.25, 0.0, 0.85), sand, '#9c5418')
    edge = k.math('ADD', attr.outputs['Fac'], k.math('MULTIPLY', k.noise(1.6), 0.5))
    clay = k.mix(k.span(edge, 0.3, 0.62, 0.0, 0.7), clay, '#e2bd96')
    sandy = k.span(edge, 0.6, 0.8)
    k.l.new(k.mix(sandy, clay, sand), k.bsdf.inputs['Base Color'])
    relief = k.mix(seams, k.span(curl, 0.0, 1.0, 0.25, 1.0), '#000000')
    k.bump(k.mix(sandy, relief, wave.outputs['Fac']), 0.45)
    return mat


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [ground()], lambda z, nz, x, y: 0, rings=300, segs=900)
SANDY = land.data.attributes.new('sandy', 'FLOAT', 'POINT')
for v in land.data.vertices:
    SANDY.data[v.index].value = min(1.0, max(0.0, (dune(*plan_of(v.co.x, v.co.y)) + 0.2) / 0.9))
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the dead camel-thorn trees
WOOD = material('dlWood', '#1d1714', 0.85, vary='#2b221c', vary_scale=40, bump=0.4, bump_scale=300)


def limb(bm, pts, radii, sides=7):
    """A tapering, bending limb through pts (metres), radii in metres, ending in a point."""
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


def heading(az, el):
    return Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))


LEVELS = [  # per level of branching: how many children, their length (m), radius at foot and tip (m), segments
    ((3, 4), (2.3, 3.2), (0.2, 0.11), 6),
    ((2, 3), (1.4, 2.1), (0.1, 0.05), 5),
    ((3, 4), (0.7, 1.2), (0.045, 0.024), 4),
]


def grow(bm, start, d, length, r0, r1, segs, level, size):
    """A limb from start along d, gnarled as it goes, then its own limbs."""
    pts = [start]
    for _ in range(segs):
        d = (d + Vector([rng.uniform(-0.32, 0.32) for _ in range(3)])).normalized()
        pts.append(pts[-1] + d * length / segs)
    limb(bm, pts, [r0 + (r1 - r0) * i / segs for i in range(segs + 1)], 7 if level < 2 else 5)
    if level == len(LEVELS):
        return
    count, (l0, l1), (c0, c1), csegs = LEVELS[level]
    az, el = math.atan2(d.y, d.x), math.asin(max(-1.0, min(1.0, d.z)))
    n = rng.randint(*count)
    for i in range(n):
        if level == 0:
            caz, cel = az + 2 * math.pi * (i + rng.uniform(-0.2, 0.2)) / n, math.radians(rng.uniform(42.0, 64.0))
        else:
            caz, cel = az + rng.uniform(0.35, 0.85) * (1 if i % 2 else -1), el - math.radians(rng.uniform(8.0, 24.0))
        foot = pts[-1] if i or level == 0 else pts[segs // 2 + 1]
        grow(bm, foot, heading(caz, max(cel, math.radians(-8.0))), rng.uniform(l0, l1) * size, c0 * size, c1 * size, csegs, level + 1, size)


def camel_thorn(name, x, y, size, lean):
    """A dead camel thorn: a short trunk flaring into roots, forking low into spreading limbs."""
    bm = bmesh.new()
    a, z = rng.uniform(0.0, 2 * math.pi), H(x, y)
    grow(bm, Vector((x, y, z - 0.3)), heading(a, math.radians(90.0 - lean)), rng.uniform(1.2, 1.9) * size, 0.45 * size, 0.3 * size, 4, 0, size)
    for k in range(3):                            # roots flaring into the clay
        ra = a + 2 * math.pi * (k + rng.uniform(-0.2, 0.2)) / 3
        limb(bm, [Vector((x, y, z + 0.35 * size)), Vector((x + 0.5 * size * math.cos(ra), y + 0.5 * size * math.sin(ra), z + 0.05)),
                  Vector((x + 1.1 * size * math.cos(ra), y + 1.1 * size * math.sin(ra), z - 0.15))], [0.26 * size, 0.14 * size, 0.05 * size])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    me.materials.append(WOOD)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)


TREES = [(-3.5, 5.0, 1.35, 6.0), (7.0, 1.5, 1.15, 9.0), (-11.0, -1.5, 1.1, 12.0), (1.5, -7.5, 1.0, 4.0), (11.0, 6.5, 0.95, 10.0),
         (-11.5, 7.0, 0.9, 8.0), (-5.5, -12.5, 0.85, 14.0), (10.0, -10.5, 0.9, 7.0), (-16.5, -8.0, 0.75, 16.0)]
for i, (x, y, size, lean) in enumerate(TREES):
    camel_thorn(f'dlTree{i}', x, y, size, lean)

bm = bmesh.new()                                  # a fallen trunk on the clay, one limb broken short
limb(bm, [Vector((-1.5, -2.8, 0.18)), Vector((0.5, -3.6, 0.2)), Vector((2.3, -4.0, 0.17)), Vector((3.6, -4.8, 0.14))], [0.24, 0.2, 0.15, 0.1])
limb(bm, [Vector((1.2, -3.8, 0.25)), Vector((1.8, -2.8, 0.6)), Vector((2.2, -2.1, 1.05))], [0.09, 0.07, 0.05])
me = bpy.data.meshes.new('dlFallen')
bm.to_mesh(me)
bm.free()
for poly in me.polygons:
    poly.use_smooth = True
me.materials.append(WOOD)
bpy.context.scene.collection.objects.link(bpy.data.objects.new('dlFallen', me))

# ------------------------------------------------------------------ salsola tufts at the pan's edge
SALSOLA = material('dlSalsola', '#9aa06a', 0.9, vary='#868f5c', vary_scale=14)
TUFTS = []
for x, y in ((-17.0, 3.5), (-14.5, 6.5), (15.0, 2.5), (17.0, -3.0), (-6.5, 10.5), (4.0, 10.5), (-19.5, -4.0)):
    for _ in range(rng.randint(3, 5)):
        bx, by = x + rng.uniform(-0.9, 0.9), y + rng.uniform(-0.9, 0.9)
        TUFTS.append((PL.p(bx, by, H(bx, by) + 0.25), rng.uniform(0.35, 0.6) * S, 0.65))
blob_cloud('dlSalsolaBlobs', SALSOLA, TUFTS, subdivisions=2)

# ------------------------------------------------------------------ visitors among the trees
K.people([(-1.0, 1.6), (-2.0, 1.1), (4.3, -3.2), (5.0, -3.7), (-8.0, -6.2), (8.5, 4.5), (-2.0, -16.0), (-2.7, -16.6)],
         PL.people_scale(1.0), seed=24885)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the pan turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('deadvlei')
