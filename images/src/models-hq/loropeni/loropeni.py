# The Ruins of Loropéni in the high-quality look (hq.py, parts.py), laid out in metres: Burkina Faso's
# great laterite enclosure in the savanna, about a thousand years old. Its square of tall battered walls
# of rough laterite blocks in uneven courses, a few chunky rounded stones among them, crumbled to different heights along their tops with stones left lying on
# them and grass and bushes growing there, rounded corners, a breach that serves as the way in, other
# collapses with their heaps of fallen blocks; inside, the two parallel inner walls that divide it, with
# low cross walls making rooms between them, and a shea tree growing in the back court. Round about, dry
# savanna grass with red earth showing, scrub, shea trees, and the thatched round hut by the path to the
# way in. Visitors. The enclosure is drawn about half its real size (105 m a side) so its walls read.
# Run: blender -b --factory-startup -P loropeni.py -- loropeni-1024.png 1024 loropeni.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1225)
PL = Plan(0.0390, origin=(0.0, 0.0))
S = PL.S


def masonry(name, shades, mortar, w, h, joint=0.06, rough=0.95, grime='#a39488'):
    """Coursed stone: courses about h metres high of blocks about w metres long, each block one of
    `shades`, the joints `mortar` and pressed in, the face weathered in dark patches."""
    mat = material(name, shades[0], rough)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links

    def op(kind, *ins):
        m = n.new('ShaderNodeMath')
        m.operation = kind
        for i, v in enumerate(ins):
            if isinstance(v, float):
                m.inputs[i].default_value = v
            else:
                l.new(v, m.inputs[i])
        return m.outputs[0]

    def voronoi(dims, socket, src, feature='F1'):
        v = n.new('ShaderNodeTexVoronoi')
        v.voronoi_dimensions, v.feature = dims, feature
        v.inputs['Scale'].default_value = 1.0
        l.new(src, v.inputs[socket])
        return v

    def red(v):
        c = n.new('ShaderNodeSeparateColor')
        l.new(v.outputs['Color'], c.inputs['Color'])
        return c.outputs['Red']

    def blend(a, b, f):
        return op('ADD', a, op('MULTIPLY', op('SUBTRACT', b, a), f))

    coord = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    zh = op('DIVIDE', sep.outputs['Z'], h * S)
    along = op('DIVIDE', op('ADD', sep.outputs['X'], sep.outputs['Y']), 2.7 * S)
    course = op('ADD', op('ADD', zh, op('MULTIPLY', op('SINE', op('MULTIPLY', zh, 2.3)), 0.26)),         # courses of uneven heights,
                op('MULTIPLY', op('SINE', op('ADD', along, op('MULTIPLY', zh, 0.7))), 0.22))          # rising and falling along the wall
    # on the walls (all run along x or y): blocks are lengths along x + y, a fresh run in each course
    run = op('ADD', op('DIVIDE', op('ADD', sep.outputs['X'], sep.outputs['Y']), w * S), op('MULTIPLY', op('FLOOR', course), 13.1))
    stones, stone_ends = voronoi('1D', 'W', run), voronoi('1D', 'W', run, 'DISTANCE_TO_EDGE')
    # on the tops: flags
    vec = n.new('ShaderNodeCombineXYZ')
    l.new(op('DIVIDE', sep.outputs['X'], w * S), vec.inputs['X'])
    l.new(op('DIVIDE', sep.outputs['Y'], w * S), vec.inputs['Y'])
    flags, flag_edges = voronoi('2D', 'Vector', vec.outputs['Vector']), voronoi('2D', 'Vector', vec.outputs['Vector'], 'DISTANCE_TO_EDGE')
    up = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Normal'], up.inputs['Vector'])
    flat = n.new('ShaderNodeMapRange')               # 0 on a wall, 1 on a top
    flat.inputs['From Min'].default_value, flat.inputs['From Max'].default_value = 0.6, 0.8
    l.new(op('ABSOLUTE', up.outputs['Z']), flat.inputs['Value'])
    flat = flat.outputs['Result']
    shade = n.new('ShaderNodeValToRGB')
    shade.color_ramp.interpolation = 'CONSTANT'
    els = shade.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin(shades[0])
    els[1].position, els[1].color = 1.0 / len(shades), lin(shades[1])
    for i, c in enumerate(shades[2:], 2):
        els.new(i / len(shades)).color = lin(c)
    l.new(blend(red(stones), red(flags), flat), shade.inputs['Fac'])
    gap = blend(op('MINIMUM', op('MULTIPLY', stone_ends.outputs['Distance'], w), op('MULTIPLY', op('PINGPONG', course, 0.5), h)),
                op('MULTIPLY', flag_edges.outputs['Distance'], w), flat)
    face = n.new('ShaderNodeMapRange')               # 0 in a joint, 1 on a block's face
    face.inputs['From Min'].default_value = joint * 0.3
    face.inputs['From Max'].default_value = joint
    l.new(gap, face.inputs['Value'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = lin(mortar)
    l.new(shade.outputs['Color'], mix.inputs['B'])
    l.new(face.outputs['Result'], mix.inputs['Factor'])
    stain = n.new('ShaderNodeTexNoise')
    stain.inputs['Scale'].default_value = 1.0 / (2.2 * S)
    stain.inputs['Detail'].default_value = 8.0
    stain.inputs['Roughness'].default_value = 0.65
    l.new(coord.outputs['Object'], stain.inputs['Vector'])
    dim = n.new('ShaderNodeValToRGB')
    dim.color_ramp.elements[0].position, dim.color_ramp.elements[0].color = 0.38, lin(grime)
    dim.color_ramp.elements[1].position, dim.color_ramp.elements[1].color = 0.62, (1, 1, 1, 1)
    l.new(stain.outputs['Fac'], dim.inputs['Fac'])
    mul = n.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    l.new(mix.outputs['Result'], mul.inputs['A'])
    l.new(dim.outputs['Color'], mul.inputs['B'])
    l.new(mul.outputs['Result'], n['Principled BSDF'].inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.8
    bump.inputs['Distance'].default_value = 0.003
    pits = n.new('ShaderNodeTexNoise')               # the stone's rough, pitted face
    pits.inputs['Scale'].default_value = 1.0 / (0.25 * S)
    pits.inputs['Detail'].default_value = 6.0
    l.new(coord.outputs['Object'], pits.inputs['Vector'])
    l.new(op('ADD', face.outputs['Result'], op('MULTIPLY', pits.outputs['Fac'], 0.6)), bump.inputs['Height'])
    l.new(bump.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


def mottled(name, colours, patch, rough=0.95, bump=0.5):
    """Ground in soft patches of several colours, patch metres across."""
    mat = material(name, colours[0], rough, bump=bump, bump_scale=700)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    noise = n.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1.0 / (patch * S)
    noise.inputs['Detail'].default_value = 6.0
    noise.inputs['Roughness'].default_value = 0.62
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], noise.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.36, lin(colours[0])
    els[1].position, els[1].color = 0.64, lin(colours[-1])
    for i, c in enumerate(colours[1:-1], 1):
        els.new(0.36 + 0.28 * i / (len(colours) - 1)).color = lin(c)
    l.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['loSavanna'] = mottled('loSavanna', ['#b3a35e', '#a99a58', '#9d9653', '#bba966', '#a8935a'], 3.0)
M['loCourt'] = mottled('loCourt', ['#a07c52', '#a98b5a', '#929052', '#a4754e'], 2.2)
M['loEarth'] = material('loEarth', '#a8673f', 0.95, vary='#9a5c39', vary_scale=40, bump=0.4, bump_scale=300)
M['loPath'] = material('loPath', '#b77f55', 0.95, vary='#a8744d', vary_scale=50, bump=0.3, bump_scale=300)
M['loGrass'] = material('loGrass', '#8f9350', 0.95, vary='#9b9b57', vary_scale=60, bump=0.5, bump_scale=500)
M['loLat'] = masonry('loLat', ['#76503f', '#6b4e41', '#7e5641', '#655047', '#845a42', '#705446', '#8a6651', '#5d4639'], '#7f604c', 0.9, 0.5, joint=0.05,
                     grime='#86786f')
M['loChunk'] = material('loChunk', '#845a44', 0.95, vary='#66503f', vary_scale=120, bump=0.9, bump_scale=900)
M['loHeap'] = material('loHeap', '#7f4a33', 0.95, vary='#6c5143', vary_scale=90, bump=0.8, bump_scale=600)
M['loMud'] = material('loMud', '#b07650', 0.95, vary='#a56c48', vary_scale=40, bump=0.4, bump_scale=300)
M['loThatch'] = thatch('loThatch', '#c9aa62', '#9c7f45')
M['loDoor'] = material('loDoor', '#3c3029', 0.8)
M['loBark'] = material('loBark', '#5a4636', 0.9, vary='#4c3b2e', vary_scale=60, bump=0.6, bump_scale=400)
M['loShea'] = material('loShea', '#4c6a33', 0.9, vary='#577740', vary_scale=12)
M['loShea2'] = material('loShea2', '#5b7536', 0.9, vary='#668242', vary_scale=12)
M['loBush'] = material('loBush', '#5e7a3a', 0.9, vary='#6a8642', vary_scale=14)
M['loDry'] = material('loDry', '#97884a', 0.9, vary='#8a7c43', vary_scale=14)
M['loTuft'] = material('loTuft', '#a08f4e', 0.95, vary='#958646', vary_scale=20)

# ------------------------------------------------------------------ the plan
A = 25.0                                          # half the enclosure's side, to its walls' middle
T0, T1, HW = 0.7, 0.3, 6.5                        # the outer walls' half-thickness at the foot and at HW metres up
PATHS = [((11.5, -37.0), (11.5, -25.0)), ((11.5, -25.0), (8.0, -14.0)), ((8.0, -14.0), (-1.5, 2.0)), ((11.5, -31.0), (-4.0, -33.0))]
PH = [rng.uniform(0.0, 6.28) for _ in range(8)]


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def H(X, Y):
    return 0.15 * math.sin(X / 7.0 + 1.0) * math.cos(Y / 6.0)


def on_path(X, Y, half=1.0):
    for (ax, ay), (bx, by) in PATHS:
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
        if math.hypot(X - ax - dx * t, Y - ay - dy * t) < half + 0.25 * math.sin(X * 0.7 + Y * 0.5):
            return True
    return False


def patchy(X, Y, k):
    """Soft blobs a few metres across: patch k of the open ground where this is over a threshold."""
    return (math.sin(X / 3.6 + PH[k]) * math.cos(Y / 3.1 + PH[k + 1]) + 0.55 * math.sin((X + Y) / 2.3 + PH[k + 2]) +
            0.3 * math.sin(X / 0.9 + Y / 1.3) * math.cos(Y / 0.8 - X / 1.7))


def inside(X, Y, m=0.0):
    return abs(X) < A - m and abs(Y) < A - m


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if on_path(X, Y):
        return 3
    if inside(X, Y):
        return 1 if patchy(X, Y, 0) > 0.9 else 2
    if PL.r(X, Y) > PL.reach - 1.2:
        return 0
    if patchy(X, Y, 2) > 0.95:
        return 1
    if patchy(X, Y, 4) > 0.8:
        return 4
    return 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['loSavanna'], M['loEarth'], M['loCourt'], M['loPath'], M['loGrass']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def battered_wall(x0, y0, x1, y1, top, t0, t1, hw, seg=1.5):
    """A wall from (x0, y0) to (x1, y1), its faces leaning in from half-thickness t0 at the foot to t1 at
    hw metres up, broken along its top: top(u) its height u metres along; odd blocks left lying on top,
    grass and bushes growing there."""
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(1, round(L / seg))
    a = math.atan2(y1 - y0, x1 - x0)
    nx, ny = math.sin(a), -math.cos(a)
    for j in range(n):
        u = (j + 0.5) / n
        x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        tz = top(u * L) * rng.uniform(0.9, 1.06)
        tt = t0 + (t1 - t0) * tz / hw
        K.side_prism('lat', x, y, nx, ny, L / n, [(-t0, -0.4), (t0, -0.4), (tt, tz), (-tt, tz)])
        if rng.random() < 0.14 and tz > 1.4:          # a chunky rounded stone standing proud of a face
            z, r, sd = rng.uniform(0.6, tz - 0.8), rng.uniform(0.5, 0.75), rng.choice((1.0, -1.0))
            d = sd * (t0 + (t1 - t0) * z / hw)
            K.blob('chunk', x + nx * d, y + ny * d, z, r, 0.75)
        if rng.random() < 0.15:
            K.blob('chunk', x, y, tz + 0.15, rng.uniform(0.4, 0.6), 0.7)
        elif rng.random() < 0.4:
            v = rng.uniform(-0.25, 0.25) * L / n
            K.turned_box('lat', x + math.cos(a) * v, y + math.sin(a) * v, L / n * rng.uniform(0.3, 0.55), tt * 1.5, tz, tz + rng.uniform(0.25, 0.45),
                         a + rng.uniform(-0.1, 0.1))
        elif rng.random() < 0.3:
            K.blob('bush' if rng.random() < 0.5 else 'dry', x, y, tz + 0.15, rng.uniform(0.35, 0.6), 0.6)


def heap(x, y, r, n):
    """A heap of fallen blocks where a wall came down."""
    K.blob('heap', x, y, H(x, y) - r * 0.25, r, 0.32)
    for _ in range(n):
        bx, by = x + rng.uniform(-r, r), y + rng.uniform(-r, r)
        z = H(bx, by) + 0.25 * max(0.0, r - math.hypot(bx - x, by - y))
        K.turned_box('lat', bx, by, rng.uniform(0.4, 0.8), rng.uniform(0.3, 0.55), z - 0.2, z + rng.uniform(0.2, 0.38), rng.uniform(0.0, math.pi))


# ------------------------------------------------------------------ the enclosure: four tall battered walls, rounded corners, breaches
SIDES = [(-A, -A, A, -A), (A, -A, A, A), (A, A, -A, A), (-A, A, -A, -A)]     # front, east, back, west
BREACHES = {0: [(34.0, 38.5, 0.35), (11.0, 16.0, 2.0)], 2: [(18.0, 22.0, 2.6)], 3: [(27.0, 31.0, 1.3)]}


def outer_top(side):
    def top(u):
        h = min(6.6, max(3.4, 5.8 + 0.9 * math.sin(u / 5.3 + PH[side]) + 0.45 * math.sin(u / 2.3 + 2.0 * PH[side])))
        for a, b, low in BREACHES.get(side, ()):
            d = max(a - u, u - b, 0.0)                # metres outside the breach
            if d < 1.5:
                h = min(h, low + (h - low) * d / 1.5)
        return h
    return top


for side, (x0, y0, x1, y1) in enumerate(SIDES):
    battered_wall(x0, y0, x1, y1, outer_top(side), T0, T1, HW)
for cx, cy in ((-A, -A), (A, -A), (A, A), (-A, A)):                         # the rounded corners
    lathe(f'loCorner{cx:.0f}{cy:.0f}', M['loLat'], [(0.0, -0.4 * S), (1.5 * S, -0.4 * S), (0.95 * S, 7.2 * S), (0.0, 7.2 * S)], PL.p(cx, cy, 0.0), segs=20)
for side, breaches in BREACHES.items():                                     # heaps of fallen blocks at the breaches, both sides
    x0, y0, x1, y1 = SIDES[side]
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / L, -(x1 - x0) / L
    for a, b, low in breaches:
        for u in (a, b):
            for off in (1.8, -1.8):
                heap(x0 + (x1 - x0) * u / L + nx * off, y0 + (y1 - y0) * u / L + ny * off, 1.5, 6)

# ------------------------------------------------------------------ inside: the two parallel inner walls, the rooms between them
YA, YB = 2.0, 9.0


def inner_top(base, gaps, phase):
    def top(u):
        for a, b, low in gaps:
            if a < u < b:
                return low
        return base + 0.6 * math.sin(u / 3.1 + phase) + 0.3 * math.sin(u / 1.3 + 2.0 * phase)
    return top


battered_wall(-A + 0.5, YA, A - 0.5, YA, inner_top(3.0, [(21.5, 23.5, 0.3), (36.0, 40.0, 1.0)], PH[5]), 0.5, 0.28, 4.0)
battered_wall(-A + 0.5, YB, A - 0.5, YB, inner_top(3.4, [(29.5, 31.5, 0.3), (8.0, 11.0, 1.4)], PH[6]), 0.5, 0.28, 4.0)
for x in (-15.0, -7.0, 4.0, 14.0):
    battered_wall(x, YA + 0.4, x, YB - 0.4, inner_top(2.0, [], x), 0.4, 0.25, 3.0)
battered_wall(-4.0, YB + 0.4, -4.0, 16.0, inner_top(1.6, [], PH[7]), 0.4, 0.25, 3.0)
for _ in range(26):                                                        # blocks fallen inside
    x, y = rng.uniform(-A + 2.0, A - 2.0), rng.choice((YA, YB, -A + 1.6, A - 1.6)) + rng.uniform(-1.6, 1.6)
    z = H(x, y)
    K.turned_box('lat', x, y, rng.uniform(0.4, 0.8), rng.uniform(0.3, 0.55), z - 0.2, z + rng.uniform(0.2, 0.36), rng.uniform(0.0, math.pi))


# ------------------------------------------------------------------ shea trees, the hut by the path, scrub, visitors
def shea(x, y, h, r, mat):
    z = H(x, y)
    lathe(f'loTrunk{x:.0f}{y:.0f}', M['loBark'], [(0.0, 0.0), (0.42 * S, 0.0), (0.3 * S, (h - r * 0.6) * S), (0.0, (h - r * 0.6) * S)], PL.p(x, y, z - 0.2), segs=10)
    blob_cloud(f'loCrown{x:.0f}{y:.0f}', mat, [(PL.p(x + dx * r, y + dy * r, z + h - r * (0.55 - dz)), rr * r * S, 0.72)
                                               for dx, dy, dz, rr in ((0.0, 0.0, 0.25, 0.85), (0.5, 0.2, 0.0, 0.62), (-0.45, 0.3, 0.05, 0.6), (0.1, -0.45, 0.0, 0.6),
                                                                      (-0.2, 0.5, 0.1, 0.55))], subdivisions=3)


shea(-12.0, 16.5, 11.0, 4.6, M['loShea'])                                  # in the back court
for x, y, h, r, mat in ((-32.0, 2.0, 9.5, 3.8, M['loShea2']), (31.5, 6.0, 10.0, 4.0, M['loShea']), (-8.0, 32.0, 10.5, 4.0, M['loShea2']),
                        (12.0, 31.5, 9.0, 3.6, M['loShea']), (30.0, -9.0, 7.5, 3.0, M['loShea2'])):
    if PL.r(x, y) < PL.reach - r - 0.8:
        shea(x, y, h, r, mat)

HX, HY = -2.5, -32.5                                                       # the thatched hut
lathe('loHutWall', M['loMud'], [(0.0, -0.3 * S), (2.2 * S, -0.3 * S), (2.2 * S, 2.0 * S), (0.0, 2.0 * S)], PL.p(HX, HY, H(HX, HY)), segs=32)
lathe('loHutRoof', M['loThatch'], [(0.0, 0.0), (2.9 * S, 0.0), (1.4 * S, 1.3 * S), (0.12 * S, 2.7 * S), (0.0, 2.8 * S)], PL.p(HX, HY, H(HX, HY) + 1.85), segs=32)
K.turned_box('door', HX - 0.46, HY - 2.15, 0.9, 0.3, H(HX, HY) - 0.1, H(HX, HY) + 1.6, math.radians(-12.0))


def open_ground(x, y, m):
    """Away from the walls, the paths, the hut and the rim by about m metres."""
    if PL.r(x, y) > PL.reach - 1.2 - m or on_path(x, y, 1.3 + m) or math.hypot(x - HX, y - HY) < 3.5 + m:
        return False
    return not (abs(abs(x) - A) < 2.0 + m and abs(y) < A + 2.0 + m) and not (abs(abs(y) - A) < 2.0 + m and abs(x) < A + 2.0 + m)


for _ in range(150):                                                       # scrub clumps
    x, y = rng.uniform(-37.0, 37.0), rng.uniform(-37.0, 37.0)
    if not open_ground(x, y, 1.0) or (inside(x, y) and (abs(y - YA) < 2.5 or abs(y - YB) < 2.5)):
        continue
    role = 'bush' if rng.random() < 0.6 else 'dry'
    for _ in range(rng.randint(3, 6)):
        bx, by = x + rng.uniform(-0.75, 0.75), y + rng.uniform(-0.75, 0.75)
        r = rng.uniform(0.4, 0.9)
        K.blob(role, bx, by, H(bx, by) + r * 0.45, r, 0.65)
for _ in range(160):                                                       # grass tufts
    x, y = rng.uniform(-37.0, 37.0), rng.uniform(-37.0, 37.0)
    if open_ground(x, y, 0.0):
        K.blob('tuft', x, y, H(x, y) + 0.05, rng.uniform(0.22, 0.36), 0.45)

spots = [(11.3, -34.0), (12.0, -29.5), (10.6, -21.0), (6.5, -9.5), (-1.0, -30.0), (-8.0, 5.5), (16.5, 16.0), (-18.0, 20.0)]
K.people([(x, y, H(x, y)) for x, y in spots], PL.people_scale(1.0), seed=1225)

K.build({'lat': M['loLat'], 'chunk': M['loChunk'], 'heap': M['loHeap'], 'door': M['loDoor'], 'bush': M['loBush'], 'dry': M['loDry'], 'tuft': M['loTuft']})
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the way in turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('loropeni')
