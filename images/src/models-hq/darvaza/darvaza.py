# The Darvaza Gas Crater in the high-quality look (hq.py, parts.py), laid out in metres: the big round
# pit in the Karakum, about 70 m across, filling most of the tile. Its walls are sheer at the top, in
# pale beds of clay and limestone cut by joints and blackened lower down, over slopes of fallen scree;
# its dark floor glows orange and yellow in veins and patches and throws a warm light up the lower
# walls; twisting tongues of flame, orange with yellow hearts, burn in clusters all round the foot of
# the walls, out on the floor, up the scree and in cracks near the rim (the glow kept at strengths the
# view transform shows as orange, not washed to peach). Round it a low bank of spoil, the rippled
# sand and a few low dunes with grey saxaul bushes; at the viewing edge a rope barrier and visitors
# looking in, a white four-by-four and a felt yurt of the camp. Visitors at real size. The pit is drawn
# about 16 m deep, half its 30 m, so the burning floor shows.
# Run: blender -b --factory-startup -P darvaza.py -- darvaza-1024.png 1024 darvaza.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
import hq
from parts import *

setup(base=False)
rng = random.Random(70458)
PL = Plan(0.033, origin=(0.0, 0.0))
S = PL.S

# ------------------------------------------------------------------ the plan
R0, DEEP = 32.0, 16.0                             # the pit's radius at its rim, and its depth
WALL, SCREE = 3.5, 7.0                            # where the sheer wall meets the scree, and the scree the floor (in from the rim)


def rim(a):
    """The rim's radius at angle a: round, with bays and spurs."""
    return R0 * (1.0 + 0.04 * math.sin(3 * a + 1.0) + 0.03 * math.sin(7 * a + 2.0) + 0.015 * math.sin(13 * a))


DUNES = [(-30.0, 30.0, 0.6, 2.2), (34.0, 24.0, -0.4, 1.8), (-38.0, -14.0, 1.2, 1.6), (36.0, -20.0, 0.9, 1.5), (5.0, 41.0, 0.1, 1.9)]


def H(X, Y):
    r, a = math.hypot(X, Y), math.atan2(Y, X)
    q = rim(a)
    edge = min(1.0, max(0.0, (PL.reach - 0.8 - r) / 5.0))
    if r < q:
        d = q - r
        if d < 1.0:                               # the lip
            return 0.3 - 1.5 * d * d
        if d < WALL:                              # the sheer wall, a ledge part way down
            t = (d - 1.0) / (WALL - 1.0)
            return -1.2 - 10.8 * t ** 0.9 - (0.5 if t > 0.5 else 0.0)
        if d < SCREE:                             # the scree
            t = (d - WALL) / (SCREE - WALL)
            return -12.0 - (DEEP - 12.0) * t ** 0.8 + 0.3 * math.sin(a * 23.0) * (1.0 - t)
        return -DEEP + 0.35 * math.sin(X / 3.1) * math.cos(Y / 2.7) + 0.25 * math.sin(X / 1.3 + Y / 1.7)
    h = 0.8 * math.exp(-((r - q - 2.5) / 2.2) ** 2)
    for cx, cy, turn, top in DUNES:
        u, v = (X - cx) * math.cos(turn) + (Y - cy) * math.sin(turn), -(X - cx) * math.sin(turn) + (Y - cy) * math.cos(turn)
        h += top * math.exp(-(u / 9.0) ** 2 - (v / 3.2) ** 2) * (1.0 + 0.25 * math.tanh(v))
    return h * edge + 0.12 * math.sin(X / 2.3 + Y / 4.1)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    d = rim(math.atan2(Y, X)) - math.hypot(X, Y)
    if d < -0.2:
        return 0
    if d < WALL + 0.1:
        return 1
    if d < SCREE + 0.2:
        return 2
    return 3


def hide_underside(mat):
    """Hides the ground's underside from the camera: the pit hangs below the base, and its outside must
    not show under the tile. Light still finds it solid."""
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    out = n['Material Output']
    src = out.inputs['Surface'].links[0].from_socket
    both = n.new('ShaderNodeMath')
    both.operation = 'MULTIPLY'
    l.new(n.new('ShaderNodeNewGeometry').outputs['Backfacing'], both.inputs[0])
    l.new(n.new('ShaderNodeLightPath').outputs['Is Camera Ray'], both.inputs[1])
    mix = n.new('ShaderNodeMixShader')
    l.new(both.outputs[0], mix.inputs[0])
    l.new(src, mix.inputs[1])
    l.new(n.new('ShaderNodeHoldout').outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], out.inputs['Surface'])
    return mat


class Nodes:
    """Shorthand for building a material's nodes."""

    def __init__(self, mat):
        self.mat = mat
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

    def cracks(self, metres, squash=(1.0, 1.0, 1.0), width=0.05):
        """1 along the edges of Voronoi cells (joints, veins), 0 inside them."""
        tex = self.n.new('ShaderNodeTexVoronoi')
        tex.feature = 'DISTANCE_TO_EDGE'
        tex.inputs['Scale'].default_value = 1.0 / (metres * S)
        self.l.new(self.mapped(squash), tex.inputs['Vector'])
        return self.span(tex.outputs['Distance'], width, 0.0)

    def span(self, value, a, b, lo=0.0, hi=1.0):
        mr = self.n.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = a, b
        mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = lo, hi
        self.l.new(value, mr.inputs['Value'])
        return mr.outputs['Result']

    def depth(self, top, bottom):
        """0 at height `top` metres, 1 at `bottom` (heights above the ground, the pit's negative)."""
        sep = self.n.new('ShaderNodeSeparateXYZ')
        self.l.new(self.obj, sep.inputs['Vector'])
        return self.span(sep.outputs['Z'], G + top * S, G + bottom * S)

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

    def glow(self, colour, strength):
        """Glowing, seen by the camera only: the pit's lights throw the glow, so the many small flames
        don't speckle the render."""
        self.l.new(colour, self.bsdf.inputs['Emission Color'])
        self.l.new(self.times(strength, self.n.new('ShaderNodeLightPath').outputs['Is Camera Ray']), self.bsdf.inputs['Emission Strength'])
        self.mat.cycles.emission_sampling = 'NONE'


def sand():
    mat = material('dvSand', '#d6bd8b', 0.95)
    k = Nodes(mat)
    wave = k.n.new('ShaderNodeTexWave')
    wave.inputs['Scale'].default_value = 1.0 / (0.9 * S)
    wave.inputs['Distortion'].default_value = 6.0
    k.l.new(k.mapped((1.0, 0.35, 1.0)), wave.inputs['Vector'])
    col = k.mix(k.span(k.noise(6.0), 0.4, 0.7), k.ramp(wave.outputs['Fac'], [(0.3, '#cdb381'), (0.7, '#dcc492')]), '#c7ab78')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    k.bump(wave.outputs['Fac'], 0.25)
    return mat


def walls():
    """The sheer walls: beds of pale clay and limestone, gently wavering, cut by joints, blackened low down."""
    mat = material('dvWall', '#b9ad97', 0.92)
    k = Nodes(mat)
    wave = k.n.new('ShaderNodeTexWave')
    wave.wave_type, wave.bands_direction = 'BANDS', 'Z'
    wave.inputs['Scale'].default_value = 2 * math.pi / (20 * 1.3 * S)
    wave.inputs['Distortion'].default_value = 1.5
    wave.inputs['Detail Scale'].default_value = 0.5
    k.l.new(k.obj, wave.inputs['Vector'])
    thick = k.n.new('ShaderNodeTexWave')
    thick.wave_type, thick.bands_direction = 'BANDS', 'Z'
    thick.inputs['Scale'].default_value = 2 * math.pi / (20 * 3.7 * S)
    thick.inputs['Distortion'].default_value = 2.5
    k.l.new(k.obj, thick.inputs['Vector'])
    beds = k.ramp(wave.outputs['Fac'], [(0.15, '#a69a85'), (0.4, '#c3b8a2'), (0.6, '#b3a790'), (0.85, '#958b7d')])
    col = k.mix(k.span(thick.outputs['Fac'], 0.55, 0.8, 0.0, 0.55), beds, '#cfc6b1')
    col = k.mix(k.span(k.noise(3.0), 0.45, 0.75, 0.0, 0.6), col, '#8d8373')
    joints = k.times(k.cracks(4.0, (1.0, 1.0, 0.18), 0.03), k.span(k.noise(5.0), 0.45, 0.55))
    col = k.mix(k.times(joints, 0.45), col, '#6a6156')
    col = k.mix(k.times(k.depth(-9.0, -12.0), 0.75), col, '#5a5048')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    wash = k.depth(-4.0, -12.0)                   # the fire's light up the lower walls
    k.glow(k.ramp(wash, [(0.0, '#ffa020'), (1.0, '#ff951a')]), k.times(k.times(wash, wash), 0.16))
    k.bump(k.most(wave.outputs['Fac'], joints), 0.5)
    return hide_underside(mat)


def scree():
    """The fallen scree: dark burnt rubble, embers glowing near its foot."""
    mat = material('dvScree', '#6f655a', 0.95)
    k = Nodes(mat)
    stones = k.n.new('ShaderNodeTexVoronoi')
    stones.inputs['Scale'].default_value = 1.0 / (1.0 * S)
    k.l.new(k.obj, stones.inputs['Vector'])
    tone = k.n.new('ShaderNodeSeparateColor')
    k.l.new(stones.outputs['Color'], tone.inputs['Color'])
    col = k.ramp(tone.outputs[0], [(0.2, '#4a423b'), (0.5, '#554c44'), (0.85, '#625850')])
    col = k.mix(k.times(k.depth(-12.0, -DEEP), 0.8), col, '#2b2522')
    k.l.new(col, k.bsdf.inputs['Base Color'])
    embers = k.times(k.span(k.noise(1.5, detail=6.0), 0.6, 0.7), k.depth(-13.0, -DEEP + 0.5))
    hot = k.ramp(k.noise(2.0), [(0.3, '#ff8a10'), (0.7, '#ffb830')])
    k.glow(k.mix(k.span(embers, 1.0, 0.0), hot, '#ff9a1c'), k.most(k.times(embers, 1.2), k.span(k.depth(-12.0, -DEEP), 0.0, 1.0, 0.12, 0.22)))
    k.bump(stones.outputs['Distance'], 0.6)
    return hide_underside(mat)


def floor():
    """The burning floor: dark, with glowing veins and patches."""
    mat = material('dvFloor', '#1e1916', 0.95)
    k = Nodes(mat)
    veins = k.cracks(4.0, width=0.07)
    hearts = k.cracks(4.0, width=0.025)           # the hottest middles of the veins
    patches = k.span(k.noise(5.0, detail=5.0), 0.5, 0.62)
    k.l.new(k.ramp(k.noise(1.2), [(0.3, '#15110f'), (0.7, '#2a221d')]), k.bsdf.inputs['Base Color'])
    orange = k.ramp(k.noise(1.0), [(0.3, '#ff8a10'), (0.7, '#ffa020')])
    k.glow(k.mix(hearts, orange, '#ffd050'), k.most(k.most(k.times(veins, 1.15), k.times(patches, 0.75)), k.times(hearts, 1.5)))
    k.bump(veins, 0.4)
    return hide_underside(mat)


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [hide_underside(sand()), walls(), scree(), floor()], pick, rings=300, segs=900)


def open_base():
    """Opens the base under the pit: the ground's closing disc and the wood's top would hide the pit
    below the turf's depth, so the disc goes and the wood becomes a ring."""
    bm = bmesh.new()
    bm.from_mesh(land.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 100], context='FACES_ONLY')
    bm.to_mesh(land.data)
    bm.free()
    bpy.data.objects.remove(bpy.data.objects['plinth'])
    annulus('plinth', M['wood'], hq.PLINTH_R, 1.25, G - 2 * hq.TURF, G - hq.TURF, segs=128, bevel=0.01)


open_base()
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the flames


def flame_material(name, heat):
    """A flame lit from within: yellow at its heart (low down and where it faces the viewer), deep orange
    at its edges and tip. Its base colour is black so the sun adds nothing, and its glow stays near 1,
    where the view transform keeps orange orange (stronger washes it to peach)."""
    mat = material(name, '#000000', 1.0)
    mat.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.0
    k = Nodes(mat)
    sep = k.n.new('ShaderNodeSeparateXYZ')
    k.l.new(k.n.new('ShaderNodeTexCoord').outputs['Generated'], sep.inputs['Vector'])
    edge = k.n.new('ShaderNodeLayerWeight').outputs['Facing']
    hot = k.most(k.span(sep.outputs['Z'], 0.55, 0.05), k.span(edge, 0.55, 0.1, 0.0, heat))
    hot = k.times(hot, k.span(sep.outputs['Z'], 0.9, 0.6))
    colour = k.ramp(hot, [(0.0, '#ff7c00'), (0.4, '#ff951a'), (0.75, '#ffce50'), (1.0, '#ffe789')])
    k.glow(colour, k.span(hot, 0.0, 1.0, 0.75, 1.45))
    return mat


FLAMES = (flame_material('dvFlame', 1.0), flame_material('dvFlameDeep', 0.7))
TONGUE = [(0.0, 0.75), (0.12, 1.0), (0.3, 0.92), (0.5, 0.66), (0.68, 0.42), (0.84, 0.2), (0.94, 0.08)]


def width(t):
    for (t0, w0), (t1, w1) in zip(TONGUE, TONGUE[1:]):
        if t <= t1:
            return w0 + (w1 - w0) * (t - t0) / (t1 - t0)
    return TONGUE[-1][1]


def tongue(mat, h, r, matrix):
    """One tongue of flame, h metres tall and r wide at the foot: a flattened, twisting, tapering body
    with a wavy outline, swaying as it rises to a point."""
    sway, phase, twist, lobes = rng.uniform(0.1, 0.2) * h, rng.uniform(0.0, 2 * math.pi), rng.choice((-1, 1)) * rng.uniform(1.5, 3.2), rng.choice((2, 3))
    bm = bmesh.new()
    rings = []
    for i in range(13):
        t = 0.94 * i / 12
        w = width(t) * r
        cx = sway * (math.sin(2.6 * t + phase) - math.sin(phase))
        cy = 0.6 * sway * (math.cos(2.1 * t + phase) - math.cos(phase))
        turn = twist * t
        ring = []
        for j in range(12):
            th = 2 * math.pi * j / 12
            wav = 1.0 + 0.22 * math.sin(lobes * th + 7.0 * t + phase)
            px, py = w * wav * math.cos(th), 0.62 * w * wav * math.sin(th)
            ring.append(bm.verts.new(((cx + px * math.cos(turn) - py * math.sin(turn)) * S, (cy + px * math.sin(turn) + py * math.cos(turn)) * S, t * h * S)))
        rings.append(ring)
    tip = bm.verts.new((sway * (math.sin(2.6 + phase) - math.sin(phase)) * S, 0.6 * sway * (math.cos(2.1 + phase) - math.cos(phase)) * S, h * S))
    for lo, hi in zip(rings, rings[1:]):
        for j in range(12):
            bm.faces.new((lo[j], lo[(j + 1) % 12], hi[(j + 1) % 12], hi[j]))
    for j in range(12):
        bm.faces.new((rings[-1][j], rings[-1][(j + 1) % 12], tip))
    bm.faces.new(list(reversed(rings[0])))
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new('dvFlame')
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(f'dvFlame{rng.randrange(10 ** 6)}', me)
    ob.matrix_world = matrix
    bpy.context.scene.collection.objects.link(ob)
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False


def flame(x, y, z, h, r):
    """A fire: three to five tongues of flame from one spot, of different heights, leaning apart."""
    for j in range(rng.randint(3, 5)):
        hh, rr = h * (1.0 if j == 0 else rng.uniform(0.35, 0.8)), r * (1.0 if j == 0 else rng.uniform(0.55, 0.85))
        ox, oy = (rng.uniform(-0.7, 0.7) * r for _ in range(2))
        tongue(rng.choice(FLAMES), hh, rr, Matrix.Translation(PL.p(x + ox, y + oy, z - 0.2)) @ Matrix.Rotation(rng.uniform(0.0, 2 * math.pi), 4, 'Z')
               @ Matrix.Rotation(rng.uniform(-0.22, 0.22), 4, 'X') @ Matrix.Rotation(rng.uniform(-0.22, 0.22), 4, 'Y'))


def far(x, y):
    """Whether (x, y) is on the far side of the pit, where the viewer sees into it."""
    return 0.21 * x + 0.98 * y > -2.0


def at_depth(a, d):
    """The point d metres in from the rim at angle a, and the ground's height there."""
    r = rim(a) - d
    x, y = r * math.cos(a), r * math.sin(a)
    return x, y, H(x, y)


for k in range(120):                              # all round the foot of the walls (only where they can be seen)
    a = 2 * math.pi * k / 120 + rng.uniform(-0.02, 0.02)
    x, y, z = at_depth(a, rng.uniform(SCREE + 0.2, SCREE + 1.8))
    if far(x, y):
        flame(x, y, z, rng.uniform(1.6, 4.6), rng.uniform(0.5, 0.9))
for _ in range(55):                               # out on the floor
    a, q = rng.uniform(0.0, 2 * math.pi), rng.uniform(0.0, R0 - SCREE - 2.5)
    x, y = q * math.cos(a), q * math.sin(a)
    if far(x, y):
        flame(x, y, H(x, y), rng.uniform(0.9, 3.4), rng.uniform(0.45, 0.85))
for _ in range(50):                               # up the scree
    a = rng.uniform(0.0, 2 * math.pi)
    x, y, z = at_depth(a, rng.uniform(WALL + 0.8, SCREE - 0.6))
    if far(x, y):
        flame(x, y, z, rng.uniform(1.0, 2.4), rng.uniform(0.3, 0.5))
for _ in range(36):                               # in cracks near the rim
    a = rng.uniform(0.0, 2 * math.pi)
    x, y, z = at_depth(a, rng.uniform(1.6, 2.4))
    if far(x, y):
        flame(x, y, z, rng.uniform(0.8, 1.6), rng.uniform(0.22, 0.35))
for k in range(4):                                # the glow thrown up the walls
    a = math.pi * (k + 0.5) / 4
    light = bpy.data.lights.new(f'dvGlow{k}', 'POINT')
    light.energy, light.color, light.shadow_soft_size = 1.5, (1.0, 0.45, 0.12), 3.0 * S
    ob = bpy.data.objects.new(f'dvGlow{k}', light)
    ob.matrix_world = Matrix.Translation(PL.p(12.0 * math.cos(a), 12.0 * math.sin(a) - 2.0, -DEEP + 8.0))
    bpy.context.scene.collection.objects.link(ob)

# ------------------------------------------------------------------ saxaul bushes on the sand
SAXAUL = material('dvSaxaul', '#8a946a', 0.9, vary='#7c875f', vary_scale=14)
BUSHES = []
for _ in range(70):
    a, q = rng.uniform(0.0, 2 * math.pi), rng.uniform(R0 + 4.0, PL.reach - 2.0)
    x, y = q * math.cos(a), q * math.sin(a)
    if q < rim(a) + 3.5:
        continue
    for _ in range(rng.randint(2, 4)):
        bx, by = x + rng.uniform(-0.9, 0.9), y + rng.uniform(-0.9, 0.9)
        BUSHES.append((PL.p(bx, by, H(bx, by) + 0.4), rng.uniform(0.45, 0.85) * S, 0.7))
blob_cloud('dvSaxaulBlobs', SAXAUL, BUSHES, subdivisions=2)

# ------------------------------------------------------------------ the viewing edge, the four-by-four and the yurt
MATS = {
    'post': material('dvPost', '#8c7a62', 0.85),
    'jeep': material('dvJeep', '#e9e8e3', 0.35, coat=0.6),
    'glass': material('dvGlass', '#36404a', 0.15),
    'tyre': material('dvTyre', '#2e2c2b', 0.9),
    'rack': material('dvRack', '#4a4c4f', 0.5, metallic=0.5),
    'felt': material('dvFelt', '#e6dfcf', 0.9, vary='#ddd5c3', vary_scale=40),
    'band': material('dvBand', '#4d6a8c', 0.7),
    'door': material('dvDoor', '#3f5f84', 0.7),
}
ROPE = []
for k in range(9):                                # the rope barrier along the viewing edge
    a = math.radians(-82.0 + 5.0 * k)
    q = rim(a) + 1.4
    x, y = q * math.cos(a), q * math.sin(a)
    z = H(x, y)
    K.box('post', x - 0.06, y - 0.06, x + 0.06, y + 0.06, z - 0.3, z + 0.95)
    ROPE.append(PL.p(x, y, z + 0.85))
tube('dvRope', MATS['post'], ROPE, 0.025 * S)


def frame(x, y, z, *turns):
    m = Matrix.Translation(Vector((*PL.xy(x, y), G + z * S)))
    for t in turns:
        m = m @ t
    return m @ Matrix.Translation(Vector((0.0, 0.0, -G)))


def build_at(m, make):
    """Builds make(kit) about the origin, then moves it all by m."""
    before = set(bpy.data.objects)
    kit = Kit(PL)
    make(kit)
    kit.build(MATS)
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = m @ ob.matrix_world


def jeep(kit):
    kit.box('jeep', -2.4, -0.95, 2.4, 0.95, 0.45, 1.45)
    kit.box('jeep', -2.3, -0.88, 1.0, 0.88, 1.43, 2.0)
    kit.box('glass', -2.2, -0.91, 0.95, 0.91, 1.5, 1.92)
    kit.box('glass', 0.95, -0.8, 1.02, 0.8, 1.5, 1.92)
    kit.box('rack', -2.2, -0.8, 0.8, 0.8, 2.0, 2.12)
    for x in (-1.5, 1.6):
        for y in (-0.88, 0.88):
            along = Matrix.Translation(PL.p(x, y, 0.4)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
            lathe(f'dvWheel{x}{y}', MATS['tyre'], [(0.4 * S, -0.14 * S), (0.4 * S, 0.14 * S), (0.0, 0.14 * S)], (0.0, 0.0, 0.0), segs=16, matrix=along)
    lathe('dvSpare', MATS['tyre'], [(0.38 * S, 0.0), (0.38 * S, 0.24 * S), (0.0, 0.24 * S)], (0.0, 0.0, 0.0), segs=16,
          matrix=Matrix.Translation(PL.p(-2.4, 0.0, 1.05)) @ Matrix.Rotation(-math.pi / 2, 4, 'Y'))


def yurt(kit):
    lathe('dvYurt', MATS['felt'], [(3.0 * S, -0.2 * S), (3.0 * S, 1.7 * S), (1.2 * S, 2.7 * S), (0.55 * S, 2.95 * S), (0.0, 2.95 * S)], PL.p(0.0, 0.0, 0.0), segs=32, smooth=True)
    lathe('dvYurtBand', MATS['band'], [(3.03 * S, 0.9 * S), (3.03 * S, 1.15 * S), (0.0, 1.15 * S)], PL.p(0.0, 0.0, 0.0), segs=32)
    kit.relief('door', 0.0, -3.0, 0.0, -1.0, -0.2, 0.08, [(-0.5, 0.0), (0.5, 0.0), (0.5, 1.5), (-0.5, 1.5)])


ja = math.radians(-50.0)
jx, jy = (rim(ja) + 7.5) * math.cos(ja), (rim(ja) + 7.5) * math.sin(ja)
build_at(frame(jx, jy, H(jx, jy), Matrix.Rotation(ja + 1.2, 4, 'Z')), jeep)
ya = math.radians(-118.0)
yx, yy = (rim(ya) + 7.0) * math.cos(ya), (rim(ya) + 7.0) * math.sin(ya)
build_at(frame(yx, yy, H(yx, yy), Matrix.Rotation(ya + math.pi / 2, 4, 'Z')), yurt)

# ------------------------------------------------------------------ visitors at the viewing edge, by the car and the yurt
spots = []
for deg, out in ((-78.0, 0.6), (-72.0, 0.7), (-64.0, 0.5), (-58.0, 0.8), (-46.0, 3.5), (-112.0, 4.0)):
    a = math.radians(deg)
    q = rim(a) + out
    spots.append((q * math.cos(a), q * math.sin(a), H(q * math.cos(a), q * math.sin(a))))
K.people(spots, PL.people_scale(1.0), seed=70458)

K.build(MATS)
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the pit turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('darvaza')
