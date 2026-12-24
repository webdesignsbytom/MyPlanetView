# Matobo Hills in the high-quality look (hq.py, parts.py), laid out in metres: a low whaleback dome of
# bare granite, its sheets peeling in steps, streaked by rain and lichen; on its summit World's View,
# the ring of huge rounded boulders round the plain granite grave slab with its bronze plate; balancing
# kopjes, stacks of rounded boulders, on its flanks and on the two small domes beside it; msasa trees
# and bush in the savanna grass round its foot, and visitors on the summit.
# Run: blender -b --factory-startup -P matobo-hills.py -- matobo-hills-1024.png 1024 matobo-hills.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
rng = random.Random(1904)
PL = Plan(0.075, origin=(0.0, 1.0))
S = PL.S


def granite(name, base, mottle, streak, lichen):
    """Weathered granite: grey-beige mottled darker, rain streaks running down it and grey-green lichen
    in patches, its grain rough."""
    mat = material(name, base, 0.85, vary=mottle, vary_scale=1.0 / (1.6 * S), bump=0.4, bump_scale=300)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    src = bsdf.inputs['Base Color'].links[0].from_socket
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (0.7 * S), 1.0 / (0.7 * S), 1.0 / (4.2 * S))
    l.new(coord.outputs['Object'], mp.inputs['Vector'])
    out = src
    for vec, scale, at, colour in ((mp.outputs['Vector'], 1.0, (0.5, 0.72), streak), (coord.outputs['Object'], 1.0 / (2.2 * S), (0.5, 0.8), lichen)):
        tex = n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = scale
        tex.inputs['Detail'].default_value = 5.0
        l.new(vec, tex.inputs['Vector'])
        ramp = n.new('ShaderNodeValToRGB')
        els = ramp.color_ramp.elements
        els[0].position, els[0].color = at[0], (1.0, 1.0, 1.0, 1.0)
        els[1].position, els[1].color = at[1], lin(colour)
        l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
        mix = n.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        mix.blend_type = 'MULTIPLY'
        mix.inputs['Factor'].default_value = 1.0
        l.new(out, mix.inputs['A'])
        l.new(ramp.outputs['Color'], mix.inputs['B'])
        out = mix.outputs['Result']
    l.new(out, bsdf.inputs['Base Color'])
    return mat


M['mhDome'] = cavity(granite('mhDome', '#a9a192', '#928a7b', '#888275', '#8a8e7c'), 0.06, 0.8)
M['mhGranite'] = cavity(granite('mhGranite', '#b3aa99', '#948b7b', '#7d766a', '#7b8170'), 0.06, 0.8)
M['mhGraniteB'] = cavity(granite('mhGraniteB', '#a99f8e', '#8c8373', '#766f63', '#767b6a'), 0.06, 0.8)
M['mhGrass'] = material('mhGrass', '#8a9c48', 0.92, vary='#aea65c', vary_scale=0.6 / S, bump=0.25, bump_scale=420)
M['mhSoil'] = material('mhSoil', '#bca782', 0.95, vary='#ab9671', vary_scale=1.0 / S, bump=0.3, bump_scale=500)
M['mhSlab'] = material('mhSlab', '#a39d92', 0.6, vary='#978f83', vary_scale=4.0 / S, bump=0.1, bump_scale=300)
M['mhBronze'] = material('mhBronze', '#5e4f33', 0.45, metallic=0.7)
M['mhBark'] = material('mhBark', '#6c6052', 0.9, vary='#5f5547', vary_scale=10, bump=0.4, bump_scale=150)
M['mhLeaf'] = material('mhLeaf', '#5b8738', 0.8, vary='#66923f', vary_scale=8, bump=0.3, bump_scale=120)
M['mhLeafB'] = material('mhLeafB', '#7b8c3a', 0.8, vary='#879843', vary_scale=8, bump=0.3, bump_scale=120)
M['mhLeafC'] = material('mhLeafC', '#a3963f', 0.8, vary='#ad9f48', vary_scale=8, bump=0.3, bump_scale=120)
M['mhBush'] = material('mhBush', '#4d7633', 0.85, vary='#56803a', vary_scale=8, bump=0.3, bump_scale=120)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the ground: the granite domes in the savanna grass
DOMES = [(0.0, 4.5, 16.0, 13.0, 7.5), (-11.0, 9.5, 5.0, 4.0, 2.6), (10.5, -6.0, 5.5, 4.0, 1.6)]   # middle, half-widths, height


def dome(x, y):
    """The bare rock's height over the grass (0 off the rock), its sheets peeling in steps 2 m apart."""
    wob = 1.0 + 0.08 * noise.noise(Vector((x * 0.12, y * 0.12, 3.0)))
    best = 0.0
    for cx, cy, rx, ry, h in DOMES:
        q = math.hypot((x - cx) / rx, (y - cy) / ry) * wob
        if q < 1.0:
            best = max(best, h * (1.0 - q ** 2.6) ** 1.2)
    if best <= 0.0:
        return 0.0
    k, f = divmod(best / 2.0, 1.0)
    return 2.0 * (k + 0.7 * f + 0.3 * smooth((f - 0.8) / 0.2)) + 0.25 * noise.noise(Vector((x * 0.3, y * 0.3, 7.0))) * min(1.0, best)


def g(x, y):
    return max(0.12 * noise.noise(Vector((x * 0.2, y * 0.2, 1.0))), dome(x, y))


GRASS, SOIL, ROCK = range(3)


def pick(z, nz, x, y):
    d = dome(x / S + PL.ox, y / S + PL.oy)
    return ROCK if d > 0.35 else SOIL if d > 0.0 else GRASS


ground_tile(lambda x, y: g(x / S + PL.ox, y / S + PL.oy) * S, [M['mhGrass'], M['mhSoil'], M['mhDome']], pick, rings=320, segs=940)
K = Kit(PL)

# ------------------------------------------------------------------ the boulders: World's View's ring, the balancing kopjes, loose boulders
STONES, STONES_B = bmesh.new(), bmesh.new()


def boulder(x, y, z, rx, ry, rz, a, tilt=0.0, cuts=1, seat=-0.9, crown=9.0):
    """A weathered granite boulder: a rounded lump swollen by noise, split flat on a side or two, a crack
    round it and tafoni pitted into its lower flanks, sitting on a small flat seat (and carrying the next
    boulder on a flat crown); its middle at height z, turned by a and leaning by tilt."""
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=4, radius=1.0)
    off = Vector((rng.uniform(0, 50), rng.uniform(0, 50), rng.uniform(0, 50)))
    planes = [(Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.3, 0.3))).normalized(), rng.uniform(0.7, 0.88)) for _ in range(cuts)]
    crack, at = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.5, 0.5))).normalized(), rng.uniform(-0.3, 0.3)
    for v in tmp.verts:
        n = v.co.normalized()
        p = n * (1.0 + 0.16 * noise.noise(n * 0.9 + off) + 0.06 * noise.noise(n * 2.4 + off) + 0.02 * noise.noise(n * 6.0 + off))
        for pn, d in planes:                                           # the split faces
            if p.dot(pn) > d:
                p -= pn * (p.dot(pn) - d)
        gap = abs(p.dot(crack) - at)
        if gap < 0.05:                                                 # the crack
            p *= 1.0 - (0.05 - gap) * 1.4
        if n.z < 0.3:                                                  # tafoni on the lower flanks
            pit = noise.voronoi(n * 3.5 + off)[0][0]
            if pit < 0.22:
                p *= 1.0 - (0.22 - pit) * 0.35 * (0.3 - n.z)
        p.z = min(max(p.z, seat), crown)
        v.co = p
    m = (Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X')
         @ Matrix.Diagonal((rx * S, ry * S, rz * S, 1.0)))
    bmesh.ops.transform(tmp, matrix=m, verts=tmp.verts)
    me = bpy.data.meshes.new('boulderTmp')
    tmp.to_mesh(me)
    tmp.free()
    (STONES if rng.random() < 0.5 else STONES_B).from_mesh(me)
    bpy.data.meshes.remove(me)


RC = (0.0, 5.0)                                                        # World's View: the ring round the grave, open to the front
for k in range(8):
    a = math.radians(-60.0 + 235.0 * k / 7)
    rx, rz = rng.uniform(2.6, 3.3), rng.uniform(2.1, 2.7)
    x, y = RC[0] + 7.2 * math.cos(a), RC[1] + 7.2 * math.sin(a)
    boulder(x, y, g(x, y) + rz * 0.62, rx, rx * rng.uniform(0.75, 0.95), rz, rng.uniform(0, math.pi), rng.uniform(-0.06, 0.06), cuts=rng.choice((1, 2)))

STACKS = [  # x, y, the boulders from the bottom up (rx, ry, rz); each balances on the one below, off its middle
    (-11.0, -2.5, [(3.4, 2.6, 2.2), (1.7, 1.5, 1.4), (2.4, 1.6, 1.5)]),
    (10.5, -6.0, [(3.0, 2.5, 2.0), (2.6, 1.7, 1.7), (1.2, 1.0, 1.1)]),
    (12.5, 7.0, [(3.4, 2.9, 2.4), (1.9, 1.6, 1.6), (2.8, 2.0, 1.8)]),
    (-11.0, 10.0, [(3.0, 2.5, 2.2), (2.0, 1.6, 1.7), (1.5, 1.3, 1.2), (1.1, 0.9, 1.0)]),
    (-8.0, -10.5, [(2.6, 2.2, 1.7), (2.0, 1.3, 1.2)]),
    (8.0, 12.5, [(2.8, 2.3, 2.1), (2.2, 1.5, 1.5)]),
    (-15.0, 3.5, [(2.4, 2.0, 1.8), (1.6, 1.1, 1.2)])]
for x, y, sizes in STACKS:
    top = None
    for i, (rx, ry, rz) in enumerate(sizes):
        last = i == len(sizes) - 1
        if top is None:
            bx, by, z = x, y, g(x, y) + rz * 0.6
        else:
            bx, by = x + rng.uniform(-0.3, 0.3) * rx, y + rng.uniform(-0.3, 0.3) * ry
            z = top + rz * 0.88
        boulder(bx, by, z, rx, ry, rz, rng.uniform(0, math.pi), rng.uniform(-0.15, 0.15), cuts=rng.choice((1, 2)), crown=9.0 if last else 0.92)
        top = z + rz * 0.92
for x, y, rx, rz in ((-5.5, -6.5, 1.6, 1.2), (4.0, -9.5, 1.3, 1.0), (14.5, -0.5, 1.8, 1.4), (-3.0, 15.0, 2.2, 1.7), (14.0, -11.0, 1.1, 0.9),
                     (-13.5, -8.0, 1.4, 1.1), (6.5, -3.5, 1.2, 0.9), (-7.5, 1.0, 1.0, 0.8), (3.0, 16.5, 1.5, 1.2)):
    boulder(x, y, g(x, y) + rz * 0.55, rx, rx * rng.uniform(0.75, 0.95), rz, rng.uniform(0, math.pi), cuts=rng.choice((1, 2)))
finish('boulders', STONES, M['mhGranite'], smooth_all=True)
finish('bouldersB', STONES_B, M['mhGraniteB'], smooth_all=True)

# ------------------------------------------------------------------ the grave: a plain granite slab, its bronze plate
GZ = g(*RC)
K.box('slab', RC[0] - 1.4, RC[1] - 0.9, RC[0] + 1.4, RC[1] + 0.9, GZ - 0.3, GZ + 0.35)
K.box('bronze', RC[0] - 0.95, RC[1] - 0.55, RC[0] + 0.95, RC[1] + 0.55, GZ + 0.35, GZ + 0.39)

# ------------------------------------------------------------------ msasa trees and bush round the foot of the dome
ROUND = {}


def round_blob(role, x, y, z, r, squat=1.0):
    ROUND.setdefault(role, []).append((PL.p(x, y, z), r * S, squat))


def msasa(x, y, h, r, role):
    """A msasa: a short trunk forking into a few limbs under a broad umbrella crown."""
    z0 = g(x, y)
    fork = (x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3), z0 + h * 0.45)
    tube(f'trunk{x:+.0f}{y:+.0f}', M['mhBark'], [PL.p(x, y, z0 - 0.2), PL.p(*fork)], 0.2 * S).data.use_fill_caps = True
    for j in range(4):
        a = 2 * math.pi * j / 4 + rng.uniform(0.0, 0.6)
        tip = (x + 0.5 * r * math.cos(a), y + 0.5 * r * math.sin(a), z0 + h * 0.78)
        tube(f'limb{x:+.0f}{y:+.0f}{j}', M['mhBark'], [PL.p(*fork), PL.p(*tip)], 0.11 * S).data.use_fill_caps = True
    round_blob(role, x, y, z0 + h * 0.86, r * 0.6, 0.5)
    for j in range(7):
        a = 2 * math.pi * j / 7 + rng.uniform(0.0, 0.5)
        d = r * rng.uniform(0.45, 0.62)
        round_blob(role, x + d * math.cos(a), y + d * math.sin(a), z0 + h * rng.uniform(0.76, 0.84), r * rng.uniform(0.4, 0.5), 0.55)


for x, y, h, r, role in ((-6.0, 16.0, 6.5, 2.8, 'leaf'), (8.5, 15.0, 6.0, 2.4, 'leafB'), (-15.0, -3.5, 5.5, 2.4, 'leafC'), (15.5, 2.5, 6.0, 2.5, 'leaf'),
                         (6.0, -13.5, 5.0, 2.2, 'leafB'), (-16.0, 8.0, 5.0, 2.0, 'leafB'), (16.0, -6.0, 4.6, 2.0, 'leafC'), (-1.0, 18.0, 5.0, 2.0, 'leafC')):
    msasa(x, y, h, r, role)
placed = 0
for _ in range(3000):                                                  # bush in the grass
    if placed >= 34:
        break
    x, y = rng.uniform(-19.0, 19.0), rng.uniform(-19.0, 21.0)
    if PL.r(x, y) > PL.reach - 1.4 or dome(x, y) > 0.0 or any(math.hypot(x - sx, y - sy) < 3.6 for sx, sy, _ in STACKS):
        continue
    placed += 1
    r = rng.uniform(0.5, 1.1)
    for k in range(2):
        a = rng.uniform(0, 2 * math.pi)
        round_blob('bush', x + 0.4 * r * math.cos(a), y + 0.4 * r * math.sin(a), g(x, y) + r * 0.45, r * 0.8, 0.8)

K.people([(x, y, g(x, y)) for x, y in ((-2.2, 3.4), (1.9, 2.6), (-0.6, 1.8), (2.6, 4.6), (-3.4, 6.2), (3.0, -3.5), (3.7, -4.6))],
         PL.people_scale(1.0), seed=1904)
K.build({'slab': M['mhSlab'], 'bronze': M['mhBronze']})
ROUND_MATS = {'leaf': M['mhLeaf'], 'leafB': M['mhLeafB'], 'leafC': M['mhLeafC'], 'bush': M['mhBush']}
for role, blobs in ROUND.items():
    blob_cloud(f'mh{role}Round', ROUND_MATS[role], blobs, subdivisions=3)
render('matobo-hills')
