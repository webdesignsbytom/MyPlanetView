# Nachi Falls and Seiganto-ji in the Kii mountains of Japan, in the high-quality look (hq.py, parts.py),
# laid out in metres: the three-storey pagoda of Seiganto-ji drawn without its red, in dark timber and
# white plaster under copper-green roofs with upturned corners, hip ridges and bells, its spire of nine
# rings and the jewel; on its stone terrace with the steps and the stone lanterns. Behind it the rock face
# Nachi Falls drops down, its water streaking into the pool at its foot, ledges of scrub on the face and
# the cedar forest on its top, the face no taller than the pagoda. Cedars kept back at the sides; the path
# to the pool. The ground is one piece with the base.
# Run: blender -b --factory-startup -P nachi.py -- nachi-1024.png 1024 nachi.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1612)
PL = Plan(0.075, origin=(0.0, 3.0))
S = PL.S

M['nfPlaster'] = cavity(material('nfPlaster', '#f1ede3', 0.7, vary='#e9e4d8', vary_scale=14, bump=0.04, bump_scale=220), 0.02, 0.55)
M['nfTimber'] = cavity(material('nfTimber', '#3d3229', 0.75, vary='#463a2f', vary_scale=16), 0.02, 0.6)
M['nfSlat'] = material('nfSlat', '#6e5a46', 0.75)
M['nfGrille'] = material('nfGrille', '#231d18', 0.8)
M['nfDoor'] = material('nfDoor', '#4a3b2e', 0.7, vary='#43352a', vary_scale=20)
M['nfCopper'] = cavity(banded(material('nfCopper', '#5f9a86', 0.5, vary='#6ca792', vary_scale=9, metallic=0.2), 'Z', 0.314 / (0.3 * S), strength=0.45), 0.02, 0.55)
M['nfCopperDark'] = material('nfCopperDark', '#4c8070', 0.5, metallic=0.25)
M['nfBronze'] = material('nfBronze', '#a68a4c', 0.35, vary='#b2955a', vary_scale=20, metallic=0.6)
M['nfGranite'] = cavity(ashlar('nfGranite', '#bdb9ae', '#a29e93', '#b5b1a6', 1.2, 0.5, S), 0.02, 0.5)
M['nfLantern'] = cavity(material('nfLantern', '#a9a59b', 0.85, vary='#9f9b91', vary_scale=18, bump=0.3, bump_scale=200), 0.02, 0.5)
M['nfGravel'] = material('nfGravel', '#d2cab6', 0.92, vary='#c7bfab', vary_scale=24, bump=0.4, bump_scale=400)
def jointed(name, base, crack, vary):
    """Granite-porphyry in blocks: Voronoi joints a little taller than wide, cracks pressed in, the stone
    mottled and roughened."""
    mat = masonry(name, base, crack, scale=1.0 / (1.8 * S), rough=0.9, vary=vary)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    vor = [x for x in n if x.bl_idname == 'ShaderNodeTexVoronoi'][0]
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0, 1.0, 0.6)
    l.new(coord.outputs['Object'], mp.inputs['Vector'])
    warp = n.new('ShaderNodeTexNoise')                                 # the joints wander: no two blocks alike
    warp.inputs['Scale'].default_value = 1.0 / (2.5 * S)
    l.new(coord.outputs['Object'], warp.inputs['Vector'])
    centred = n.new('ShaderNodeVectorMath')
    centred.operation = 'MULTIPLY_ADD'
    centred.inputs[1].default_value = (1.4 * S,) * 3
    centred.inputs[2].default_value = (-0.7 * S,) * 3
    l.new(warp.outputs['Color'], centred.inputs[0])
    shifted = n.new('ShaderNodeVectorMath')
    shifted.operation = 'ADD'
    l.new(mp.outputs['Vector'], shifted.inputs[0])
    l.new(centred.outputs['Vector'], shifted.inputs[1])
    l.new(shifted.outputs['Vector'], vor.inputs['Vector'])
    grain = n.new('ShaderNodeTexNoise')
    grain.inputs['Scale'].default_value = 1.0 / (0.25 * S)
    grain.inputs['Detail'].default_value = 6.0
    l.new(coord.outputs['Object'], grain.inputs['Vector'])
    bump = [x for x in n if x.bl_idname == 'ShaderNodeBump'][0]
    bump2 = n.new('ShaderNodeBump')
    bump2.inputs['Strength'].default_value = 0.35
    bump2.inputs['Distance'].default_value = 0.002
    l.new(grain.outputs['Fac'], bump2.inputs['Height'])
    l.new(bump2.outputs['Normal'], bump.inputs['Normal'])
    [x for x in n if x.bl_idname == 'ShaderNodeValToRGB'][0].color_ramp.elements[1].position = 0.03   # fine cracks
    return mat


M['nfRock'] = cavity(jointed('nfRock', '#7a776f', '#625f59', '#6c6962'), 0.03, 0.75)
M['nfRockWet'] = cavity(jointed('nfRockWet', '#64625c', '#55534e', '#5a5853'), 0.03, 0.75)
M['nfWater'] = material('nfWater', '#4c8590', 0.08, vary='#55909a', vary_scale=5, bump=0.05, bump_scale=30, coat=0.5)
M['nfFall'] = thatch('nfFall', '#f7fafb', '#c6d9e1', scale=1.0 / (0.09 * S), streak=16.0, rough=0.4, bump=0.3)
M['nfFoam'] = material('nfFoam', '#f4f7f7', 0.9)
M['nfCedar'] = material('nfCedar', '#2e5934', 0.85, vary='#36633b', vary_scale=8, bump=0.3, bump_scale=90)
M['nfCanopy'] = material('nfCanopy', '#36653b', 0.85, vary='#3f7044', vary_scale=8, bump=0.3, bump_scale=90)
M['nfScrub'] = material('nfScrub', '#4a7436', 0.85, vary='#557f3e', vary_scale=10, bump=0.3, bump_scale=120)
M['nfTrunk'] = material('nfTrunk', '#6a4a37', 0.9, vary='#5f4232', vary_scale=10)
M['nfShrub'] = material('nfShrub', '#4d7c3a', 0.85, vary='#578742', vary_scale=10, bump=0.4, bump_scale=120)

M['nfGrass'] = material('nfGrass', '#76a24a', 0.92, vary='#6b9743', vary_scale=2.5, bump=0.2, bump_scale=420)
M['nfMoss'] = material('nfMoss', '#557a3c', 0.92, vary='#4c6e36', vary_scale=6, bump=0.3, bump_scale=300)
M['nfPath'] = material('nfPath', '#cbc2ad', 0.92, vary='#c0b7a2', vary_scale=24, bump=0.4, bump_scale=400)
M['nfPoolBed'] = material('nfPoolBed', '#5d6b5e', 0.9, vary='#56645a', vary_scale=10, bump=0.4, bump_scale=200)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the ground: the lawn, the rock face round its top, the falls' pool
H, FACE = 16.0, 2.6                                                    # the face's top; how far it leans back from its foot
EX, EY, EA, EB = 0.0, 12.0, 17.0, 6.0                                  # the rock's footprint, an ellipse
XF = 8.0                                                              # where the falls come down
PX, PY, PR = XF, 6.6, 2.6                                              # their pool
PROFILE = [(0.0, 0.0), (0.28, 0.36), (0.4, 0.38), (0.66, 0.74), (0.76, 0.755), (0.93, 0.97), (1.0, 1.0)]
PATHS = [[(-8.0, -17.0), (-8.0, -11.0)], [(-2.0, -6.0), (4.0, -2.0), (6.6, 3.2)], [(6.6, 3.2), (7.5, -17.0)]]


def profile(u):
    for (u0, f0), (u1, f1) in zip(PROFILE, PROFILE[1:]):
        if u <= u1:
            return f0 + (f1 - f0) * (u - u0) / (u1 - u0)
    return 1.0


def depth(x, y):
    """Metres inside the rock's footprint from its foot (negative outside), its foot wavering, the
    falls' notch cut back into it."""
    a = math.atan2(y - EY, x - EX)
    q = math.hypot((x - EX) / EA, (y - EY) / EB) * (1.0 + 0.03 * math.sin(5 * a + 0.6) + 0.015 * math.sin(13 * a))
    return (1.0 - q) * EB - 2.0 * smooth(1.0 - abs(x - XF) / 2.6) * (y < EY)


def g(x, y):
    """Metres over the base."""
    d = depth(x, y)
    if d < 0.0:
        h = 1.2 * smooth((d + 4.0) / 4.0)                              # the scree at the foot
    elif d < FACE:
        h = 1.2 + (H - 1.2) * profile(d / FACE)
    else:
        h = H + 0.4 * math.sin(0.5 * x) * math.sin(0.4 * y)
    h = min(h, (H + 1.0) * smooth((PL.reach - PL.r(x, y) - 0.6) / 8.0))  # down to the rim at the back
    dp = math.hypot(x - PX, y - PY)
    if dp < PR:
        h = min(h, -0.9 + 2.1 * smooth((dp / PR - 0.6) / 0.4))
    return h


def path_distance(x, y):
    best = 1e9
    for path in PATHS:
        for (ax, ay), (bx, by) in zip(path, path[1:]):
            dx, dy = bx - ax, by - ay
            t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
            best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


NAMES = ['nfGrass', 'nfMoss', 'nfRock', 'nfPath', 'nfPoolBed', 'nfRockWet']
GRASS, MOSS, ROCK, PATHM, BED, WET = range(len(NAMES))


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    zm = z / S
    if zm < -0.2:
        return BED
    if nz < 0.6:
        if abs(mx - XF) < 3.2 + 0.8 * math.sin(0.9 * zm):              # wet beside the falls
            return WET
        if math.sin(0.55 * mx + 0.9 * math.sin(0.3 * zm)) * math.sin(0.42 * zm + 0.3 * mx) > 0.62:
            return MOSS                                                # moss in patches
        return ROCK
    if zm > 1.5:
        return MOSS
    if path_distance(mx, my) < 0.9:
        return PATHM
    return GRASS


ground_tile(lambda x, y: g(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=340, segs=960)
K = Kit(PL)
ROUND = {}


def round_blob(role, x, y, z, r, squat=1.0):
    """A smooth round blob (a crown, a bush, foam, a bell), drawn at the end as one smooth cloud."""
    ROUND.setdefault(role, []).append((PL.p(x, y, z), r * S, squat))


# ------------------------------------------------------------------ the falls: a streaming sheet down the face, the pool, the spray
def face_y(x, z):
    """The y where the face reaches height z at x, found by walking back from the foot."""
    y = EY - EB - 3.0
    while g(x, y) < z and y < EY:
        y += 0.05
    return y


rows = [H - 0.6 - (H + 0.05) * k / 24 for k in range(25)]
fall = bmesh.new()
grid = []
for z in rows:
    w = 1.7 + 1.0 * (1.0 - z / H)
    yc = face_y(XF, max(z, 1.3)) - 0.35
    grid.append([fall.verts.new(PL.p(XF + u * w, yc - 0.18 * (1.0 - u * u), z)) for u in (-1.0, -0.5, 0.0, 0.5, 1.0)])
for a, b in zip(grid, grid[1:]):
    for k in range(4):
        fall.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
finish('falls', fall, M['nfFall'], smooth_all=True)
cylinder('pool', M['nfWater'], PR * 0.8 * S, 0.02 * S, PL.p(PX, PY, -0.47), segs=48)
yb = face_y(XF, 1.3) - 0.4
for k in range(16):                                                    # the spray where it lands
    a = 2 * math.pi * k / 16
    rr = rng.uniform(0.4, 1.5)
    round_blob('foam', XF + rr * math.cos(a), yb - 0.4 + 0.6 * rr * math.sin(a), -0.3 + rng.uniform(0.0, 0.7), rng.uniform(0.35, 0.65), 0.7)

# ------------------------------------------------------------------ the scrub on the face's ledges and the cedar forest on its top
placed = 0
for _ in range(4000):
    if placed >= 70:
        break
    x, y = rng.uniform(-16.0, 16.0), rng.uniform(4.0, 21.0)
    d = depth(x, y)
    if not 0.0 < d < FACE or PL.r(x, y) > PL.reach - 1.5 or abs(x - XF) < 2.8:
        continue
    h = g(x, y)
    slope = abs(g(x, y + 0.15) - g(x, y - 0.15)) / 0.3
    if h < 4.0 or slope > 2.5:
        continue
    placed += 1
    round_blob('scrub', x, y, h + 0.2, rng.uniform(0.45, 0.85), 0.7)
placed = 0
for _ in range(3000):
    if placed >= 70:
        break
    x, y = rng.uniform(-16.0, 16.0), rng.uniform(8.0, 22.0)
    if depth(x, y) < FACE + 0.4 or PL.r(x, y) > PL.reach - 3.0:
        continue
    h = g(x, y)
    if h < H - 1.5:
        continue
    placed += 1
    r = rng.uniform(1.0, 1.6)
    round_blob('canopy', x, y, h + r * 0.3, r, 0.8)


BLOCKS = bmesh.new()


def block(x, y, z, size, nx, ny, thick, out):
    """An angular block of the face standing out of it: a rough icosahedron, flattened against the face,
    turned at random and pushed `out` metres from it."""
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=1, radius=1.0)
    for v in tmp.verts:
        v.co *= rng.uniform(0.82, 1.12)
    a = math.atan2(ny, nx)
    m = (Matrix.Translation(PL.p(x + nx * out, y + ny * out, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(rng.uniform(-0.35, 0.35), 4, 'Y')
         @ Matrix.Diagonal((thick * S, size * S * rng.uniform(0.8, 1.2), size * 0.7 * S, 1.0)))
    bmesh.ops.transform(tmp, matrix=m, verts=tmp.verts)
    me = bpy.data.meshes.new('blockTmp')
    tmp.to_mesh(me)
    tmp.free()
    BLOCKS.from_mesh(me)
    bpy.data.meshes.remove(me)


def face_normal(x, y):
    gx = depth(x + 0.1, y) - depth(x - 0.1, y)
    gy = depth(x, y + 0.1) - depth(x, y - 0.1)
    L = math.hypot(gx, gy)
    return -gx / L, -gy / L


placed = 0
for _ in range(5000):
    if placed >= 60:
        break
    x, y = rng.uniform(-17.0, 17.0), rng.uniform(4.0, 20.0)
    d = depth(x, y)
    if not 0.15 < d < FACE - 0.3 or abs(x - XF) < 2.8 or PL.r(x, y) > PL.reach - 2.5:
        continue
    h = g(x, y)
    if h < 2.0 or h > H - 1.5:
        continue
    nx, ny = face_normal(x, y)
    if placed < 12:                                                    # a few flat slabs jutting out as overhangs
        block(x, y, h, rng.uniform(2.0, 3.0), nx, ny, 0.9, 0.35)
    else:
        block(x, y, h, rng.uniform(1.1, 2.2), nx, ny, rng.uniform(0.6, 0.9), -0.1)
    placed += 1
finish('faceBlocks', BLOCKS, M['nfRock'], smooth_sides=False)


def cedar(x, y, z, h, r):
    """A Japanese cedar: its straight trunk and a narrow cone of smooth crowns."""
    cylinder(f'cedarTrunk{x:+.0f}{y:+.0f}', M['nfTrunk'], 0.3 * S, h * 0.45 * S, PL.p(x, y, z - 0.1), segs=10)
    for k in range(7):
        t = k / 6
        round_blob('cedar', x, y, z + h * (0.32 + 0.6 * t), r * (1.0 - 0.72 * t), 0.8)


for x, y, h, r in ((-15.8, 1.5, 14.0, 2.1), (-12.6, 5.2, 15.0, 2.2), (13.5, -4.5, 13.0, 2.0), (15.0, 1.5, 14.5, 2.1), (11.5, -9.5, 11.0, 1.8)):
    cedar(x, y, g(x, y), h, r)

# ------------------------------------------------------------------ the terrace, its steps, the lanterns
TX0, TY0, TX1, TY1, TZ = -14.0, -9.0, -2.0, 2.0, 1.2
K.box('granite', TX0, TY0, TX1, TY1, -0.3, TZ)
K.box('gravel', TX0 + 0.25, TY0 + 0.25, TX1 - 0.25, TY1 - 0.25, TZ, TZ + 0.03)
tops = [TZ * (k + 1) / 6 for k in range(6)]
for k, top in enumerate(tops):                                         # the steps, each its own slab
    K.box('granite', -9.6, TY0 - 0.36 * (6 - k), -6.4, TY0, tops[k - 1] if k else -0.3, top)
for sx in (-10.0, -6.4):
    K.box('granite', sx, TY0 - 2.3, sx + 0.4, TY0, -0.3, TZ + 0.25)


def lantern(x, y, z):
    """A stone lantern: its base, shaft, the light box and the curled hexagonal cap with its jewel."""
    lathe(f'lantern{x:+.0f}{y:+.0f}', M['nfLantern'], [(r * S, zz * S) for r, zz in ((0.45, 0.0), (0.45, 0.15), (0.25, 0.22), (0.16, 0.28), (0.15, 0.9), (0.26, 0.96),
          (0.42, 1.02), (0.42, 1.12), (0.3, 1.16), (0.3, 1.55), (0.58, 1.6), (0.52, 1.72), (0.16, 1.96), (0.09, 2.04), (0.15, 2.14), (0.0, 2.3))],
          PL.p(x, y, z), segs=6)
    lathe(f'lanternLight{x:+.0f}{y:+.0f}', M['nfDoor'], [(0.31 * S, 1.24 * S), (0.31 * S, 1.48 * S)], PL.p(x, y, z), segs=6)


for x, y in ((-11.2, -11.7), (-4.8, -11.7), (5.0, 2.6), (3.5, -2.6)):
    lantern(x, y, g(x, y))
for x, y in ((-13.2, -8.2), (-2.8, -8.2)):
    lantern(x, y, TZ)

# ------------------------------------------------------------------ the pagoda
X, Y = -8.0, -3.5
Z0 = TZ + 0.8
K.box('granite', X - 3.8, Y - 3.8, X + 3.8, Y + 3.8, TZ, Z0)            # its stone base and its steps
for k in range(3):
    K.box('granite', X - 1.2, Y - 3.8 - 0.3 * (3 - k), X + 1.2, Y - 3.8, TZ + 0.27 * k, TZ + 0.27 * (k + 1))
BAYS = (-1.0, -1.0 / 3, 1.0 / 3, 1.0)


def walls(c, z0, h):
    """A storey: white plaster between dark posts and tie beams, a panelled door in the middle bay of each
    side and lattice windows either side of it."""
    K.box('plaster', X - c, Y - c, X + c, Y + c, z0, z0 + h)
    us = [c * t for t in BAYS]
    for u in us:                                                       # the posts: the corners on the front and back
        for sy in (-1, 1):
            K.box('timber', X + u - 0.14, Y + sy * c - 0.08, X + u + 0.14, Y + sy * c + 0.08, z0, z0 + h)
    for u in us[1:-1]:
        for sx in (-1, 1):
            K.box('timber', X + sx * c - 0.08, Y + u - 0.14, X + sx * c + 0.08, Y + u + 0.14, z0, z0 + h)
    for zb, t in ((z0 + 0.35, 0.2), (z0 + h - 0.75, 0.2), (z0 + h - 0.22, 0.22)):
        K.box('timber', X - c - 0.05, Y - c - 0.05, X + c + 0.05, Y + c + 0.05, zb, zb + t)
    bay = 2 * c / 3
    for nx, ny in ((0, -1), (-1, 0), (0, 1), (1, 0)):
        cx, cy = X + nx * c, Y + ny * c
        K.opening('door', cx, cy, z0 + 0.55, bay * 0.62, h - 1.45, nx, ny, 'rect', 0.12)
        K.opening('timber', cx, cy, z0 + 0.55 + (h - 1.45) / 2 - 0.04, bay * 0.62, 0.08, nx, ny, 'rect', 0.16)
        for s in (-1, 1):
            u = s * bay
            wx, wy = cx - ny * u, cy + nx * u
            K.opening('grille', wx, wy, z0 + 0.85, bay * 0.55, h - 2.0, nx, ny, 'rect', 0.12)
            for j in range(5):
                v = (j - 2) * bay * 0.11
                K.opening('slat', wx - ny * v, wy + nx * v, z0 + 0.85, 0.05, h - 2.0, nx, ny, 'rect', 0.16)


def brackets(c, zt):
    """The bracket sets under the eaves, stepping out in dark timber round a band of white."""
    for out, z0, z1, role in ((0.3, 0.0, 0.3, 'timber'), (0.5, 0.3, 0.55, 'plaster'), (0.75, 0.55, 0.85, 'timber'), (0.95, 0.85, 1.0, 'timber')):
        K.box(role, X - c - out, Y - c - out, X + c + out, Y + c + out, zt + z0, zt + z1)


def balcony(c, z0):
    """The balcony round an upper storey: its deck and railing."""
    o = c + 0.62
    K.box('timber', X - o - 0.05, Y - o - 0.05, X + o + 0.05, Y + o + 0.05, z0 - 0.14, z0)
    for zr in (0.38, 0.74):                                            # the rails: the side ones a little lower, so no faces meet
        for sy in (-1, 1):
            K.box('timber', X - o - 0.04, Y + sy * o - 0.04, X + o + 0.04, Y + sy * o + 0.04, z0 + zr, z0 + zr + 0.08)
        for sx in (-1, 1):
            K.box('timber', X + sx * o - 0.04, Y - o + 0.04, X + sx * o + 0.04, Y + o - 0.04, z0 + zr - 0.02, z0 + zr + 0.06)
    for k in range(5):                                                 # the posts: the corners once, on the front and back
        t = -o + 2 * o * k / 4
        spots = [(X + t, Y - o), (X + t, Y + o)] + ([(X - o, Y + t), (X + o, Y + t)] if 0 < k < 4 else [])
        for px, py in spots:
            K.box('timber', px - 0.05, py - 0.05, px + 0.05, py + 0.05, z0, z0 + 0.84)


def square_ring(bm, half, z, n, lift=0.0, flare=0.0):
    """A square ring of 4n points round the pagoda's axis, its corners lifted and pushed out."""
    ring = []
    for side in range(4):
        for i in range(n):
            t = -1.0 + 2.0 * i / n
            u, v = ((t, -1.0), (1.0, t), (-t, 1.0), (-1.0, -t))[side]
            c = abs(t) ** 4
            h = half + flare * c
            ring.append(bm.verts.new(PL.p(X + u * h, Y + v * h, z + lift * c)))
    return ring


def roof(name, c, eave, half, rise, top):
    """A roof: its soffit from the brackets, the thick eave curving up to its corners, the slopes sagging
    up to the storey above (or to the top), the hip ridges and a bell at each corner."""
    lift, flare, n = 0.65, 0.4, 16
    rings = [(c + 0.9, eave + 0.95 - 0.7, 0.0, 0.0), (half, eave, lift, flare), (half + 0.04, eave + 0.42, lift, flare),
             (half - 0.7, eave + 0.42 + rise * 0.13, lift * 0.5, flare * 0.45), (half - 1.5, eave + 0.42 + rise * 0.36, lift * 0.2, flare * 0.15),
             (top + 0.4, eave + 0.42 + rise * 0.8, 0.0, 0.0), (top, eave + 0.42 + rise, 0.0, 0.0)]
    bm = bmesh.new()
    rs = [square_ring(bm, h, z, n, lf, fl) for h, z, lf, fl in rings]
    for a, b in zip(rs, rs[1:]):
        for k in range(4 * n):
            bm.faces.new((a[k], a[(k + 1) % (4 * n)], b[(k + 1) % (4 * n)], b[k]))
    bm.faces.new(list(reversed(rs[0])))
    bm.faces.new(rs[-1])
    hips = [[rs[j][k * n].co.copy() for j in range(2, len(rs))] for k in range(4)]
    finish(name, bm, M['nfCopper'])
    for k, pts in enumerate(hips):
        tube(f'{name}Hip{k}', M['nfCopperDark'], [p + Vector((0.0, 0.0, 0.12 * S)) for p in pts], 0.13 * S).data.use_fill_caps = True
        corner = pts[0]
        round_blob('bronze', (corner.x / S) + PL.ox, (corner.y / S) + PL.oy, (corner.z - G) / S - 0.55, 0.16, 1.3)
    return eave + 0.42 + rise


C1, C2, C3 = 3.0, 2.35, 1.95
walls(C1, Z0, 3.6)
brackets(C1, Z0 + 3.6)
Z2 = roof('roof1', C1, Z0 + 3.6 + 0.7, 5.0, 1.7, C2 + 0.3) - 0.05
balcony(C2, Z2)
walls(C2, Z2, 2.4)
brackets(C2, Z2 + 2.4)
Z3 = roof('roof2', C2, Z2 + 2.4 + 0.7, 4.4, 1.5, C3 + 0.3) - 0.05
balcony(C3, Z3)
walls(C3, Z3, 2.2)
brackets(C3, Z3 + 2.2)
ZA = roof('roof3', C3, Z3 + 2.2 + 0.7, 3.9, 2.6, 0.45)

K.box('copperDark', X - 0.5, Y - 0.5, X + 0.5, Y + 0.5, ZA - 0.2, ZA + 0.5)  # the spire: its box, bowl, lotus, nine rings, flame and jewel
lathe('spireBowl', M['nfBronze'], [(r * S, z * S) for r, z in ((0.45, 0.0), (0.55, 0.12), (0.5, 0.35), (0.3, 0.5), (0.24, 0.55))], PL.p(X, Y, ZA + 0.5), segs=24, smooth=True)
lathe('spireLotus', M['nfBronze'], [(r * S, z * S) for r, z in ((0.2, 0.0), (0.42, 0.2), (0.38, 0.32), (0.12, 0.34))], PL.p(X, Y, ZA + 1.05), segs=24)
cylinder('spirePole', M['nfBronze'], 0.08 * S, 5.0 * S, PL.p(X, Y, ZA + 1.3), segs=12)
for k in range(9):
    r = 0.42 - 0.012 * k
    lathe(f'spireRing{k}', M['nfBronze'], [(0.0, 0.0), (r * S, 0.03 * S), (r * S, 0.12 * S), (0.0, 0.15 * S)], PL.p(X, Y, ZA + 1.45 + 0.4 * k), segs=24, smooth=True)
for a in (0.0, math.pi / 2):
    K.turned_box('bronzeBox', X, Y, 0.9, 0.06, ZA + 5.1, ZA + 5.9, a)
round_blob('bronze', X, Y, ZA + 6.15, 0.2, 1.0)
round_blob('bronze', X, Y, ZA + 6.5, 0.17, 1.35)

# ------------------------------------------------------------------ shrubs, people
shrubs = 0
for _ in range(800):
    if shrubs >= 16:
        break
    x, y = PL.ox + rng.uniform(-PL.reach, PL.reach), PL.oy + rng.uniform(-PL.reach, PL.reach)
    if PL.r(x, y) > PL.reach - 1.5 or path_distance(x, y) < 1.6 or depth(x, y) > -1.0 or math.hypot(x - PX, y - PY) < PR + 1.0:
        continue
    if TX0 - 1.0 < x < TX1 + 1.0 and TY0 - 3.0 < y < TY1 + 1.0:
        continue
    shrubs += 1
    round_blob('shrub', x, y, g(x, y) + 0.25, rng.uniform(0.5, 0.9), 0.7)

K.people([(x, y, g(x, y)) for x, y in ((-8.0, -14.5), (-7.2, -12.6), (2.2, -3.4), (6.6, 2.4), (5.4, 3.2), (7.6, -9.0))] +
         [(-11.5, -6.5, TZ + 0.03), (-4.5, -7.8, TZ + 0.03), (-4.0, 1.0, TZ + 0.03)],
         PL.people_scale(1.0), seed=1612)
K.build({'granite': M['nfGranite'], 'gravel': M['nfGravel'], 'plaster': M['nfPlaster'], 'timber': M['nfTimber'], 'door': M['nfDoor'], 'grille': M['nfGrille'],
         'slat': M['nfSlat'], 'copperDark': M['nfCopperDark'], 'bronzeBox': M['nfBronze']})
ROUND_MATS = {'foam': M['nfFoam'], 'scrub': M['nfScrub'], 'canopy': M['nfCanopy'], 'cedar': M['nfCedar'], 'shrub': M['nfShrub'], 'bronze': M['nfBronze']}
for role, blobs in ROUND.items():
    blob_cloud(f'nf{role}Round', ROUND_MATS[role], blobs, subdivisions=3)
render('nachi')
