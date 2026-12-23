# The Galápagos Islands in the high-quality look (hq.py, parts.py), laid out in metres, after the toon:
# a few metres of a volcanic island's shore seen close, its animals at their real size as simple
# sculpted shapes. Charcoal pahoehoe lava along the shore, swelling in lobes creased where they meet,
# each lobe's skin wrinkled into ropes bowed downstream, split by cracks, with tide pools in its
# hollows and lava cactus in its cracks; a cove of white coral sand; the sea a band along the back,
# clear, turquoise over the sand and deeper blue farther out, foam where it laps the shore. Inland the
# arid zone's red-brown earth with saltbush, a grey-green ground cover, stones, a tree opuntia with its
# scaly trunk and crown of pads, and palo santo trees, grey-white and bare. A giant tortoise in front,
# its shell parted into scutes; marine iguanas piled on the lava, black with spiky crests and salt-white
# heads; a sea lion asleep on the sand and another propped up looking out to sea; a blue-footed booby
# on a rock in the shallows. No volcano and no Pinnacle Rock: at this size they would not fit.
# Run: blender -b --factory-startup -P galapagos.py -- galapagos-1024.png 1024 galapagos.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
PL = Plan(0.24, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(6390)


def water():
    """The sea: clear, its colour deepening the farther light goes through it; shadows pass."""
    mat = material('gaWater', '#f4fcfb', 0.03, bump=0.05, bump_scale=3.0 / S, transmission=1.0)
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
    vol.inputs['Color'].default_value = lin('#3fc4c4')
    vol.inputs['Density'].default_value = 12.0
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


def shell(name, base, seam):
    """A tortoise's shell: its scutes, each a plate of horn, parted by dark seams."""
    mat = material(name, base, 0.6, vary='#61563f', vary_scale=6.0 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    col = n['Principled BSDF'].inputs['Base Color']
    vor = n.new('ShaderNodeTexVoronoi')
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs['Scale'].default_value = 1.0 / (0.26 * S)
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], vor.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.03, lin(seam)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.09, (1.0, 1.0, 1.0, 1.0)
    l.new(vor.outputs['Distance'], ramp.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    l.new(col.links[0].from_socket, mix.inputs[6])
    l.new(ramp.outputs['Color'], mix.inputs[7])
    l.new(mix.outputs[2], col)
    return mat


M['gaWater'] = water()
M['gaBed'] = material('gaBed', '#1d4c60', 0.9, vary='#245a6c', vary_scale=0.8 / S)
M['gaShallow'] = material('gaShallow', '#e0d6ba', 0.9, vary='#cfc5a6', vary_scale=0.6 / S)
M['gaLava'] = material('gaLava', '#4c4946', 0.4, vary='#5a5651', vary_scale=0.8 / S, bump=0.5, bump_scale=8.0 / S, coat=0.3)
M['gaWetLava'] = material('gaWetLava', '#302e2c', 0.25, bump=0.5, bump_scale=8.0 / S, coat=0.5)
M['gaSand'] = material('gaSand', '#ece4cf', 0.9, vary='#ddd3b9', vary_scale=0.8 / S, bump=0.2, bump_scale=10.0 / S)
M['gaEarth'] = material('gaEarth', '#74695b', 0.95, vary='#807262', vary_scale=0.4 / S, bump=0.3, bump_scale=6.0 / S)
M['gaGrass'] = material('gaGrass', '#a39468', 0.95, vary='#978a62', vary_scale=0.6 / S)
M['gaMat'] = material('gaMat', '#7f8c6c', 0.95, vary='#909b7c', vary_scale=1.2 / S, bump=0.5, bump_scale=14.0 / S)
M['gaShrub'] = material('gaShrub', '#66714a', 0.9, vary='#7a8158', vary_scale=1.5 / S, bump=0.4, bump_scale=6.0 / S)
M['gaCover'] = material('gaCover', '#8b9878', 0.9, vary='#9aa585', vary_scale=2.0 / S, bump=0.4, bump_scale=10.0 / S)
M['gaPad'] = material('gaPad', '#6e8c44', 0.7, vary='#7d9a4f', vary_scale=2.0 / S)
M['gaBark'] = material('gaBark', '#8a6a4c', 0.9, vary='#77593f', vary_scale=3.0 / S, bump=0.6, bump_scale=12.0 / S)
M['gaPaloSanto'] = material('gaPaloSanto', '#cbc8bf', 0.8, vary='#b9b5aa', vary_scale=3.0 / S, bump=0.3, bump_scale=10.0 / S)
M['gaCactus'] = material('gaCactus', '#9d9a5a', 0.7, vary='#878a55', vary_scale=4.0 / S, bump=0.4, bump_scale=30.0 / S)
M['gaBoulder'] = material('gaBoulder', '#3d3a37', 0.5, vary='#4a4642', vary_scale=2.0 / S, bump=0.6, bump_scale=6.0 / S, coat=0.2)
M['gaFoam'] = material('gaFoam', '#f4f7f6', 0.6)
M['gaSkin'] = material('gaSkin', '#6b675d', 0.8, bump=0.3, bump_scale=20.0 / S)
M['gaIguana'] = material('gaIguana', '#232220', 0.35, vary='#38342f', vary_scale=8.0 / S, bump=0.5, bump_scale=30.0 / S, coat=0.35)
M['gaIguanaHead'] = material('gaIguanaHead', '#d2cdc1', 0.85, vary='#b9b3a5', vary_scale=20.0 / S, bump=0.6, bump_scale=40.0 / S)
M['gaSeaLion'] = material('gaSeaLion', '#76604b', 0.3, vary='#836b54', vary_scale=4.0 / S, coat=0.4)
M['gaSeaLionWet'] = material('gaSeaLionWet', '#3f3a35', 0.2, coat=0.6)
M['gaWhite'] = material('gaWhite', '#f1efe9', 0.7)
M['gaBrown'] = material('gaBrown', '#6e5a45', 0.8)
M['gaFeet'] = material('gaFeet', '#3fa7d6', 0.4)
M['gaBeak'] = material('gaBeak', '#7f93a0', 0.5)
M['gaShell'] = shell('gaShell', '#564b3a', '#3a3227')


# ------------------------------------------------------------------ the shore: the sea a band along the back
def coast(X):
    """Where the waterline runs, y at x."""
    return 2.6 + 0.45 * math.sin(X / 1.3) + 0.22 * math.sin(X / 0.6 + 1.0)


def inland(X, Y):
    """How far inland of the waterline (negative out at sea)."""
    return coast(X) - Y


def cove(X, Y):
    """How much (X, Y) belongs to the sandy cove, 0 to 1."""
    return sst(0.5, 1.2, X) * sst(5.6, 4.6, X) * sst(2.7, 1.6, inland(X, Y))


def lava(X, Y):
    """How much (X, Y) is bare lava: the shore, and tongues running inland at either side."""
    reach = 3.0 + 2.2 * sst(-1.0, -3.2, X) * (1.0 + 0.5 * noise.noise((X / 1.4, Y / 1.4, 3.0))) + 1.6 * sst(4.0, 5.5, X) + 0.8 * noise.noise((X / 1.1, Y / 1.1, 14.0))
    return sst(reach + 0.25, reach - 0.15, inland(X, Y)) * (1.0 - cove(X, Y))


LOBES = {}                                                        # the pahoehoe's lobes, hashed by 1.3 m squares
for i in range(-6, 6):
    for j in range(-6, 6):
        LOBES[(i, j)] = (1.3 * (i + rng.uniform(0.15, 0.85)), 1.3 * (j + rng.uniform(0.15, 0.85)), rng.uniform(0.0, 0.12),
                         math.pi / 2 + rng.uniform(-0.9, 0.9))
# its middle, how much higher it swells, the way it flowed


def lobe(X, Y):
    """The nearest lobe, and how far (X, Y) lies from the crease with the next."""
    ci, cj = math.floor(X / 1.3), math.floor(Y / 1.3)
    d1, d2, near = 1e9, 1e9, None
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            L = LOBES.get((ci + di, cj + dj))
            if L:
                d = math.hypot(X - L[0], Y - L[1])
                if d < d1:
                    d1, d2, near = d, d1, L
                elif d < d2:
                    d2 = d
    return near, (d2 - d1) / 2.0


def lava_relief(X, Y):
    """Pahoehoe: each lobe a swelling creased where it meets the next, its skin wrinkled into ropes bowed
    round a point upstream, split by cracks."""
    (cx, cy, h, a), edge = lobe(X, Y)
    dome = (0.08 + h) * sst(0.0, 0.45, edge)
    s = math.hypot(X - cx + 0.9 * math.cos(a), Y - cy + 0.9 * math.sin(a)) + 0.12 * noise.noise((X / 0.8, Y / 0.8, 4.0))
    ropes = 0.02 * math.sin(2 * math.pi * s / 0.18) * sst(0.06, 0.25, edge)
    crack = 0.05 * sst(0.06, 0.0, abs(noise.noise((X / 0.7, Y / 0.7, 6.0))))
    return dome + ropes - crack + 0.025 * noise.noise((X / 0.3, Y / 0.3, 5.0))


PILE_AT = (0.3, 1.2)                                             # where the iguanas lie piled


def H(X, Y):
    c = inland(X, Y)
    top = 0.12 + 0.16 * sst(0.0, 6.0, c) + 0.05 * noise.noise((X / 1.5, Y / 1.5, 8.0))
    rock = top + 0.06 + lava_relief(X, Y)
    if c < 0.0:                                                     # the sea floor, the lava running out under it
        floor = -0.08 - 0.21 * sst(-0.6, -2.6, c) + 0.02 * noise.noise((X / 0.8, Y / 0.8, 7.0))
        return floor + (rock - floor) * sst(-0.5, 0.0, c) * lava(X, Y)
    beach = -0.1 + 0.28 * sst(-0.3, 2.2, c)
    pools = (0.28 * sst(0.25, 0.4, noise.noise((X / 0.9, Y / 0.9, 9.0))) * sst(0.15, 0.45, c) * sst(2.2, 1.5, c)
             * sst(1.0, 1.6, math.hypot(X - PILE_AT[0], Y - PILE_AT[1])))   # tide pools in the shore's lava, none under the iguanas
    solid = top + (rock - pools - top) * lava(X, Y)
    return solid + (beach - solid) * cove(X, Y)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    Z = z / S
    if Z < -0.02 and inland(X, Y) < -2.0 + 0.4 * noise.noise((X / 1.2, Y / 1.2, 10.0)):
        return 0
    if Z < -0.02 and (lava(X, Y) < 0.5 or inland(X, Y) < -0.6 + 0.2 * noise.noise((X / 0.7, Y / 0.7, 15.0))):
        return 1
    if cove(X, Y) > 0.5:
        return 4
    if lava(X, Y) > 0.5:
        if Z < 0.04:
            return 3
        return 2
    if noise.noise((X / 1.1, Y / 1.1, 13.0)) > 0.1:                  # a grey-green mat of low plants in patches
        return 7
    if noise.noise((X / 0.6, Y / 0.6, 11.0)) > 0.35:
        return 6
    return 5


def side(z, x, y):
    X, Y = plan_of(x, y)
    if inland(X, Y) < 0.0:
        return 0
    if cove(X, Y) > 0.5:
        return 4
    if lava(X, Y) > 0.5 or z < 0.05 + 0.012 * noise.noise((X / 0.9, Y / 0.9, 16.0)):   # the cut through the lava; the soil lies on it
        return 2
    return 5


ground = ground_tile(lambda x, y: H(*plan_of(x, y)) * S,
                     [M['gaBed'], M['gaShallow'], M['gaLava'], M['gaWetLava'], M['gaSand'], M['gaEarth'], M['gaGrass'], M['gaMat']],
                     pick, rings=320, segs=1000, side=side, side_rows=24)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
K.clipped('water', [(PL.reach * math.cos(2 * math.pi * k / 160), PL.reach * math.sin(2 * math.pi * k / 160)) for k in range(160)], -0.33, 0.0)


# ------------------------------------------------------------------ sculpted shapes, placed in metres
def ellipsoid(bm, cx, cy, cz, rx, ry, rz, heading=0.0, pitch=0.0, roll=0.0, segs=20):
    m = (Matrix.Translation(PL.p(cx, cy, cz)) @ Matrix.Rotation(heading, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'Y') @ Matrix.Rotation(roll, 4, 'X')
         @ Matrix.Diagonal((rx * S, ry * S, rz * S, 1.0)))
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=max(8, segs // 2), radius=1.0, matrix=m)


def local(x0, y0, a, u, v):
    """The point u ahead and v to the left of (x0, y0), facing a."""
    return x0 + u * math.cos(a) - v * math.sin(a), y0 + u * math.sin(a) + v * math.cos(a)


def limb(bm, p0, p1, r0, r1, segs=10):
    """A tapered round limb from p0 to p1, in metres."""
    a, b = PL.p(*p0), PL.p(*p1)
    d = b - a
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r0 * S, radius2=r1 * S, depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ rot)


def body(bm, x0, y0, z0, a, line, segs=18):
    """A smooth sculpted body along a line of (u, v, w, half width, half height) stations in its own frame
    (u ahead, v to the left, w up), turned to face a and set down at (x0, y0, z0); its ends closed."""
    n = len(line)
    rings = []
    for i in range(n):
        u, v, w, rw, rh = line[i]
        p, q = line[max(0, i - 1)], line[min(n - 1, i + 1)]
        tx, ty, tz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
        L = math.sqrt(tx * tx + ty * ty + tz * tz)
        tx, ty, tz = tx / L, ty / L, tz / L
        sx, sy = -ty / math.hypot(tx, ty), tx / math.hypot(tx, ty)  # to its left, level
        ux, uy, uz = -tz * sy, tz * sx, tx * sy - ty * sx           # its up
        ring = []
        for k in range(segs):
            f = 2 * math.pi * k / segs
            lu = u + rw * math.cos(f) * sx + rh * math.sin(f) * ux
            lv = v + rw * math.cos(f) * sy + rh * math.sin(f) * uy
            lw = w + rh * math.sin(f) * uz
            ring.append(bm.verts.new(PL.p(x0 + lu * math.cos(a) - lv * math.sin(a), y0 + lu * math.sin(a) + lv * math.cos(a), z0 + lw)))
        rings.append(ring)
    for i in range(n - 1):
        for k in range(segs):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % segs], rings[i + 1][(k + 1) % segs], rings[i + 1][k]))
    for i, end in ((0, line[0]), (n - 1, line[n - 1])):
        tip = bm.verts.new(PL.p(x0 + end[0] * math.cos(a) - end[1] * math.sin(a), y0 + end[0] * math.sin(a) + end[1] * math.cos(a), z0 + end[2]))
        for k in range(segs):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % segs], tip))


SHAPES = {}


def part(mat):
    return SHAPES.setdefault(mat, bmesh.new())


def rock(bm, x0, y0, z0, rx, ry, rz, seed):
    """A rough boulder: a ball dented and knobbed by noise, its top flattened a little."""
    m = Matrix.Translation(PL.p(x0, y0, z0)) @ Matrix.Diagonal((rx * S, ry * S, rz * S, 1.0))
    made = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0, matrix=Matrix.Identity(4))
    for v in made['verts']:
        c = v.co.copy()
        k = 1.0 + 0.22 * noise.noise((c.x * 1.6 + seed, c.y * 1.6, c.z * 1.6)) + 0.08 * noise.noise((c.x * 5.0, c.y * 5.0 + seed, c.z * 5.0))
        v.co = m @ Vector((c.x * k, c.y * k, min(c.z * k, 0.75)))


# ------------------------------------------------------------------ the sea's foam where it laps the lava and the sand
foam, X = [], -6.2
while X < 6.2:
    y = coast(X) - 0.5
    while H(X, y) > 0.0 and y < coast(X) + 1.2:                     # out to where the shore dips under the water
        y += 0.03
    x, y = X + rng.uniform(-0.05, 0.05), y + rng.uniform(-0.06, 0.04)
    if PL.r(x, y) < PL.reach - 0.3:
        r = rng.uniform(0.06, 0.1)
        if lava(x, y) > 0.5:
            r = rng.uniform(0.09, 0.15)
        foam.append((PL.p(x, y, 0.005), r * S, 0.25))
    X += rng.uniform(0.04, 0.08)
blob_cloud('foam', M['gaFoam'], foam, subdivisions=2)

# ------------------------------------------------------------------ the arid ground: saltbush, ground cover, stones; lava cactus in the lava's cracks
CLEAR = ((-1.2, -2.7, 1.5), (2.2, -3.7, 1.3), (PILE_AT[0], PILE_AT[1], 1.4), (2.9, 0.6, 1.4), (3.9, 1.9, 1.1))   # where the animals lie: no bushes on them


def free(X, Y, m):
    return all(math.hypot(X - cx, Y - cy) > r + m for cx, cy, r in CLEAR)


bushes, cover = [], []
while len(bushes) < 240:
    X, Y = rng.uniform(-6.2, 6.2), rng.uniform(-6.2, 6.2)
    r = rng.uniform(0.2, 0.5)
    if PL.r(X, Y) < PL.reach - 1.3 * r - 0.05 and inland(X, Y) > 3.2 and lava(X, Y) < 0.3 and free(X, Y, r) and noise.noise((X / 1.4, Y / 1.4, 12.0)) > -0.25:
        for _ in range(3):                                          # each a low clump of a few rounded masses
            bx, by = X + rng.uniform(-0.5, 0.5) * r, Y + rng.uniform(-0.5, 0.5) * r
            bushes.append((PL.p(bx, by, H(bx, by) + 0.25 * r), r * rng.uniform(0.6, 1.0) * S, rng.uniform(0.5, 0.65)))
while len(cover) < 200:
    X, Y = rng.uniform(-6.2, 6.2), rng.uniform(-6.2, 6.2)
    r = rng.uniform(0.08, 0.2)
    if (PL.r(X, Y) < PL.reach - r - 0.1 and inland(X, Y) > 2.6 and lava(X, Y) < 0.4 and cove(X, Y) < 0.2 and free(X, Y, r)
            and noise.noise((X / 1.1, Y / 1.1, 13.0)) > 0.15):
        cover.append((PL.p(X, Y, H(X, Y) + 0.01), r * S, 0.4))
blob_cloud('saltbush', M['gaShrub'], bushes, subdivisions=3)
blob_cloud('groundCover', M['gaCover'], cover, subdivisions=2)
stones = 0
while stones < 55:
    X, Y = rng.uniform(-6.2, 6.2), rng.uniform(-6.2, 6.2)
    if PL.r(X, Y) < PL.reach - 0.4 and inland(X, Y) > 2.4 and cove(X, Y) < 0.2 and free(X, Y, 0.2):
        K.blob('stone', X, Y, H(X, Y), rng.uniform(0.04, 0.12), 0.6)
        stones += 1
for cx, cy in ((-3.4, 2.1), (-1.6, 0.9), (5.3, -0.5), (-5.0, 1.0)):    # lava cactus: clumps of short upright stems
    for _ in range(rng.randint(7, 12)):
        x, y = cx + rng.uniform(-0.22, 0.22), cy + rng.uniform(-0.22, 0.22)
        z, h = H(x, y), rng.uniform(0.2, 0.5)
        tx, ty = x + rng.uniform(-0.05, 0.05), y + rng.uniform(-0.05, 0.05)
        limb(part(M['gaCactus']), (x, y, z - 0.03), (tx, ty, z + h), 0.035, 0.03, 8)
        ellipsoid(part(M['gaCactus']), tx, ty, z + h, 0.03, 0.03, 0.03, 0.0, 0.0, 0.0, 8)


# ------------------------------------------------------------------ a tree opuntia and the palo santo trees
def opuntia(x0, y0, h, seed):
    """A tree opuntia: a scaly trunk branching into upturned arms, each ending in chains of flat oval pads."""
    tr = random.Random(seed)
    z0 = H(x0, y0)
    top = (x0 + 0.06, y0 - 0.03, z0 + 0.5 * h)
    limb(part(M['gaBark']), (x0, y0, z0 - 0.2), top, 0.22, 0.17, 14)
    for k in range(5):
        a = 2 * math.pi * k / 5 + tr.uniform(-0.3, 0.3)
        reach = tr.uniform(0.2, 0.4)
        tip = (top[0] + reach * math.cos(a), top[1] + reach * math.sin(a), top[2] + tr.uniform(0.15, 0.25) * h)
        limb(part(M['gaBark']), top, tip, 0.12, 0.09, 10)
        for _ in range(3):
            ca, ce = a + tr.uniform(-1.2, 1.2), tr.uniform(0.3, 1.1)
            x, y, z = tip
            for _ in range(tr.randint(2, 4)):
                x, y, z = x + 0.32 * math.cos(ca) * math.cos(ce), y + 0.32 * math.sin(ca) * math.cos(ce), z + 0.32 * math.sin(ce)
                ellipsoid(part(M['gaPad']), x, y, z, 0.22, 0.045, 0.16, ca + tr.uniform(-0.4, 0.4), -ce + tr.uniform(-0.3, 0.3), tr.uniform(-0.3, 0.3), 12)
                ca, ce = ca + tr.uniform(-0.6, 0.6), ce + tr.uniform(-0.4, 0.3)


def palo_santo(x0, y0, h, seed):
    """A palo santo in the dry season: a smooth grey-white trunk forking again and again into bare twigs."""
    tr = random.Random(seed)
    z0 = H(x0, y0)
    tips = [((x0, y0, z0 - 0.1), (x0 + tr.uniform(-0.1, 0.1), y0 + tr.uniform(-0.1, 0.1), z0 + 0.4 * h), 0.11, math.pi / 2)]
    for level in range(4):
        grown = []
        for p0, p1, r, up in tips:
            limb(part(M['gaPaloSanto']), p0, p1, r, r * 0.75, 8)
            for _ in range(2 + level // 2):
                na, nu = tr.uniform(0.0, 2 * math.pi), up - tr.uniform(0.25, 0.6)
                L = 0.55 * h * 0.62 ** (level + 1)
                grown.append((p1, (p1[0] + L * math.cos(nu) * math.cos(na), p1[1] + L * math.cos(nu) * math.sin(na), p1[2] + L * math.sin(nu)), r * 0.62, nu + 0.2))
        tips = grown
    for p0, p1, r, _ in tips:
        limb(part(M['gaPaloSanto']), p0, p1, r, r * 0.5, 6)


opuntia(-4.2, -0.4, 3.0, 41)
palo_santo(-3.7, -2.3, 2.8, 55)
palo_santo(4.2, -1.6, 2.4, 68)


# ------------------------------------------------------------------ the giant tortoise
def tortoise(x0, y0, a, sc):
    z0 = H(x0, y0)
    m = Matrix.Translation(PL.p(x0, y0, z0)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((sc * S, sc * S, sc * S, 1.0))
    lathe('tortoiseShell', M['gaShell'], [(0.0, 0.24), (0.6, 0.24), (0.69, 0.32), (0.68, 0.42), (0.61, 0.58), (0.49, 0.72), (0.3, 0.82), (0.0, 0.86)],
          (0.0, 0.0, 0.0), segs=48, matrix=m, smooth=True, sy=0.78)
    skin = part(M['gaSkin'])
    for u, v in ((0.36, 0.3), (0.36, -0.3), (-0.34, 0.3), (-0.34, -0.3)):
        top, foot = local(x0, y0, a, sc * u, sc * v), local(x0, y0, a, sc * u * 1.12, sc * v * 1.2)
        limb(skin, (top[0], top[1], z0 + 0.34 * sc), (foot[0], foot[1], z0 - 0.02), 0.1 * sc, 0.125 * sc, 12)
    neck0, neck1 = local(x0, y0, a, 0.52 * sc, 0.0), local(x0, y0, a, 0.9 * sc, 0.04 * sc)
    limb(skin, (neck0[0], neck0[1], z0 + 0.4 * sc), (neck1[0], neck1[1], z0 + 0.6 * sc), 0.09 * sc, 0.065 * sc, 12)
    hx, hy = local(x0, y0, a, 0.99 * sc, 0.05 * sc)
    ellipsoid(skin, hx, hy, z0 + 0.62 * sc, 0.12 * sc, 0.075 * sc, 0.07 * sc, a + 0.1, 0.25)
    tx, ty = local(x0, y0, a, -0.7 * sc, 0.0)
    ellipsoid(skin, tx, ty, z0 + 0.25 * sc, 0.08 * sc, 0.04 * sc, 0.04 * sc, a, 0.4)


tortoise(-1.2, -2.7, -1.75, 1.1)
tortoise(2.2, -3.7, -2.6, 0.95)


# ------------------------------------------------------------------ the marine iguanas, piled on the lava facing the sun
def iguana(x0, y0, z0, a, sc, seed):
    """A marine iguana basking flat: black, its spiky crest down its back, its blunt head crusted white with
    salt, its long flattened tail curling aside, its legs splayed."""
    tr = random.Random(seed)
    bend = tr.uniform(-0.5, 0.5)
    line = [(-0.95 + 0.1 * k, bend * (0.7 - 0.1 * k) ** 2, 0.035 + 0.004 * k, 0.008 + 0.005 * k, 0.012 + 0.006 * k) for k in range(7)]
    line.extend([(-0.22, 0.0, 0.075, 0.1, 0.068), (-0.02, 0.0, 0.085, 0.115, 0.078), (0.16, 0.0, 0.085, 0.1, 0.072),
                 (0.28, 0.0, 0.095, 0.06, 0.055), (0.36, 0.0, 0.1, 0.062, 0.058), (0.45, 0.0, 0.09, 0.04, 0.035), (0.49, 0.0, 0.085, 0.01, 0.01)])
    body(part(M['gaIguana']), x0, y0, z0, a, [(sc * u, sc * v, sc * w, sc * rw, sc * rh) for u, v, w, rw, rh in line], 14)
    hx, hy = local(x0, y0, a, 0.39 * sc, 0.0)
    ellipsoid(part(M['gaIguanaHead']), hx, hy, z0 + 0.1 * sc, 0.085 * sc, 0.068 * sc, 0.064 * sc, a, -0.1, 0.0, 14)
    for k in range(14):                                             # the crest's spines, tallest at the neck
        u = 0.3 - 0.075 * k
        sx, sy = local(x0, y0, a, sc * u, bend * max(0.0, -0.25 - u) ** 2 * sc)
        top = 0.085 + 0.07 * sst(-0.9, 0.1, u)
        h = (0.035 + 0.04 * sst(-0.7, 0.25, u)) * sc
        limb(part(M['gaIguana']), (sx, sy, z0 + top * sc - 0.01), (sx, sy, z0 + top * sc + h), 0.014 * sc, 0.002, 6)
    for u, v in ((0.15, 0.12), (0.15, -0.12), (-0.16, 0.12), (-0.16, -0.12)):
        lx, ly = local(x0, y0, a, u * sc, v * sc)
        ellipsoid(part(M['gaIguana']), lx, ly, z0 + 0.03 * sc, 0.11 * sc, 0.03 * sc, 0.025 * sc, a + math.copysign(1.1, v) * math.copysign(1.0, u), 0.0, 0.0, 8)


PILE = ((0.0, 0.0, 0, 0.0), (0.42, 0.3, 0, 0.15), (-0.4, 0.35, 0, -0.1), (0.3, -0.42, 0, 0.1), (-0.5, -0.3, 0, 0.25), (0.1, 0.12, 1, 0.7),
        (-0.2, -0.1, 1, -0.55), (0.9, -0.1, 0, -0.2))
# where each lies from the pile's middle, whether on top of the others, turned from the rest
for k, (dx, dy, up, da) in enumerate(PILE):
    x, y = PILE_AT[0] + dx, PILE_AT[1] + dy
    iguana(x, y, H(x, y) + 0.13 * up, -2.2 + da, 1.1, 71 + k)


# ------------------------------------------------------------------ the sea lions: one asleep on the sand, one propped up looking out to sea
SEA_LION = ((-1.0, 0.12, 0.03, 0.03), (-0.88, 0.14, 0.1, 0.08), (-0.6, 0.18, 0.2, 0.16), (-0.25, 0.23, 0.27, 0.22), (0.1, 0.25, 0.29, 0.24),
            (0.4, 0.24, 0.24, 0.21), (0.6, 0.22, 0.16, 0.15), (0.7, 0.22, 0.115, 0.115), (0.8, 0.235, 0.13, 0.125), (0.9, 0.235, 0.12, 0.11),
            (0.98, 0.22, 0.075, 0.065), (1.04, 0.2, 0.02, 0.02))
# along it, the height of its middle, half its width and height


def sea_lion(x0, y0, a, raised, mat):
    z0 = H(x0, y0)
    lift = 0.6 * raised                                             # propped on its fore-flippers: its chest raised, its head looking ahead
    line = []
    for u, w, rw, rh in SEA_LION:
        chest = min(max(u, 0.0), 0.75)
        line.append((u - chest + chest * math.cos(lift), 0.0, w + chest * math.sin(lift), rw, rh))
    body(part(mat), x0, y0, z0, a, line, 24)
    for sgn in (-1.0, 1.0):
        fx, fy = local(x0, y0, a, 0.3, 0.33 * sgn)
        ellipsoid(part(mat), fx, fy, z0 + 0.04, 0.32, 0.13, 0.03, a + 0.6 * sgn, 0.0, 0.0, 14)
        rx, ry = local(x0, y0, a, -1.04, 0.13 * sgn)
        ellipsoid(part(mat), rx, ry, z0 + 0.05, 0.22, 0.09, 0.022, a + 0.35 * sgn, 0.0, 0.0, 14)


sea_lion(2.9, 0.6, 0.25, 0.0, M['gaSeaLion'])
sea_lion(3.9, 1.9, 2.75, 1.0, M['gaSeaLionWet'])

# ------------------------------------------------------------------ the blue-footed booby on its rock in the shallows
BX, BY = -0.2, 3.9
rock(part(M['gaBoulder']), BX, BY, -0.05, 0.55, 0.45, 0.4, 3.0)
BZ = -0.05 + 0.4 * 0.75 - 0.02
A = -1.9
for sgn in (-1.0, 1.0):
    fx, fy = local(BX, BY, A, 0.05, 0.07 * sgn)
    ellipsoid(part(M['gaFeet']), fx, fy, BZ + 0.015, 0.08, 0.055, 0.018, A + 0.25 * sgn, 0.0, 0.0, 12)
    lx, ly = local(BX, BY, A, 0.0, 0.055 * sgn)
    limb(part(M['gaFeet']), (lx, ly, BZ), (lx, ly, BZ + 0.2), 0.02, 0.02, 6)
ellipsoid(part(M['gaWhite']), BX, BY, BZ + 0.38, 0.14, 0.13, 0.22, A, -0.35)
for sgn in (-1.0, 1.0):
    wx, wy = local(BX, BY, A, -0.05, 0.1 * sgn)
    ellipsoid(part(M['gaBrown']), wx, wy, BZ + 0.42, 0.2, 0.05, 0.11, A, -0.6)
kx, ky = local(BX, BY, A, -0.2, 0.0)
ellipsoid(part(M['gaBrown']), kx, ky, BZ + 0.22, 0.12, 0.05, 0.03, A, 0.6)
hx, hy = local(BX, BY, A, 0.05, 0.0)
ellipsoid(part(M['gaWhite']), hx, hy, BZ + 0.66, 0.075, 0.07, 0.075, A)
nx, ny = local(BX, BY, A, 0.12, 0.0)
limb(part(M['gaBeak']), (nx, ny, BZ + 0.66), (nx + 0.1 * math.cos(A), ny + 0.1 * math.sin(A), BZ + 0.62), 0.025, 0.006, 8)

for mat, bm in SHAPES.items():
    finish(f'{mat.name}Shapes', bm, mat, smooth_all=True)
K.build({'water': M['gaWater'], 'stone': M['gaBoulder']})

# turned a little, as the toon is
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [ground] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('galapagos')
