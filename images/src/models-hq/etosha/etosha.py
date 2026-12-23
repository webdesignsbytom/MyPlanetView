# Etosha National Park in the high-quality look (hq.py, parts.py), laid out in metres: Okaukuejo's
# waterhole on the edge of the great white salt pan, its still water ringed by trampled wet mud and pale
# calcrete, the cracked white pan stretching away behind, the dry grassland round it; the animals come
# down to drink: elephants white with calcrete dust, drinking with their trunks curled into the water, a
# calf between them; a giraffe splayed to drink and another standing by; zebras in their stripes, heads
# down at the water's edge; springbok, tan and white, drinking and watching; mopane bushes and trees at
# the sides; and in front the camp's low curving stone viewing wall, its thatched shelter over benches,
# visitors watching from behind it, and its floodlights on their poles.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P etosha.py -- etosha-1024.png 1024 etosha.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
PL = Plan(0.09)
S = PL.S
rng = random.Random(1878)

AS = 1.5                          # animals drawn larger than life, as the people are, so they read beside them

M['etMudWet'] = material('etMudWet', '#7a7062', 0.3, vary='#6f665a', vary_scale=12, bump=0.3, bump_scale=300, coat=0.2)
M['etCalcrete'] = material('etCalcrete', '#c9c1b0', 0.9, vary='#bdb4a2', vary_scale=10, bump=0.5, bump_scale=300)
M['etGround'] = material('etGround', '#c8b48a', 0.95, vary='#bca67c', vary_scale=14, bump=0.5, bump_scale=400)
M['etPan'] = material('etPan', '#ece7dc', 0.85, vary='#ddd6c7', vary_scale=6, bump=0.25, bump_scale=400)
M['etSide1'] = material('etSide1', '#b5a383', 0.95, vary='#a89676', vary_scale=20, bump=0.4, bump_scale=300)
M['etSide2'] = material('etSide2', '#a08e70', 0.95, vary='#948266', vary_scale=20, bump=0.4, bump_scale=300)
M['etWaterCut'] = material('etWaterCut', '#5f7470', 0.3, vary='#667a76', vary_scale=8, coat=0.2)
M['etElephant'] = material('etElephant', '#a8a196', 0.85, vary='#9a9388', vary_scale=30, bump=0.5, bump_scale=250)
M['etTusk'] = material('etTusk', '#efe8d8', 0.5)
M['etGiraffeLeg'] = material('etGiraffeLeg', '#e6d6b4', 0.7)
M['etDark'] = material('etDark', '#2a2622', 0.6)
M['etSpringbok'] = material('etSpringbok', '#c48a55', 0.7, vary='#b97f4c', vary_scale=20)
M['etWhite'] = material('etWhite', '#f1ece2', 0.7)
M['etHorn'] = material('etHorn', '#3a332c', 0.5)
M['etEye'] = material('etEye', '#141210', 0.3)
M['etMopane'] = material('etMopane', '#7f8c45', 0.85, vary='#8f9a4e', vary_scale=40, bump=0.6, bump_scale=300)
M['etMopaneDry'] = material('etMopaneDry', '#a89a52', 0.85, vary='#b6a75c', vary_scale=40, bump=0.6, bump_scale=300)
M['etBark'] = material('etBark', '#6e6252', 0.9, vary='#605546', vary_scale=40, bump=0.5, bump_scale=200)
M['etTuft'] = material('etTuft', '#d7c08a', 0.95, vary='#c9b07a', vary_scale=40)
M['etWall'] = rubble('etWall', '#bfb39c', '#8c8170', 0.45, 0.3, S, vary='#ada08a', joint=0.12)
M['etCoping'] = material('etCoping', '#d4ccbb', 0.85, vary='#c8c0ae', vary_scale=20)
M['etThatch'] = thatch('etThatch', '#b49c6a', '#7f6c48')
M['etTimber'] = material('etTimber', '#7a6248', 0.85)
M['etSteel'] = material('etSteel', '#8e9296', 0.4, metallic=0.7)
M['etLamp'] = material('etLamp', '#f4f1e6', 0.3)


def pond(name):
    """The waterhole's still water: glossy, its colour following the mesh's 'depth', muddy at the edge,
    grey-green out in the middle."""
    mat = material(name, '#6d7f78', 0.12, bump=0.04, bump_scale=60, coat=0.2)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    att = n.new('ShaderNodeAttribute')
    att.attribute_name = 'depth'
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin('#8b8370')
    els[1].position, els[1].color = 1.0, lin('#4f6e6c')
    els.new(0.25).color = lin('#6c7a6c')
    l.new(att.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


def bands(name, light, dark, period_m, heading, axis='X', mark=0.5, distortion=1.2):
    """Black and white bands `period_m` apart: across an animal turned to `heading` (axis X), or round
    its legs (axis Z)."""
    mat = material(name, light, 0.7)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    coord = n.new('ShaderNodeTexCoord')
    mapping = n.new('ShaderNodeMapping')
    mapping.inputs['Rotation'].default_value = (0.0, 0.0, -heading)
    l.new(coord.outputs['Object'], mapping.inputs['Vector'])
    tex = n.new('ShaderNodeTexWave')
    tex.bands_direction = axis
    tex.inputs['Scale'].default_value = 0.314 / (period_m * S)
    tex.inputs['Distortion'].default_value = distortion
    tex.inputs['Detail'].default_value = 1.0
    l.new(mapping.outputs['Vector'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin(light)
    els[1].position, els[1].color = mark, lin(dark)
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['etWater'] = pond('etWater')


def patches(name, base, line, cell_m, width=0.14):
    """A giraffe's coat: brown patches parted by broad cream lines (voronoi cells `cell_m` across)."""
    mat = material(name, base, 0.7)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    coord = n.new('ShaderNodeTexCoord')
    tex = n.new('ShaderNodeTexVoronoi')
    tex.feature = 'DISTANCE_TO_EDGE'
    tex.inputs['Scale'].default_value = 1.0 / (cell_m * S)
    l.new(coord.outputs['Object'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin(line)
    els[1].position, els[1].color = width, lin(base)
    l.new(tex.outputs['Distance'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['etGiraffe'] = patches('etGiraffe', '#a65f2a', '#eee2c4', 0.75)
M['etZebraLeg'] = bands('etZebraLeg', '#f2efe8', '#1c1b1a', 0.2, 0.0, 'Z', 0.55)


# ------------------------------------------------------------------ the waterhole, the pan, the ground
def hole_r(a):
    return 6.6 + 0.8 * math.sin(3 * a + 1.0) + 0.5 * math.sin(5 * a + 2.0)


def edge_d(x, y):
    """How far a point is from the waterhole's water (negative in it)."""
    return math.hypot(x, y) - hole_r(math.atan2(y, x))


def pan_d(x, y):
    """How far into the white pan a point is (negative outside it)."""
    u, v = 0.707 * (x + y), 0.707 * (y - x)                               # back, away from the camera, and across
    return u - (10.5 + 1.0 * math.sin(v / 4.0) + 0.01 * v * v)


def nz2(x, y, f, seed):
    return noise.noise(Vector((x * f, y * f, seed)))


def height(x, y):
    d = edge_d(x, y)
    if d < 0.0:
        return 0.0
    z = 0.35 * sst(0.0, 4.0, d) + 0.1 * sst(4.0, 12.0, d) + 0.06 * nz2(x, y, 0.3, 1.0) * sst(1.0, 4.0, d)
    return z - 0.2 * sst(-1.5, 1.5, pan_d(x, y))


def pick(z, nz, x, y):
    mx, my = x / S, y / S
    d = edge_d(mx, my)
    if d < 0.0:
        return 0
    if d < 1.2 + 0.3 * nz2(mx, my, 0.6, 3.0):
        return 1
    if pan_d(mx, my) > 0.3 * nz2(mx, my, 0.4, 5.0):
        return 4
    if d < 5.0 + 1.2 * nz2(mx, my, 0.25, 4.0):
        return 2
    return 3


def side(z, x, y):
    if z > -1.1 * S and edge_d(x / S, y / S) < 0.0:
        return 7
    return 5 if int(z / S / 0.6) % 2 == 0 else 6


land = ground_tile(lambda x, y: height(x / S, y / S) * S, [M['etWater'], M['etMudWet'], M['etCalcrete'], M['etGround'], M['etPan'], M['etSide1'], M['etSide2'],
                                                            M['etWaterCut']], pick, rings=320, segs=1000, side=side, side_rows=10)
depth = land.data.color_attributes.new('depth', 'FLOAT_COLOR', 'POINT')
for v, c in zip(land.data.vertices, depth.data):
    k = min(1.0, max(0.0, -edge_d(v.co.x / S, v.co.y / S) / 5.0))
    c.color = (k, k, k, 1.0)
K = Kit(PL)


def pipe(bm, pts, r0, r1, sides=8):
    """A tapering round pipe along world points into a shared mesh, its radii in metres."""
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = t.cross(Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))).normalized()
        b = t.cross(a)
        r = (r0 + (r1 - r0) * i / (len(pts) - 1)) * S
        rings.append([bm.verts.new(p + (a * math.cos(2 * math.pi * k / sides) + b * math.sin(2 * math.pi * k / sides)) * r) for k in range(sides)])
    for ra, rb in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new((ra[k], ra[j], rb[j], rb[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


class Body:
    """An animal's frame: (along back from its front, across to its left, up) in metres, scaled by AS
    and `k`, to world points."""

    def __init__(self, x, y, heading, k):
        self.x, self.y, self.k = x, y, k * AS
        self.fx, self.fy = math.cos(heading), math.sin(heading)
        self.sx, self.sy = -self.fy, self.fx
        self.z0 = height(x - self.fx * self.k, y - self.fy * self.k)

    def p(self, s, a, z):
        k = self.k
        return PL.p(self.x - self.fx * s * k + self.sx * a * k, self.y - self.fy * s * k + self.sy * a * k, self.z0 + z * k)

    def loft(self, name, mat, secs, n=14, belly=0.85):
        """The body lofted round its spine: sections (along, half-width, half-height, height of the middle)."""
        bm = bmesh.new()
        rings = []
        for s, hw, hh, zc in secs:
            ring = []
            for j in range(n):
                c, sn = math.cos(2 * math.pi * j / n), math.sin(2 * math.pi * j / n)
                ring.append(bm.verts.new(self.p(s, hw * c, zc + hh * sn * (belly if sn < 0 else 1.0))))
            rings.append(ring)
        for a_, b_ in zip(rings, rings[1:]):
            for j in range(n):
                i = (j + 1) % n
                bm.faces.new((a_[j], a_[i], b_[i], b_[j]))
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
        finish(name, bm, mat, smooth_all=True)

    def limb(self, key, pts, r0, r1, sides=8):
        pipe(LIMBS.setdefault(key, bmesh.new()), [self.p(*q) for q in pts], r0 * self.k, r1 * self.k, sides)

    def flap(self, key, centre, along, up, side_, tilt=0.35):
        """A flat oval flap (an ear) standing out from the side of the head."""
        bm = LIMBS.setdefault(key, bmesh.new())
        s0, a0, z0 = centre
        ring = [bm.verts.new(self.p(s0 + along * math.cos(t), a0 + side_ * (tilt * along * (1 + math.cos(t))), z0 + up * math.sin(t)))
                for t in [2 * math.pi * j / 16 for j in range(16)]]
        bm.faces.new(ring)

    def dot(self, key, q, r, squat=1.0):
        DOTS.setdefault(key, []).append((self.p(*q), r * self.k * S, squat))


LIMBS, DOTS = {}, {}


def toward_water(a, off):
    """A spot `off` metres back from the water's edge at angle a (degrees) round the waterhole, and the
    heading facing the water."""
    a = math.radians(a)
    r = hole_r(a) + off
    return r * math.cos(a), r * math.sin(a), a + math.pi


# ------------------------------------------------------------------ the elephants
ELE = [(0.0, 0.3, 0.35, 1.95), (0.15, 0.5, 0.6, 2.3), (0.45, 0.58, 0.68, 2.42), (0.75, 0.56, 0.66, 2.3), (1.0, 0.7, 0.85, 2.12), (1.4, 0.82, 0.95, 2.05),
       (2.2, 0.86, 0.98, 2.0), (3.0, 0.8, 0.92, 1.98), (3.5, 0.62, 0.76, 1.98), (3.75, 0.3, 0.4, 2.0)]


def elephant(name, a, r, k):
    """An elephant drinking: its barrel body and domed head, its great ears, its trunk curled down into
    the water, its tusks, its four pillar legs and its tail."""
    x, y, h = toward_water(a, r)
    B = Body(x, y, h, k)
    B.loft(name, M['etElephant'], ELE)
    for s, side_ in ((1.4, 1), (1.4, -1), (3.0, 1), (3.0, -1)):
        B.limb('etElephant', [(s, side_ * 0.48, 1.7), (s, side_ * 0.5, 0.9), (s + 0.05, side_ * 0.5, -0.05)], 0.32, 0.3, 10)
    for side_ in (1, -1):
        B.flap('etElephant', (0.95, side_ * 0.62, 2.25), 0.55, 0.75, side_)
        B.dot('etEye', (0.3, side_ * 0.5, 2.35), 0.045)
        if k > 0.7:
            B.limb('etTusk', [(0.12, side_ * 0.22, 1.75), (-0.2, side_ * 0.26, 1.5), (-0.5, side_ * 0.22, 1.62)], 0.065, 0.035)
    B.limb('etElephant', [(0.02, 0.0, 1.95), (-0.3, 0.0, 1.55), (-0.55, 0.0, 0.9), (-0.62, 0.0, 0.35), (-0.55, 0.0, -0.08)], 0.19, 0.09, 10)
    B.limb('etElephant', [(3.72, 0.0, 2.05), (3.82, 0.0, 1.5), (3.84, 0.0, 1.05)], 0.045, 0.035, 6)


elephant('etEle0', 25, 0.4, 1.0)
elephant('etEle1', 70, 0.4, 0.95)
elephant('etEleCalf', 47, 0.35, 0.55)


# ------------------------------------------------------------------ the giraffes
GIR = [(0.0, 0.2, 0.28, 2.05), (0.3, 0.3, 0.42, 2.0), (0.9, 0.3, 0.4, 1.9), (1.4, 0.26, 0.35, 1.8), (1.62, 0.1, 0.14, 1.8)]


def giraffe(name, a, r, drink):
    """A giraffe: its short sloping body on long legs, its long neck and small head with its ossicones;
    drinking, its front legs splayed wide and its neck bowed down to the water."""
    x, y, h = toward_water(a, r)
    B = Body(x, y, h, 1.0)
    secs = [(s, hw, hh, zc - 0.45 * (1 - s / 1.62)) for s, hw, hh, zc in GIR] if drink else GIR
    B.loft(name, M['etGiraffe'], secs)
    for s, side_ in ((0.25, 1), (0.25, -1), (1.35, 1), (1.35, -1)):
        if s < 1 and drink:
            B.limb('etGiraffeLeg', [(s, side_ * 0.18, 1.55), (s - 0.1, side_ * 0.55, 0.8), (s - 0.15, side_ * 0.85, -0.03)], 0.075, 0.06)
        else:
            B.limb('etGiraffeLeg', [(s, side_ * 0.18, 1.7), (s, side_ * 0.19, 0.8), (s, side_ * 0.19, -0.03)], 0.075, 0.06)
    if drink:
        neck = [(0.1, 0.0, 1.85), (-0.4, 0.0, 1.45), (-0.9, 0.0, 0.85), (-1.25, 0.0, 0.35)]
        head = [(-1.25, 0.0, 0.35), (-1.45, 0.0, 0.08), (-1.52, 0.0, -0.05)]
    else:
        neck = [(0.1, 0.0, 2.2), (-0.35, 0.0, 3.0), (-0.65, 0.0, 3.8), (-0.8, 0.0, 4.35)]
        head = [(-0.8, 0.0, 4.35), (-1.1, 0.0, 4.3), (-1.3, 0.0, 4.15)]
    B.limb('etGiraffe', neck, 0.19, 0.1)
    B.limb('etGiraffe', head, 0.11, 0.06)
    hx, hy, hz = head[0]
    up = -1 if drink else 1
    for side_ in (1, -1):
        B.limb('etDark', [(hx, side_ * 0.05, hz + up * 0.05), (hx + 0.02, side_ * 0.06, hz + up * 0.2)], 0.025, 0.02, 6)
        B.dot('etEye', (hx - 0.12, side_ * 0.08, hz + up * 0.02), 0.025)
    B.limb('etGiraffe', [(1.6, 0.0, 1.85), (1.68, 0.0, 1.3), (1.7, 0.0, 1.0)], 0.03, 0.025, 6)


giraffe('etGiraffe0', -40, 1.6, True)
giraffe('etGiraffe1', -14, 4.0, False)


# ------------------------------------------------------------------ the zebras
ZEB = [(0.0, 0.2, 0.28, 1.05), (0.25, 0.26, 0.34, 1.05), (0.8, 0.27, 0.33, 1.0), (1.3, 0.25, 0.33, 1.05), (1.55, 0.13, 0.18, 1.1)]


def zebra(name, a, r, drink, seed):
    """A zebra: its horse's body and neck in black and white stripes, its legs banded round, its mane,
    muzzle and tail tuft dark; drinking, its head down to the water."""
    x, y, h = toward_water(a, r)
    B = Body(x, y, h, 1.0)
    coat = bands(name + 'Coat', '#f2efe8', '#1c1b1a', 0.24, h, 'X', 0.55, 1.5 + seed * 0.2)
    B.loft(name, coat, ZEB)
    for s, side_ in ((0.25, 1), (0.25, -1), (1.3, 1), (1.3, -1)):
        B.limb('etZebraLeg', [(s, side_ * 0.14, 0.85), (s, side_ * 0.15, 0.4), (s, side_ * 0.15, -0.03)], 0.065, 0.045)
    if drink:
        neck = [(0.05, 0.0, 1.2), (-0.3, 0.0, 0.8), (-0.6, 0.0, 0.38)]
        head = [(-0.6, 0.0, 0.38), (-0.78, 0.0, 0.08), (-0.82, 0.0, -0.02)]
    else:
        neck = [(0.05, 0.0, 1.25), (-0.25, 0.0, 1.6), (-0.42, 0.0, 1.82)]
        head = [(-0.42, 0.0, 1.85), (-0.65, 0.0, 1.7), (-0.82, 0.0, 1.5)]
    ZEBRAS.append((B, neck, head, coat))
    B.dot('etDark', head[-1], 0.075, 0.9)
    B.dot('etDark', (1.56, 0.0, 1.12), 0.04)
    B.limb('etDark', [(1.55, 0.0, 1.12), (1.62, 0.0, 0.8), (1.64, 0.0, 0.55)], 0.03, 0.05, 6)
    B.limb('etDark', [(q[0] + 0.03, 0.0, q[2] + 0.13) for q in neck], 0.04, 0.03, 6)
    hx, hy, hz = head[0]
    for side_ in (1, -1):
        B.limb('etWhite', [(hx + 0.04, side_ * 0.05, hz + 0.08), (hx + 0.08, side_ * 0.08, hz + 0.25)], 0.04, 0.015, 6)
        B.dot('etEye', ((hx + head[1][0]) / 2, side_ * 0.09, (hz + head[1][2]) / 2 + 0.05), 0.022)


ZEBRAS = []
for k, (a, r, drink) in enumerate(((115, 0.5, True), (131, 0.5, True), (147, 0.5, True), (163, 0.5, True), (100, 4.0, False))):
    zebra(f'etZebra{k}', a, r, drink, k)
for k, (B, neck, head, coat) in enumerate(ZEBRAS):
    bm = bmesh.new()
    pipe(bm, [B.p(*q) for q in neck], 0.16 * B.k, 0.12 * B.k)
    pipe(bm, [B.p(*q) for q in head], 0.12 * B.k, 0.075 * B.k)
    finish(f'etZebra{k}Neck', bm, coat, smooth_all=True)


# ------------------------------------------------------------------ the springbok
SPR = [(0.0, 0.12, 0.17, 0.66), (0.2, 0.15, 0.2, 0.66), (0.6, 0.15, 0.19, 0.66), (0.85, 0.13, 0.17, 0.7), (0.98, 0.06, 0.08, 0.72)]


def springbok(name, x, y, heading, drink):
    """A springbok: tan back and white belly, a dark band between, slender legs, white face and its
    lyre-shaped horns; drinking, its head down to the water."""
    B = Body(x, y, heading, 1.0)
    B.loft(name, M['etSpringbok'], SPR, 12)
    B.loft(name + 'Belly', M['etWhite'], [(s, hw * 0.96, hh * 0.85, zc - 0.07) for s, hw, hh, zc in SPR[1:-1]], 12)
    for s, side_ in ((0.15, 1), (0.15, -1), (0.85, 1), (0.85, -1)):
        B.limb('etWhite', [(s, side_ * 0.08, 0.55), (s, side_ * 0.08, 0.25), (s, side_ * 0.08, -0.03)], 0.035, 0.025, 6)
    if drink:
        neck = [(0.05, 0.0, 0.72), (-0.15, 0.0, 0.4), (-0.3, 0.0, 0.12)]
        head = [(-0.3, 0.0, 0.12), (-0.42, 0.0, -0.02)]
    else:
        neck = [(0.05, 0.0, 0.72), (-0.12, 0.0, 0.95), (-0.18, 0.0, 1.05)]
        head = [(-0.18, 0.0, 1.05), (-0.38, 0.0, 0.92)]
    B.limb('etSpringbok', neck, 0.075, 0.055)
    B.limb('etWhite', head, 0.065, 0.035)
    hx, hy, hz = head[0]
    up = -1 if drink else 1
    for side_ in (1, -1):
        B.limb('etHorn', [(hx + 0.02, side_ * 0.04, hz + up * 0.06), (hx + 0.04, side_ * 0.08, hz + up * 0.2), (hx - 0.02, side_ * 0.05, hz + up * 0.3)], 0.018, 0.01, 6)
        B.dot('etEye', (hx - 0.08, side_ * 0.055, hz + up * 0.02), 0.018)


for k, (a, r, drink) in enumerate(((-65, 0.45, True), (-80, 0.45, True), (-95, 0.45, True), (2, 0.5, True), (-108, 2.5, False), (-58, 4.5, False))):
    springbok(f'etSpringbok{k}', *toward_water(a, r), drink)
for k, (x, y, hd) in enumerate(((11.3, 7.1, 200), (7.3, 10.8, -60))):
    springbok(f'etSpringbokOut{k}', x, y, math.radians(hd), False)


# ------------------------------------------------------------------ mopane
WALL_R = 12.3


def in_front(x, y):
    """In the viewing area: by the wall and behind it, in front of the camera."""
    a = math.degrees(math.atan2(y, x))
    return (a < -85.0 or a > 175.0) and math.hypot(x, y) > WALL_R - 1.8


def mopane(x, y, h, r, tr):
    """A mopane tree: its trunk forking into a few boughs, its crown of olive leaves, some going yellow."""
    z = height(x, y)
    top = Vector((x + tr.uniform(-0.3, 0.3), y + tr.uniform(-0.3, 0.3), z + h * 0.55))
    pipe(LIMBS.setdefault('etBark', bmesh.new()), [PL.p(x, y, z - 0.3), PL.p(*top)], 0.22, 0.16, 7)
    for j in range(3):
        a = 2 * math.pi * j / 3 + tr.uniform(-0.4, 0.4)
        end = top + Vector((math.cos(a) * r * 0.5, math.sin(a) * r * 0.5, h * 0.3))
        pipe(LIMBS['etBark'], [PL.p(*top), PL.p(*end)], 0.12, 0.07, 6)
        for i in range(3):
            CROWNS[tr.choice(('etMopane', 'etMopane', 'etMopaneDry'))].append((PL.p(end.x + tr.uniform(-0.8, 0.8), end.y + tr.uniform(-0.8, 0.8), end.z + tr.uniform(-0.2, 0.5)),
                                                                                r * tr.uniform(0.38, 0.5) * S, 0.7))


CROWNS = {'etMopane': [], 'etMopaneDry': []}
for a, r, h, cr in ((95, 13.0, 5.0, 2.2), (0, 13.0, 4.6, 2.1), (165, 12.8, 4.6, 2.1), (-62, 13.0, 4.2, 2.0)):
    mopane(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), h, cr, rng)
placed = 0
while placed < 14:
    x, y = rng.uniform(-16.0, 16.0), rng.uniform(-16.0, 16.0)
    if edge_d(x, y) < 5.5 or PL.r(x, y) > PL.reach - 2.6 or pan_d(x, y) > -1.0 or in_front(x, y):
        continue
    for j in range(rng.randint(2, 4)):
        bx, by = x + rng.uniform(-1.0, 1.0), y + rng.uniform(-1.0, 1.0)
        rr = rng.uniform(0.6, 1.1)
        CROWNS[rng.choice(('etMopane', 'etMopane', 'etMopaneDry'))].append((PL.p(bx, by, height(bx, by) + rr * 0.5), rr * S, 0.75))
    placed += 1
for mat, blobs in CROWNS.items():
    blob_cloud(mat + 'Crowns', M[mat], blobs, subdivisions=2)


# ------------------------------------------------------------------ the viewing wall, its shelter and the floodlights
pts = [(WALL_R * math.cos(math.radians(a)), WALL_R * math.sin(math.radians(a))) for a in range(-177, -92, 4)]
for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ang = math.atan2(y1 - y0, x1 - x0)
    L = math.hypot(x1 - x0, y1 - y0) + 0.05
    z = height(cx, cy)
    K.turned_box('wall', cx, cy, L, 0.5, z - 0.3, z + 1.05, ang)
    K.turned_box('coping', cx, cy, L, 0.62, z + 1.05, z + 1.15, ang)


def behind(a, r):
    a = math.radians(a)
    return r * math.cos(a), r * math.sin(a)


SH = behind(-135, WALL_R + 1.5)                                         # the thatched shelter over the benches, along the wall
shz = height(*SH)
TX, TY = math.cos(math.radians(-45)), math.sin(math.radians(-45))
NX, NY = math.cos(math.radians(-135)), math.sin(math.radians(-135))


def shelter_p(a, b, z):
    return PL.p(SH[0] + TX * a + NX * b, SH[1] + TY * a + NY * b, z)


for a in (-2.6, 0.0, 2.6):
    for b in (-1.0, 1.0):
        cylinder(f'etShelterPost{a}{b}', M['etTimber'], 0.1 * S, 2.6 * S, shelter_p(a, b, shz - 0.2), segs=8)
roof = bmesh.new()
lo = [roof.verts.new(shelter_p(a * 3.2, b * 1.6, shz + 2.4)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
ridge = [roof.verts.new(shelter_p(a * 1.8, 0.0, shz + 3.4)) for a in (-1, 1)]
roof.faces.new((lo[0], lo[1], ridge[1], ridge[0]))
roof.faces.new((lo[2], lo[3], ridge[0], ridge[1]))
roof.faces.new((lo[1], lo[2], ridge[1]))
roof.faces.new((lo[3], lo[0], ridge[0]))
roof.faces.new(list(reversed(lo)))
finish('etShelterRoof', roof, M['etThatch'], smooth_sides=False)
for a in (-146, -135, -124):
    bx, by = behind(a, WALL_R + 1.2)
    K.turned_box('bench', bx, by, 1.8, 0.45, height(bx, by) + 0.4, height(bx, by) + 0.48, math.radians(a + 90))
    for e in (-0.75, 0.75):
        lx, ly = bx + e * math.cos(math.radians(a + 90)), by + e * math.sin(math.radians(a + 90))
        K.turned_box('bench', lx, ly, 0.08, 0.4, height(lx, ly), height(lx, ly) + 0.4, math.radians(a + 90))
for a in (-181, -89):
    fx_, fy_ = behind(a, WALL_R + 0.8)
    fz = height(fx_, fy_)
    cylinder(f'etFloodPole{a}', M['etSteel'], 0.09 * S, 8.5 * S, PL.p(fx_, fy_, fz - 0.2), segs=8)
    for e in (-0.4, 0.4):
        K.turned_box('lamp', fx_ + e * math.cos(math.radians(a + 90)), fy_ + e * math.sin(math.radians(a + 90)), 0.35, 0.3, fz + 8.0, fz + 8.4, math.radians(a + 90))


# ------------------------------------------------------------------ grass
tufts = bmesh.new()
placed = 0
while placed < 700:
    x, y = rng.uniform(-16.5, 16.5), rng.uniform(-16.5, 16.5)
    if PL.r(x, y) > PL.reach - 0.6 or edge_d(x, y) < 4.0 or pan_d(x, y) > -0.5 or in_front(x, y):
        continue
    z = height(x, y) - 0.04
    h, r = rng.uniform(0.3, 0.55), rng.uniform(0.2, 0.35)
    for j in range(6):
        a = 2 * math.pi * j / 6 + rng.uniform(-0.3, 0.3)
        ca, sa = math.cos(a), math.sin(a)
        tufts.faces.new((tufts.verts.new(PL.p(x + ca * 0.06 - sa * 0.04, y + sa * 0.06 + ca * 0.04, z)), tufts.verts.new(PL.p(x + ca * 0.06 + sa * 0.04, y + sa * 0.06 - ca * 0.04, z)),
                         tufts.verts.new(PL.p(x + ca * r, y + sa * r, z + h))))
    placed += 1
finish('etTufts', tufts, M['etTuft'], smooth_sides=False)

for key, bm in LIMBS.items():
    finish(key + 'Limbs', bm, M[key], smooth_sides=True)
for key, blobs in DOTS.items():
    blob_cloud(key + 'Dots', M[key], blobs, subdivisions=1)

# ------------------------------------------------------------------ the visitors
spots = [behind(a, r) for a, r in ((-170, 13.1), (-160, 13.0), (-151, 13.2), (-140, 13.1), (-129, 13.0), (-118, 13.2), (-106, 13.1), (-132, 14.1))]
K.people([(x, y, height(x, y)) for x, y in spots], PL.people_scale(), seed=1878)
K.build({'wall': M['etWall'], 'coping': M['etCoping'], 'bench': M['etTimber'], 'lamp': M['etLamp']})
render('etosha')
