# The Serengeti in the high-quality look (hq.py, parts.py), laid out in metres: a stretch of the plains
# sixty metres across in the dry season's gold; a kopje, a pile of rounded granite boulders weathered
# from the bedrock, a fig and bushes rooted between them, a pride of lions on its stones, the lionesses
# lying in the sun, the male on the highest boulder but one, a lioness standing watch on the top, two
# cubs; a long single file of the migration crossing in front, blue wildebeest and plains zebra walking
# nose to tail with their dust, more grazing behind; an umbrella thorn acacia with its flat crown; two
# termite mounds; and a safari vehicle with its roof raised, its visitors standing up to watch, its
# tracks in the grass behind it.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P serengeti.py -- serengeti-1024.png 1024 serengeti.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils.bvhtree import BVHTree

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.075, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1951)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def hash2(i, j):
    return math.sin(i * 127.1 + j * 311.7) * 43758.5453 % 1.0


def vnoise(x, y):
    """Smooth value noise, 0 to 1, its features about a unit apart."""
    i, j = math.floor(x), math.floor(y)
    fx, fy = smooth(x - i), smooth(y - j)
    a, b, c, d = hash2(i, j), hash2(i + 1, j), hash2(i, j + 1), hash2(i + 1, j + 1)
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy


# ------------------------------------------------------------------ materials
def mix_in(mat, fac, colour):
    """Mixes `colour` into the material's colour by the socket `fac`."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base_ = n['Principled BSDF'].inputs['Base Color']
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(fac, m.inputs['Factor'])
    l.new(base_.links[0].from_socket, m.inputs[6])
    m.inputs[7].default_value = lin(colour)
    l.new(m.outputs[2], base_)


def ranged(mat, src, lo, hi, amount):
    n, l = mat.node_tree.nodes, mat.node_tree.links
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(src, r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
    r.inputs['To Max'].default_value = amount
    return r.outputs['Result']


def noise(mat, size, stretch=1.0, detail=3.0):
    """Noise over the model, its features about `size` metres across and `stretch` times as tall."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (size * S), 1.0 / (size * S), 1.0 / (size * stretch * S))
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Detail'].default_value = detail
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    return nz.outputs['Fac']


def striped(name, base, dark, amount, rough=0.8):
    """A hide with bands round it where the attribute 'stripe' crosses a whole number: a zebra's, or the
    faint brindling on a wildebeest's shoulders."""
    mat = material(name, base, rough, vary=base, vary_scale=60, bump=0.3, bump_scale=900)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    at = n.new('ShaderNodeAttribute')
    at.attribute_name = 'stripe'
    sine = n.new('ShaderNodeMath')
    sine.operation = 'SINE'
    mul = n.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    mul.inputs[1].default_value = 2 * math.pi
    l.new(at.outputs['Fac'], mul.inputs[0])
    l.new(mul.outputs['Value'], sine.inputs[0])
    mix_in(mat, ranged(mat, sine.outputs['Value'], -0.05, 0.2, amount), dark)
    return mat


def granite():
    mat = cavity(material('sgGranite', '#8f887c', 0.85, vary='#7f786d', vary_scale=40, bump=0.9, bump_scale=1600), 0.03, 0.3)
    mix_in(mat, ranged(mat, noise(mat, 1.8, 4.0, 1.5), 0.54, 0.68, 0.6), '#4a463f')
    mix_in(mat, ranged(mat, noise(mat, 2.5, 1.0, 2.0), 0.58, 0.72, 0.4), '#a9a294')
    mix_in(mat, ranged(mat, noise(mat, 0.35, 1.0, 5.0), 0.6, 0.68, 0.7), '#9c9a5c')
    mix_in(mat, ranged(mat, noise(mat, 0.25, 1.0, 5.0), 0.64, 0.7, 0.6), '#d2cdbf')
    return mat


M['sgGrass'] = material('sgGrass', '#ad8a3e', 0.95, vary='#9c7c38', vary_scale=12, bump=0.6, bump_scale=600)
mix_in(M['sgGrass'], ranged(M['sgGrass'], noise(M['sgGrass'], 7.0), 0.55, 0.75, 0.6), '#8a8040')
mix_in(M['sgGrass'], ranged(M['sgGrass'], noise(M['sgGrass'], 3.0, 1.0, 4.0), 0.6, 0.72, 0.5), '#c9a95e')
M['sgTrack'] = material('sgTrack', '#8f7a58', 0.95, vary='#7f6c4e', vary_scale=40, bump=0.4, bump_scale=600)
M['sgSide'] = material('sgSide', '#8a6e48', 0.95, vary='#7d6342', vary_scale=20)
M['sgGranite'] = granite()
M['sgBlade'] = material('sgBlade', '#c9a24f', 0.9, vary='#b38d44', vary_scale=200)
M['sgBlade2'] = material('sgBlade2', '#d8bd76', 0.9, vary='#c6a964', vary_scale=200)
M['sgBlade3'] = material('sgBlade3', '#97904a', 0.9, vary='#86803f', vary_scale=200)
M['sgMound'] = cavity(material('sgMound', '#9c7d55', 0.95, vary='#8a6d4a', vary_scale=60, bump=0.8, bump_scale=600), 0.02, 0.5)
M['sgBark'] = cavity(material('sgBark', '#5a4c3e', 0.9, vary='#4a3e33', vary_scale=80, bump=0.8, bump_scale=900), 0.02, 0.5)
M['sgCrown'] = material('sgCrown', '#525f2a', 0.9, vary='#67743a', vary_scale=40, bump=0.9, bump_scale=500)
M['sgFig'] = material('sgFig', '#3e5a26', 0.9, vary='#4d6a2e', vary_scale=30, bump=0.9, bump_scale=500)
M['sgBush'] = material('sgBush', '#77804a', 0.9, vary='#666f3e', vary_scale=30, bump=0.9, bump_scale=500)
M['sgGnu'] = striped('sgGnu', '#433e38', '#2a2724', 0.3)
M['sgBeard'] = material('sgBeard', '#d6d0bd', 0.95)
M['sgZebra'] = striped('sgZebra', '#ecebe3', '#1c1b1a', 1.0, rough=0.7)
M['sgDark'] = material('sgDark', '#232120', 0.7)
M['sgHorn'] = material('sgHorn', '#3b3732', 0.5)
M['sgLion'] = material('sgLion', '#b8935c', 0.85, vary='#c4a26c', vary_scale=60, bump=0.3, bump_scale=900)
M['sgMane'] = material('sgMane', '#6e4f2e', 0.95, vary='#5c4126', vary_scale=200, bump=0.9, bump_scale=800)
M['sgDust'] = material('sgDust', '#c7ad7c', 0.9)
M['sgDust'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.12
M['sgBody'] = material('sgBody', '#5f6a45', 0.5, vary='#57623f', vary_scale=30, coat=0.2)
M['sgCanvas'] = material('sgCanvas', '#c9b98a', 0.9, vary='#bcab7d', vary_scale=40)
M['sgTyre'] = material('sgTyre', '#262626', 0.8)
M['sgGlass'] = material('sgGlass', '#2a3238', 0.15, coat=0.6)
M['sgMetal'] = material('sgMetal', '#8d9296', 0.35, metallic=0.7)
M['sgSeat'] = material('sgSeat', '#4b3a2c', 0.8)

# ------------------------------------------------------------------ the kopje: corestones weathered out of the granite
# (x, y, z, half length, half width, half height, turn, how many spalled faces, split): a split
# boulder is cut in two along its middle, the halves a crack apart.
BOULDERS = [(3.0, 8.5, 0.0, 6.6, 4.6, 2.8, 0.2, 3, 0), (9.5, 6.5, 0.0, 4.2, 3.6, 2.3, -0.3, 3, 1), (6.5, 12.6, 0.0, 4.6, 3.2, 2.5, 0.8, 2, 0),
            (2.2, 8.8, 2.9, 3.4, 2.6, 2.1, 0.5, 3, 1), (6.8, 9.4, 2.3, 3.0, 2.5, 2.3, -0.2, 3, 0), (4.6, 5.6, 2.1, 2.1, 1.7, 1.5, 0.9, 2, 0),
            (4.2, 9.2, 6.2, 2.3, 1.8, 1.5, 0.2, 2, 0), (7.8, 10.6, 5.7, 1.5, 1.2, 1.15, 1.0, 2, 0), (-3.2, 8.4, 0.0, 2.0, 1.6, 1.6, 0.3, 2, 1),
            (12.0, 10.6, 0.0, 1.6, 1.2, 1.1, 0.4, 1, 0), (-0.8, 3.2, 0.0, 1.3, 1.0, 0.8, 2.0, 1, 0), (12.6, 3.0, 0.0, 1.0, 0.8, 0.6, 0.7, 1, 0),
            (0.4, 13.4, 0.0, 1.4, 1.2, 1.0, 0.7, 1, 0), (10.6, 13.0, 2.0, 1.7, 1.3, 1.2, -0.6, 2, 0), (-1.4, 11.8, 2.4, 1.3, 1.1, 1.0, 1.4, 1, 0)]
NS = 2.7                                     # how square-shouldered the corestones are


def boulder(bm, k, cx, cy, cz, rx, ry, rz, rot, facets, split):
    """One corestone: a rounded block with spalled flat faces, or two halves a crack apart."""
    cuts = []
    for j in range(facets + 1):
        a, tilt = 2 * math.pi * j / (facets + 1) + rng.uniform(-0.6, 0.6), rng.uniform(-0.2, 0.7)
        cuts.append((Vector((math.cos(a) * math.cos(tilt), math.sin(a) * math.cos(tilt), math.sin(tilt))), rng.uniform(0.66, 0.84)))
    halves = [(Vector((1.0, 0.0, 0.0)), -0.03), (Vector((-1.0, 0.0, 0.0)), -0.03)] if split else [None]
    ca, sa = math.cos(rot), math.sin(rot)
    for half in halves:
        ico = bmesh.new()
        bmesh.ops.create_icosphere(ico, subdivisions=5 if rx > 3.0 else 4, radius=1.0)
        for v in ico.verts:
            d = v.co.normalized()
            u = d * (abs(d.x) ** NS + abs(d.y) ** NS + abs(d.z) ** NS) ** (-1.0 / NS)
            u *= 1.0 + 0.07 * (vnoise(d.x * 2.6 + k, d.y * 2.6 + d.z * 1.9) - 0.5) + 0.03 * (vnoise(d.x * 7.0 - d.z * 3.0, d.y * 7.0 + k) - 0.5)
            for n, lim in cuts + ([half] if half else []):
                over = u.dot(n) - lim
                if over > 0.0:
                    u -= n * over
            lx, ly, lz = u.x * rx, u.y * ry, max(-cz / rz - 0.15, u.z) * rz
            v.co = PL.p(cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, cz + lz)
        tmp = bpy.data.meshes.new('tmp')
        ico.to_mesh(tmp)
        ico.free()
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)


kb = bmesh.new()
for k, spec in enumerate(BOULDERS):
    boulder(kb, k, *spec)
ROCK = BVHTree.FromBMesh(kb)
finish('kopje', kb, M['sgGranite'], smooth_all=True)
TOP = PL.p(0.0, 0.0, 40.0).z


def rock_top(x, y):
    """The kopje's top over (x, y) in metres, and its normal; None off it."""
    hit = ROCK.ray_cast(Vector((PL.p(x, y).x, PL.p(x, y).y, TOP)), Vector((0.0, 0.0, -1.0)))
    if hit[0] is None:
        return None
    return (hit[0].z - G) / S, hit[1]


def root(x, y):
    """The rock's or the ground's height at (x, y)."""
    hit = rock_top(x, y)
    return hit[0] if hit else ground(x, y)


SCREE = []
for k in range(120):
    a, rr = rng.uniform(0.0, 2 * math.pi), rng.uniform(5.0, 10.5)
    x, y = 4.5 + rr * math.cos(a), 8.5 + 0.8 * rr * math.sin(a)
    if PL.r(x, y) < PL.reach - 1.5 and rock_top(x, y) is None:
        SCREE.append((PL.p(x, y, 0.05), rng.uniform(0.15, 0.55) * S, rng.uniform(0.45, 0.8)))
blob_cloud('scree', M['sgGranite'], SCREE, subdivisions=2)

# ------------------------------------------------------------------ the plain: its grass, its tracks, its termite mounds
TRACK = [(19.5, -9.5), (14.5, -12.8), (9.0, -14.5)]
MOUNDS = [(-13.0, 12.0, 1.7), (16.0, 3.0, 1.2)]


def to_line(x, y, pts):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = min(1.0, max(0.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def ground(x, y):
    r = math.hypot(x, y)
    h = 0.4 * vnoise(x / 11.0, y / 11.0) + 0.12 * vnoise(x / 2.5, y / 2.5) + 0.5 * smooth(1.0 - math.hypot(x - 4.5, y - 8.5) / 13.0)
    return h * (1.0 - smooth((r - PL.reach + 2.4) / 2.0))


def ruts(x, y):
    return abs(to_line(x, y, TRACK) - 0.8) < 0.2


def pick(z, nz, x, y):
    return 1 if ruts(x / S + PL.ox, y / S + PL.oy) else 0


ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M['sgGrass'], M['sgTrack'], M['sgSide']], pick, rings=300, segs=900, side=2)
K = Kit(PL)
for k, (mx, my, mh) in enumerate(MOUNDS):
    prof = ((0.9 * mh, -0.2), (0.75 * mh, 0.25 * mh), (0.45 * mh, 0.7 * mh), (0.2 * mh, 1.0 * mh), (0.08 * mh, 1.25 * mh), (0.0, 1.3 * mh))
    lathe(f'mound{k}', M['sgMound'], [(r * S, z * S) for r, z in prof], PL.p(mx, my, ground(mx, my)).to_tuple(), segs=14)

# ------------------------------------------------------------------ meshes of many pieces, each point with its 'stripe' value
MESHES = {}


def pieces(role):
    if role not in MESHES:
        bm = bmesh.new()
        bm.verts.layers.float.new('stripe')
        MESHES[role] = bm
    return MESHES[role]


def add_loft(bm, rings, stripes, cap=True):
    """Faces through rings of world points, each point's 'stripe' value from stripes (a list per ring)."""
    lay = bm.verts.layers.float['stripe']
    vs = []
    for ring, st in zip(rings, stripes):
        row = [bm.verts.new(p) for p in ring]
        for v, val in zip(row, st):
            v[lay] = val
        vs.append(row)
    n = len(rings[0])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))
    if cap:
        bm.faces.new(list(reversed(vs[0])))
        bm.faces.new(vs[-1])


def local(x0, y0, h, z0, sc=1.0):
    """Points in an animal's or a vehicle's own frame (ahead, left, up, in metres) at (x0, y0, z0) facing h."""
    c, s_ = math.cos(h), math.sin(h)
    return lambda f, l, z: PL.p(x0 + sc * (c * f - s_ * l), y0 + sc * (s_ * f + c * l), z0 + sc * z)


def limb(role, at, pts, radii, spacing=0.0, segs=8, sc=1.0):
    """A round limb through pts (in the frame `at`), its radius running through radii, its bands `spacing` apart along it."""
    wp = [at(*p) for p in pts]
    rings, stripes, run = [], [], 0.0
    for k, (p, r) in enumerate(zip(wp, radii)):
        a, b = wp[max(0, k - 1)], wp[min(len(wp) - 1, k + 1)]
        d = (b - a).normalized()
        side = d.cross(Vector((0.0, 0.0, 1.0)))
        if side.length < 1e-4:
            side = Vector((1.0, 0.0, 0.0))
        side.normalize()
        up = side.cross(d).normalized()
        if k:
            run += (wp[k] - wp[k - 1]).length / S
        rings.append([p + (side * math.cos(2 * math.pi * j / segs) + up * math.sin(2 * math.pi * j / segs)) * r * sc * S for j in range(segs)])
        stripes.append([run / spacing if spacing else 0.0] * segs)
    add_loft(pieces(role), rings, stripes)


def torso(role, at, spec, bands, rump, front=-9.0):
    """A body lofted through (ahead, half-width, half-height, middle's height) rings, banded every `bands`
    metres along it ahead of `front`, the bands sweeping back over the rump by `rump`."""
    rings, stripes = [], []
    for f, w, hh, c in spec:
        ring, st = [], []
        for j in range(16):
            th = 2 * math.pi * j / 16
            z = c + hh * math.sin(th) * (0.9 if math.sin(th) < 0 else 1.0)
            ring.append(at(f, w * math.cos(th), z))
            st.append(f / bands + rump * max(0.0, -f - 0.3) * (z - c) / bands if f > front else 0.75)
        rings.append(ring)
        stripes.append(st)
    add_loft(pieces(role), rings, stripes)


BLOBS = {}


def blob(role, p, r, squat=1.0):
    BLOBS.setdefault(role, []).append((p, r * S, squat))


# ------------------------------------------------------------------ the animals
def legs(role, dark, at, fore, hind, width, swing, thick, bands):
    """Four legs walking: the fore pair at `fore` ahead, the hind at `hind`, `swing` the stride."""
    for k, side in enumerate((-1.0, 1.0)):
        st = swing * (1.0 if k == 0 else -1.0)
        limb(role, at, [(fore, side * width, 0.95), (fore + 0.4 * st + 0.03, side * width, 0.45), (fore + st, side * width, 0.07)],
             [thick, 0.55 * thick, 0.5 * thick], bands)
        limb(role, at, [(hind, side * (width + 0.01), 0.95), (hind - 0.1 - 0.3 * st, side * width, 0.5), (hind - st, side * width, 0.07)],
             [1.2 * thick, 0.55 * thick, 0.5 * thick], bands)
        for f in (fore + st, hind - st):
            blob(dark, at(f + 0.02, side * width, 0.05), 0.055, 0.9)


def wildebeest(x, y, h, swing, head_down=0.0):
    """A blue wildebeest walking: its sloping back, the hump of its shoulders, its long dark face, its
    curved horns, its beard and its mane."""
    at = local(x, y, h, ground(x, y))
    torso('gnu', at, ((-0.8, 0.09, 0.1, 0.98), (-0.7, 0.21, 0.22, 0.96), (-0.5, 0.26, 0.26, 0.95), (-0.15, 0.31, 0.32, 0.99), (0.2, 0.34, 0.39, 1.04),
                      (0.45, 0.32, 0.42, 1.07), (0.62, 0.24, 0.36, 1.12), (0.72, 0.12, 0.2, 1.18)), 0.12, 0.0, 0.0)
    hz = 1.25 - head_down
    limb('gnu', at, [(0.5, 0.0, 1.3), (0.78, 0.0, 1.3 - 0.4 * head_down), (0.95, 0.0, hz)], [0.22, 0.17, 0.14], 0.12)
    limb('gnuDark', at, [(0.94, 0.0, hz + 0.03), (1.08, 0.0, hz - 0.2), (1.2, 0.0, hz - 0.42)], [0.135, 0.125, 0.11])
    blob('gnuDark', at(1.21, 0.0, hz - 0.45), 0.12, 0.8)
    limb('gnuDark', at, [(0.42, 0.0, 1.5), (0.72, 0.0, 1.46 - 0.35 * head_down), (0.93, 0.0, hz + 0.15)], [0.05, 0.05, 0.04])
    blob('beard', at(0.8, 0.0, 1.02 - 0.6 * head_down), 0.09, 2.0)
    for side in (-1.0, 1.0):
        limb('horn', at, [(0.97, side * 0.08, hz + 0.08), (0.95, side * 0.25, hz + 0.06), (0.92, side * 0.33, hz + 0.2), (0.97, side * 0.27, hz + 0.3)],
             [0.05, 0.042, 0.03, 0.015], segs=6)
    legs('gnu', 'gnuDark', at, 0.4, -0.6, 0.15, swing, 0.075, 0.0)
    limb('gnuDark', at, [(-0.82, 0.0, 1.12), (-0.9, 0.0, 0.82), (-0.93, 0.0, 0.58)], [0.03, 0.03, 0.065], segs=6)


def zebra(x, y, h, swing, head_down=0.0):
    """A plains zebra walking: its round body and level back, its upright striped neck and mane, its long head."""
    at = local(x, y, h, ground(x, y))
    torso('zebra', at, ((-0.95, 0.12, 0.14, 1.05), (-0.85, 0.27, 0.3, 1.02), (-0.55, 0.33, 0.36, 1.0), (-0.1, 0.33, 0.37, 1.0),
                        (0.3, 0.32, 0.37, 1.02), (0.55, 0.27, 0.35, 1.06), (0.72, 0.18, 0.27, 1.12), (0.8, 0.1, 0.15, 1.17)), 0.17, 0.9)
    top = 1.72 - head_down
    limb('zebra', at, [(0.6, 0.0, 1.25), (0.85, 0.0, 1.52 - 0.5 * head_down), (0.98, 0.0, top)], [0.19, 0.13, 0.11], 0.13)
    limb('zebra', at, [(0.98, 0.0, top + 0.02), (1.15, 0.0, top - 0.17), (1.3, 0.0, top - 0.38)], [0.11, 0.09, 0.075], 0.07)
    blob('zebraDark', at(1.31, 0.0, top - 0.4), 0.08, 0.9)
    limb('zebra', at, [(0.6, 0.0, 1.45), (0.84, 0.0, 1.68 - 0.5 * head_down), (0.97, 0.0, top + 0.12)], [0.04, 0.04, 0.03], 0.05, segs=6)
    for side in (-1.0, 1.0):
        limb('zebra', at, [(1.0, side * 0.06, top + 0.06), (0.97, side * 0.09, top + 0.2)], [0.035, 0.008], segs=6)
    legs('zebra', 'zebraDark', at, 0.5, -0.68, 0.15, swing, 0.085, 0.09)
    limb('zebraDark', at, [(-0.95, 0.0, 1.15), (-1.02, 0.0, 0.8), (-1.04, 0.0, 0.62)], [0.03, 0.03, 0.06], segs=6)


def seat(x, y):
    """The flattest place on the rock near (x, y), and its height: lions lie where the stone is level."""
    best = None
    for i in range(-3, 4):
        for j in range(-3, 4):
            hit = rock_top(x + 0.4 * i, y + 0.4 * j)
            if hit and (best is None or hit[1].z - 0.03 * math.hypot(i, j) > best[0]):
                best = (hit[1].z - 0.03 * math.hypot(i, j), x + 0.4 * i, y + 0.4 * j, hit[0])
    return best[1:] if best else (x, y, ground(x, y))


def lion(x, y, h, pose, sc=1.0, male=False):
    """A lion lying in the sun with its head up, or standing; a male with his mane."""
    x, y, z = seat(x, y)
    at = local(x, y, h, z - 0.06, sc)
    if pose == 'lying':
        torso('lion', at, ((-0.72, 0.1, 0.1, 0.3), (-0.6, 0.24, 0.2, 0.28), (-0.3, 0.26, 0.22, 0.27), (0.05, 0.25, 0.23, 0.3), (0.35, 0.22, 0.24, 0.35),
                           (0.5, 0.14, 0.18, 0.4), (0.56, 0.07, 0.09, 0.43)), 1.0, 0.0)
        hx, hz = 0.72, 0.62
        for side in (-1.0, 1.0):
            limb('lion', at, [(0.35, side * 0.13, 0.22), (0.62, side * 0.14, 0.07), (0.88, side * 0.13, 0.06)], [0.08, 0.065, 0.06], sc=sc)
            blob('lion', at(-0.42, side * 0.2, 0.22), 0.2 * sc, 0.75)
        limb('lion', at, [(-0.7, 0.0, 0.3), (-0.95, 0.25, 0.08), (-1.2, 0.35, 0.06)], [0.04, 0.035, 0.035], segs=6, sc=sc)
        tuft = at(-1.22, 0.36, 0.07)
    else:
        torso('lion', at, ((-0.75, 0.1, 0.12, 0.72), (-0.65, 0.2, 0.22, 0.7), (-0.3, 0.22, 0.24, 0.68), (0.1, 0.22, 0.26, 0.7), (0.4, 0.21, 0.27, 0.74),
                           (0.55, 0.15, 0.2, 0.78), (0.6, 0.08, 0.1, 0.8)), 1.0, 0.0)
        hx, hz = 0.78, 0.95
        for side in (-1.0, 1.0):
            limb('lion', at, [(0.4, side * 0.12, 0.72), (0.42, side * 0.12, 0.35), (0.44, side * 0.12, 0.05)], [0.085, 0.065, 0.06], sc=sc)
            limb('lion', at, [(-0.55, side * 0.13, 0.72), (-0.62, side * 0.13, 0.38), (-0.55, side * 0.13, 0.05)], [0.1, 0.065, 0.06], sc=sc)
        limb('lion', at, [(-0.75, 0.0, 0.75), (-1.05, 0.0, 0.5), (-1.3, 0.0, 0.42)], [0.04, 0.035, 0.035], segs=6, sc=sc)
        tuft = at(-1.32, 0.0, 0.42)
    blob('mane', tuft, 0.06 * sc, 1.2)
    blob('lion', at(hx, 0.0, hz), 0.16 * sc, 1.0)
    blob('lion', at(hx + 0.13, 0.0, hz - 0.05), 0.09 * sc, 0.85)
    for side in (-1.0, 1.0):
        blob('lion', at(hx - 0.03, side * 0.1, hz + 0.13), 0.04 * sc, 0.8)
    if male:
        for k in range(10):
            a = 2 * math.pi * k / 10
            blob('mane', at(hx - 0.12, 0.17 * math.cos(a), hz - 0.02 + 0.17 * math.sin(a)), 0.15 * sc, 1.0)
        blob('mane', at(hx - 0.28, 0.0, hz - 0.12), 0.2 * sc, 1.1)


# the migration across the front, mostly in single file, here and there two abreast, and more grazing behind
LINE = [(-21.0, 0.5), (-13.0, -6.0), (-4.0, -9.5), (6.0, -9.0), (13.5, -5.5), (21.0, -0.5)]


def line_point(s):
    """The point s metres along the line, and the way it runs there."""
    for (ax, ay), (bx, by) in zip(LINE, LINE[1:]):
        ln = math.hypot(bx - ax, by - ay)
        if s <= ln:
            return ax + (bx - ax) * s / ln, ay + (by - ay) * s / ln, math.atan2(by - ay, bx - ax)
        s -= ln
    return LINE[-1][0], LINE[-1][1], 0.0


DUST = []
s = 2.0
k = 0
while s < 52.0:
    x0, y0, a = line_point(s)
    for side in ((0.0,) if k % 3 else (-0.85, 0.85)):
        x, y = x0 - side * math.sin(a) + 0.3 * math.sin(1.7 * k), y0 + side * math.cos(a) + 0.3 * math.cos(2.3 * k)
        if PL.r(x, y) < PL.reach - 2.0:
            swing = 0.17 * math.sin(1.9 * k + 3.0 * side)
            if (k + int(side > 0)) % 4 == 2:
                zebra(x, y, a + 0.08 * math.sin(2.1 * k), swing)
            else:
                wildebeest(x, y, a + 0.08 * math.sin(2.1 * k), swing, 0.15 * (k % 3 == 1))
    if k % 2 and PL.r(x0, y0) < PL.reach - 3.0:
        DUST.append((PL.p(x0 - 1.4 * math.cos(a), y0 - 1.4 * math.sin(a), 0.5), rng.uniform(1.0, 1.5) * S, 0.55))
    s += rng.uniform(2.6, 3.3)
    k += 1
for x, y, a, kind in ((-10.0, 9.0, 0.4, 'z'), (-12.5, 6.0, 2.6, 'g'), (-8.0, 12.5, -0.6, 'g'), (-2.5, 1.0, 1.2, 'z'),
                      (-11.0, 0.5, 0.9, 'g'), (-0.5, -1.5, -0.3, 'g'), (11.0, -0.5, 2.9, 'g'), (14.5, 6.5, 2.0, 'z'), (8.0, 1.0, -2.6, 'g')):
    if kind == 'z':
        zebra(x, y, a, 0.04, 0.55)
    else:
        wildebeest(x, y, a, 0.05, 0.55)
blob_cloud('dust', M['sgDust'], DUST, subdivisions=2)

# the pride on the kopje: the male on the balanced boulder, a lioness standing watch on the top, the
# rest lying on the warm rock, two cubs at the front
lion(4.0, 9.0, math.radians(170.0), 'standing', 1.0)
lion(7.8, 10.5, math.radians(230.0), 'lying', 1.2, male=True)
lion(1.0, 8.0, math.radians(280.0), 'lying', 1.0)
lion(7.6, 8.0, math.radians(250.0), 'lying', 1.0)
lion(4.6, 5.4, math.radians(265.0), 'lying', 1.0)
lion(10.5, 5.6, math.radians(215.0), 'lying', 0.98)
lion(0.2, 5.0, math.radians(300.0), 'lying', 0.5)
lion(1.4, 4.6, math.radians(230.0), 'lying', 0.46)


# ------------------------------------------------------------------ the umbrella thorns, the candelabra tree, the fig and the bushes
def acacia(name, ax, ay, crown, height, seed):
    """An umbrella thorn: a leaning trunk forking into limbs that fan out to a wide flat crown, thin
    layers of leaves with the sky through them."""
    tr = random.Random(seed)
    lean = tr.uniform(0.0, 2 * math.pi)
    fork = (ax + 0.4 * math.cos(lean), ay + 0.4 * math.sin(lean), 0.4 * height)
    tube(f'{name}Trunk', M['sgBark'], [PL.p(ax, ay, -0.2), PL.p(ax + 0.2 * math.cos(lean), ay + 0.2 * math.sin(lean), 0.22 * height), PL.p(*fork)],
         0.045 * height * S)
    leaves = []
    for j in range(7):
        a = 2 * math.pi * j / 7 + tr.uniform(-0.3, 0.3)
        reach_ = crown * tr.uniform(0.55, 0.85)
        mid = (ax + 0.45 * reach_ * math.cos(a), ay + 0.4 * reach_ * math.sin(a), 0.72 * height)
        end = (ax + reach_ * math.cos(a), ay + 0.85 * reach_ * math.sin(a), 0.93 * height)
        tube(f'{name}Limb{j}', M['sgBark'], [PL.p(*fork), PL.p(*mid), PL.p(*end)], 0.016 * height * S)
    clumps = int(9 * crown)
    for j in range(clumps):
        a, rr = 2.4 * j, crown * math.sqrt((j + 0.5) / clumps)
        if tr.random() < 0.12:
            continue
        cx, cy = ax + 1.08 * rr * math.cos(a), ay + 0.92 * rr * math.sin(a)
        cz = height * (0.96 + 0.06 * (1.0 - rr / crown)) + tr.uniform(-0.15, 0.15)
        for i in range(6):
            b = 2.4 * i + j
            leaves.append((PL.p(cx + 0.55 * math.cos(b) * min(1, i), cy + 0.55 * math.sin(b) * min(1, i), cz + tr.uniform(-0.12, 0.12)),
                           tr.uniform(0.38, 0.55) * S, 0.38))
    blob_cloud(f'{name}Crown', M['sgCrown'], leaves, subdivisions=2)


acacia('acacia', -11.0, 7.5, 5.0, 6.6, 3)
acacia('acaciaBack', -4.0, 15.0, 3.0, 4.8, 5)
acacia('acaciaSmall', -7.0, 2.5, 2.3, 3.9, 8)

def fig(name, fx, fy, crown, height):
    """A rock fig, its roots in the kopje's cracks, its crown dense and dark."""
    fz = root(fx, fy)
    tube(f'{name}Trunk', M['sgBark'], [PL.p(fx, fy, fz - 0.3), PL.p(fx + 0.3, fy + 0.2, fz + 0.5 * height), PL.p(fx + 0.1, fy + 0.5, fz + 0.85 * height)],
         0.2 * S)
    leaves = []
    for k in range(int(16 * crown)):
        a, rr = 2.4 * k, crown * math.sqrt((k + 0.5) / (16 * crown))
        leaves.append((PL.p(fx + 0.1 + rr * math.cos(a), fy + 0.5 + rr * math.sin(a), fz + height + 0.8 * (1.0 - rr / crown) + 0.3 * math.cos(1.3 * k)),
                       rng.uniform(0.6, 0.9) * S, 0.7))
    blob_cloud(name, M['sgFig'], leaves, subdivisions=2)


fig('fig', 11.4, 9.0, 2.4, 3.6)
fig('figBack', -0.4, 11.4, 1.8, 2.8)
BUSH = []
for x, y in ((-2.5, 12.0), (1.5, 14.0), (12.8, 7.5), (9.5, 14.2), (-3.6, 5.5), (5.0, 15.6), (13.4, 12.0), (-4.5, 10.0), (6.8, 3.6)):
    for j in range(6):
        a = 2.4 * j
        bx, by = x + 0.7 * math.cos(a) * min(1, j), y + 0.7 * math.sin(a) * min(1, j)
        BUSH.append((PL.p(bx, by, root(bx, by) + 0.35), rng.uniform(0.45, 0.8) * S, 0.75))
blob_cloud('bushes', M['sgBush'], BUSH, subdivisions=2)

# ------------------------------------------------------------------ the grass in tufts
GB = bmesh.new()
for gx in range(-50, 51):
    for gy in range(-50, 51):
        x, y = gx * 0.4 + rng.uniform(-0.17, 0.17), gy * 0.4 + rng.uniform(-0.17, 0.17)
        if PL.r(x, y) > PL.reach - 0.5 or rng.random() > 0.62 or ruts(x, y) or rock_top(x, y):
            continue
        z = ground(x, y)
        ht = rng.uniform(0.3, 0.7)
        for j in range(5):
            a = 1.26 * j + rng.uniform(0.0, 0.9)
            lean = rng.uniform(0.08, 0.2)
            tip = PL.p(x + lean * math.cos(a), y + lean * math.sin(a), z + ht * rng.uniform(0.75, 1.0))
            px, py = 0.025 * math.sin(a), -0.025 * math.cos(a)
            f = GB.faces.new((GB.verts.new(PL.p(x - px, y - py, z - 0.03)), GB.verts.new(PL.p(x + px, y + py, z - 0.03)), GB.verts.new(tip)))
            f.material_index = (gx * 7 + gy * 3 + j) % 3
multi('grass', GB, [M['sgBlade'], M['sgBlade2'], M['sgBlade3']], smooth=False)


# ------------------------------------------------------------------ the safari vehicle, its roof raised
def vehicle(x, y, h):
    at = local(x, y, h, ground(x, y))
    xy = local(x, y, h, 0.0)

    def plan_xy(f, l):
        p = xy(f, l, 0.0)
        return p.x / S + PL.ox, p.y / S + PL.oy

    for role, f0, f1, l0, l1, z0, z1 in (('body', -2.35, 2.35, -0.95, 0.95, 0.45, 1.25), ('body', 1.0, 2.35, -0.92, 0.92, 1.25, 1.32),
                                         ('glass', 0.85, 1.0, -0.85, 0.85, 1.3, 1.85), ('body', -2.35, 0.85, -0.95, -0.85, 1.25, 1.4),
                                         ('body', -2.35, 0.85, 0.85, 0.95, 1.25, 1.4), ('body', -2.35, -2.25, -0.95, 0.95, 1.25, 1.4),
                                         ('seat', -2.1, 0.6, -0.8, 0.8, 0.45, 0.8), ('canvas', -1.9, 0.55, -1.0, 1.0, 3.0, 3.07),
                                         ('metal', 2.35, 2.45, -0.8, 0.8, 0.55, 0.95)):
        K.solid(role, [plan_xy(f, l) for f, l in ((f0, l0), (f1, l0), (f1, l1), (f0, l1))], ground(x, y) + z0, ground(x, y) + z1)
    for f in (-1.85, -0.65, 0.5):
        for side in (-1.0, 1.0):
            post = ((f - 0.05, side * 0.95), (f + 0.05, side * 0.95), (f + 0.05, side * 0.85), (f - 0.05, side * 0.85))
            K.solid('body', [plan_xy(ff, ll) for ff, ll in post], ground(x, y) + 1.4, ground(x, y) + 3.0)
    for f in (-1.45, 1.55):
        for side in (-1.0, 1.0):
            m = Matrix.Translation(at(f, side * 0.93, 0.42)) @ Matrix.Rotation(h, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
            cylinder(f'wheel{f}{side}', M['sgTyre'], 0.42 * S, 0.3 * S, (0.0, 0.0, -0.15 * S), segs=20, matrix=m)
    m = Matrix.Translation(at(-2.5, 0.0, 1.0)) @ Matrix.Rotation(h + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
    cylinder('spare', M['sgTyre'], 0.4 * S, 0.25 * S, (0.0, 0.0, -0.12 * S), segs=20, matrix=m)
    return [(*plan_xy(f, l), ground(x, y) + 0.95) for f, l in ((-1.6, -0.4), (-1.5, 0.45), (-0.3, 0.4), (-0.2, -0.45))]


VISITORS = vehicle(9.0, -14.5, math.radians(197.0))
K.people(VISITORS, PL.people_scale(1.0), seed=1959)

for role, bm in MESHES.items():
    finish(role, bm, {'gnu': M['sgGnu'], 'gnuDark': M['sgDark'], 'horn': M['sgHorn'], 'zebra': M['sgZebra'], 'zebraDark': M['sgDark'],
                      'lion': M['sgLion']}[role], smooth_all=True)
for role, blobs in BLOBS.items():
    blob_cloud(f'{role}Blobs', {'gnuDark': M['sgDark'], 'zebraDark': M['sgDark'], 'lion': M['sgLion'], 'mane': M['sgMane'], 'beard': M['sgBeard']}[role],
               blobs, subdivisions=2)
K.build({'body': M['sgBody'], 'glass': M['sgGlass'], 'seat': M['sgSeat'], 'canvas': M['sgCanvas'], 'metal': M['sgMetal']})

R_TURN = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('serengeti')
