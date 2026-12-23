# Gal Vihara, Polonnaruwa, in the high-quality look (hq.py, parts.py), laid out in metres: the four
# images of the Buddha cut in the 12th century into one granite outcrop, its natural top rounded and
# uneven, warm grey with darker streaks where the rain runs down and a few cracks, the faces cut back
# into niches smoother and paler than the rock round them. From the left: the large
# seated Buddha in meditation on his throne with lions, his halo and the arched torana round him with
# its pinnacles; the inscription panel; the cave with its carved pilasters and lintel and the small
# seated Buddha in its mouth; the standing Buddha with his arms crossed on his lotus pedestal; the
# reclining Buddha on his bed, lying on his right side, his shoulder and hip rising, his robe in a few
# gentle ridges, his head with its curls and ushnisha resting on his right hand on the round pillow with
# a lotus on its end, his left arm along his side and his feet stacked evenly. In front, the paved
# terrace with the low brick plinth of the old image house before the seated Buddha and flowers left as
# offerings, a sand path through the lawn with frangipani trees and shrubs, visitors; trees behind.
# Run: blender -b --factory-startup -P polonnaruwa.py -- polonnaruwa-1024.png 1024 polonnaruwa.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1153)
PL = Plan(0.08, origin=(-0.3, 3.5))
S = PL.S
Z0 = 0.25                                         # the terrace's top
NICHES = [(-16.6, -11.4, 1.2), (-11.2, -6.4, 0.3), (-4.8, -1.6, 1.0), (0.0, 16.6, 1.4)]     # each cut face's x span and how far back it stands

M['pvStatue'] = cavity(material('pvStatue', '#aeaaa1', 0.7, vary='#959189', vary_scale=9, bump=0.15, bump_scale=80), 0.03, 0.6)
M['pvDim'] = material('pvDim', '#6f6b64', 0.8)
M['pvDark'] = material('pvDark', '#24221f', 0.9)
M['pvCut'] = cavity(material('pvCut', '#a19d94', 0.8, vary='#8d8981', vary_scale=7, bump=0.2, bump_scale=90), 0.03, 0.6)


def streaked(name, base, vary, streak, unit):
    """Weathered granite: mottled, with darker streaks running down its steep faces where the rain runs off."""
    mat = material(name, base, 0.9, vary=vary, vary_scale=5, bump=0.5, bump_scale=60)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    col = n['Principled BSDF'].inputs['Base Color']
    coord = n.new('ShaderNodeTexCoord')
    stretch = n.new('ShaderNodeVectorMath')
    stretch.operation = 'MULTIPLY'
    stretch.inputs[1].default_value = (1.0 / (0.8 * unit), 1.0 / (0.8 * unit), 1.0 / (7.0 * unit))
    l.new(coord.outputs['Object'], stretch.inputs[0])
    noise = n.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1.0
    noise.inputs['Detail'].default_value = 3.0
    l.new(stretch.outputs['Vector'], noise.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.52
    ramp.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = lin(streak)
    l.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    geo = n.new('ShaderNodeNewGeometry')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Normal'], sep.inputs['Vector'])
    flat = n.new('ShaderNodeMath')
    flat.operation = 'ABSOLUTE'
    l.new(sep.outputs['Z'], flat.inputs[0])
    steep = n.new('ShaderNodeMath')
    steep.operation = 'MULTIPLY_ADD'
    steep.inputs[1].default_value = -0.75
    steep.inputs[2].default_value = 1.0
    l.new(flat.outputs['Value'], steep.inputs[0])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    l.new(steep.outputs['Value'], mix.inputs['Factor'])
    if col.links:
        l.new(col.links[0].from_socket, mix.inputs[6])
    else:
        mix.inputs[6].default_value = col.default_value
    l.new(ramp.outputs['Color'], mix.inputs[7])
    l.new(mix.outputs[2], col)
    return mat


M['pvRock'] = streaked('pvRock', '#8e8478', '#766d62', '#b0a89e', S)
M['pvRockFace'] = cavity(streaked('pvRockFace', '#8e8478', '#776e63', '#b0a89e', S), 0.03, 0.6)
M['pvCrack'] = material('pvCrack', '#58514a', 0.9)
M['pvBrick'] = cavity(material('pvBrick', '#8f674a', 0.9, vary='#7b583e', vary_scale=6, bump=0.3, bump_scale=70), 0.03, 0.6)
M['pvBark'] = material('pvBark', '#b8ad99', 0.8, vary='#a39882', vary_scale=20, bump=0.3, bump_scale=200)
M['pvLeafF'] = material('pvLeafF', '#4d7f37', 0.8, vary='#5e8f44', vary_scale=16, bump=0.5, bump_scale=200)
M['pvFlowerW'] = material('pvFlowerW', '#f4efe2', 0.6)
M['pvFlowerY'] = material('pvFlowerY', '#e9c14a', 0.6)
M['pvFlowerP'] = material('pvFlowerP', '#e7a0b4', 0.6)
M['pvPave'] = ashlar('pvPave', '#cbc4b6', '#aba496', '#c1baab', 1.0, 1.0, S)
M['pvLawn'] = material('pvLawn', '#76a24a', 0.88, vary='#85ae56', vary_scale=12, bump=0.35, bump_scale=200)
M['pvSand'] = material('pvSand', '#d6c9a8', 0.95, vary='#c9bb98', vary_scale=50, bump=0.3, bump_scale=300)
M['pvLeafA'] = material('pvLeafA', '#3f7734', 0.8, vary='#4e8640', vary_scale=16, bump=0.5, bump_scale=200)
M['pvLeafB'] = material('pvLeafB', '#5b8e3a', 0.8, vary='#6c9c45', vary_scale=16, bump=0.5, bump_scale=200)


# ------------------------------------------------------------------ the ground: the outcrop, its cut faces, the terrace, the lawn
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def face_y(X):
    """Where the rock's face stands: cut back in the niches, jutting out between them, curving away at the ends."""
    for a, b, d in NICHES:
        if a <= X <= b:
            return d
    return -0.6 + 0.04 * max(0.0, abs(X + 0.5) - 17.5) ** 2


def T(X):
    """The outcrop's height over its face: highest over the standing Buddha, a rise over the seated one, its top uneven,
    falling to the ground at its ends."""
    return ((8.0 + 2.0 * math.exp(-((X + 4.0) / 7.0) ** 2) + 1.2 * math.exp(-((X + 14.0) / 3.5) ** 2) + 0.6 * math.sin(X / 2.6 + 1.0)
             + 0.35 * math.sin(X / 1.3 + 0.4)) * smooth((X + 23.0) / 6.0) * smooth((21.0 - X) / 5.0))


EDGE = 0.9                                        # how far the rounded top falls away at the face


def terrace(X, Y):
    return -4.0 < Y and -18.5 < X < 17.5


def H(X, Y):
    base = 0.05 * math.sin(X / 3.0 + 0.2) * math.sin(Y / 4.0 + 0.5)
    if terrace(X, Y):
        base += Z0
    u = Y - face_y(X)
    t = T(X)
    if u <= 0.0 or t <= 0.0:
        return base
    prof = math.sqrt(max(0.0, 1.0 - (u / 12.0) ** 2))
    q = min(1.0, u / 3.5)
    lump = (0.7 * math.sin(X * 0.5 + 0.7) * math.sin(u * 0.55 + 0.4) + 0.4 * math.sin(X * 1.1 - u * 0.8 + 2.0)) * smooth((u - 0.5) / 3.0)
    return max(base, ((t - EDGE * (1.0 - q) ** 2) * smooth(u / 0.15) + lump) * prof)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if H(X, Y) > Z0 + 0.45 or nz < 0.5:
        if nz < 0.5 and any(a - 0.3 < X < b + 0.3 and Y < d + 0.4 for a, b, d in NICHES):
            return 2
        return 3
    if terrace(X, Y):
        return 1
    if -2.6 < X < 0.6 and Y < -4.0:
        return 4
    return 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['pvLawn'], M['pvPave'], M['pvCut'], M['pvRock'], M['pvSand']], pick, rings=320, segs=1100)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ shapes for the figures
def ell(bm, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0):
    """An ellipsoid with its radii in metres, turned by yaw about the vertical and pitch about y."""
    m = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'Y') @ Matrix.Diagonal((rx * S, ry * S, rz * S, 1.0))
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1.0, matrix=m)


def cyl_y(bm, x, y0, y1, z, r, segs=28):
    """A cylinder lying along y."""
    m = Matrix.Translation(PL.p(x, (y0 + y1) / 2, z)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r * S, radius2=r * S, depth=abs(y1 - y0) * S, matrix=m)


def body(name, x, y, z0, prof, sy, mat):
    """A robed body turned on a lathe, flattened front to back by sy."""
    lathe(name, mat, [(r * S, z * S) for r, z in prof], PL.p(x, y, z0), segs=40, smooth=True, sy=sy)


def loft(bm, sections, n=28):
    """A smooth body lofted along x through elliptical sections (x, y, z, ry, rz), closed at both ends."""
    rings = [[bm.verts.new(PL.p(x, y + ry * math.cos(2 * math.pi * k / n), z + rz * math.sin(2 * math.pi * k / n))) for k in range(n)]
             for x, y, z, ry, rz in sections]
    for ra, rb in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((ra[k], ra[(k + 1) % n], rb[(k + 1) % n], rb[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def head(bm, x, y, z, r):
    """A head with its hair-knot, long ears and nose, facing the front (-y)."""
    ell(bm, x, y, z, r, r * 1.02, r * 1.3)
    ell(bm, x, y + 0.05, z + r * 1.4, r * 0.52, r * 0.52, r * 0.46)
    for s in (-1, 1):
        ell(bm, x + s * r * 1.04, y + 0.05, z - r * 0.2, r * 0.24, r * 0.28, r * 0.8)
    ell(bm, x, y - r * 1.06, z - r * 0.05, r * 0.18, r * 0.18, r * 0.3)


# ------------------------------------------------------------------ the cut faces: the niches' back and side walls, the natural rock between
def face_panel(role, a, b, y):
    """A wall standing at y from x = a to b, its top following the rock's rounded edge."""
    c = (a + b) / 2
    n = max(4, int((b - a) / 0.5))
    K.relief(role, c, y, 0.0, -1.0, -0.4, 0.06, [(a - c, Z0 - 0.1), (b - c, Z0 - 0.1)] + [(a + (b - a) * (n - k) / n - c, T(a + (b - a) * (n - k) / n) - EDGE - 0.04)
                                                                                         for k in range(n + 1)])


def side_panel(x, y0, y1, nx):
    """A niche's side wall at x from y0 to y1, facing nx into the niche."""
    c = (y0 + y1) / 2
    h = (y1 - y0) / 2
    K.relief('cut', x, c, nx, 0.0, -0.3, 0.05, [(-h, Z0 - 0.1), (h, Z0 - 0.1), (h, T(x) - EDGE - 0.04), (-h, T(x) - EDGE - 0.04)])


for a, b, d in NICHES:
    face_panel('cut', a, b, d)
    side_panel(a, -0.6, d, 1.0)
    side_panel(b, -0.6, d, -1.0)
for a, b in ((-17.8, -16.6), (-11.4, -11.2), (-6.4, -4.8), (-1.6, 0.0), (16.6, 17.2)):
    face_panel('rockFace', a, b, -0.6)


def crack(X, seed):
    """A crack down one of the rock's faces between the niches at X, and back over its top."""
    lr = random.Random(seed)
    pts = []
    top = T(X) - EDGE
    z = Z0 + 0.5
    while z < top - 0.1:
        pts.append(PL.p(X + lr.uniform(-0.12, 0.12), -0.67, z))
        z += 0.55
    v = 0.4
    while v < 4.0:
        x = X + lr.uniform(-0.2, 0.2) - 0.08 * v * math.copysign(1.0, X)
        pts.append(PL.p(x, face_y(x) + v, H(x, face_y(x) + v)))
        v += 0.5
    tube(f'rockCrack{seed}', M['pvCrack'], pts, 0.05 * S)


for k, X in enumerate((-17.2, -5.6, -0.8, 16.9)):
    crack(X, k)


# ------------------------------------------------------------------ the seated Buddha on his throne, his halo and torana
BX, BY = -14.0, 0.35
ZS = Z0 + 1.7
K.box('cut', BX - 2.5, -1.1, BX + 2.5, 1.3, Z0 - 0.1, Z0 + 0.22)
K.box('cut', BX - 2.3, -0.9, BX + 2.3, 1.3, Z0 + 0.2, ZS - 0.2)
K.box('cut', BX - 2.45, -1.05, BX + 2.45, 1.3, ZS - 0.2, ZS)
for u in (-1.45, 1.45):
    K.blob('carve', BX + u, -0.92, Z0 + 0.85, 0.36, 1.1)
    K.blob('carve', BX + u * 1.1, -0.9, Z0 + 1.25, 0.2, 1.0)
for u in (-0.5, 0.0, 0.5):
    K.blob('carve', BX + u, -0.95, Z0 + 0.85, 0.15, 1.8)
for u in (-2.15, -0.95, 0.95, 2.15):
    K.box('carve', BX + u - 0.1, -1.0, BX + u + 0.1, -0.9, Z0 + 0.22, ZS - 0.2)
bm = bmesh.new()
ell(bm, BX, BY - 0.1, ZS + 0.42, 1.65, 0.95, 0.42)
for s in (-1, 1):
    ell(bm, BX + s * 1.25, BY - 0.4, ZS + 0.38, 0.5, 0.55, 0.36)
    ell(bm, BX + s * 0.5, BY - 0.55, ZS + 0.74, 0.36, 0.3, 0.12)
    ell(bm, BX + s * 0.98, BY - 0.05, ZS + 1.68, 0.25, 0.32, 0.6, pitch=-s * 0.2)
    ell(bm, BX + s * 0.62, BY - 0.45, ZS + 0.98, 0.55, 0.25, 0.22, pitch=s * 0.32)
ell(bm, BX, BY - 0.62, ZS + 0.8, 0.5, 0.28, 0.14)
head(bm, BX, BY - 0.05, ZS + 3.15, 0.42)
finish('seatedBuddha', bm, M['pvStatue'], smooth_all=True)
body('seatedBody', BX, BY, ZS, [(0.0, 0.55), (0.8, 0.55), (0.76, 1.3), (0.88, 1.95), (0.96, 2.25), (0.62, 2.52), (0.28, 2.64), (0.0, 2.7)], 0.6, M['pvStatue'])
bmesh.ops.create_cone(K.bm('carve'), cap_ends=True, segments=36, radius1=1.25 * S, radius2=1.25 * S, depth=0.16 * S,
                      matrix=Matrix.Translation(PL.p(BX, 1.12, ZS + 3.15)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
K.relief('carve', BX, 1.2, 0.0, -1.0, -0.1, 0.24, [(u, ZS + v) for u, v in K.arch_band(4.5, 5.0, 3.9, 4.7, 'round')])
K.blob('carve', BX, 1.0, ZS + 5.2, 0.34, 1.4)
for s in (-1, 1):
    K.blob('carve', BX + s * 2.1, 0.95, ZS + 2.8, 0.36, 1.0)
    K.blob('carve', BX + s * 1.55, 1.0, ZS + 4.55, 0.24, 1.5)

# ------------------------------------------------------------------ the inscription panel and the cave with its small Buddha
K.relief('carve', -10.3, 0.3, 0.0, -1.0, -0.1, 0.08, [(-0.75, Z0 + 0.8), (0.75, Z0 + 0.8), (0.75, Z0 + 3.6), (-0.75, Z0 + 3.6)])
for k in range(9):
    z = Z0 + 1.05 + 0.28 * k
    K.relief('dim', -10.3, 0.3, 0.0, -1.0, 0.0, 0.1, [(-0.6, z), (0.6, z), (0.6, z + 0.05), (-0.6, z + 0.05)])
CX = -7.9
K.opening('dark', CX, 0.3, Z0, 2.6, 2.9, 0.0, -1.0, 'rect', 0.3)
for s in (-1, 1):
    K.relief('carve', CX, 0.3, 0.0, -1.0, -0.1, 0.25, [(s * 1.6 - 0.22, Z0), (s * 1.6 + 0.22, Z0), (s * 1.6 + 0.22, Z0 + 3.0), (s * 1.6 - 0.22, Z0 + 3.0)])
K.relief('carve', CX, 0.3, 0.0, -1.0, -0.1, 0.3, [(-2.0, Z0 + 3.0), (2.0, Z0 + 3.0), (2.0, Z0 + 3.4), (-2.0, Z0 + 3.4)])
bm = bmesh.new()
ell(bm, CX, 0.25, Z0 + 0.5, 0.62, 0.35, 0.2)
ell(bm, CX, 0.08, Z0 + 0.66, 0.24, 0.14, 0.08)
head(bm, CX, 0.25, Z0 + 1.62, 0.18)
finish('caveBuddha', bm, M['pvDim'], smooth_all=True)
body('caveBody', CX, 0.25, Z0 + 0.55, [(0.0, 0.0), (0.34, 0.0), (0.32, 0.5), (0.38, 0.82), (0.24, 0.95), (0.0, 1.0)], 0.55, M['pvDim'])

# ------------------------------------------------------------------ the standing Buddha with his arms crossed
SX, SY = -3.2, 0.2
lathe('standPedestal', M['pvStatue'], [(r * S, z * S) for r, z in [(1.25, 0.0), (1.25, 0.25), (1.05, 0.35), (1.15, 0.55), (1.2, 0.7), (0.95, 0.85),
                                                                    (0.0, 0.85)]], PL.p(SX, SY, Z0), segs=40, smooth=True)
for k in range(9):
    a = math.pi + math.pi * (k + 0.5) / 9
    K.blob('carve', SX + 1.15 * math.cos(a), SY + 1.15 * math.sin(a), Z0 + 0.5, 0.26, 0.9)
body('standBody', SX, SY, Z0, [(0.0, 0.85), (0.72, 0.85), (0.8, 1.2), (0.7, 2.2), (0.62, 3.1), (0.64, 3.8), (0.76, 4.4), (0.9, 4.95), (0.95, 5.25), (0.7, 5.55),
                               (0.3, 5.72), (0.26, 5.85), (0.0, 5.9)], 0.62, M['pvStatue'])
bm = bmesh.new()
head(bm, SX, SY - 0.05, Z0 + 6.3, 0.42)
for s in (-1, 1):
    ell(bm, SX + s * 0.92, SY, Z0 + 4.6, 0.24, 0.3, 0.62)
    ell(bm, SX, SY - 0.5, Z0 + 4.7 + s * 0.05, 0.82, 0.22, 0.2, pitch=s * 0.28)
    ell(bm, SX + s * 0.7, SY - 0.45, Z0 + 4.7 - s * 0.22, 0.2, 0.17, 0.14)
    ell(bm, SX + s * 0.24, SY - 0.6, Z0 + 0.95, 0.15, 0.3, 0.1)
finish('standingBuddha', bm, M['pvStatue'], smooth_all=True)

# ------------------------------------------------------------------ the reclining Buddha on his bed, his head on his hand on the round pillow
def spline(table, x):
    """The values of a table of rows (x, values...) at x, by a Catmull-Rom curve through them."""
    i = 0
    while i < len(table) - 2 and x > table[i + 1][0]:
        i += 1
    p0, p1, p2, p3 = table[max(i - 1, 0)], table[i], table[i + 1], table[min(i + 2, len(table) - 1)]
    t = (x - p1[0]) / (p2[0] - p1[0])
    return [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
            for a, b, c, d in zip(p0[1:], p1[1:], p2[1:], p3[1:])]


def steps(a, b, d):
    return [a + (b - a) * k / round((b - a) / d) for k in range(round((b - a) / d) + 1)]


def curls(bm, x, y, z, rx, ry, rz, n, keep, size):
    """Snail-shell curls over part of an ellipsoid, spread evenly by a golden spiral; keep(dx, dy, dz) says where."""
    for k in range(n):
        dz = 1.0 - 2.0 * (k + 0.5) / n
        ring = math.sqrt(1.0 - dz * dz)
        dx, dy = ring * math.cos(k * 2.39996), ring * math.sin(k * 2.39996)
        if keep(dx, dy, dz):
            ell(bm, x + rx * dx, y + ry * dy, z + rz * dz, size, size, size)


def head_side(bm, x, y, z, r):
    """A head lying on its right cheek, the crown towards +x and the face to the front (-y): the long ear uppermost, the
    nose, the hair in curls and the ushnisha on the crown, curled too."""
    ell(bm, x, y, z, r * 1.3, r * 1.04, r)
    ell(bm, x + r * 1.42, y + r * 0.06, z, r * 0.42, r * 0.5, r * 0.5)
    ell(bm, x - r * 0.15, y + r * 0.1, z + r * 0.98, r * 0.8, r * 0.3, r * 0.2)
    ell(bm, x - r * 0.05, y - r * 1.04, z, r * 0.3, r * 0.17, r * 0.17)
    curls(bm, x, y, z, r * 1.29, r * 1.03, r * 0.99, 300, lambda dx, dy, dz: dz > -0.55 and (dx > 0.3 or (dy > 0.2 and dx > -0.3)), r * 0.11)
    curls(bm, x + r * 1.42, y + r * 0.06, z, r * 0.41, r * 0.49, r * 0.49, 60, lambda dx, dy, dz: dz > -0.6, r * 0.1)


F, YR, KR = 0.3, 0.35, 1.1                         # where his feet are, the line he lies along, his size
ZB = Z0 + 0.95                                    # the top of his bed
K.box('cut', F - 0.3, -1.2, F + 16.0, 1.45, Z0 - 0.1, Z0 + 0.25)
K.box('cut', F - 0.2, -1.1, F + 15.9, 1.45, Z0 + 0.2, ZB)


def at(x, dy, z):
    """A point on the figure, in his own units from his feet along his length and up from the bed."""
    return F + KR * x, YR + KR * dy, ZB + KR * z


# his body under the robe, lying on its side: each row is (along, centre height, half depth, half height); the
# shoulder and hip rise, the waist dips, the legs lie together
BODY = [(0.75, 0.66, 0.5, 0.64), (0.95, 0.7, 0.54, 0.69), (2.2, 0.78, 0.55, 0.76), (3.4, 0.77, 0.55, 0.75), (4.2, 0.8, 0.58, 0.78),
        (5.6, 0.95, 0.66, 0.92), (6.6, 1.1, 0.72, 1.06), (7.3, 1.2, 0.74, 1.16), (8.0, 1.12, 0.7, 1.08), (8.6, 1.08, 0.66, 1.04),
        (9.6, 1.3, 0.74, 1.26), (10.5, 1.5, 0.76, 1.46), (11.1, 1.6, 0.74, 1.52), (11.6, 1.7, 0.6, 1.1), (11.95, 2.1, 0.48, 0.62),
        (12.2, 2.45, 0.45, 0.5)]
# his left arm along his side, from the wrist on the thigh to the shoulder: (along, out to the front, height, half depth, half height)
ARM = [(6.7, -0.34, 2.25, 0.2, 0.17), (7.4, -0.32, 2.42, 0.26, 0.24), (8.3, -0.3, 2.32, 0.3, 0.28), (9.2, -0.28, 2.55, 0.34, 0.32),
       (10.1, -0.24, 2.85, 0.38, 0.36), (10.8, -0.18, 3.05, 0.42, 0.4), (11.3, -0.1, 3.1, 0.4, 0.38), (11.6, 0.0, 2.95, 0.25, 0.22)]
bm = bmesh.new()
loft(bm, [(at(x, 0.0, zc)[0], YR, at(x, 0.0, zc)[2], KR * ry, KR * rz) for x in steps(0.75, 12.2, 0.2) for zc, ry, rz in [spline(BODY, x)]], 32)
loft(bm, [(*at(x, dy, z), KR * ry, KR * rz) for x in steps(6.7, 11.6, 0.2) for dy, z, ry, rz in [spline(ARM, x)]], 20)
ell(bm, *at(6.2, -0.36, 1.98), KR * 0.55, KR * 0.26, KR * 0.1, pitch=0.12)
for zf in (0.38, 1.02):                           # the feet, one exactly on the other, soles to the end, toes even
    ell(bm, *at(0.45, -0.25, zf), KR * 0.32, KR * 0.66, KR * 0.3)
    ell(bm, *at(0.62, 0.05, zf), KR * 0.22, KR * 0.24, KR * 0.24)
    for t in range(5):
        ell(bm, *at(0.45, -0.86, zf - 0.2 + 0.1 * t), KR * 0.1, KR * 0.09, KR * 0.06)
ell(bm, *at(12.6, -0.1, 1.72), KR * 0.5, KR * 0.32, KR * 0.12)              # his right hand under his cheek, fingers to the crown
for t in range(4):
    ell(bm, *at(13.25, -0.34 + 0.15 * t, 1.72), KR * 0.32, KR * 0.07, KR * 0.08)
head_side(bm, *at(12.9, 0.0, 2.7), KR * 0.88)
PX, PZ = at(12.9, 0.0, 0.8)[0], at(12.9, 0.0, 0.8)[2]
YF = YR - KR * 1.2                                # the pillow's front end, its lotus towards us
cyl_y(bm, PX, YF, YR + 1.0, PZ, KR * 0.82)
cyl_y(bm, PX, YF - 0.06, YF + 0.02, PZ, KR * 0.66)
cyl_y(bm, PX, YF - 0.14, YF, PZ, KR * 0.2)
for k in range(10):
    a = 2 * math.pi * k / 10
    ell(bm, PX + KR * 0.42 * math.cos(a), YF - 0.08, PZ + KR * 0.42 * math.sin(a), KR * 0.17, 0.05, KR * 0.08, pitch=-a)
finish('recliningBuddha', bm, M['pvStatue'], smooth_all=True)
for k, th in enumerate((130.0, 155.0, 180.0, 205.0)):    # the robe's gentle ridges along his body
    c, sn = math.cos(math.radians(th)), math.sin(math.radians(th))
    tube(f'robeRidge{k}', M['pvStatue'], [PL.p(*at(x, ry * c, zc + rz * sn)) for x in steps(1.1, 10.9, 0.25) for zc, ry, rz in [spline(BODY, x)]],
         0.06 * KR * S)


# ------------------------------------------------------------------ trees behind and on the rock, visitors
def tree(x, y, h, seed):
    lr = random.Random(seed)
    z = H(x, y)
    role = ('leafA', 'leafB')[seed % 2]
    tube(f'treeTrunk{seed}', M['trunk'], [PL.p(x, y, z - 0.3), PL.p(x + lr.uniform(-0.4, 0.4), y + lr.uniform(-0.4, 0.4), z + h * 0.62)], 0.3 * S)
    for j in range(7):
        a = 2 * math.pi * j / 7 + lr.uniform(-0.3, 0.3)
        K.blob(role, x + 1.3 * math.cos(a), y + 1.3 * math.sin(a), z + h * lr.uniform(0.62, 0.78), lr.uniform(1.2, 1.7), 0.85)
    K.blob(role, x, y, z + h * 0.88, 1.7, 0.85)


seed = 0
for ring_r, a0, a1, step in ((PL.reach - 3.3, 28.0, 152.0, 11.0),):
    a = a0
    while a <= a1:
        b = math.radians(a + rng.uniform(-2.5, 2.5))
        rr = ring_r - rng.uniform(0.0, 1.2)
        tree(PL.ox + rr * math.cos(b), PL.oy + rr * math.sin(b), rng.uniform(6.5, 10.0), seed)
        seed += 1
        a += step

def frangipani(x, y, sc, seed):
    """A frangipani: a short pale trunk forking into a few bare branches, each with a flat tuft of leaves and white flowers."""
    lr = random.Random(seed)
    z = H(x, y)
    fork = PL.p(x, y, z + 1.3 * sc)
    tube(f'frangTrunk{seed}', M['pvBark'], [PL.p(x, y, z - 0.2), fork], 0.2 * S * sc)
    for j in range(5):
        a = 2 * math.pi * j / 5 + lr.uniform(-0.3, 0.3)
        rr = lr.uniform(1.0, 1.5) * sc
        tip = (x + rr * math.cos(a), y + rr * math.sin(a), z + lr.uniform(2.9, 3.4) * sc)
        tube(f'frangBranch{seed}x{j}', M['pvBark'], [fork, PL.p(x + 0.45 * rr * math.cos(a), y + 0.45 * rr * math.sin(a), z + 2.2 * sc), PL.p(*tip)], 0.1 * S * sc)
        K.blob('leafF', tip[0], tip[1], tip[2] + 0.2 * sc, lr.uniform(0.75, 0.9) * sc, 0.4)
        for i in range(4):
            b = lr.uniform(0.0, 2 * math.pi)
            K.blob('flowerW', tip[0] + 0.45 * sc * math.cos(b), tip[1] + 0.45 * sc * math.sin(b), tip[2] + 0.5 * sc, 0.15, 0.7)
    K.blob('leafF', x, y, z + 3.5 * sc, 0.9 * sc, 0.4)


frangipani(-5.0, -11.5, 1.0, 1)
frangipani(4.5, -11.5, 1.0, 2)
frangipani(8.5, -9.5, 0.85, 3)


def brick_run(x0, y0, x1, y1, seed):
    """A run of the image house's brick plinth, its foot course whole and its wall broken to uneven heights."""
    lr = random.Random(seed)
    K.box('brick', min(x0, x1) - 0.4, min(y0, y1) - 0.4, max(x0, x1) + 0.4, max(y0, y1) + 0.4, Z0 - 0.1, Z0 + 0.2)
    n = max(1, round(max(abs(x1 - x0), abs(y1 - y0)) / 0.4))
    ph = lr.uniform(0.0, 6.0)
    for k in range(n):
        a, b = k / n, (k + 1) / n
        xa, xb = x0 + (x1 - x0) * a, x0 + (x1 - x0) * b
        ya, yb = y0 + (y1 - y0) * a, y0 + (y1 - y0) * b
        top = Z0 + 0.58 + 0.12 * math.sin(ph + 1.7 * k / 3.0) + lr.uniform(-0.04, 0.04)
        K.box('brick', min(xa, xb) - 0.28, min(ya, yb) - 0.28, max(xa, xb) + 0.28, max(ya, yb) + 0.28, Z0 + 0.15, top)


brick_run(-16.9, -0.7, -16.9, -3.0, 1)
brick_run(-10.9, -0.7, -10.9, -3.0, 2)
brick_run(-16.9, -3.0, -14.8, -3.0, 3)
brick_run(-13.2, -3.0, -10.9, -3.0, 4)

for k, (x, y, z) in enumerate(((BX - 1.4, -1.0, Z0 + 0.22), (BX + 1.3, -1.0, Z0 + 0.22), (SX - 0.5, SY - 0.8, Z0 + 0.85), (SX + 0.55, SY - 0.75, Z0 + 0.85),
                               (F + 3.0, -0.95, ZB), (F + 7.5, -0.95, ZB), (F + 12.0, -0.95, ZB), (CX + 1.2, -0.1, Z0))):
    lr = random.Random(k)
    for j in range(6):
        a = 2.4 * j
        K.blob(('flowerW', 'flowerY', 'flowerP')[(j + k) % 3], x + 0.2 * math.cos(a), y + 0.1 * math.sin(a), z + 0.08, lr.uniform(0.1, 0.14), 0.6)

for k, (x, y) in enumerate(((-13.0, -7.0), (-8.0, -9.5), (13.0, -6.0), (14.0, -4.0))):
    for j in range(3):
        a = 2.1 * j + k
        K.blob(('leafA', 'leafB')[(j + k) % 2], x + 0.7 * math.cos(a), y + 0.7 * math.sin(a), H(x, y) + 0.45, 0.85 - 0.12 * j, 0.7)

spots = [(-9.0, -2.5), (-5.5, -3.0), (2.0, -2.8), (7.5, -3.2), (-1.0, -7.0), (-1.5, -11.0), (-14.0, -2.0), (11.0, -2.4)]
K.people([(x, y, H(x, y)) for x, y in spots], PL.people_scale(1.3), seed=1153)

K.build({'cut': M['pvCut'], 'rockFace': M['pvRockFace'], 'brick': M['pvBrick'], 'leafF': M['pvLeafF'], 'flowerW': M['pvFlowerW'],
         'flowerY': M['pvFlowerY'], 'flowerP': M['pvFlowerP'], 'carve': M['pvStatue'], 'dim': M['pvDim'], 'dark': M['pvDark'], 'leafA': M['pvLeafA'], 'leafB': M['pvLeafB']})

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('polonnaruwa')
