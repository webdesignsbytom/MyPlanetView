# Wadi Rum (Jordan) in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres with the relief
# squeezed as a museum model: a red-sand wadi running into the picture between sandstone jebels that fill the
# tile. At the back a massif of seven buttresses (the Seven Pillars), its higher domes behind them; on the left
# and the right more jebels close the valley. Each jebel is built ring by ring as real rock: a dark granite
# foot flaring out in rounded blocks; the red Umm Ishrin sandstone over it in beds that step out and in as real
# ledges, each with a weathered notch at its foot and an overhang above that; a bench where the cream Disi
# sandstone begins, its sheer faces fluted; lumpy "melting" domes on top, split into lobes by the joints.
# Vertical joints, chimneys and siqs cut the faces from foot to dome; desert varnish streaks the walls; sand
# lies on the ledges. Scree aprons of fallen blocks lie at every foot, and a red dune climbs the back massif.
# In the valley the Um Fruth rock bridge stands on its outcrop: one rock, its span layered and weathered, its
# underside rough, a visitor on top. The floor is red sand in dunes and ripples with rock outcrops, acacias and
# scrub; a Bedouin camp of black goat-hair tents (poles, guy ropes, a divider, rugs and cushions, a fire with
# its coffee pots); a camel caravan with riders, couched camels by the camp; a 4x4 with its tracks in the sand
# and visitors beside it. The ground is one piece with its base (ground_tile), every rise down inside the rim.
# Run: blender -b --factory-startup -P wadi-rum.py -- wadi-rum-1024.png 1024 wadi-rum.blend [samples]
import os
import sys
import math
import random
import bisect
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import Kit
from scenery import _block, _mesh, _stone
from mathutils import Vector, Matrix, Euler
from mathutils import noise as mnoise
from mathutils.bvhtree import BVHTree

setup(base=False)
S = 0.0155
PL = Plan(S)
K = Kit(PL)
REACH = PL.reach
rng = random.Random(7071)
CA, SA = math.cos(math.radians(32.0)), math.sin(math.radians(32.0))
TAU = 2.0 * math.pi
SCENE = bpy.context.scene


# ------------------------------------------------------------------ the plan: u across the view, v away from the camera
def XY(u, v):
    return (CA * u + SA * v, -SA * u + CA * v)


def UV(x, y):
    return (CA * x - SA * y, SA * x + CA * y)


def P(u, v, z):
    return PL.p(*XY(u, v), z)


def nz(x, y, z=0.0):
    return mnoise.noise(Vector((x, y, z)))


def mixc(a, b, t):
    t = min(1.0, max(0.0, t))
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(4))


def angd(a, b):
    return abs((a - b + math.pi) % TAU - math.pi)


def seg_d(u, v, pts):
    best = 1e9
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        du, dv = u1 - u0, v1 - v0
        t = max(0.0, min(1.0, ((u - u0) * du + (v - v0) * dv) / (du * du + dv * dv)))
        best = min(best, math.hypot(u - u0 - t * du, v - v0 - t * dv))
    return best


# ------------------------------------------------------------------ materials
def nodes(mat):
    return mat.node_tree.nodes, mat.node_tree.links


def mix_in(mat, fac, colour, blend='MIX'):
    n, l = nodes(mat)
    base_ = n['Principled BSDF'].inputs['Base Color']
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    m.blend_type = blend
    l.new(fac, m.inputs['Factor'])
    if base_.links:
        l.new(base_.links[0].from_socket, m.inputs[6])
    else:
        m.inputs[6].default_value = base_.default_value
    m.inputs[7].default_value = lin(colour)
    l.new(m.outputs[2], base_)


def ranged(mat, src, lo, hi, amount):
    n, l = nodes(mat)
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(src, r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
    r.inputs['To Max'].default_value = amount
    return r.outputs['Result']


def tex(mat, size, stretch=1.0, detail=3.0, shift=0.0, local=False):
    """Noise over the model, its features about `size` metres across and `stretch` times as tall."""
    n, l = nodes(mat)
    mp = n.new('ShaderNodeMapping')
    k = 1.0 if local else S
    mp.inputs['Scale'].default_value = (1.0 / (size * k), 1.0 / (size * k), 1.0 / (size * stretch * k))
    mp.inputs['Location'].default_value = (shift, 2.0 * shift, 0.5 * shift)
    if local:
        l.new(n.new('ShaderNodeTexCoord').outputs['Object'], mp.inputs['Vector'])
    else:
        l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs['Vector'])
    t = n.new('ShaderNodeTexNoise')
    t.inputs['Detail'].default_value = detail
    l.new(mp.outputs['Vector'], t.inputs['Vector'])
    return t.outputs['Fac']


def product(mat, a, b):
    n, l = nodes(mat)
    m = n.new('ShaderNodeMath')
    m.operation = 'MULTIPLY'
    l.new(a, m.inputs[0])
    l.new(b, m.inputs[1])
    return m.outputs[0]


def attr(mat, name, out='Fac'):
    a = mat.node_tree.nodes.new('ShaderNodeAttribute')
    a.attribute_type = 'GEOMETRY'
    a.attribute_name = name
    return a.outputs[out]


def facing_up(mat, lo, hi, amount):
    n, l = nodes(mat)
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Normal'], sep.inputs[0])
    return ranged(mat, sep.outputs['Z'], lo, hi, amount)


def local_z(mat, lo, hi, amount):
    n, l = nodes(mat)
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs[0])
    return ranged(mat, sep.outputs['Z'], lo, hi, amount)


def rock_material():
    """Sandstone and granite: the colour each vertex carries (its bed, its zone), mottled, broad weathered
    patches, desert varnish in long dark streaks, pale runnels, sand lying on the ledges, dark in its cracks."""
    mat = material('wrRock', '#b06a48', 0.9, bump=0.5, bump_scale=1.0 / (0.6 * S))
    n, l = nodes(mat)
    l.new(attr(mat, 'rock', 'Color'), n['Principled BSDF'].inputs['Base Color'])
    mix_in(mat, ranged(mat, tex(mat, 1.6, 1.0, 4.0, 1.0), 0.42, 0.7, 0.5), '#8a6250', 'MULTIPLY')
    mix_in(mat, ranged(mat, tex(mat, 15.0, 1.0, 2.0, 2.0), 0.52, 0.68, 0.35), '#dd9e6c')
    mix_in(mat, product(mat, ranged(mat, tex(mat, 1.0, 14.0, 2.0, 3.0), 0.55, 0.66, 0.8),
                        ranged(mat, tex(mat, 10.0, 2.0, 2.0, 4.0), 0.45, 0.6, 1.0)), '#4a2f26')
    mix_in(mat, ranged(mat, tex(mat, 1.4, 9.0, 2.0, 5.0), 0.62, 0.72, 0.35), '#efd6b0')
    mix_in(mat, product(mat, facing_up(mat, 0.62, 0.88, 0.85), attr(mat, 'wall')), '#d4834e')
    return cavity(mat, 1.5 * S, 0.34)


def sand_material():
    """Wadi Rum's red sand: paler on the dunes, darker and stony on the scree, packed in the tyre tracks,
    rippled by the wind (a fine ripple in the shading over the ripples the ground carries)."""
    mat = material('wrSand', '#c9713f', 0.94, vary='#d6844f', vary_scale=1.0 / (16.0 * S), bump=0.25, bump_scale=1.0 / (0.3 * S))
    mix_in(mat, ranged(mat, tex(mat, 5.0, 1.0, 3.0, 21.0), 0.56, 0.7, 0.3), '#bf6b3d')
    mix_in(mat, ranged(mat, attr(mat, 'pale'), 0.0, 1.0, 0.6), '#dc9963')
    mix_in(mat, ranged(mat, attr(mat, 'track'), 0.0, 1.0, 0.55), '#a65d37')
    mix_in(mat, ranged(mat, attr(mat, 'scree'), 0.0, 1.0, 0.75), '#985a40')
    stony = ranged(mat, attr(mat, 'scree'), 0.25, 1.0, 1.0)
    mix_in(mat, product(mat, stony, ranged(mat, tex(mat, 0.35, 1.0, 4.0, 22.0), 0.6, 0.7, 0.75)), '#5a3d33')
    mix_in(mat, product(mat, stony, ranged(mat, tex(mat, 0.3, 1.0, 4.0, 23.0), 0.62, 0.72, 0.6)), '#dcb48c')
    n, l = nodes(mat)
    bsdf = n['Principled BSDF']
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0.0, 0.0, -math.radians(68.0))
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs['Vector'])
    wave = n.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'X'
    wave.inputs['Scale'].default_value = 0.314 / (0.8 * S)
    wave.inputs['Distortion'].default_value = 3.0
    wave.inputs['Detail Scale'].default_value = 1.5
    l.new(mp.outputs['Vector'], wave.inputs['Vector'])
    flat = n.new('ShaderNodeMath')
    flat.operation = 'MULTIPLY'
    l.new(wave.outputs['Fac'], flat.inputs[0])
    l.new(ranged(mat, attr(mat, 'scree'), 0.0, 0.6, 1.0), flat.inputs[1])
    inv = n.new('ShaderNodeMath')
    inv.operation = 'SUBTRACT'
    l.new(wave.outputs['Fac'], inv.inputs[0])
    l.new(flat.outputs[0], inv.inputs[1])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.3
    bump.inputs['Distance'].default_value = 0.001
    l.new(inv.outputs[0], bump.inputs['Height'])
    if bsdf.inputs['Normal'].links:
        l.new(bsdf.inputs['Normal'].links[0].from_socket, bump.inputs['Normal'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return cavity(mat, 0.8 * S, 0.62)


def block_material(name, base, light, dark):
    mat = material(name, base, 0.88, vary=light, vary_scale=1.0 / (1.5 * S), bump=0.6, bump_scale=1.0 / (0.3 * S))
    mix_in(mat, ranged(mat, tex(mat, 0.6, 1.0, 3.0, 31.0), 0.58, 0.7, 0.45), dark)
    return cavity(mat, 0.5 * S, 0.5)


def cloth(name, colours, axis, period, rough=0.95):
    """Woven cloth in bands across its own axis (goat hair, sadu weaving), a fine weave in the shading."""
    mat = striped(name, colours, axis, 0.314 / period, rough=rough)
    n, l = nodes(mat)
    wave = [x for x in n if x.bl_idname == 'ShaderNodeTexWave'][0]
    wave.inputs['Distortion'].default_value = 0.4
    bt = n.new('ShaderNodeTexNoise')
    bt.inputs['Scale'].default_value = 40.0
    bt.inputs['Detail'].default_value = 6.0
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], bt.inputs['Vector'])
    b = n.new('ShaderNodeBump')
    b.inputs['Strength'].default_value = 0.35
    b.inputs['Distance'].default_value = 0.01
    l.new(bt.outputs['Fac'], b.inputs['Height'])
    l.new(b.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


M['wrRock'] = rock_material()
M['wrSand'] = sand_material()
BLOCKS = {'red': block_material('wrBlockRed', '#9c4c35', '#b45d40', '#5e3428'),
          'cream': block_material('wrBlockCream', '#d2a77d', '#e0bd94', '#8f6a4f'),
          'gran': block_material('wrBlockGranite', '#64504a', '#7b625a', '#3e322f')}
MAT = {
    'cloth': cloth('wrGoatHair', ('#2d2521', '#3a2f29', '#2d2521', '#433730', '#2d2521', '#3a2f29', '#b7a284'), 'Y', 2.6),
    'sadu': cloth('wrSadu', ('#a2422b', '#2c2420', '#e3d3b1', '#c98a30', '#a2422b', '#2c2420', '#e3d3b1', '#3e6a6a'), 'Z', 1.6, 0.9),
    'rug': cloth('wrRug', ('#a8462c', '#a8462c', '#2e2622', '#e1cfa9', '#c7862f', '#a8462c', '#2e2622', '#e1cfa9'), 'X', 1.4, 0.92),
    'rug2': cloth('wrRug2', ('#2f2723', '#c58a33', '#a3432c', '#e3d4b4', '#2f2723', '#a3432c'), 'Y', 1.1, 0.92),
    'blanket': cloth('wrBlanket', ('#a3432c', '#2d2622', '#d9b25a', '#e8dcc0', '#a3432c', '#3d6c6a'), 'X', 0.55, 0.9),
    'bag': cloth('wrBag', ('#2c2420', '#a3432c', '#e3d3b1', '#c98a30'), 'Z', 0.35, 0.9),
    'cushA': material('wrCushA', '#a7472f', 0.9, vary='#94402a', vary_scale=40),
    'cushB': material('wrCushB', '#c4882f', 0.9, vary='#b3792a', vary_scale=40),
    'cushC': material('wrCushC', '#3b5f63', 0.9, vary='#34555a', vary_scale=40),
    'pole': material('wrPole', '#6b4c33', 0.8, vary='#5b3f2a', vary_scale=60, bump=0.3, bump_scale=300),
    'rope': material('wrRope', '#c2ab83', 0.9),
    'hide': material('wrCamel', '#c49463', 0.85, vary='#b0814f', vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.15 * S)),
    'camelDark': material('wrCamelDark', '#5c4535', 0.85),
    'saddle': material('wrSaddle', '#7a5034', 0.7),
    'robe': material('wrRobe', '#eeebe2', 0.8),
    'stone': material('wrFireStone', '#6e625a', 0.9, vary='#857870', vary_scale=200),
    'ash': material('wrAsh', '#5a524c', 0.95, vary='#77706a', vary_scale=200),
    'log': material('wrLog', '#4f3a2a', 0.85),
    'ember': material('wrEmber', '#ff8a3c', 0.6, emission=('#ff6a1f', 6.0)),
    'flame': material('wrFlame', '#ffc25a', 0.6, emission=('#ffa53a', 10.0)),
    'brass': material('wrBrass', '#c9a04a', 0.3, metallic=0.9),
    'body': material('wrJeep', '#e7e1d0', 0.45, vary='#ddd6c3', vary_scale=60, coat=0.25),
    'trim': material('wrTrim', '#2b2b2b', 0.6),
    'glass': material('wrGlass', '#4d6474', 0.3, vary='#5b7383', vary_scale=40, coat=0.4),
    'steel': material('wrSteel', '#9aa0a4', 0.35, metallic=0.85),
    'lamp': material('wrLamp', '#f3f1e6', 0.15, coat=0.6),
    'tyre': material('wrTyre', '#2f2f2e', 0.85, bump=0.5, bump_scale=400),
    'rim': material('wrRim', '#cfcfca', 0.35, metallic=0.6),
    'bench': material('wrBench', '#8a6142', 0.75),
    'canopy': cloth('wrCanopy', ('#d9c6a0', '#d9c6a0', '#a3432c', '#d9c6a0', '#2d2521'), 'X', 0.9, 0.9),
}
mix_in(MAT['body'], local_z(MAT['body'], 0.95, 0.5, 0.65), '#c48d63')


# ------------------------------------------------------------------ small solids
def sweep_bm(bm, pts, radii, sides=8):
    """A tube through points, its radius changing point to point, capped."""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    tans = [(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(n)]
    ref = Vector((0.0, 0.0, 1.0)) if abs(tans[0].z) < 0.9 else Vector((1.0, 0.0, 0.0))
    n1 = tans[0].cross(ref).normalized()
    rings = []
    for i in range(n):
        t = tans[i]
        n1 = n1 - t * n1.dot(t)
        if n1.length < 1e-6:
            n1 = t.orthogonal()
        n1.normalize()
        n2 = t.cross(n1)
        rings.append([bm.verts.new(pts[i] + radii[i] * (math.cos(TAU * k / sides) * n1 + math.sin(TAU * k / sides) * n2)) for k in range(sides)])
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


class Local:
    """Parts drawn in their own metres about a spot on the plan, turned to a heading (radians from +u, the
    view's right), each material's parts built as one object placed there (its cloth bands run with it)."""

    def __init__(self, u, v, z, heading=0.0, scale=1.0):
        self.u, self.v, self.z, self.h, self.k = u, v, z, heading, scale
        self.mat = Matrix.Translation(P(u, v, z)) @ Matrix.Rotation(heading - math.radians(32.0), 4, 'Z') @ Matrix.Scale(S * scale, 4)
        self.bms = {}

    def at(self, x, y, z=0.0):
        c, s_ = math.cos(self.h), math.sin(self.h)
        return (self.u + self.k * (x * c - y * s_), self.v + self.k * (x * s_ + y * c), self.z + self.k * z)

    def bm(self, key):
        return self.bms.setdefault(key, bmesh.new())

    def box(self, key, x0, y0, z0, x1, y1, z1):
        bmesh.ops.create_cube(self.bm(key), size=1.0, matrix=Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
                              @ Matrix.Diagonal((abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), 1.0)))

    def rod(self, key, p0, p1, r, segs=10, r1=None):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cone(self.bm(key), cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=r if r1 is None else r1,
                              depth=d.length, matrix=Matrix.Translation((p0 + p1) / 2) @ rot)

    def egg(self, key, c, rx, ry, rz, rot=(0.0, 0.0, 0.0), sub=2):
        m = Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((rx, ry, rz, 1.0))
        bmesh.ops.create_icosphere(self.bm(key), subdivisions=sub, radius=1.0, matrix=m)

    def sweep(self, key, pts, radii, sides=8):
        sweep_bm(self.bm(key), pts, radii, sides)

    def prism(self, key, prof, y0, y1):
        bm = self.bm(key)
        add_prism(bm, [bm.verts.new((x, y0, z)) for x, z in prof], [bm.verts.new((x, y1, z)) for x, z in prof])

    def turn(self, key, prof, c, axis='z', segs=16):
        """A solid of revolution of (radius, along) pairs about an axis through c."""
        bm = self.bm(key)
        rings = []
        for r, a in prof:
            ring = []
            for k in range(segs):
                p, q = math.cos(TAU * k / segs) * r, math.sin(TAU * k / segs) * r
                if axis == 'z':
                    co = (c[0] + p, c[1] + q, c[2] + a)
                elif axis == 'y':
                    co = (c[0] + q, c[1] + a, c[2] + p)
                else:
                    co = (c[0] + a, c[1] + p, c[2] + q)
                ring.append(bm.verts.new(co))
            rings.append(ring)
        for A, B in zip(rings, rings[1:]):
            for k in range(segs):
                j = (k + 1) % segs
                bm.faces.new((A[k], A[j], B[j], B[k]))
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])

    def sheet(self, key, rows):
        """A surface through rows of points (each row the same length)."""
        bm = self.bm(key)
        vs = [[bm.verts.new(p) for p in row] for row in rows]
        for a, b in zip(vs, vs[1:]):
            for k in range(len(a) - 1):
                bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))

    def build(self, name, smooth=(), solid=None):
        solid = solid or {}
        for key, bm in self.bms.items():
            if key in solid:
                bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            for f in bm.faces:
                f.smooth = key in smooth
            me = bpy.data.meshes.new(name + key)
            bm.to_mesh(me)
            bm.free()
            me.materials.append(MAT[key] if key in MAT else M[key])
            ob = bpy.data.objects.new(name + key, me)
            ob.matrix_world = self.mat
            SCENE.collection.objects.link(ob)
            if key in solid:
                mod = ob.modifiers.new('cloth', 'SOLIDIFY')
                mod.thickness = solid[key]
                mod.offset = 0.0
        self.bms = {}


# ------------------------------------------------------------------ the jebels, ring by ring
ROCK = bmesh.new()
RCOL = ROCK.verts.layers.float_color.new('rock')
RWALL = ROCK.verts.layers.float.new('wall')
FOOTS = []          # (cu, cv, cos, sin, N, reach at the foot, its largest, talus height, talus reach)

GRAN = [lin(c) for c in ('#55433f', '#6b544e', '#84665b')]
REDS = [lin(c) for c in ('#8a3d2c', '#9c4731', '#b05539', '#bd6644', '#a3553e', '#c27650', '#93432f')]
DISI = [lin(c) for c in ('#cfa074', '#d9ad80', '#c4926a', '#e0b88d', '#d3a679')]
DOMES = [lin(c) for c in ('#d6aa7c', '#c99568', '#e0bc90')]
VARN = lin('#4a3027')
ORNG = lin('#d58f5b')
NOTCH_D = lin('#9a7055')
DOME_D = lin('#a27a58')


def strata(seed, zG, zD, top, bench):
    """A massif's beds: the granite's top, then red beds a few metres thick, then the thicker Disi beds."""
    rr = random.Random(seed)
    beds, z = [zG], zG
    while z < top + 25.0:
        nxt = z + (rr.uniform(2.8, 6.0) if z < zD else rr.uniform(7.0, 12.0))
        if z < zD < nxt - 1.0:
            nxt = zD
        beds.append(nxt)
        z = nxt
    return {'zG': zG, 'zD': zD, 'beds': beds, 'tone': [rr.random() for _ in beds], 'bench': bench}


def rock_colour(st, zn, b, h, nh, pu, pv, sf, q):
    zG, zD = st['zG'], st['zD']
    cw = 1.4 * nz(pu / 14.0, pv / 14.0, sf + 21.0)
    wg = 1.0 - sst(zG + cw - 0.8, zG + cw + 0.8, zn)
    wd = sst(zD + cw - 1.2, zD + cw + 1.2, zn)
    g = mixc(mixc(GRAN[0], GRAN[2], 0.5 + 0.9 * nz(pu / 4.0, pv / 4.0, zn / 4.0 + sf)), GRAN[1], 0.25)
    tone = st['tone'][max(0, b)]
    i = int(tone * len(REDS)) % len(REDS)
    r = mixc(REDS[i], REDS[(i + 1) % len(REDS)], 0.5 + 0.8 * nz(pu / 6.0, pv / 6.0, zn / 3.0 + sf))
    j = int(tone * len(DISI)) % len(DISI)
    d = mixc(DISI[j], DISI[(j + 1) % len(DISI)], 0.5 + 0.8 * nz(pu / 7.0, pv / 7.0, zn / 4.0 + sf))
    if nh > 0.0 and h < nh:
        r = mixc(r, VARN, 0.3 * (1.0 - h / nh))
        d = mixc(d, NOTCH_D, 0.35 * (1.0 - h / nh))
    c = mixc(mixc(r, d, wd), g, wg)
    if q > 0.0 and zn >= zG:
        dm = mixc(DOMES[0], DOMES[2], 0.5 + 0.9 * nz(pu / 5.0, pv / 5.0, zn / 5.0 + sf))
        dm = mixc(dm, ORNG, 0.85 * max(0.0, nz(pu / 11.0, pv / 11.0, zn / 9.0 + sf + 3.0)))
        dm = mixc(dm, DOME_D, 0.6 * sst(0.0, 0.3, nz(pu / 6.0, pv / 6.0, zn / 6.0 + sf + 9.0)))
        c = mixc(c, dm, sst(0.0, 0.3, q))
    else:
        s = nz(pu / 2.2, pv / 2.2, zn / 26.0 + sf + 7.0)
        c = mixc(c, VARN, 0.7 * sst(0.12, 0.4, s) * (0.35 + 0.65 * (1.0 - wg)))
    return c


def tower(cu, cv, hw, hd, turn, wall, dome, seed, st, taper=0.06, flare=3.0, lobes=2, talus=(4.5, 7.0)):
    """One jebel or buttress: a superellipse in plan (hw across, hd deep, turned), rings stacked from under the
    sand to its wall top. Inward offsets (metres) make its relief: the granite's flare and rounded blocks,
    each bed's ledge, notch and overhang, the Disi bench and flutes, the joints and chimneys up the faces.
    On top a shoulder steps in, and the domes rise from it: a cluster of lumpy beehive domes, cut by the
    chimneys running on as clefts."""
    rr = random.Random(seed)
    sf = (seed % 89) * 1.37
    ta = math.radians(turn)
    ct, sn = math.cos(ta), math.sin(ta)
    per = math.pi * (3 * (hw + hd) - math.sqrt((3 * hw + hd) * (hw + 3 * hd)))
    N = max(72, int(per / 0.5))
    pw = rr.uniform(2.4, 3.4)
    cs = [(math.cos(TAU * k / N), math.sin(TAU * k / N)) for k in range(N)]
    R0 = []
    for ca, sa in cs:
        r = 1.0 / ((abs(ca) / hw) ** pw + (abs(sa) / hd) ** pw) ** (1.0 / pw)
        R0.append(r * (1.0 + 0.06 * nz(1.7 * ca, 1.7 * sa, sf) + 0.03 * nz(4.0 * ca, 4.0 * sa, sf + 3.0)))
    J = []

    def joint(w, dep, z0, z1, wa):
        a = rr.uniform(0.0, TAU)
        rk = R0[int(a / TAU * N) % N]
        J.append((a, w / rk, dep, z0, z1, wa / rk, rr.uniform(0.0, 9.0)))
    for _ in range(rr.randint(2, 3)):                          # chimneys and siqs, foot to top
        joint(rr.uniform(1.0, 1.7), rr.uniform(2.6, 4.4), -8.0, wall + 8.0, rr.uniform(0.6, 1.5))
    for _ in range(max(6, int(per / 3.5))):                    # joints and cracks, part of the way
        z0 = rr.uniform(-8.0, 0.7 * wall)
        joint(rr.uniform(0.3, 0.65), rr.uniform(0.8, 2.2), z0, min(wall + 6.0, z0 + rr.uniform(0.3, 1.0) * wall), rr.uniform(0.3, 1.0))
    beds = st['beds']
    nb = len(beds)
    boff, bamp, bnot, bnh = [], [], [], []
    for zb in beds:
        if zb >= st['zD'] - 0.01:
            boff.append(rr.gauss(0.0, 0.45))
            bamp.append(0.4)
            bnot.append(rr.uniform(0.2, 0.5))
            bnh.append(rr.uniform(0.8, 1.5))
        else:
            hard = rr.uniform(0.8, 1.4) if rr.random() < 0.18 else 0.0
            boff.append(rr.gauss(0.15, 0.4) + hard)
            bamp.append(0.45)
            bnot.append(rr.uniform(0.3, 0.85))
            bnh.append(rr.uniform(0.45, 1.0))
    W = [[0.3 * nz(2.2 * ca, 2.2 * sa, sf + 7.0 + 1.3 * b) for ca, sa in cs] for b in range(nb)]
    nfl = max(8, int(per / 2.2))
    lean = (rr.uniform(-1.0, 1.0), rr.uniform(-1.0, 1.0), rr.uniform(0.0, 6.0))
    bench = st['bench'] * rr.uniform(0.6, 1.3)
    zG, zD = st['zG'], st['zD']
    bset = [zb for zb in beds if -2.0 < zb < wall - 1.0]
    zs = set()
    z = -6.0
    while z < wall - 0.4:
        if all(abs(z - zb) > 0.75 for zb in bset):
            zs.add(round(z, 3))
        z += 1.0
    for zb in bset:
        for dz in (-0.45, -0.07, 0.07, 0.3, 0.6):
            zs.add(round(zb + dz, 3))
    levels = sorted(z for z in zs if z < wall - 0.3) + [wall]

    def place(lx, ly, zz):
        return P(cu + lx * ct - ly * sn, cv + lx * sn + ly * ct, zz)

    rings = []
    foot = None
    for zn in levels:
        bi = bisect.bisect_right(beds, zn) - 1
        if bi < 0:
            fw = max(0.0, (zn + 6.0) / (zG + 6.0)) if zG > -6.0 else 1.0
            wv = [w * fw for w in W[0]]
        elif bi + 1 < nb:
            t = (zn - beds[bi]) / (beds[bi + 1] - beds[bi])
            wv = [W[bi][k] * (1.0 - t) + W[bi + 1][k] * t for k in range(N)]
        else:
            wv = W[bi]
        jm = [0.0] * N
        for ja, jw, dep, z0, z1, wa, ph in J:
            if z0 < zn < z1:
                fade = sst(z0, z0 + 3.0, zn) * (1.0 - sst(z1 - 3.0, z1, zn))
                ac = (ja + wa * math.sin(zn / 15.0 + ph)) % TAU
                kc = int(ac / TAU * N)
                span = int(jw / TAU * N) + 2
                for kk in range(kc - span, kc + span + 2):
                    k = kk % N
                    d_ = angd(TAU * k / N, ac)
                    if d_ < jw:
                        jm[k] += dep * fade * (1.0 - d_ / jw) ** 0.6
        tz = max(0.0, zn) / wall
        shrink = 1.0 - taper * tz
        ramp_in = min(1.0, tz * 4.0)
        lx_ = lean[0] * math.sin(tz * 2.4 + lean[2]) * ramp_in
        ly_ = lean[1] * math.sin(tz * 3.0 + lean[2]) * ramp_in
        if bi >= 0:
            b = min(bi, nb - 2)
            zb, zt = beds[b], beds[b + 1]
            h = zn - zb
        else:
            b, zt, h = -1, zG, 0.0
        ring, radii = [], []
        for k, (ca, sa) in enumerate(cs):
            rho = R0[k] * shrink
            pu, pv = cu + R0[k] * (ca * ct - sa * sn), cv + R0[k] * (ca * sn + sa * ct)
            qu, qv = cu + rho * (ca * ct - sa * sn), cv + rho * (ca * sn + sa * ct)
            nh = 0.0
            if b < 0:
                tt = max(0.0, zn) / zG if zG > 0.0 else 1.0
                m = -flare * (1.0 - tt) ** 1.5 - (1.3 * nz(qu / 5.0, qv / 5.0, zn / 5.0 + sf) + 0.5 * nz(qu / 1.8, qv / 1.8, zn / 1.8 + sf))
            else:
                o = boff[b] + bamp[b] * nz(1.3 * ca, 1.3 * sa, sf + 2.1 * b)
                notch = bnot[b] * (0.3 + 1.2 * max(0.0, 0.45 + nz(1.8 * ca, 1.8 * sa, sf + 5.3 * b)))
                m = -o + notch * (1.0 - sst(0.0, bnh[b], h)) + 0.18 * sst(zt - 0.5, zt - 0.05, zn)
                m -= 0.35 * nz(qu / 3.0, qv / 3.0, zn / 5.0 + sf) + 1.1 * nz(qu / 8.0, qv / 8.0, zn / 14.0 + sf + 30.0)
                if zn >= zD:
                    fl = 0.5 + 1.5 * max(0.0, nz(qu / 6.0, qv / 6.0, zn / 20.0 + sf + 40.0))
                    m += bench + 0.45 * fl * (0.5 + 0.5 * math.sin(nfl * TAU * k / N + 1.2 * nz(ca, sa, zn / 18.0 + sf))) ** 2
                nh = bnh[b]
            m += jm[k]
            r = max(0.15 * rho, rho - m)
            vert = ROCK.verts.new(place(r * ca + lx_, r * sa + ly_, zn + wv[k]))
            vert[RCOL] = rock_colour(st, zn, b, h, nh, pu, pv, sf, 0.0)
            vert[RWALL] = 1.0
            ring.append(vert)
            radii.append(r)
        rings.append(ring)
        if foot is None and zn >= 0.5:
            foot = radii
    # the top: a rounded edge, a shoulder, and the domes rising from it
    rtop, ztop, jtop = radii, [v_.co.z for v_ in rings[-1]], jm
    lxT, lyT = lx_, ly_
    rd = random.Random(seed + 7)
    mr = min(hw, hd)
    subs = []
    for i in range(lobes + 2):
        a = rd.uniform(0.0, TAU)
        d = rd.uniform(0.1, 0.42) * mr if i else rd.uniform(0.0, 0.12) * mr
        rad = rd.uniform(0.36, 0.52) * mr if i else rd.uniform(0.5, 0.62) * mr
        subs.append((d * math.cos(a), d * math.sin(a), rad, min(dome, 1.1 * rad) * (rd.uniform(0.6, 0.9) if i else 1.0)))

    def domes(lx, ly):
        best = 0.0
        for sx, sy, sr, sh in subs:
            d2 = ((lx - sx) ** 2 + (ly - sy) ** 2) / (sr * sr)
            if d2 < 1.0:
                best = max(best, sh * (1.0 - d2) ** 0.5)
        return best
    nd = max(12, int(0.8 * mr / 0.6))
    steps = [(0.96, 0.3), (0.9, 0.5)] + [(0.85 - 0.81 * i / nd, None) for i in range(nd + 1)]
    for s, dz in steps:
        ring = []
        for k, (ca, sa) in enumerate(cs):
            r = s * rtop[k]
            lx, ly = r * ca, r * sa
            qu, qv = cu + lx * ct - ly * sn, cv + lx * sn + ly * ct
            if dz is not None:
                zz, f = ztop[k] + dz * S, 0.0
            else:
                f = sst(0.85, 0.7, s)
                lump = 1.4 * nz(qu / 5.0, qv / 5.0, sf + 11.0) + 0.55 * nz(qu / 2.2, qv / 2.2, sf + 12.0)
                rise = f * (domes(lx, ly) + lump)
                cleft = min(0.6 * jtop[k], 0.5 * max(0.0, rise)) * f * sst(0.45, 0.7, s)
                zz = ztop[k] + S * max(0.3, 0.5 + rise - cleft)
            vert = ROCK.verts.new(place(lx + lxT, ly + lyT, (zz - G) / S))
            vert[RCOL] = rock_colour(st, wall, b, 9.0, 0.0, qu, qv, sf, f)
            vert[RWALL] = 0.35 * max(0.0, 1.0 - 4.0 * f)
            ring.append(vert)
        rings.append(ring)
    for a, b_ in zip(rings, rings[1:]):
        for k in range(N):
            j = (k + 1) % N
            ROCK.faces.new((a[k], a[j], b_[j], b_[k]))
    ROCK.faces.new(list(reversed(rings[0])))
    zc = sum(v_.co.z for v_ in rings[-1]) / N + 0.2 * S
    apex = ROCK.verts.new(place(lxT, lyT, (zc - G) / S))
    apex[RCOL] = DOMES[0]
    apex[RWALL] = 0.0
    for k in range(N):
        ROCK.faces.new((rings[-1][k], rings[-1][(k + 1) % N], apex))
    FOOTS.append((cu, cv, ct, sn, N, foot, max(foot), talus[0], talus[1]))


# the massifs' beds: granite top, Disi base, highest wall, bench at the Disi
ST_BACK = strata(11, 11.0, 44.0, 90.0, 1.4)
ST_LEFT = strata(23, 9.0, 36.0, 70.0, 1.2)
ST_RIGHT = strata(37, 8.0, 34.0, 66.0, 1.0)
ST_KNOLL = strata(53, 3.0, 30.0, 20.0, 0.0)
ST_GRAN = strata(59, 40.0, 80.0, 20.0, 0.0)

# (u, v, half width, half depth, turn, wall, dome, seed, lobes)
BACK = [(-50, 40, 11.0, 13.0, 8, 58, 9, 101, 1), (-33, 46, 11.0, 13.0, 4, 64, 10, 102, 2), (-16, 49, 11.5, 14.0, -3, 68, 11, 103, 2),
        (1, 50, 11.0, 14.0, 2, 72, 11, 104, 2), (18, 49, 11.5, 14.0, -4, 69, 11, 105, 2), (34, 45, 11.0, 13.0, 3, 64, 10, 106, 2),
        (48, 37, 10.5, 13.0, -8, 58, 9, 107, 1),
        (-36, 62, 15.0, 11.0, 10, 66, 13, 111, 2), (-8, 69, 16.0, 12.0, -6, 74, 15, 112, 3), (21, 67, 15.0, 11.0, 5, 72, 14, 113, 2),
        (44, 55, 13.0, 11.0, -12, 66, 12, 114, 2)]
LEFT = [(-56, -44, 11.0, 10.0, 15, 44, 8, 201, 1), (-44, -60, 8.0, 7.0, 25, 26, 6, 207, 1), (-66, -19, 12.0, 11.0, -10, 50, 9, 202, 2), (-63, -1, 12.0, 11.0, 6, 55, 10, 203, 2),
        (-66, 16, 12.0, 12.0, -4, 58, 10, 204, 2), (-58, 30, 11.0, 11.0, 12, 56, 9, 205, 1), (-75, 2, 9.0, 11.0, 0, 50, 8, 206, 1)]
RIGHT = [(58, -30, 10.0, 10.0, -12, 38, 8, 301, 1), (66, -12, 11.0, 11.0, 8, 46, 9, 302, 2), (62, 8, 11.0, 11.0, -5, 52, 10, 303, 2),
         (68, 24, 10.0, 10.0, 10, 56, 10, 304, 1), (75, 2, 9.0, 10.0, 0, 48, 8, 305, 1), (46, -56, 8.0, 7.0, -20, 24, 6, 306, 1)]
for group, st in ((BACK, ST_BACK), (LEFT, ST_LEFT), (RIGHT, ST_RIGHT)):
    for u, v, hw, hd, tn, wall, dome, seed, lobes in group:
        tower(u, v, hw, hd, tn, wall, dome, seed, st, lobes=lobes)
# rock outcrops on the valley floor: a sandstone knoll, a pile of granite domes, a low knoll at the front
tower(-41, 8, 6.5, 5.5, 20, 7, 4, 401, ST_KNOLL, taper=0.1, flare=1.5, talus=(2.0, 4.0))
tower(42, -28, 5.5, 4.5, -25, 4, 3.5, 402, ST_GRAN, taper=0.12, flare=1.0, talus=(1.5, 3.0))
tower(47, -22, 3.5, 3.0, 10, 2.5, 2.5, 403, ST_GRAN, taper=0.12, flare=0.8, talus=(1.0, 2.5))
rock = multi('wrJebels', ROCK, [M['wrRock']], smooth=True)
rock.data.set_sharp_from_angle(angle=math.radians(50.0))


# ------------------------------------------------------------------ the Um Fruth rock bridge on its outcrop
ST_ARCH = strata(41, -30.0, 15.0, 32.0, 0.4)
ARCH = (-11.0, 2.0, 19.0, 3.5)                               # the abutment's and the mass's middles (u, v)


def arch_outcrop():
    """The outcrop as one rock: its abutment, its main mass and the span between drawn as rough solids, made
    one by a voxel remesh, then carved: beds stepping out and in as ledges with notches and overhangs on the
    steep faces, joints across the fin, lumps, a rough hanging underside."""
    bm = bmesh.new()

    def column(cu, cv, hw, hd, z1, dome, seed):
        rr = random.Random(seed)
        N = 72
        pw = 2.6
        cs = [(math.cos(TAU * k / N), math.sin(TAU * k / N)) for k in range(N)]
        R0 = [1.0 / ((abs(ca) / hw) ** pw + (abs(sa) / hd) ** pw) ** (1.0 / pw) * (1.0 + 0.08 * nz(2 * ca, 2 * sa, seed)) for ca, sa in cs]
        levels = [(-4.0, 0.0)] + [(z1 * i / 12.0, 0.0) for i in range(1, 13)] + [(z1 + dome * q, q) for q in (0.3, 0.55, 0.75, 0.9, 0.97)]
        rings = []
        for z, q in levels:
            s_ = math.cos(q * math.pi / 2.0) ** 0.7 if q > 0.0 else 1.0
            sh = (1.0 - 0.1 * max(0.0, z) / z1 + 0.15 * max(0.0, 1.0 - max(0.0, z) / 4.0)) * s_
            rings.append([bm.verts.new(P(cu + R0[k] * sh * ca, cv + R0[k] * sh * sa, z)) for k, (ca, sa) in enumerate(cs)])
        for a, b in zip(rings, rings[1:]):
            for k in range(N):
                j = (k + 1) % N
                bm.faces.new((a[k], a[j], b[j], b[k]))
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
        FOOTS.append((cu, cv, 1.0, 0.0, N, [r * 1.12 for r in R0], max(R0) * 1.12, 2.6, 4.5))
    column(ARCH[0], ARCH[1], 4.3, 4.4, 18.0, 3.0, 3)
    column(ARCH[2], ARCH[3], 10.5, 7.5, 23.0, 6.0, 5)
    column(31.0, 6.5, 5.5, 5.0, 13.0, 3.5, 7)
    # the span: sections along u, a rounded box between its intrados and its deck
    secs = []
    NS = 46
    for i in range(NS + 1):
        u = -12.0 + 28.0 * i / NS
        e = (u - 1.4) / 7.6
        zb = 15.0 * math.sqrt(max(0.0, 1.0 - e * e)) if abs(e) < 1.0 else 0.0
        zt = 18.6 + 0.12 * (u - 1.4) + 0.5 * math.sin(u * 0.7) + 1.5 * min(1.0, e * e) ** 2
        hwid = 2.6 + 1.6 * min(1.0, e * e) ** 2
        vc = 2.3 + 0.9 * math.sin((u + 12.0) / 28.0 * math.pi)
        zc, hh = (zb + zt) / 2.0, (zt - zb) / 2.0
        ring = []
        for k in range(20):
            th = TAU * k / 20
            c_, s_ = math.cos(th), math.sin(th)
            nn = hwid * math.copysign(abs(c_) ** 0.5, c_)
            zz = zc + hh * math.copysign(abs(s_) ** 0.5, s_)
            ring.append(bm.verts.new(P(u, vc + nn, zz)))
        secs.append(ring)
    for a, b in zip(secs, secs[1:]):
        for k in range(20):
            j = (k + 1) % 20
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(list(reversed(secs[0])))
    bm.faces.new(secs[-1])
    me = bpy.data.meshes.new('wrArchRough')
    bm.to_mesh(me)
    bm.free()
    tmp = bpy.data.objects.new('wrArchRough', me)
    SCENE.collection.objects.link(tmp)
    mod = tmp.modifiers.new('rm', 'REMESH')
    mod.mode = 'VOXEL'
    mod.voxel_size = 0.28 * S
    mod.adaptivity = 0.0
    dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    out = bmesh.new()
    out.from_mesh(me2)
    bpy.data.meshes.remove(me2)
    out.normal_update()
    col = out.verts.layers.float_color.new('rock')
    wl = out.verts.layers.float.new('wall')
    rr = random.Random(77)
    beds = ST_ARCH['beds']
    nb = len(beds)
    boff = [rr.gauss(0.1, 0.35) + (rr.uniform(0.5, 0.9) if rr.random() < 0.2 else 0.0) for _ in beds]
    bnot = [rr.uniform(0.25, 0.6) for _ in beds]
    bnh = [rr.uniform(0.4, 0.9) for _ in beds]
    cracks = [(rr.uniform(-15.0, 36.0), rr.uniform(0.3, 0.6), rr.uniform(0.5, 1.2)) for _ in range(11)]
    moves = []
    for v_ in out.verts:
        x, y, z = v_.co.x / S, v_.co.y / S, (v_.co.z - G) / S
        u, w_ = UV(x, y)
        n = v_.normal
        nu, nv = CA * n.x - SA * n.y, SA * n.x + CA * n.y
        hf = math.hypot(nu, nv)
        bi = max(0, min(nb - 2, bisect.bisect_right(beds, z) - 1))
        zb, zt = beds[bi], beds[bi + 1]
        h = z - zb
        o = boff[bi] + 0.35 * nz(u / 6.0, w_ / 6.0, 2.1 * bi + 3.0)
        out_ = o - bnot[bi] * (1.0 - sst(0.0, bnh[bi], h)) - 0.3 * sst(zt - 0.5, zt - 0.05, z)
        lump = 0.45 * nz(u / 3.2, w_ / 3.2, z / 3.2 + 5.0) + 0.2 * nz(u / 1.2, w_ / 1.2, z / 1.2 + 6.0)
        crack = 0.0
        for uc, wc, dep in cracks:
            d_ = abs(u + 0.4 * math.sin(z / 4.0 + uc) - uc)
            if d_ < wc:
                crack += dep * (1.0 - d_ / wc) ** 0.6
        under = max(0.0, -n.z) * (0.55 * nz(u / 1.8, w_ / 1.8, z / 1.8 + 8.0) + 0.3)
        dh = out_ * hf * hf * sst(0.5, 2.0, z)
        dn = lump - crack * abs(nv) + under
        mu = (nu / hf * dh if hf > 1e-4 else 0.0) + nu * dn
        mv = (nv / hf * dh if hf > 1e-4 else 0.0) + nv * dn
        moves.append((v_, u + mu, w_ + mv, z + n.z * dn))
        q = 0.6 * sst(0.4, 0.85, n.z) * sst(15.0, 19.0, z)
        v_[col] = rock_colour(ST_ARCH, z, bi, h, bnh[bi], u, w_, 5.0, q)
        v_[wl] = 1.0 - sst(16.0, 18.5, z)
    for v_, u, w_, z in moves:
        v_.co = P(u, w_, z)
    out.normal_update()
    tree = BVHTree.FromBMesh(out)
    ob = multi('wrRockBridge', out, [M['wrRock']], smooth=True)
    return tree


ARCH_TREE = arch_outcrop()


def on_rock(u, v, tree):
    hit = tree.ray_cast(P(u, v, 200.0), Vector((0.0, 0.0, -1.0)))
    return (hit[0].z - G) / S if hit[0] is not None else None


# ------------------------------------------------------------------ the ground
def feet(u, v):
    """How far (u, v) stands outside the nearest rock's foot, and the scree heaped there."""
    best, tal = 1e9, 0.0
    for cu, cv, ct, sn, N, reach, rmax, th, tw in FOOTS:
        du, dv = u - cu, v - cv
        lim = rmax + 4.0 * tw + 4.0
        if abs(du) > lim or abs(dv) > lim:
            continue
        lx, ly = du * ct + dv * sn, -du * sn + dv * ct
        rho = math.hypot(lx, ly)
        f = (math.atan2(ly, lx) % TAU) / TAU * N
        k = int(f)
        t = f - k
        g = rho - (reach[k % N] * (1.0 - t) + reach[(k + 1) % N] * t)
        best = min(best, g)
        tal = max(tal, th * math.exp(-(max(g, 0.0) / tw) ** 1.3))
    return best, tal


CAMP = (-20.0, -46.0)
Z_CAMP = 0.6
JEEP = (22.3, -46.4)
Z_JEEP = 0.45
# dune crests from right to left (the windward side faces the camera): points, height, windward reach, lee reach
DUNES = [([(-18.0, -8.0), (-28.0, -14.0), (-40.0, -14.0), (-50.0, -6.0)], 4.6, 12.0, 6.0),
         ([(34.0, -58.0), (24.0, -65.0), (10.0, -66.0), (-2.0, -61.0)], 4.2, 12.0, 5.8)]
DUNE_L = [sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(d[0], d[0][1:])) for d in DUNES]
TRACKS = [([(46.0, 30.0), (40.0, 10.0), (36.0, -10.0), (31.0, -26.0), (27.0, -38.0), (24.5, -42.5)], 0.16, 1.0),
          ([(-52.0, -2.0), (-32.0, -3.0), (-10.0, -12.0), (12.0, -22.0), (30.0, -40.0)], 0.08, 0.5)]


def dune_h(u, v, i):
    pts, hd, lw, ll = DUNES[i]
    best = (1e9, 0.0, 0.0)
    cum = 0.0
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        du, dv = u1 - u0, v1 - v0
        sl = math.hypot(du, dv)
        t = max(0.0, min(1.0, ((u - u0) * du + (v - v0) * dv) / (sl * sl)))
        d = math.hypot(u - u0 - t * du, v - v0 - t * dv)
        if d < best[0]:
            best = (d, cum + t * sl, du * (v - v0) - dv * (u - u0))
        cum += sl
    d, s, side = best
    taper = math.sin(math.pi * min(1.0, max(0.0, s / DUNE_L[i]))) ** 0.6
    hh = hd * taper
    if hh <= 0.0:
        return 0.0
    if side >= 0.0:
        return hh * max(0.0, 1.0 - d / (lw * (0.5 + 0.5 * taper))) ** 1.6
    return hh * max(0.0, 1.0 - d / (ll * (0.6 + 0.4 * taper)))


def ramp_h(u, v):
    """The red dune climbing the back massif, highest against the cliff."""
    if not -46.0 < u < -6.0:
        return 0.0
    t = (u + 44.0) / 34.0
    taper = math.sin(math.pi * min(1.0, max(0.0, t))) ** 0.8
    d = max(0.0, 34.0 - v)
    return 14.0 * taper * max(0.0, 1.0 - d / 34.0) ** 1.5


def ground_eval(u, v):
    """The ground's height (metres) and its paint: scree, tyre track, pale sand."""
    r = math.hypot(u, v)
    edge = 1.0 - sst(REACH - 15.0, REACH - 5.0, r)
    base = 0.35 + 0.3 * nz(u / 35.0, v / 35.0, 3.0) + 0.15 * nz(u / 12.0, v / 12.0, 5.0)
    g, tal = feet(u, v)
    tal *= 1.0 + 0.35 * nz(u / 18.0, v / 18.0, 41.0)
    dn = max(dune_h(u, v, i) for i in range(len(DUNES)))
    rp = ramp_h(u, v)
    relief = max(dn, rp, tal)
    scree = (1.0 - sst(2.0, 11.0, g)) * (1.0 if tal >= rp else 0.2)
    rut = trk = 0.0
    for pts, dep, stg in TRACKS:
        d = seg_d(u, v, pts)
        if d < 3.0:
            rut = max(rut, dep * math.exp(-((d - 1.28) / 0.32) ** 2))
            trk = max(trk, stg * math.exp(-((d - 1.28) / 0.45) ** 2))
    mc = 1.0 - sst(0.78, 1.0, math.hypot((u - CAMP[0]) / 22.0, (v - CAMP[1]) / 15.0))
    mj = 1.0 - sst(0.7, 1.0, math.hypot(u - JEEP[0], v - JEEP[1]) / 7.0)
    scree *= 1.0 - mc
    amp = 0.16 * (1.0 - scree) * (1.0 - mc) * (1.0 - 0.7 * trk) * (1.0 - mj) * (0.4 + 0.6 * edge)
    ph = (0.26 * u + 0.97 * v) * TAU / 2.3 + 2.4 * nz(u / 13.0, v / 13.0, 9.0)
    h = base + relief * edge + amp * (0.5 + 0.5 * math.sin(ph)) ** 1.5 - rut
    h = h * (1.0 - mc) + Z_CAMP * mc
    h = h * (1.0 - mj) + Z_JEEP * mj
    pale = 0.55 * sst(0.6, 2.6, dn) + 0.5 * sst(1.0, 8.0, rp) * (1.0 - scree) + 0.25 * max(0.0, nz(u / 20.0, v / 20.0, 51.0))
    return h, scree * edge, trk * (1.0 - mj), min(1.0, pale)


def ground_h(u, v):
    return ground_eval(u, v)[0]


land = ground_tile(lambda x, y: ground_h(*UV(x / S, y / S)) * S, [M['wrSand']], lambda z, nzv, x, y: 0, rings=340, segs=1000)
lme = land.data
vals = {'scree': [], 'track': [], 'pale': []}
for vtx in lme.vertices:
    if math.hypot(vtx.co.x, vtx.co.y) > PLINTH_R - 0.012:
        a, b, c = 0.0, 0.0, 0.2
    else:
        _, a, b, c = ground_eval(*UV(vtx.co.x / S, vtx.co.y / S))
    vals['scree'].append(a)
    vals['track'].append(b)
    vals['pale'].append(c)
for key, vs in vals.items():
    lme.attributes.new(key, 'FLOAT', 'POINT').data.foreach_set('value', vs)


# ------------------------------------------------------------------ scree: blocks fallen from the walls
BV = {k: ([], []) for k in BLOCKS}
for _ in range(14000):
    u, v = rng.uniform(-90.0, 90.0), rng.uniform(-90.0, 90.0)
    if math.hypot(u, v) > REACH - 9.0:
        continue
    g, tal = feet(u, v)
    if g < 0.4 or g > 13.0 or rng.random() > (1.0 - g / 13.0) ** 1.7:
        continue
    if ramp_h(u, v) > tal + 0.5 or math.hypot(u - CAMP[0], v - CAMP[1]) < 26.0 or math.hypot(u - JEEP[0], v - JEEP[1]) < 9.0:
        continue
    if any(seg_d(u, v, pts) < 2.5 for pts, _, _ in TRACKS):
        continue
    r = 0.3 + 2.3 * rng.random() ** 2.6 * (1.25 - g / 13.0)
    if tal < 1.5:
        r *= 0.6
    z = ground_h(u, v) - 0.3 * r
    p = rng.random()
    kind = 'gran' if p < 0.22 else ('cream' if p < 0.45 else 'red')
    x, y = XY(u, v)
    V, F = BV[kind]
    _block(V, F, x * S, y * S, z * S, r * S, rng)
V, F = BV['gran']                                                # rounded granite boulders heaped at the front
for k, (u, v, r) in enumerate(((-12.0, -77.0, 2.6), (-9.0, -75.5, 1.9), (-14.5, -74.5, 1.7), (-11.0, -79.5, 1.5), (-7.0, -78.0, 1.2),
                               (-15.5, -78.5, 1.1), (-11.5, -75.0, 1.4))):
    x, y = XY(u, v)
    _stone(V, F, (x * S, y * S, G + (ground_h(u, v) + 0.45 * r) * S), r * S, 0.85 * r * S, 0.7 * r * S, rng.uniform(0.0, TAU), 37.0 + 3.1 * k)
for kind, (V, F) in BV.items():
    if V:
        _mesh(f'wrScree_{kind}', V, F, [BLOCKS[kind]], smooth=False)


# ------------------------------------------------------------------ acacias and scrub
LEAF = [material('wrAcacia1', '#6c7a38', 0.85, vary='#7b8840', vary_scale=1.0 / (0.8 * S), bump=0.5, bump_scale=1.0 / (0.25 * S)),
        material('wrAcacia2', '#5d6c32', 0.85, vary='#6b7a39', vary_scale=1.0 / (0.8 * S), bump=0.5, bump_scale=1.0 / (0.25 * S))]
SCRUB = [material('wrScrub1', '#8a8a52', 0.9, vary='#9a9659', vary_scale=1.0 / (0.5 * S), bump=0.5, bump_scale=1.0 / (0.15 * S)),
         material('wrScrub2', '#727d46', 0.9, vary='#7f8a4d', vary_scale=1.0 / (0.5 * S), bump=0.5, bump_scale=1.0 / (0.15 * S)),
         material('wrScrub3', '#a08a5a', 0.9, vary='#ad9764', vary_scale=1.0 / (0.5 * S), bump=0.5, bump_scale=1.0 / (0.15 * S))]
BARK = material('wrBark', '#4d3b2f', 0.85, vary='#5b4838', vary_scale=1.0 / (0.5 * S), bump=0.4, bump_scale=1.0 / (0.1 * S))
BARK_BM = bmesh.new()
CROWN = [[], []]


def acacia(u, v, f, seed):
    """An umbrella thorn: a short trunk forking into spreading limbs, its crown a flat parasol of grouped blobs."""
    rr = random.Random(seed)
    z0 = ground_h(u, v)
    a_ = rr.uniform(0.0, TAU)
    th = rr.uniform(1.2, 1.6) * f
    fork = (u + 0.35 * f * math.cos(a_), v + 0.35 * f * math.sin(a_), z0 + th)
    sweep_bm(BARK_BM, [P(u, v, z0 - 0.4), P(u + 0.12 * f * math.cos(a_), v + 0.12 * f * math.sin(a_), z0 + 0.5 * th), P(*fork)],
             [0.27 * f * S, 0.22 * f * S, 0.18 * f * S], 8)
    nl = rr.randint(3, 4)
    crown_z = fork[2] + 2.1 * f
    for i in range(nl):
        a = a_ + TAU * i / nl + rr.uniform(-0.4, 0.4)
        reach = rr.uniform(2.0, 2.8) * f
        rise = rr.uniform(1.7, 2.2) * f
        mid = (fork[0] + 0.4 * reach * math.cos(a), fork[1] + 0.4 * reach * math.sin(a), fork[2] + 0.6 * rise)
        tip = (fork[0] + reach * math.cos(a), fork[1] + reach * math.sin(a), fork[2] + rise)
        sweep_bm(BARK_BM, [P(*fork), P(*mid), P(*tip)], [0.13 * f * S, 0.09 * f * S, 0.05 * f * S], 6)
        for j in range(rr.randint(4, 6)):
            b = rr.uniform(0.0, TAU)
            d = rr.uniform(0.0, 1.3) * f
            CROWN[rr.randint(0, 1)].append((P(tip[0] + d * math.cos(b), tip[1] + d * math.sin(b), crown_z + rr.uniform(-0.2, 0.35) * f),
                                            rr.uniform(1.0, 1.45) * f * S, rr.uniform(0.36, 0.48)))
    for j in range(5):
        b = rr.uniform(0.0, TAU)
        d = rr.uniform(0.0, 1.4) * f
        CROWN[rr.randint(0, 1)].append((P(fork[0] + d * math.cos(b), fork[1] + d * math.sin(b), crown_z + 0.3 * f), rr.uniform(1.1, 1.5) * f * S, 0.4))


for k, (u, v, f) in enumerate(((-44.0, -24.0, 1.35), (38.0, -40.0, 1.3), (-16.0, 24.0, 1.2), (31.0, 25.0, 1.15), (-30.0, -66.0, 1.3),
                               (12.0, -44.0, 1.1), (-8.0, -56.0, 1.2))):
    acacia(u, v, f, 900 + k)
finish('wrAcaciaWood', BARK_BM, BARK, smooth_all=True)
for k in range(2):
    blob_cloud(f'wrAcaciaCrown{k}', LEAF[k], CROWN[k], subdivisions=2)
SB = [[], [], []]
for _ in range(900):
    u, v = rng.uniform(-80.0, 80.0), rng.uniform(-88.0, 40.0)
    if math.hypot(u, v) > REACH - 10.0 or len(SB[0]) + len(SB[1]) + len(SB[2]) > 520:
        continue
    g, tal = feet(u, v)
    if g < 2.0 or ramp_h(u, v) > 1.0 or math.hypot(u - CAMP[0], v - CAMP[1]) < 22.0 or math.hypot(u - JEEP[0], v - JEEP[1]) < 8.0:
        continue
    if any(seg_d(u, v, pts) < 2.6 for pts, _, _ in TRACKS) or -24.0 < u < 14.0 and -32.0 < v < -18.0:
        continue
    if max(dune_h(u, v, i) for i in range(len(DUNES))) > 1.2:
        continue
    k = rng.randrange(3)
    z = ground_h(u, v)
    r = rng.uniform(0.45, 0.9)
    for j in range(rng.randint(3, 5)):
        b = rng.uniform(0.0, TAU)
        d = rng.uniform(0.0, 0.7) * r
        SB[k].append((P(u + d * math.cos(b), v + d * math.sin(b), z + 0.35 * r), rng.uniform(0.5, 0.8) * r * S, 0.72))
for k in range(3):
    blob_cloud(f'wrScrub{k}', SCRUB[k], SB[k], subdivisions=2)


# ------------------------------------------------------------------ the Bedouin camp
def tent(u, v, heading, L, D, hc, hf, hb, nposts, xdiv, name, open_front=True):
    """A goat-hair tent (bayt al-sha'ar): its roof cloth in long strips pulled up into peaks over the middle
    row of poles, sagging between them, scalloped at its edges between the edge poles and guyed out to
    stakes; walls hanging at the back and ends; the women's side closed in front, the men's side open with
    its valance; a woven divider between them; rugs and cushions on its floor."""
    T = Local(u, v, Z_CAMP, heading, 1.5)
    poles = [-L / 2 + L * (i + 0.5) / nposts for i in range(nposts)]
    sp = poles[1] - poles[0]

    def roof_z(x, y):
        yf = y / (D / 2)
        edge = hf if yf < 0.0 else hb
        z = hc - (hc - edge) * abs(yf) ** 1.25
        z += sum(0.32 * math.exp(-((x - xp) ** 2 + (1.3 * y) ** 2) / 0.35) for xp in poles)
        z -= 0.2 * math.sin(math.pi * (x - poles[0]) / sp) ** 2 * (1.0 - abs(yf))
        z -= 0.12 * math.sin(math.pi * (x + L / 2) / 1.5) ** 2 * abs(yf) ** 3
        z -= 0.3 * (abs(x) / (L / 2)) ** 6
        return z
    nx, ny = int(L / 0.16), int(D / 0.16)
    xs = [-L / 2 + L * i / nx for i in range(nx + 1)]
    ys = [-D / 2 + D * j / ny for j in range(ny + 1)]
    T.sheet('cloth', [[(x, y, roof_z(x, y)) for y in ys] for x in xs])
    rows = []
    for jz in range(6):                                          # the back wall, folded
        t = jz / 5
        rows.append([(x, D / 2 + 0.25 * t + 0.07 * t * math.sin(x * TAU / 0.55), roof_z(x, D / 2) * (1.0 - t) + 0.02 * t) for x in xs])
    T.sheet('cloth', rows)
    for sx in (-1.0, 1.0):                                       # the ends
        x = sx * L / 2
        T.sheet('cloth', [[(x + sx * 0.22 * (jz / 5) + 0.06 * (jz / 5) * math.sin(y * TAU / 0.5), y, roof_z(x, y) * (1.0 - jz / 5) + 0.02 * (jz / 5))
                           for y in ys] for jz in range(6)])
    front_closed = [x for x in xs if x <= xdiv + 1e-6] if open_front else xs
    if len(front_closed) > 1:
        T.sheet('cloth', [[(x, -D / 2 - 0.22 * (jz / 5) - 0.06 * (jz / 5) * math.sin(x * TAU / 0.5), roof_z(x, -D / 2) * (1.0 - jz / 5) + 0.02 * (jz / 5))
                           for x in front_closed] for jz in range(6)])
    if open_front:
        val = [x for x in xs if x >= xdiv - 1e-6]
        T.sheet('cloth', [[(x, -D / 2 - 0.02 * jz, roof_z(x, -D / 2) - 0.12 * jz) for x in val] for jz in range(4)])
        # the divider, the rugs and cushions of the open side
        T.sheet('sadu', [[(xdiv + 0.08, y, roof_z(xdiv, y) * jz / 6 + 0.03 * (1 - jz / 6)) for y in ys[1:-1]] for jz in range(7)])
        T.box('rug', xdiv + 0.2, -D / 2 + 0.25, 0.02, L / 2 - 0.25, D / 2 - 0.3, 0.06)
        x = xdiv + 0.6
        k = 0
        while x < L / 2 - 0.6:
            T.box(('cushA', 'cushB', 'cushC')[k % 3], x - 0.4, D / 2 - 0.95, 0.06, x + 0.4, D / 2 - 0.4, 0.38)
            T.box(('cushB', 'cushC', 'cushA')[k % 3], x - 0.4, D / 2 - 0.45, 0.06, x + 0.4, D / 2 - 0.28, 0.72)
            x += 0.88
            k += 1
        T.box('rug2', xdiv + 1.0, -D / 2 + 0.6, 0.06, xdiv + 2.4, -D / 2 + 1.6, 0.1)
    for xp in poles:                                             # the middle row of poles
        T.rod('pole', (xp, 0.0, 0.0), (xp, 0.0, roof_z(xp, 0.0) - 0.04), 0.06, 8)
    xe = -L / 2 + 0.3
    while xe < L / 2 - 0.2:                                      # the edge poles, the guy ropes and their stakes
        for sy, zf in ((-1.0, hf), (1.0, hb)):
            ye = sy * (D / 2 - 0.06)
            ze = roof_z(xe, sy * D / 2)
            if sy < 0.0:
                T.rod('pole', (xe, ye, 0.0), (xe, ye, ze - 0.03), 0.045, 8)
            sx_ = xe * 1.06
            T.rod('rope', (xe, sy * (D / 2 + 0.03), ze - 0.03), (sx_, sy * (D / 2 + 2.2), 0.12), 0.03, 5)
            T.rod('pole', (sx_, sy * (D / 2 + 2.2), -0.05), (sx_ - 0.03 * sx_, sy * (D / 2 + 2.3), 0.32), 0.04, 6)
        xe += 1.5
    for sx in (-1.0, 1.0):
        for y in (-D / 4, D / 4):
            z_ = roof_z(sx * L / 2, y)
            T.rod('rope', (sx * (L / 2 + 0.03), y, z_ - 0.05), (sx * (L / 2 + 2.2), y * 1.2, 0.12), 0.03, 5)
            T.rod('pole', (sx * (L / 2 + 2.2), y * 1.2, -0.05), (sx * (L / 2 + 2.28), y * 1.2, 0.32), 0.04, 6)
    T.build(name, solid={'cloth': 0.08, 'sadu': 0.05})
    return T, roof_z


MAIN, _ = tent(CAMP[0] + 4.0, CAMP[1] + 4.0, 0.08, 12.0, 4.8, 2.35, 1.75, 1.35, 4, -2.2, 'wrTentMain')
SIDE, _ = tent(CAMP[0] - 12.0, CAMP[1] + 4.0, 0.4, 7.0, 4.0, 2.0, 1.5, 1.25, 2, -3.5, 'wrTentSide', open_front=False)


def campfire(u, v):
    F_ = Local(u, v, Z_CAMP, 0.3, 1.5)
    for k in range(10):
        a = TAU * k / 10
        F_.egg('stone', (0.55 * math.cos(a), 0.55 * math.sin(a), 0.06), 0.16, 0.12, 0.11, rot=(0.0, 0.0, a), sub=1)
    F_.rod('ash', (0.0, 0.0, -0.02), (0.0, 0.0, 0.05), 0.46, 16)
    for a in (0.3, 2.4, 4.4):
        F_.rod('log', (0.42 * math.cos(a), 0.42 * math.sin(a), 0.07), (-0.12 * math.cos(a), -0.12 * math.sin(a), 0.2), 0.055, 6)
    F_.egg('ember', (0.0, 0.0, 0.09), 0.24, 0.24, 0.07, sub=1)
    F_.egg('flame', (0.0, 0.0, 0.28), 0.12, 0.12, 0.26, sub=2)
    F_.egg('flame', (0.08, 0.05, 0.2), 0.08, 0.08, 0.16, sub=1)
    for x, y, s_ in ((0.85, 0.2, 1.0), (0.95, -0.25, 0.8)):      # the dallah coffee pots
        F_.turn('brass', [(0.1 * s_, 0.0), (0.12 * s_, 0.05 * s_), (0.1 * s_, 0.15 * s_), (0.05 * s_, 0.21 * s_), (0.065 * s_, 0.27 * s_),
                          (0.04 * s_, 0.34 * s_), (0.006, 0.37 * s_)], (x, y, 0.0), 'z', 14)
        F_.rod('brass', (x + 0.08 * s_, y, 0.17 * s_), (x + 0.22 * s_, y, 0.31 * s_), 0.018, 6)
    F_.box('rug', -2.5, -1.0, 0.02, -1.0, 0.9, 0.06)
    F_.box('rug2', 1.2, -0.9, 0.02, 2.4, 1.0, 0.06)
    F_.box('cushA', -2.4, 0.95, 0.03, -1.1, 1.35, 0.4)
    F_.box('cushC', 1.3, 1.05, 0.03, 2.3, 1.45, 0.4)
    F_.build('wrFire', smooth={'flame', 'ember', 'stone'})
    return F_


FIRE = campfire(CAMP[0] + 4.0, CAMP[1] - 6.5)


# ------------------------------------------------------------------ camels
def camel(u, v, heading, seed, pose='walk', rider=False, packs=False, phase=1.0):
    """A dromedary drawn from ellipsoids and tapering limbs: barrel, chest, rump and hump, the long neck dipping
    forward and rising to the head, ears, eyes, dark muzzle, legs jointed at elbow, knee, stifle and hock
    on broad pads, a tasselled tail; a saddle blanket with its wooden pommels and saddle bags."""
    C = Local(u, v, ground_h(u, v) - 0.04, heading, 1.6)
    hd = 'hide'
    if pose == 'walk':
        C.egg(hd, (0.0, 0.0, 1.47), 0.92, 0.39, 0.41)
        C.egg(hd, (0.62, 0.0, 1.4), 0.46, 0.36, 0.45)
        C.egg(hd, (-0.7, 0.0, 1.5), 0.44, 0.37, 0.42)
        C.egg(hd, (-0.06, 0.0, 1.86), 0.56, 0.33, 0.42)
        C.sweep(hd, [(0.8, 0.0, 1.6), (1.15, 0.0, 1.38), (1.48, 0.0, 1.42), (1.72, 0.0, 1.75), (1.82, 0.0, 2.12)], [0.27, 0.22, 0.18, 0.16, 0.15], 12)
        hx, hz = 1.98, 2.26
        for s in (-1.0, 1.0):
            sw = 0.2 * s * phase
            C.sweep(hd, [(0.62, 0.2 * s, 1.3), (0.66 + 0.3 * sw, 0.21 * s, 0.98), (0.7 + 0.8 * sw, 0.19 * s, 0.58), (0.72 + 1.2 * sw, 0.19 * s, 0.13)],
                    [0.15, 0.11, 0.075, 0.065], 8)
            C.egg('camelDark', (0.78 + 1.2 * sw, 0.19 * s, 0.06), 0.16, 0.12, 0.065, sub=1)
            C.sweep(hd, [(-0.72, 0.22 * s, 1.42), (-0.56 + 0.3 * sw, 0.24 * s, 0.98), (-0.84 + 0.8 * sw, 0.2 * s, 0.55), (-0.77 + 1.2 * sw, 0.2 * s, 0.13)],
                    [0.2, 0.13, 0.08, 0.065], 8)
            C.egg('camelDark', (-0.72 + 1.2 * sw, 0.2 * s, 0.06), 0.16, 0.12, 0.065, sub=1)
        C.sweep(hd, [(-1.12, 0.0, 1.66), (-1.2, 0.0, 1.35), (-1.19, 0.0, 1.05)], [0.06, 0.045, 0.03], 6)
        C.egg('camelDark', (-1.19, 0.0, 0.98), 0.05, 0.05, 0.1, sub=1)
        hump = (-0.06, 1.86)
    else:
        C.egg(hd, (0.0, 0.0, 0.62), 0.92, 0.44, 0.42)
        C.egg(hd, (0.6, 0.0, 0.6), 0.45, 0.4, 0.45)
        C.egg(hd, (-0.7, 0.0, 0.62), 0.44, 0.42, 0.42)
        C.egg(hd, (-0.06, 0.0, 1.02), 0.56, 0.35, 0.42)
        for s in (-1.0, 1.0):
            C.egg(hd, (0.78, 0.34 * s, 0.13), 0.45, 0.13, 0.13)
            C.egg(hd, (-0.45, 0.43 * s, 0.2), 0.5, 0.16, 0.18)
            C.egg('camelDark', (1.2, 0.3 * s, 0.07), 0.13, 0.1, 0.06, sub=1)
        C.sweep(hd, [(0.82, 0.0, 0.8), (1.12, 0.0, 0.82), (1.35, 0.0, 1.1), (1.45, 0.0, 1.5), (1.47, 0.0, 1.74)], [0.27, 0.22, 0.18, 0.16, 0.15], 12)
        C.sweep(hd, [(-1.12, 0.0, 0.8), (-1.2, 0.0, 0.5), (-1.16, 0.0, 0.25)], [0.06, 0.045, 0.03], 6)
        hx, hz = 1.63, 1.88
        hump = (-0.06, 1.02)
    C.egg(hd, (hx, 0.0, hz), 0.3, 0.14, 0.15, rot=(0.0, 0.3, 0.0))
    C.egg(hd, (hx + 0.24, 0.0, hz - 0.09), 0.15, 0.11, 0.12, rot=(0.0, 0.3, 0.0))
    C.egg('camelDark', (hx + 0.35, 0.0, hz - 0.13), 0.05, 0.09, 0.07, sub=1)
    for s in (-1.0, 1.0):
        C.egg(hd, (hx - 0.12, 0.09 * s, hz + 0.16), 0.04, 0.03, 0.08, sub=1)
        C.egg('camelDark', (hx + 0.04, 0.13 * s, hz + 0.06), 0.025, 0.02, 0.025, sub=1)
    if rider or packs:
        bx, bz = hump
        C.egg('blanket', (bx, 0.0, bz + 0.06), 0.64, 0.42, 0.37)
        C.rod('saddle', (bx + 0.46, 0.0, bz + 0.15), (bx + 0.5, 0.0, bz + 0.62), 0.045, 8)
        C.rod('saddle', (bx - 0.56, 0.0, bz + 0.15), (bx - 0.6, 0.0, bz + 0.56), 0.045, 8)
        for s in (-1.0, 1.0):
            C.box('bag', bx - 0.45, 0.4 * s, bz - 0.55, bx + 0.2, 0.52 * s, bz - 0.05)
        if packs:
            C.egg('rug2', (bx, 0.0, bz + 0.45), 0.5, 0.35, 0.2)
        if rider:
            for s in (-1.0, 1.0):
                C.sweep('robe', [(bx, 0.18 * s, bz + 0.42), (bx + 0.12, 0.42 * s, bz + 0.2), (bx + 0.2, 0.45 * s, bz - 0.25)], [0.11, 0.1, 0.09], 8)
    C.build(f'wrCamel{seed}', smooth={'hide', 'camelDark', 'blanket', 'rug2'})
    return C, hump


SC = PL.people_scale(exaggerate=1.5)
FIG = 1.75 * 1.5                                                 # a figure's height in metres
spots = []
riders = []
CARAVAN = []
for k, (u, v, rid, pk) in enumerate(((-16.0, -27.0, True, False), (-7.5, -26.0, True, False), (1.0, -25.0, False, True))):
    C, hump = camel(u, v, 0.06, 500 + k, 'walk', rider=rid, packs=pk, phase=(1.0, -0.8, 0.9)[k])
    CARAVAN.append(C)
    if rid:
        uu, vv, zz = C.at(hump[0], 0.0, hump[1] + 0.42)
        riders.append((*XY(uu, vv), zz - 0.42 * FIG))
for a, b in zip(CARAVAN[1:], CARAVAN):                            # the lead ropes, halter to saddle
    p0 = a.at(-0.66, 0.0, 2.2)
    p1 = b.at(2.3, 0.0, 2.15)
    tube('wrLeadRope', MAT['rope'], [P(*p0), P((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2 - 0.5), P(*p1)], 0.05 * S, 1)
lead = CARAVAN[-1].at(2.3, 0.0, 2.15)
tube('wrLeadRope', MAT['rope'], [P(*lead), P(lead[0] + 2.2, lead[1] + 0.2, 1.6)], 0.05 * S, 1)
spots.append((*XY(lead[0] + 2.8, lead[1] + 0.25), ground_h(lead[0] + 2.8, lead[1] + 0.25)))
camel(CAMP[0] + 18.0, CAMP[1] - 3.0, 2.6, 510, 'couched', packs=True)
camel(CAMP[0] + 19.5, CAMP[1] - 9.0, 2.2, 511, 'couched')


# ------------------------------------------------------------------ the 4x4 and its tracks
def jeep(u, v, heading):
    """A desert pickup: its body run across from a side outline with the wheel arches cut in it, flared arches,
    a cab with real pillars and the glass set back in them, a grille with its bars, headlamps, bumpers,
    mirrors; the open bed with its benches, a canopy on a steel frame; wheels with rounded tyres, rims and hubs."""
    J_ = Local(u, v, Z_JEEP, heading, 1.6)

    def arc(cx, cz, r, n=10):
        return [(cx + r * math.cos(math.pi * (1.0 - i / n)), cz + r * math.sin(math.pi * (1.0 - i / n))) for i in range(n + 1)]
    prof = ([(-2.55, 0.52), (-1.98, 0.52)] + arc(-1.45, 0.43, 0.53) + [(-0.92, 0.52), (1.02, 0.52)] + arc(1.55, 0.43, 0.53)
            + [(2.08, 0.52), (2.58, 0.56), (2.66, 0.9), (2.6, 1.12), (1.0, 1.17), (0.96, 1.02), (-2.55, 1.02)])
    J_.prism('body', prof, -0.88, 0.88)
    for cx in (-1.45, 1.55):
        for s in (-1.0, 1.0):
            J_.sweep('trim', [(cx + 0.58 * math.cos(math.pi * (1.0 - i / 10)), 0.9 * s, 0.43 + 0.58 * math.sin(math.pi * (1.0 - i / 10))) for i in range(11)],
                     [0.05] * 11, 6)
    J_.box('body', -0.42, -0.82, 1.0, 0.96, 0.82, 1.28)
    J_.box('body', -0.45, -0.8, 1.79, 0.62, 0.8, 1.88)
    for s in (-1.0, 1.0):
        J_.rod('body', (0.95, 0.78 * s, 1.2), (0.6, 0.77 * s, 1.83), 0.045, 8)
        J_.box('body', 0.2, 0.73 * s, 1.26, 0.3, 0.82 * s, 1.81)
        J_.box('body', -0.46, 0.72 * s, 1.26, -0.3, 0.82 * s, 1.81)
        J_.box('glass', -0.3, 0.7 * s, 1.28, 0.9, 0.76 * s, 1.78)
        J_.box('trim', 0.86, 0.84 * s, 1.34, 0.96, 1.0 * s, 1.5)
        J_.box('trim', 0.0, 0.82 * s, 1.17, 0.14, 0.85 * s, 1.2)
        J_.rod('lamp', (2.6, 0.68 * s, 0.86), (2.69, 0.68 * s, 0.86), 0.1, 12)
        J_.rod('steel', (2.58, 0.68 * s, 0.86), (2.65, 0.68 * s, 0.86), 0.125, 12)
        J_.box('lamp', -2.58, 0.7 * s, 0.82, -2.53, 0.82 * s, 0.98)
    J_.box('body', -0.47, -0.8, 1.26, -0.38, 0.8, 1.32)
    J_.prism('glass', [(0.89, 1.2), (0.56, 1.8), (0.52, 1.8), (0.85, 1.2)], -0.72, 0.72)
    J_.box('glass', -0.44, -0.58, 1.32, -0.4, 0.58, 1.74)
    J_.box('trim', 2.6, -0.58, 0.66, 2.66, 0.58, 1.0)
    for z in (0.72, 0.81, 0.9):
        J_.box('steel', 2.65, -0.58, z, 2.69, 0.58, z + 0.035)
    J_.box('steel', 2.58, -0.92, 0.46, 2.82, 0.92, 0.66)
    J_.box('steel', -2.68, -0.9, 0.48, -2.5, 0.9, 0.62)
    J_.box('trim', -2.52, -0.8, 1.03, -0.5, 0.8, 1.07)
    for s in (-1.0, 1.0):
        J_.box('body', -2.55, 0.8 * s, 1.0, -0.45, 0.88 * s, 1.34)
        J_.box('bench', -2.4, 0.46 * s, 1.07, -0.62, 0.78 * s, 1.4)
        J_.box('cushA', -2.4, 0.46 * s, 1.4, -0.62, 0.78 * s, 1.47)
        for x in (-2.5, -0.52):
            J_.rod('steel', (x, 0.86 * s, 1.3), (x, 0.86 * s, 2.55), 0.035, 8)
        J_.rod('steel', (-2.5, 0.86 * s, 2.55), (-0.52, 0.86 * s, 2.55), 0.03, 8)
    J_.box('body', -2.6, -0.88, 1.0, -2.52, 0.88, 1.32)
    J_.box('body', -0.52, -0.88, 1.0, -0.44, 0.88, 1.34)
    J_.box('canopy', -2.64, -0.96, 2.56, -0.38, 0.96, 2.61)
    tyre = [(0.3, -0.15), (0.4, -0.15), (0.44, -0.1), (0.44, 0.1), (0.4, 0.15), (0.3, 0.15)]
    for cx in (-1.45, 1.55):
        for s in (-1.0, 1.0):
            J_.turn('tyre', [(r, s * 0.8 + a) for r, a in tyre], (cx, 0.0, 0.43), 'y', 20)
            J_.turn('rim', [(0.3, s * 0.8 - 0.13 * s), (0.3, s * 0.8 + 0.11 * s), (0.08, s * 0.8 + 0.13 * s)], (cx, 0.0, 0.43), 'y', 16)
    J_.turn('tyre', [(r, -0.72 + a * 0.9) for r, a in tyre], (0.0, 0.0, 1.5), 'x', 20)
    J_.build('wrJeep', smooth={'tyre', 'lamp'})
    return J_


JEEP_HEADING = math.atan2(-4.5, -2.5)
JP = jeep(JEEP[0], JEEP[1], JEEP_HEADING)


# ------------------------------------------------------------------ people
def seated(L, x, y, z):
    uu, vv, zz = L.at(x, y, z)
    return (*XY(uu, vv), zz - 0.42 * FIG)


for x, y in ((0.4, 2.0), (-0.6, 2.4), (2.3, -0.9)):            # visitors by the 4x4
    uu, vv, _ = JP.at(x, y)
    spots.append((*XY(uu, vv), ground_h(uu, vv)))
riders += [seated(JP, -1.6, 0.6, 1.47), seated(JP, -1.0, -0.6, 1.47)]
for x, y in ((0.6, 1.4), (-1.9, -1.4)):                         # the host by the fire, a guest
    uu, vv, _ = FIRE.at(x, y)
    spots.append((*XY(uu, vv), Z_CAMP))
uu, vv, _ = MAIN.at(1.5, -3.6)
spots.append((*XY(uu, vv), Z_CAMP))
top = on_rock(1.4, 3.0, ARCH_TREE)                              # a visitor on the bridge, more at its foot
if top is not None:
    spots.append((*XY(1.4, 3.0), top - 0.05))
for u, v in ((6.0, -7.0), (8.5, -6.0), (-14.0, -8.0)):
    spots.append((*XY(u, v), ground_h(u, v)))
K.people(spots, SC, seed=11)
K.people(riders, SC, seed=12)

render('wadi-rum')
