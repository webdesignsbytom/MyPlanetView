# Bali in the high-quality look (hq.py, parts.py, scenery.py): Garuda Wisnu Kencana, the giant statue of
# Vishnu riding Garuda on the Bukit peninsula, in metres, all of copper and brass with verdigris in its hollows.
# The figures sculpted as smooth, merged forms (metaballs): Garuda in front and below, a man's muscled body
# crouched to spring, the arms reaching forward with open hands, the talons gripping the rock, the eagle's head
# with its gold hooked beak open, round bulging eyes under a heavy brow, his crown in tiers of gold leaves and
# green stones; his wings sweeping out, up and back, rows of feathers laid along each wing's arm, flight
# feathers behind and coverts over them, their tips flicking up like flames; Vishnu standing on Garuda's back in
# a man's proportions, his face modelled, in his copper cloth with its folds and the long end hanging in front, collar, belt and
# bands of gold, four arms, the discus raised on one finger and the conch in another hand, the tall tiered
# crown. All on its rock, on the tall pedestal building in stepped tiers with their cornices, pilasters, carved
# panels, corner ornaments and front stair; the plaza round it between the park's cut limestone cliff walls,
# courses of sawn blocks with carved panels, the passages between them; trees outside; people for scale.
# Run: blender -b --factory-startup -P bali.py -- bali-1024.png 1024 bali.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood
import hq
from mathutils import Euler
from mathutils.bvhtree import BVHTree

setup(base=False)
S = 0.025
PL = Plan(S)
THETA = math.radians(-24.0)                     # the statue's face turned to the camera, a little to one side
TURN = Matrix.Rotation(THETA, 4, 'Z')
rng = random.Random(8104)

GOLD = material('gwkGold', '#d0a24c', 0.32, vary='#b88a3a', vary_scale=1.0 / (3.0 * S), bump=0.08, bump_scale=1.0 / (0.6 * S), metallic=0.7)
GOLD2 = material('gwkGoldDeep', '#b98a3e', 0.36, vary='#a37532', vary_scale=1.0 / (3.0 * S), bump=0.08, bump_scale=1.0 / (0.6 * S), metallic=0.7)


def verdigris(mat, distance, lo, hi):
    """Turns a metal's hollows the turquoise of verdigris by ambient occlusion (within `distance` metres): full at
    AO `lo`, none from `hi`, the metal duller there."""
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    ao = n.new('ShaderNodeAmbientOcclusion')
    ao.samples = 8
    ao.inputs['Distance'].default_value = distance * S
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = lo
    ramp.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    ramp.color_ramp.elements[1].position = hi
    ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    l.new(ao.outputs['AO'], ramp.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    base = bsdf.inputs['Base Color']
    if base.links:
        l.new(base.links[0].from_socket, mix.inputs[6])
    else:
        mix.inputs[6].default_value = base.default_value
    mix.inputs[7].default_value = lin('#4f9488')
    l.new(ramp.outputs['Color'], mix.inputs[0])
    l.new(mix.outputs[2], base)
    metal = bsdf.inputs['Metallic'].default_value
    met = n.new('ShaderNodeMath')
    met.operation = 'MULTIPLY_ADD'
    l.new(ramp.outputs['Color'], met.inputs[0])
    met.inputs[1].default_value = -0.5 * metal
    met.inputs[2].default_value = metal
    l.new(met.outputs[0], bsdf.inputs['Metallic'])
    return mat


COPPER = verdigris(material('gwkCopper', '#bd7a48', 0.36, vary='#a8693a', vary_scale=1.0 / (3.0 * S), bump=0.05, bump_scale=1.0 / (0.8 * S), metallic=0.65), 1.2, 0.5, 0.78)
BRASS = verdigris(material('gwkBrass', '#cfa865', 0.34, vary='#bd9752', vary_scale=1.0 / (3.0 * S), bump=0.05, bump_scale=1.0 / (0.8 * S), metallic=0.65), 0.8, 0.5, 0.78)
PATINA = material('gwkPatina', '#4f9488', 0.45, vary='#3f8077', vary_scale=1.0 / (3.0 * S), bump=0.05, bump_scale=1.0 / (0.8 * S), metallic=0.3)
DARKEYE = material('gwkEye', '#2a2420', 0.5)
ROCK = cavity(material('gwkRock', '#8e877a', 0.9, vary='#7b7468', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.5 * S)), 0.05, 0.5)
PED = cavity(ashlar('gwkPedestal', '#dcd6ca', '#c4bdb0', '#d4cdc0', 1.8, 0.9, S), 0.03, 0.55)
PTRIM = cavity(material('gwkPedTrim', '#e6e1d6', 0.7, vary='#d8d2c5', vary_scale=1.0 / (2.0 * S), bump=0.1, bump_scale=1.0 / (0.3 * S)), 0.03, 0.55)
ORN = cavity(material('gwkParas', '#77716a', 0.85, vary='#655f58', vary_scale=1.0 / (1.0 * S), bump=0.3, bump_scale=1.0 / (0.2 * S)), 0.03, 0.5)
LIME = cavity(material('gwkLimestone', '#e3d9c1', 0.9, vary='#d2c6ab', vary_scale=1.0 / (6.0 * S), bump=0.35, bump_scale=1.0 / (0.4 * S)), 0.05, 0.5)
LIMEJ = material('gwkLimeJoint', '#b3a688', 0.95)
SHADE = material('gwkShade', '#2a2622', 0.95)
PAVE = ashlar('gwkPlaza', '#d3ccbc', '#bdb5a4', '#cbc4b3', 2.4, 2.4, S)
LAWN = material('gwkLawn', '#6f9c45', 0.9, vary='#7ca950', vary_scale=4, bump=0.3, bump_scale=200)
MATS = {'ped': PED, 'ptrim': PTRIM, 'orn': ORN, 'lime': LIME, 'limej': LIMEJ, 'shade': SHADE, 'rock': ROCK}

ZP = 25.5                                       # the pedestal's top, where the rock stands


def W(x, y, z):
    """Metres about the statue's foot (z from the plaza) to the tile."""
    return Vector((x * S, y * S, G + z * S))


# ------------------------------------------------------------------ the ground: the plaza's paving, lawn outside the cliffs
def ground_pick(z, nz, x, y):
    return 0 if math.hypot(x, y) / S < 38.5 else 1


ground_tile(lambda x, y: 0.0, [PAVE, LAWN], ground_pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ the pedestal building in its stepped tiers
def rect(h):
    return [(-h, -h), (h, -h), (h, h), (-h, h)]


TIERS = ((17.0, -0.3, 7.0), (14.0, 6.9, 14.5), (11.5, 14.4, 21.0), (9.5, 20.9, ZP))
for i, (h, z0, z1) in enumerate(TIERS):
    K.box('ped', -h, -h, h, h, z0, z1)
    K.band('ptrim', rect(h), z0 + 0.25, z0 + 1.0, 0.35)                  # its plinth
    K.cornice('ptrim', rect(h), z1, out=0.9, h=1.1)
    for f in range(4):                                                    # each face: corner pilasters, carved panels between
        a = math.pi / 2 * f - math.pi / 2
        nx, ny = round(math.cos(a)), round(math.sin(a))
        px, py = nx * h, ny * h
        for s in (-1.0, 1.0):
            u = s * (h - 0.8)
            K.relief('ptrim', px - ny * u, py + nx * u, nx, ny, -0.1, 0.45, [(-0.8, z0 + 1.0), (0.8, z0 + 1.0), (0.8, z1 - 1.1), (-0.8, z1 - 1.1)])
        n = max(2, int((2 * h - 3.2) / 4.2))
        for k in range(n):
            u = -h + 1.6 + (2 * h - 3.2) * (k + 0.5) / n
            if i == 0 and f == 0 and abs(u) < 6.0:
                continue                                                  # the front stair runs there
            x, y = px - ny * u, py + nx * u
            pw, ph = (2 * h - 3.2) / n - 1.0, z1 - z0 - 3.0
            K.relief('ptrim', x, y, nx, ny, -0.1, 0.35, [(uu, z0 + 1.4 + v) for uu, v in K.arch_band(pw, ph, pw - 0.6, ph - 0.4, 'rect')])
            K.relief('ptrim', x, y, nx, ny, -0.1, 0.38, [(-pw / 2, z0 + 1.25), (pw / 2, z0 + 1.25), (pw / 2, z0 + 1.55), (-pw / 2, z0 + 1.55)])
            cz = z0 + 1.4 + ph / 2 - 0.2                                  # a carved lozenge of dark stone in the panel
            K.relief('orn', x, y, nx, ny, -0.1, 0.5, [(0.0, cz - ph * 0.3), (pw * 0.28, cz), (0.0, cz + ph * 0.3), (-pw * 0.28, cz)])
    for sx in (-1.0, 1.0):                                                # the corner ornaments (karang) on the cornice
        for sy in (-1.0, 1.0):
            K.blob('orn', sx * (h + 0.3), sy * (h + 0.3), z1 + 0.9, 0.9, 1.4)
            K.blob('orn', sx * (h + 0.3), sy * (h + 0.3), z1 + 1.9, 0.55, 1.3)
# the front stair to the first tier, its cheeks stepped beside it
STEPS = 14
for k in range(STEPS):
    y0 = -17.0 - 5.0 + 5.0 * k / STEPS
    z = 7.0 * (k + 1) / STEPS + 0.03
    K.box('ptrim', -5.0, y0, 5.0, -16.9, -0.3, z)
    K.box('ptrim', -5.05, y0 - 0.06, 5.05, y0 + 0.18, z - 0.1, z + 0.04)
for s in (-1.0, 1.0):
    for k in range(5):
        y0 = -22.0 + 1.0 * k
        K.box('ped', s * 5.0, y0, s * 6.2, -16.9, -0.3, 1.8 + 1.4 * k)
        K.box('ptrim', s * 4.9, y0 - 0.1, s * 6.3, y0 + 1.0, 1.7 + 1.4 * k, 2.0 + 1.4 * k)
# the rock on the summit
ROCKS = [((0.0, 1.0, ZP + 2.0), (10.0, 9.0, 3.2), 0.0), ((-4.0, -2.5, ZP + 3.6), (5.0, 4.0, 3.0), 20.0), ((4.5, -1.5, ZP + 3.8), (5.0, 4.5, 3.0), -15.0),
         ((0.0, 4.5, ZP + 4.2), (6.0, 4.0, 3.4), 0.0), ((-6.5, 3.0, ZP + 2.6), (3.5, 3.0, 2.2), 0.0), ((6.0, 4.0, ZP + 2.8), (3.5, 3.0, 2.4), 0.0)]


# ------------------------------------------------------------------ sculpted forms: metaballs, each family one smooth surface
def mball(name, mat, parts, res=0.35):
    """A smooth merged form from ('ell', centre, (a, b, c) semi-axes in metres, turn), ('limb', p0, p1, r) and
    ('band', p0, p1, r, h)."""
    mb = bpy.data.metaballs.new(name)
    mb.render_resolution = res * S
    mb.resolution = res * S * 2
    for p in parts:
        e = mb.elements.new()
        e.type = 'ELLIPSOID'
        if p[0] == 'ell':
            _, c, (a, b, cz), turn = p
            m = min(a, b, cz)
            e.co = W(*c)
            e.radius = m * S / 0.574
            e.size_x, e.size_y, e.size_z = a / m, b / m, cz / m
            e.rotation = Euler((0.0, 0.0, math.radians(turn))).to_quaternion() if not isinstance(turn, tuple) else Euler(tuple(math.radians(t) for t in turn)).to_quaternion()
        elif p[0] == 'band':                                    # a ring round a limb at p0, its axis toward p1
            _, p0, p1, r, h = p
            e.co = W(*p0)
            e.radius = h * S / 0.574
            e.size_x, e.size_y, e.size_z = 1.0, r / h, r / h
            e.rotation = Vector((1.0, 0.0, 0.0)).rotation_difference((Vector(p1) - Vector(p0)).normalized())
        else:
            _, p0, p1, r = p
            v0, v1 = Vector(p0), Vector(p1)
            L = (v1 - v0).length
            e.co = W(*((v0 + v1) / 2))
            e.radius = r * S / 0.574
            e.size_x, e.size_y, e.size_z = (L / 2 + r * 0.5) / r, 1.0, 1.0
            e.rotation = Vector((1.0, 0.0, 0.0)).rotation_difference((v1 - v0).normalized())
    mb.materials.append(mat)
    ob = bpy.data.objects.new(name, mb)
    hq.COL.objects.link(ob)
    return ob


mball('gwkRockForm', ROCK, [('ell', c, ax, t) for c, ax, t in ROCKS], res=0.5)

def surface_of(ob):
    """A sculpted form's surface, to lay its jewellery on: (tree, the sign that turns its normals outward)."""
    bpy.context.view_layer.update()
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh()
    top = max(range(len(me.vertices)), key=lambda i: me.vertices[i].co.z)
    sign = 1.0 if me.vertices[top].normal.z > 0 else -1.0
    tree = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [p.vertices[:] for p in me.polygons])
    ev.to_mesh_clear()
    return tree, sign


def onto(surf, p, out):
    """The point of a sculpted surface nearest p (metres), stood out from it by `out` metres."""
    tree, sign = surf
    loc, nrm, _, _ = tree.find_nearest(W(*p))
    q = loc + nrm * (sign * out * S)
    return (q.x / S, q.y / S, (q.z - G) / S)


def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


GEMS = []                                       # the verdigris-green stones set in the gold: (centre, radius)

# ------------------------------------------------------------------ Garuda: a man's body crouched to spring, the eagle's head
ZG = ZP + 5.0                                   # the level his talons grip, on the rock's crown
LIFT = 1.8                                      # his body above the waist raised, for a man's long torso


def gup(p):
    """A point of Garuda's lifted with his torso: in full from his chest up, less down the waist, not at all below."""
    return (p[0], p[1], p[2] + LIFT * min(1.0, max(0.0, (p[2] - ZG - 9.0) / 6.0)))


def lifted(parts):
    out = []
    for p in parts:
        if p[0] == 'ell':
            out.append(('ell', gup(p[1]), p[2], p[3]))
        elif p[0] == 'band':
            out.append(('band', gup(p[1]), gup(p[2]), p[3], p[4]))
        else:
            out.append(('limb', gup(p[1]), gup(p[2]), p[3]))
    return out


GARUDA = [('ell', (0.0, 1.0, ZG + 7.6), (3.8, 3.0, 2.4), 0.0),                     # the pelvis
          ('ell', (0.0, 0.5, ZG + 10.6), (3.1, 2.4, 2.6), 0.0),                     # the narrow waist
          ('ell', (0.0, 0.3, ZG + 15.2), (5.0, 3.3, 4.2), (-8.0, 0.0, 0.0)),        # the broad ribcage
          ('ell', (0.0, 1.4, ZG + 19.4), (4.6, 2.6, 1.8), 0.0),                     # the trapezius
          ('ell', (0.0, 3.2, ZG + 18.6), (5.4, 2.6, 2.6), 0.0),                     # the back between the wings, where Vishnu stands
          ('limb', (0.0, 0.6, ZG + 19.0), (0.0, -4.4, ZG + 23.4), 2.2),             # the neck, thrust forward
          ('ell', (0.0, -7.4, ZG + 26.2), (4.3, 4.4, 4.3), 0.0),                    # the head
          ('limb', (0.0, -11.2, ZG + 27.6), (0.0, -8.6, ZG + 30.0), 0.75)]          # the ridge from the beak up the brow
for s in (-1.0, 1.0):
    for k in range(3):                                                            # the belly's muscles, three pairs
        GARUDA.append(('ell', (s, -1.85, ZG + 9.3 + 1.55 * k), (0.95, 0.75, 0.68), 0.0))
    GARUDA += [('ell', (s * 2.5, -2.5, ZG + 16.7), (2.7, 1.5, 1.9), s * -8.0),             # the pectorals
               ('ell', (s * 3.9, -0.7, ZG + 12.2), (1.3, 2.0, 2.5), 0.0),                  # the flanks
               ('ell', (s * 3.7, 1.9, ZG + 15.4), (2.0, 2.0, 3.6), 0.0),                   # the lats
               ('ell', (s * 6.1, -0.1, ZG + 18.7), (2.2, 2.3, 2.3), 0.0),                  # the deltoids
               ('limb', (s * 6.5, -0.6, ZG + 17.8), (s * 9.4, -4.8, ZG + 14.2), 1.6),      # the upper arm, reaching forward
               ('limb', (s * 7.4, -2.0, ZG + 16.8), (s * 8.8, -3.9, ZG + 15.0), 1.85),     # the biceps
               ('limb', (s * 9.4, -4.8, ZG + 14.2), (s * 10.0, -7.8, ZG + 15.6), 1.4),     # the forearm, raised
               ('limb', (s * 10.0, -7.8, ZG + 15.6), (s * 10.4, -10.4, ZG + 17.0), 1.05),
               ('ell', (s * 10.5, -11.5, ZG + 17.4), (1.35, 1.15, 0.6), 0.0),               # the open hand
               ('limb', (s * 9.4, -11.2, ZG + 17.1), (s * 8.8, -13.1, ZG + 17.7), 0.42),   # the thumb
               ('limb', (s * 3.0, 0.6, ZG + 7.2), (s * 6.3, -5.6, ZG + 6.2), 2.1),        # the thigh, crouched
               ('limb', (s * 3.9, -0.9, ZG + 8.0), (s * 5.6, -4.6, ZG + 7.2), 2.3),        # the quadriceps
               ('ell', (s * 6.3, -6.0, ZG + 6.1), (1.5, 1.5, 1.5), 0.0),                   # the knee
               ('limb', (s * 6.3, -5.8, ZG + 5.6), (s * 6.0, -4.8, ZG + 1.7), 1.25),       # the shank
               ('ell', (s * 6.25, -4.3, ZG + 4.0), (1.3, 1.5, 2.0), 0.0),                   # the calf
               ('ell', (s * 6.0, -5.0, ZG + 1.3), (1.5, 1.6, 0.8), 0.0),                    # the foot's pad
               ('limb', (s * 6.0, -4.6, ZG + 1.2), (s * 6.0, -2.4, ZG + 0.6), 0.55),       # the hind toe
               ('ell', (s * 2.6, -9.8, ZG + 24.0), (2.0, 2.2, 2.0), 0.0),                  # the jowls
               ('limb', (s * 0.7, -11.6, ZG + 29.0), (s * 4.0, -9.8, ZG + 29.9), 0.85),    # the brow, heavy and fierce
               ('limb', (s * 3.4, -10.0, ZG + 25.0), (s * 4.7, -6.0, ZG + 26.4), 0.6),     # the cheek's feathers, swept back
               ('limb', (s * 3.2, -9.4, ZG + 23.0), (s * 4.5, -5.4, ZG + 24.0), 0.6)]
    for f in range(4):                                                            # the fingers, spread
        GARUDA.append(('limb', (s * (10.5 + (f - 1.5) * 0.62), -12.2, ZG + 17.4), (s * (10.5 + (f - 1.5)), -14.8, ZG + 16.9 - 0.25 * abs(f - 1.5)), 0.4))
    for k in (-1.0, 0.0, 1.0):                                                    # the toes, gripping the rock's edge
        GARUDA.append(('limb', (s * 6.0 + k * 0.6, -5.6, ZG + 1.2), (s * 6.0 + k * 1.35, -7.5, ZG + 0.5), 0.6))
GSURF = surface_of(mball('gwkGaruda', COPPER, lifted(GARUDA), res=0.18))

# his gold: the talons, the nails, the collar of beads, the breast's pendant, the belt and its flap, the bands
GG = []
for s in (-1.0, 1.0):
    for k in (-1.0, 0.0, 1.0):
        GG += [('limb', (s * 6.0 + k * 1.35, -7.5, ZG + 0.5), (s * 6.0 + k * 1.5, -8.4, ZG - 0.9), 0.42),
               ('limb', (s * 6.0 + k * 1.5, -8.4, ZG - 0.9), (s * 6.0 + k * 1.45, -8.1, ZG - 2.0), 0.3)]
    for f in range(4):
        tip = (s * (10.5 + (f - 1.5)), -14.8, ZG + 16.9 - 0.25 * abs(f - 1.5))
        GG.append(('limb', tip, (tip[0], tip[1] - 0.9, tip[2] - 0.6), 0.26))
    GG += [('band', (s * 7.6, -2.3, ZG + 16.5), (s * 8.8, -3.9, ZG + 15.0), 2.3, 0.5),         # the armband
           ('band', (s * 10.3, -9.8, ZG + 16.7), (s * 10.4, -10.4, ZG + 17.0), 1.45, 0.45),    # the wristband
           ('band', (s * 6.1, -5.0, ZG + 2.8), (s * 6.0, -4.8, ZG + 1.7), 1.6, 0.4)]           # the anklet
GG = lifted(GG)
for k in range(22):                                                               # the collar of beads at the neck's root
    a = 2 * math.pi * k / 22
    p = onto(GSURF, gup((4.4 * math.cos(a), -0.3 + 3.6 * math.sin(a), ZG + 20.3 + 1.1 * math.sin(a))), 0.3)
    GG.append(('ell', p, (0.85, 0.85, 0.7), 0.0))
    if k % 2 and math.sin(a) < 0.5:
        GEMS.append((onto(GSURF, p, 0.9), 0.4))
for k in range(18):                                                               # the belt
    a = 2 * math.pi * k / 18
    p = onto(GSURF, gup((3.6 * math.cos(a), 0.6 + 2.8 * math.sin(a), ZG + 8.9)), 0.25)
    GG.append(('ell', p, (0.75, 0.75, 0.6), 0.0))
PEND = onto(GSURF, gup((0.0, -4.0, ZG + 18.0)), 0.2)
FLAP = onto(GSURF, gup((0.0, -2.8, ZG + 6.8)), 0.25)
GG += [('ell', PEND, (2.0, 0.55, 1.5), 0.0), ('ell', FLAP, (2.0, 0.55, 2.3), (12.0, 0.0, 0.0))]
GEMS += [((PEND[0], PEND[1] - 0.55, PEND[2]), 0.7), ((FLAP[0], FLAP[1] - 0.6, FLAP[2] + 0.4), 0.55)]

# his beak, gold, hooked and open, the nostrils on it; his eyes, gold, round and bulging, under the brow
GG += lifted([('ell', (0.0, -11.9, ZG + 26.2), (1.7, 1.5, 1.3), 0.0),                       # the beak's root
       ('limb', (0.0, -12.2, ZG + 27.4), (0.0, -15.4, ZG + 26.6), 0.7),               # its ridge
       ('limb', (0.0, -12.0, ZG + 26.4), (0.0, -15.8, ZG + 25.6), 1.3),               # the upper beak
       ('limb', (0.0, -15.8, ZG + 25.6), (0.0, -17.2, ZG + 23.8), 0.85),
       ('limb', (0.0, -17.2, ZG + 23.8), (0.0, -16.6, ZG + 22.5), 0.5),               # its hook
       ('limb', (0.0, -11.6, ZG + 23.8), (0.0, -14.8, ZG + 22.6), 0.8)])              # the lower, the mouth open between
mball('gwkGarudaGold', GOLD, GG, res=0.12)
mball('gwkGarudaEyes', GOLD, [('ell', gup((s * 2.5, -10.9, ZG + 27.6)), (1.45, 1.0, 1.35), 0.0) for s in (-1.0, 1.0)], res=0.1)
K.blob('shade', 0.0, -12.9, ZG + LIFT + 24.4, 0.85)                                       # the mouth
for s in (-1.0, 1.0):
    K.blob('eye', s * 2.6, -11.85, ZG + LIFT + 27.6, 0.72)
    K.blob('shade', s * 0.85, -13.4, ZG + LIFT + 27.5, 0.3)                                 # the nostrils

# his crown in tiers, each with its ring of gold leaves and its green stones
GCB = (0.0, -7.0, ZG + LIFT + 29.4)
lathe('gwkGarudaCrown', GOLD, [(r * S, h * S) for r, h in (
    (3.5, 0.0), (3.75, 0.35), (3.75, 1.35), (3.45, 1.6), (2.95, 1.6), (3.1, 1.95), (3.1, 2.95), (2.8, 3.2), (2.3, 3.2),
    (2.4, 3.55), (2.4, 4.3), (2.1, 4.5), (1.3, 4.5), (1.0, 5.1), (0.5, 5.8), (0.0, 6.3))],
      W(*GCB), segs=32, smooth=True)


def crown_rings(base, lips, bands, leaf):
    """The gold leaves standing round a crown's tiers and the stones set in its bands."""
    parts = []
    for r, h, n_ in lips:
        for k in range(n_):
            a = 2 * math.pi * (k + 0.5 * (n_ % 2)) / n_
            parts.append(('ell', (base[0] + r * math.cos(a), base[1] + r * math.sin(a), base[2] + h + leaf[2] * 0.7), leaf, math.degrees(a) + 90.0))
    for r, h, n_, g in bands:
        for k in range(n_):
            a = 2 * math.pi * k / n_
            GEMS.append(((base[0] + r * math.cos(a), base[1] + r * math.sin(a), base[2] + h), g))
    return parts


GCROWN = crown_rings(GCB, ((3.4, 1.6, 16), (2.75, 3.2, 14), (2.05, 4.5, 12)), ((3.82, 0.85, 12, 0.3), (3.17, 2.45, 10, 0.28), (2.47, 3.9, 8, 0.26)), (0.5, 0.2, 0.75))

# ------------------------------------------------------------------ the feathers: blades with a rib, laid in rows along the wings
FEATHER_BM = {'gold': bmesh.new(), 'gold2': bmesh.new()}


def blade(bm, root, d, n, L, Wd, T, curl, up, flick, rib=True):
    """A feather from root along d, its face to n: widest past its middle, a rounded point, curling back by
    `curl` metres at its tip and flicking toward `up` by `flick`, the Balinese flame; a rib on its face."""
    side = d.cross(n).normalized()

    def mid(t):
        return root + d * (L * t) - n * (curl * t * t) + up * (flick * t ** 3)
    rows = []
    for i in range(12):
        t = i / 11
        w = Wd / 2 * (0.5 + 0.5 * math.sin(math.pi * min(1.0, t * 0.85))) * max(0.06, (1.0 - t ** 3.5)) ** 0.5
        c = mid(t)
        th = T * (1.0 - 0.6 * t) / 2
        rows.append([bm.verts.new(W(*(c + side * w + n * th))), bm.verts.new(W(*(c - side * w + n * th))),
                     bm.verts.new(W(*(c - side * w - n * th))), bm.verts.new(W(*(c + side * w - n * th)))])
    for a, b in zip(rows, rows[1:]):
        for k in range(4):
            j = (k + 1) % 4
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])
    if rib:
        rr = []
        for i in range(8):
            t = 0.02 + 0.8 * i / 7
            c = mid(t)
            th = T * (1.0 - 0.6 * t) / 2
            w = Wd * 0.05
            rr.append([bm.verts.new(W(*(c + side * w + n * th * 0.5))), bm.verts.new(W(*(c - side * w + n * th * 0.5))),
                       bm.verts.new(W(*(c - side * w + n * (th + T * 0.55)))), bm.verts.new(W(*(c + side * w + n * (th + T * 0.55))))])
        for a, b in zip(rr, rr[1:]):
            for k in range(4):
                j = (k + 1) % 4
                bm.faces.new((a[k], a[j], b[j], b[k]))
        bm.faces.new(list(reversed(rr[0])))
        bm.faces.new(rr[-1])


def flight_len(u):
    """The long feathers' length along the wing: growing outward, the last few shorter at the tip."""
    return 13.0 + 12.0 * math.sin(math.pi / 2 * min(u, 0.85) / 0.85) - 4.0 * max(0.0, u - 0.85) / 0.15


# rows from the back: (count, from, to along the arm, turned up by, length x, width, in front, lifted, gold)
WING_ROWS = ((17, 0.0, 1.0, 0.0, 1.0, 3.5, 0.0, 0.0, 'gold2'),       # the flight feathers, longest, behind
             (14, 0.03, 0.94, 8.0, 0.62, 3.1, 0.8, 0.6, 'gold'),
             (12, 0.05, 0.9, 16.0, 0.38, 2.8, 1.6, 1.0, 'gold2'))      # the coverts, in front
FRONT = Vector((0.0, -1.0, 0.0))
SIDE = {-1.0: 'L', 1.0: 'R'}
for s in (-1.0, 1.0):
    e1 = Vector((s, 0.32, 0.0)).normalized()                       # outward, swept back
    e2 = Vector((0.0, 0.22, 1.0)).normalized()                     # up, leaning back
    nw = e1.cross(e2) * s                                           # the wing's face, to the front

    def wdir(phi):
        return e1 * math.cos(phi) + e2 * math.sin(phi)

    def wperp(phi):
        return e2 * math.cos(phi) - e1 * math.sin(phi)
    J0 = Vector((s * 6.2, 2.6, ZG + LIFT + 19.6))
    PA, LA = math.radians(40.0), 29.0

    def arm(u):
        return J0 + wdir(PA) * (LA * u) + wperp(PA) * (2.6 * math.sin(math.pi * u))
    for n_, u0, u1, dphi, lx, Wd, fwd, lift, role in WING_ROWS:
        for k in range(n_):
            u = u0 + (u1 - u0) * k / (n_ - 1)
            phi = math.radians(-50.0 + 130.0 * u ** 1.1 + dphi)
            L = flight_len(u) * lx
            blade(FEATHER_BM[role], arm(u) + nw * fwd + wperp(PA) * lift, wdir(phi), nw, L, Wd, 0.6, 0.5 + 0.04 * L, wperp(phi), 0.12 * L)
    for k in range(11):                                                           # small feathers over the leading edge, like scales
        u = 0.06 + 0.88 * k / 10
        phi = PA - math.radians(14.0)
        blade(FEATHER_BM['gold'], arm(u) + nw * 2.3 + wperp(PA) * 1.3, wdir(phi), nw, 4.6, 2.6, 0.5, 0.3, wperp(phi), 0.4)
    pts = [tuple(arm(u)) for u in (0.0, 0.3, 0.6, 0.85, 1.0)]
    mball(f'gwkWingArm{SIDE[s]}', GOLD, [('limb', pts[i], pts[i + 1], (2.0, 1.7, 1.4, 1.1)[i]) for i in range(4)], res=0.3)
    for k, a in enumerate((10.0, 35.0, 60.0)):                                     # the flaring ornaments at his ears
        d = Vector((s * math.cos(math.radians(a)), 0.35, math.sin(math.radians(a)))).normalized()
        nf = (FRONT - d * FRONT.dot(d)).normalized()
        blade(FEATHER_BM['gold'], Vector((s * 4.2, -7.0, ZG + LIFT + 27.2)) + d * 0.5, d, nf, 7.0 - 1.0 * k, 2.4, 0.5, 0.4, nf.cross(d) * s, 1.0)
for k in range(7):                                                                # his tail, fanned behind him onto the rock
    b = math.radians(-36.0 + 12.0 * k)
    d = Vector((0.9 * math.sin(b), 0.72, -0.62)).normalized()
    nf = (Vector((0.0, 0.0, 1.0)) - d * d.z).normalized()
    blade(FEATHER_BM['gold2' if k % 2 else 'gold'], Vector((0.0, 3.4, ZG + 7.6)) + d, d, nf, 9.5 - abs(k - 3) * 0.6, 2.8, 0.6, 0.3, nf, 1.4)
finish('gwkFeathers', FEATHER_BM['gold'], GOLD, smooth_all=True)
finish('gwkFeathersDeep', FEATHER_BM['gold2'], GOLD2, smooth_all=True)

# ------------------------------------------------------------------ Vishnu standing on Garuda's back, in brass
ZV = ZG + LIFT + 21.3                           # his soles
VY = 3.2


def V(x, y, z):
    return (x, VY + y, ZV + z)


VISHNU = [('ell', V(0.0, 0.1, 18.9), (3.5, 2.3, 2.4), 0.0),                         # the hips
          ('ell', V(0.0, 0.0, 22.1), (2.75, 1.95, 2.1), 0.0),                       # the waist
          ('ell', V(0.0, 0.15, 26.6), (4.0, 2.5, 3.7), (-5.0, 0.0, 0.0)),           # the chest
          ('ell', V(0.0, 0.5, 30.3), (3.3, 1.7, 1.2), 0.0),                         # the trapezius
          ('limb', V(0.0, 0.1, 30.2), V(0.0, -0.15, 33.2), 1.25),                   # the neck
          ('ell', V(0.0, -0.15, 35.3), (1.95, 2.25, 2.6), 0.0),                     # the head
          ('ell', V(0.0, -1.2, 33.7), (1.45, 1.2, 1.05), 0.0),                      # the jaw and chin
          ('limb', V(0.0, -2.3, 35.8), V(0.0, -2.85, 34.45), 0.36),                 # the nose's ridge
          ('ell', V(0.0, -2.85, 34.4), (0.5, 0.42, 0.38), 0.0),                     # its tip
          ('limb', V(-8.7, 0.4, 40.6), V(-8.8, 0.35, 41.3), 0.32)]                    # the finger the discus spins on
for s in (-1.0, 1.0):
    for k in range(3):
        VISHNU.append(('ell', V(s * 0.72, -1.7, 21.0 + 1.25 * k), (0.72, 0.55, 0.55), 0.0))   # the belly's muscles
    VISHNU += [('ell', V(s * 1.95, -1.65, 27.7), (2.05, 1.05, 1.45), s * -6.0),        # the pectorals
               ('ell', V(s * 3.1, 0.6, 25.2), (1.4, 1.6, 2.6), 0.0),                     # the lats
               ('ell', V(s * 4.55, 0.0, 29.9), (1.6, 1.75, 1.75), 0.0),                  # the deltoids
               ('limb', V(s * 0.2, -2.25, 36.05), V(s * 1.45, -1.95, 36.2), 0.36),       # the brow
               ('ell', V(s * 1.15, -1.75, 34.6), (0.85, 0.75, 0.75), 0.0),               # the cheek
               ('ell', V(s * 1.98, -0.25, 35.1), (0.32, 0.7, 1.05), 0.0),                # the ear
               ('limb', V(s * 2.0, 0.0, 18.0), V(s * 2.15, 0.0, 10.4), 1.55),           # the thigh
               ('ell', V(s * 2.15, -0.35, 10.4), (1.2, 1.2, 1.2), 0.0),                  # the knee
               ('limb', V(s * 2.15, -0.2, 10.4), V(s * 2.0, 0.0, 1.0), 1.0),             # the shin
               ('ell', V(s * 2.15, 0.5, 6.4), (1.2, 1.3, 2.4), 0.0),                     # the calf
               ('ell', V(s * 2.0, -1.3, 0.55), (0.95, 2.0, 0.6), 0.0)]                   # the foot
# four arms: shoulder, elbow, wrist, the hand and its size. The upper right raises the discus, the upper left the
# conch, the lower right is held up in blessing, the lower left open, giving
ARMS = ((V(-4.9, 0.5, 30.4), V(-8.0, 0.9, 34.0), V(-8.6, 0.5, 39.2), V(-8.7, 0.4, 40.2), (0.6, 0.45, 0.95)),
        (V(4.9, 0.5, 30.4), V(8.4, 0.8, 32.6), V(9.6, 0.2, 37.0), V(9.7, 0.1, 37.9), (0.6, 0.45, 0.95)),
        (V(-4.6, -0.4, 29.2), V(-6.0, -0.6, 23.8), V(-6.4, -4.4, 25.2), V(-6.5, -5.1, 26.3), (0.75, 0.32, 1.0)),
        (V(4.6, -0.4, 29.2), V(6.2, -0.3, 23.6), V(6.8, -3.6, 21.0), V(6.9, -4.4, 20.6), (0.7, 0.85, 0.5)))
for sh, el, wr, hc, hax in ARMS:
    VISHNU += [('limb', sh, el, 1.15), ('limb', lerp(sh, el, 0.3), lerp(sh, el, 0.75), 1.3),   # the upper arm and its biceps
               ('limb', el, wr, 0.95), ('ell', hc, hax, 0.0)]
VSURF = surface_of(mball('gwkVishnu', BRASS, VISHNU, res=0.15))

# his cloth, copper: wound over the hips to the ankles in folds, the long end hanging in front
SKIRT = [('ell', V(0.0, 0.0, 17.2), (3.75, 2.6, 3.4), 0.0),
         ('ell', V(0.0, -0.1, 12.6), (3.45, 2.45, 4.2), 0.0),
         ('ell', V(0.0, -0.1, 6.4), (3.3, 2.4, 4.4), 0.0),                           # falling to his ankles
         ('ell', V(0.0, -0.1, 2.6), (3.6, 2.65, 0.75), 0.0),                         # the hem
         ('limb', V(0.0, -2.5, 19.2), V(0.0, -3.0, 3.2), 0.72),                      # the long cloth in front
         ('ell', V(0.0, -3.1, 2.4), (1.35, 0.5, 1.2), 0.0)]
for k in range(7):                                                                 # the folds, standing ridges
    a = math.radians(205.0 + 130.0 * k / 6)
    SKIRT.append(('limb', V(3.5 * math.cos(a), -0.1 + 2.45 * math.sin(a), 18.6), V(3.6 * math.cos(a), -0.1 + 2.6 * math.sin(a), 3.0), 0.34))
KSURF = surface_of(mball('gwkSkirt', COPPER, SKIRT, res=0.16))

# his gold: the broad collar, the belt, bands on the arms and wrists and ankles, the ear rings, the crown's front plate
VG = []
for ring, (rx, ry, z, drop, n_, size) in enumerate(((2.7, 1.9, 30.9, 0.9, 16, (0.55, 0.45, 0.5)), (3.7, 2.6, 30.4, 1.9, 20, (0.6, 0.45, 0.55)))):
    for k in range(n_):
        a = 2 * math.pi * (k + 0.5 * ring) / n_
        p = onto(VSURF, V(rx * math.cos(a), 0.2 + ry * math.sin(a), z - drop * max(0.0, -math.sin(a))), 0.2)
        VG.append(('ell', p, size, 0.0))
        if ring and k % 2 and math.sin(a) < 0.2:
            GEMS.append((onto(VSURF, p, 0.55), 0.24))
for k in range(18):
    a = 2 * math.pi * k / 18
    p = onto(KSURF, V(3.1 * math.cos(a), 2.2 * math.sin(a), 20.4), 0.15)
    VG.append(('ell', p, (0.5, 0.5, 0.45), 0.0))
    if k % 3 == 0 and math.sin(a) < 0.0:
        GEMS.append((onto(KSURF, p, 0.45), 0.22))
for sh, el, wr, hc, hax in ARMS:
    VG += [('band', lerp(sh, el, 0.35), el, 1.5, 0.35), ('band', lerp(el, wr, 0.88), wr, 1.15, 0.3)]
for s in (-1.0, 1.0):
    VG += [('band', V(s * 2.05, 0.0, 2.0), V(s * 2.05, 0.0, 3.0), 1.2, 0.3),                    # the anklets
           ('ell', V(s * 2.2, -0.4, 34.0), (0.25, 0.65, 0.85), 0.0)]                             # the ear rings
VG.append(('ell', V(0.0, -2.45, 37.55), (0.85, 0.25, 1.05), 0.0))                     # the crown's front plate
GEMS.append((V(0.0, -2.72, 37.55), 0.36))
mball('gwkVishnuGold', GOLD, VG, res=0.1)

# his face: the eyes under the brow, the lips in copper
for s in (-1.0, 1.0):
    p = onto(VSURF, V(s * 0.82, -2.3, 35.55), -0.05)
    mball(f'gwkVEye{SIDE[s]}', GOLD, [('ell', p, (0.52, 0.26, 0.3), 0.0)], res=0.06)
    q = onto(VSURF, V(s * 0.82, -2.3, 35.55), 0.14)
    K.blob('eye', q[0], q[1], q[2], 0.2)
mball('gwkVLips', COPPER, [('ell', onto(VSURF, V(0.0, -2.6, 33.95), -0.06), (0.62, 0.28, 0.2), 0.0),
                           ('ell', onto(VSURF, V(0.0, -2.55, 33.5), -0.06), (0.5, 0.28, 0.2), 0.0)], res=0.06)

# his crown, tall, in tiers with their leaves and stones, the finial on top
VCB = V(0.0, -0.15, 36.75)
lathe('gwkVishnuCrown', GOLD, [(r * S, h * S) for r, h in (
    (2.15, 0.0), (2.3, 0.3), (2.3, 1.2), (2.1, 1.4), (1.85, 1.4), (1.95, 1.7), (1.95, 2.6), (1.75, 2.8), (1.5, 2.8), (1.6, 3.1),
    (1.6, 3.9), (1.4, 4.1), (1.15, 4.1), (1.25, 4.4), (1.2, 5.1), (0.95, 5.3), (0.55, 5.5), (0.75, 6.0), (0.5, 6.6), (0.22, 7.6), (0.0, 8.2))],
      W(*VCB), segs=32, smooth=True)
VCROWN = crown_rings(VCB, ((2.05, 1.4, 14), (1.7, 2.8, 12), (1.35, 4.1, 10)), ((2.4, 0.75, 10, 0.22), (2.05, 2.15, 8, 0.2), (1.7, 3.5, 6, 0.18)), (0.32, 0.14, 0.5))
mball('gwkCrownLeaves', GOLD, GCROWN + VCROWN, res=0.09)

# the discus, raised on his finger: its ring, spokes and flames, the green hub
DCM = V(-8.8, 0.3, 43.4)
DISC = Matrix.Translation(W(*DCM)) @ Matrix.Rotation(math.radians(90.0), 4, 'X')
annulus('gwkDiscus', GOLD, 2.6 * S, 1.95 * S, -0.25 * S, 0.25 * S, segs=48, matrix=DISC)
cylinder('gwkDiscusHub', PATINA, 0.75 * S, 0.8 * S, (0.0, 0.0, -0.4 * S), segs=24, matrix=DISC)
for k in range(8):
    cylinder(f'gwkDiscusSpoke{k}', GOLD2, 0.16 * S, 1.4 * S, (0.0, 0.0, 0.65 * S), segs=8,
             matrix=DISC @ Matrix.Rotation(2 * math.pi * k / 8, 4, 'Z') @ Matrix.Rotation(math.radians(90.0), 4, 'Y'))
mball('gwkDiscusFlames', GOLD, [('ell', (DCM[0] + 2.95 * math.cos(a), DCM[1], DCM[2] + 2.95 * math.sin(a)), (0.6, 0.22, 0.32), (0.0, -math.degrees(a), 0.0))
                                for a in (2 * math.pi * k / 16 for k in range(16))], res=0.08)
# the conch in his other raised hand: its body, its spire wound round, the mouth green inside
CCM = V(9.8, -0.2, 39.8)
mball('gwkConch', GOLD, [('ell', CCM, (1.0, 0.9, 1.7), (0.0, 15.0, 0.0)), ('ell', (CCM[0], CCM[1], CCM[2] + 1.7), (0.7, 0.65, 0.9), 0.0),
                         ('ell', (CCM[0], CCM[1], CCM[2] + 2.6), (0.4, 0.4, 0.7), 0.0)], res=0.08)
tube('gwkConchWhorl', GOLD2, [W(CCM[0] + (0.95 * (1 - t) + 0.22) * math.cos(6 * math.pi * t), CCM[1] + (0.95 * (1 - t) + 0.22) * math.sin(6 * math.pi * t),
                               CCM[2] + 0.5 + 2.6 * t) for t in (i / 47 for i in range(48))], 0.17 * S)
GEMS.append(((CCM[0] - 0.15, CCM[1] - 0.8, CCM[2] - 0.3), 0.5))
mball('gwkGems', PATINA, [('ell', c, (r, r, r), 0.0) for c, r in GEMS], res=0.07)

# ------------------------------------------------------------------ the limestone cliffs round the plaza, sawn in courses, carved
R0, R1 = 40.5, 46.5
SEG = 12.0                                       # degrees each block of cliff spans
a = 18.0
while a < 162.0:
    if any(abs(a + SEG / 2 - g) < SEG / 2 + 1.0 for g in (54.0, 126.0)):      # the passages through
        a += SEG
        continue
    top = rng.uniform(15.0, 22.0)
    a0, a1 = math.radians(a + 0.4), math.radians(a + SEG - 0.4)
    z, c = -0.5, 0
    while z < top - 0.5:
        z1 = min(top, z + 3.4)
        jut = rng.uniform(-0.3, 0.35)
        pts = [(math.cos(a0 + (a1 - a0) * i / 6) * (R0 - jut), math.sin(a0 + (a1 - a0) * i / 6) * (R0 - jut)) for i in range(7)]
        pts += [(math.cos(a1 - (a1 - a0) * i / 6) * R1, math.sin(a1 - (a1 - a0) * i / 6) * R1) for i in range(7)]
        last = z1 >= top - 0.01
        K.solid('lime', pts, z, z1 if last else z1 - 0.32)                # a sawn course, the joint below the next set in
        if last:
            break
        ins = [(math.cos(a0 + (a1 - a0) * i / 6) * (R0 + 0.45), math.sin(a0 + (a1 - a0) * i / 6) * (R0 + 0.45)) for i in range(7)]
        ins += [(math.cos(a1 - (a1 - a0) * i / 6) * (R1 - 0.4), math.sin(a1 - (a1 - a0) * i / 6) * (R1 - 0.4)) for i in range(7)]
        K.solid('limej', ins, z1 - 0.34, z1 + 0.02)
        z, c = z1, c + 1
    am = (a0 + a1) / 2
    if rng.random() < 0.6:                                                # a carved panel on its face to the plaza
        nx, ny = -math.cos(am), -math.sin(am)
        px, py = math.cos(am) * (R0 - 0.3), math.sin(am) * (R0 - 0.3)
        pw, z0 = 2 * R0 * math.sin((a1 - a0) / 2) - 2.4, rng.uniform(3.5, 5.0)
        ph = min(top - z0 - 3.5, 10.0)
        K.relief('lime', px, py, nx, ny, -0.2, 0.7, [(uu, z0 + v) for uu, v in K.arch_band(pw, ph, pw - 1.0, ph - 0.8, 'rect')])
        for fx in (-0.25, 0.0, 0.25):                                     # figures standing out in it
            u = fx * pw
            K.relief('lime', px, py, nx, ny, -0.2, 0.9, [(u - 0.8, z0 + 0.6), (u + 0.8, z0 + 0.6), (u + 0.6, z0 + ph * 0.62), (u - 0.6, z0 + ph * 0.62)])
            K.blob('lime', px - ny * u + nx * 0.8, py + nx * u + ny * 0.8, z0 + ph * 0.7, 0.75)
    a += SEG

K.build({**MATS, 'eye': DARKEYE}, 'gwk')
KP = Kit(PL)
KP.people([(-12.0, -26.0), (-9.5, -27.5), (8.0, -25.0), (11.0, -29.0), (2.0, -34.0), (-22.0, -12.0), (24.0, -8.0), (20.0, 14.0),
           (-1.5, -19.0, 3.5), (1.5, -18.0, 4.5), (-7.0, -15.2, 7.0), (9.0, -15.2, 7.0)], PL.people_scale(1.6), seed=8104)
for ob in set(bpy.data.objects) - BEFORE:
    if ob.type in ('MESH', 'CURVE', 'META'):
        ob.matrix_world = TURN @ ob.matrix_world


# ------------------------------------------------------------------ trees outside the cliffs, at the back and sides
def outside(x, y):
    X, Y = x / S, y / S
    c, s_ = math.cos(-THETA), math.sin(-THETA)
    lx, ly = X * c - Y * s_, X * s_ + Y * c
    return (math.hypot(lx, ly) - 48.5) / 5.0 if ly > -22.0 else -1.0


wood(area=outside, kind='broadleaf', size=3.2 * S, density=1.2, cap=140, seed=81, colours=('#3f7a32', '#4b8a3a', '#356a2b'),
     edge=0.2, gaps=0.05)
render('bali')
