# The Baths on Virgin Gorda, in the high-quality look (hq.py, parts.py), laid out in metres: the huge
# rounded granite boulders piled on the white beach, some resting on others, the turquoise pools and
# the channel of sea water running between them, the trail's wooden ladders, plank bridge and rope
# handrails, palms and sea grape behind, swimmers in the pools and the shallows, and a sailboat at
# anchor. The sea is the base's own ground, flat, its colour deepening away from the shore.
# Run: blender -b --factory-startup -P the-baths.py -- the-baths-1024.png 1024 the-baths.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
rng = random.Random(1835)
PL = Plan(0.075, origin=(0.0, 1.0))
S = PL.S

def granite(name, base, mottle, streak, lichen):
    """Weathered granite: warm grey-beige mottled darker, water streaks running down it and dark lichen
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


M['tbGranite'] = cavity(granite('tbGranite', '#b8a68c', '#97866e', '#8a7c6a', '#7a766a'), 0.06, 0.8)
M['tbGraniteB'] = cavity(granite('tbGraniteB', '#ae9c83', '#8f7f68', '#85776a', '#767266'), 0.06, 0.8)
M['tbWood'] = material('tbWood', '#8a6a48', 0.8, vary='#7c5e3f', vary_scale=16)
M['tbRope'] = material('tbRope', '#cdb68c', 0.9)
M['palm'] = material('tbPalm', '#4f8f3c', 0.8, vary='#5a9a45', vary_scale=8)
M['trunk'] = material('tbPalmTrunk', '#8a7458', 0.9, vary='#7c6850', vary_scale=10, bump=0.4, bump_scale=150)
M['tbNut'] = material('tbNut', '#7a6a3a', 0.7)
M['tbGrape'] = material('tbGrape', '#4f8a3a', 0.8, vary='#5c9744', vary_scale=8, bump=0.3, bump_scale=120)
M['tbHull'] = material('tbHull', '#f3f2ed', 0.35, coat=0.5)
M['tbSail'] = material('tbSail', '#ecebe4', 0.6)
M['tbBoatTrim'] = material('tbBoatTrim', '#2f5f7a', 0.5)

SAND, WET, FOAM, POOL, SHALLOW, MID, DEEP, DEEPER = range(8)
NAMES = ['tbSand', 'tbWet', 'tbFoam', 'tbPool', 'tbShallow', 'tbMid', 'tbDeep', 'tbDeeper']
M['tbSand'] = material('tbSand', '#f1e9d8', 0.95, vary='#e8dfcc', vary_scale=6, bump=0.25, bump_scale=500)
M['tbWet'] = material('tbWet', '#d8ccb2', 0.6, vary='#cfc2a6', vary_scale=6, bump=0.2, bump_scale=500)
M['tbFoam'] = material('tbFoam', '#f4f8f6', 0.5)
for name, base, vary in (('tbPool', '#7fdccf', '#8ae2d6'), ('tbShallow', '#72d6ca', '#7edccf'), ('tbMid', '#47bfc2', '#52c6c8'), ('tbDeep', '#2fa4b8', '#38acbe'),
                         ('tbDeeper', '#2588a4', '#2c90ab')):
    M[name] = material(name, base, 0.08, vary=vary, vary_scale=5, bump=0.05, bump_scale=40, coat=0.6)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the ground: the beach, the sea, the pools and the channel among the boulders
SEA = -0.45


def shore(x):
    return -5.5 + 1.8 * math.sin(0.25 * x + 0.6) + 0.8 * math.sin(0.7 * x)


POOLS = [((2.0, 0.8), (2.0, 0.8), 3.0), ((2.0, 0.8), (1.2, -5.0), 1.4), ((2.0, 0.8), (1.6, 5.4), 1.3), ((-5.4, 3.2), (-5.4, 3.2), 1.9), ((11.5, -2.6), (11.5, -2.6), 1.5)]


def pool_distance(x, y):
    """How far inside a pool or the channel (as a fraction of its radius, 0 at its middle line)."""
    best = 9.0
    for (ax, ay), (bx, by), r in POOLS:
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / L2)) if L2 > 0.0 else 0.0
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy) / r)
    return best


def g(x, y):
    e = y - shore(x)
    if e < 0.0:
        h = SEA
    else:
        h = SEA + (0.45 - SEA) * smooth(e / 1.6) + 0.25 * smooth((e - 3.0) / 8.0)
    q = pool_distance(x, y)
    if q < 1.0:
        h = min(h, SEA + (0.5 - SEA) * smooth((q - 0.7) / 0.3))
    return h


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    zm = z / S
    if zm > SEA + 0.02:
        return WET if zm < SEA + 0.3 else SAND
    out = shore(mx) - my
    if out < 0.0:
        return POOL
    if out < 0.35:
        return FOAM
    return SHALLOW if out < 2.2 else MID if out < 5.0 else DEEP if out < 9.0 else DEEPER


ground_tile(lambda x, y: g(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=320, segs=940)
K = Kit(PL)

# ------------------------------------------------------------------ the boulders
STONES, STONES_B = bmesh.new(), bmesh.new()


def boulder(x, y, z, rx, ry, rz, a, tilt=0.0, cuts=2):
    """A weathered granite boulder: a lump swollen by noise, split flat on a side or two, a crack round
    it and tafoni pitted into its lower flanks; its middle at height z, turned by a and leaning by tilt."""
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=4, radius=1.0)
    off = Vector((rng.uniform(0, 50), rng.uniform(0, 50), rng.uniform(0, 50)))
    planes = [(Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.4, 0.6))).normalized(), rng.uniform(0.55, 0.8)) for _ in range(cuts)]
    crack, at = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.5, 0.5))).normalized(), rng.uniform(-0.3, 0.3)
    for v in tmp.verts:
        n = v.co.normalized()
        p = n * (1.0 + 0.24 * noise.noise(n * 0.9 + off) + 0.08 * noise.noise(n * 2.4 + off) + 0.025 * noise.noise(n * 6.0 + off))
        for pn, d in planes:                                           # the split faces
            if p.dot(pn) > d:
                p -= pn * (p.dot(pn) - d)
        gap = abs(p.dot(crack) - at)
        if gap < 0.06:                                                 # the crack
            p *= 1.0 - (0.06 - gap) * 1.6
        if n.z < 0.3:                                                  # tafoni on the lower flanks
            pit = noise.voronoi(n * 3.5 + off)[0][0]
            if pit < 0.22:
                p *= 1.0 - (0.22 - pit) * 0.35 * (0.3 - n.z)
        v.co = p
    m = (Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X')
         @ Matrix.Diagonal((rx * S, ry * S, rz * S, 1.0)))
    bmesh.ops.transform(tmp, matrix=m, verts=tmp.verts)
    me = bpy.data.meshes.new('boulderTmp')
    tmp.to_mesh(me)
    tmp.free()
    (STONES if rng.random() < 0.5 else STONES_B).from_mesh(me)
    bpy.data.meshes.remove(me)


BOULDERS = [  # x, y, rx, ry, rz, how far its middle sits over the sand (a share of rz), its lean
    (-3.0, 9.4, 8.0, 5.0, 5.4, 0.55, 0.0), (-11.5, 7.0, 6.5, 4.0, 4.2, 0.5, 0.1), (7.2, 9.0, 6.8, 4.4, 4.8, 0.55, -0.1),
    (2.8, 5.6, 4.5, 1.8, 3.6, 0.6, 0.45), (-7.2, 3.8, 3.8, 1.6, 3.0, 0.6, -0.4),
    (13.0, 4.0, 4.4, 3.4, 3.6, 0.5, 0.1), (-15.0, 1.5, 3.4, 2.8, 3.0, 0.45, 0.0), (-9.6, -0.6, 4.4, 3.2, 3.2, 0.5, 0.15), (-2.6, 3.2, 3.0, 2.4, 2.6, 0.5, -0.1),
    (9.0, 1.6, 4.0, 3.0, 3.2, 0.5, 0.0), (14.8, -2.0, 2.6, 2.2, 2.0, 0.45, 0.2),
    (-4.6, -5.4, 2.8, 2.2, 2.0, 0.3, 0.1), (4.6, -6.8, 2.2, 1.7, 1.6, 0.25, -0.2), (-12.5, -5.6, 2.0, 1.7, 1.5, 0.35, 0.0), (10.4, -7.4, 1.5, 1.3, 1.2, 0.25, 0.3),
    (-1.0, -8.4, 1.1, 1.0, 0.9, 0.2, 0.0), (7.4, -4.4, 1.0, 0.9, 0.8, 0.3, 0.0), (-6.8, -7.8, 0.9, 0.8, 0.7, 0.2, 0.0),
    (-1.0, 15.5, 4.0, 3.0, 3.4, 0.5, 0.0), (-9.0, 13.5, 3.2, 2.6, 2.8, 0.5, 0.1), (11.0, 12.5, 3.0, 2.6, 2.6, 0.5, -0.1)]
for x, y, rx, ry, rz, up, tilt in BOULDERS:
    boulder(x, y, g(x, y) + rz * up, rx, ry, rz, rng.uniform(0, math.pi), tilt, cuts=rng.choice((2, 3, 3)))
for x, y, z, rx, ry, rz in ((-6.6, 7.6, 7.4, 3.6, 2.8, 2.8), (1.6, 9.8, 9.6, 3.4, 2.6, 2.7), (10.4, 6.4, 6.8, 2.9, 2.4, 2.4), (-12.6, 5.6, 6.0, 2.4, 2.0, 1.9)):
    boulder(x, y, z, rx, ry, rz, rng.uniform(0, math.pi), rng.uniform(-0.25, 0.25))   # the ones resting on others
finish('boulders', STONES, M['tbGranite'], smooth_all=True)
finish('bouldersB', STONES_B, M['tbGraniteB'], smooth_all=True)

# ------------------------------------------------------------------ the trail: ladders, the plank bridge over the channel, rope handrails
WOOD, ROPES = bmesh.new(), []


def beam(p0, p1, t):
    a, b = Vector(PL.p(*p0)), Vector(PL.p(*p1))
    d = b - a
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(WOOD, size=1.0, matrix=Matrix.Translation((a + b) / 2) @ rot @ Matrix.Diagonal((t * S, t * S, d.length, 1.0)))


def ladder(foot, top, width=0.6):
    """A wooden ladder leaning from foot to top: its two rails and rungs every 0.3 m."""
    fx, fy, fz = foot
    tx, ty, tz = top
    dx, dy = ty - fy, -(tx - fx)
    L = math.hypot(dx, dy)
    ox, oy = dx / L * width / 2, dy / L * width / 2
    for s in (-1, 1):
        beam((fx + s * ox, fy + s * oy, fz), (tx + s * ox, ty + s * oy, tz), 0.09)
    n = int(math.dist(foot, top) / 0.3)
    for k in range(1, n):
        t = k / n
        cx, cy, cz = fx + (tx - fx) * t, fy + (ty - fy) * t, fz + (tz - fz) * t
        beam((cx - ox, cy - oy, cz), (cx + ox, cy + oy, cz), 0.05)


bpy.context.view_layer.update()
DG = bpy.context.evaluated_depsgraph_get()
for fx, fy, tx, ty in ((8.2, -1.9, 9.0, 1.6), (-9.2, -4.3, -9.6, -0.6), (-2.2, 0.2, -2.6, 3.2)):  # each leans from its foot onto a boulder's front
    fz = max(g(fx, fy), SEA)
    d = Vector((tx - fx, ty - fy, 0.0)).normalized()
    ray = (d * math.cos(math.radians(62.0)) + Vector((0.0, 0.0, math.sin(math.radians(62.0))))).normalized()
    hit, loc = bpy.context.scene.ray_cast(DG, PL.p(fx, fy, fz + 0.3), ray)[:2]
    if hit:
        ladder((fx, fy, fz), ((loc.x / S) + PL.ox, (loc.y / S) + PL.oy, (loc.z - G) / S))
DECK = 0.52
for k in range(14):                                                    # the plank bridge across the channel
    x = -0.8 + 0.33 * k
    K.box('wood', x, -3.1, x + 0.27, -1.9, DECK - 0.1, DECK)
for y in (-3.0, -2.0):
    K.box('wood', -0.9, y - 0.1, 3.9, y + 0.1, DECK - 0.3, DECK - 0.1)
POSTS = [(-0.8, -3.25), (1.5, -3.25), (3.8, -3.25), (-0.8, -1.75), (1.5, -1.75), (3.8, -1.75)]
for x, y in POSTS:
    cylinder(f'post{x:+.0f}{y:+.0f}', M['tbWood'], 0.07 * S, 1.2 * S, PL.p(x, y, max(g(x, y), DECK) - 0.3), segs=8)
for run in ((0, 1, 2), (3, 4, 5)):
    pts = []
    for a, b in zip(run, run[1:]):
        (ax, ay), (bx, by) = POSTS[a], POSTS[b]
        za, zb = max(g(ax, ay), DECK) + 0.88, max(g(bx, by), DECK) + 0.88
        for k in range(6):
            t = k / 6
            pts.append(PL.p(ax + (bx - ax) * t, ay + (by - ay) * t, za + (zb - za) * t - 0.18 * math.sin(math.pi * t)))
    (bx, by) = POSTS[run[-1]]
    pts.append(PL.p(bx, by, max(g(bx, by), DECK) + 0.88))
    tube(f'rope{run[0]}', M['tbRope'], pts, 0.03 * S).data.use_fill_caps = True
finish('trailWood', WOOD, M['tbWood'])

# ------------------------------------------------------------------ palms, sea grape, the sailboat, people
ROUND = {}


def round_blob(role, x, y, z, r, squat=1.0):
    ROUND.setdefault(role, []).append((PL.p(x, y, z), r * S, squat))


FRONDS = bmesh.new()


def palm(x, y, h, lean):
    """A coconut palm: a curving trunk, a crown of arching fronds, smooth and folded down their midribs,
    and its nuts."""
    z0 = g(x, y)
    lx, ly = math.cos(lean) * 0.18 * h, math.sin(lean) * 0.18 * h
    top = (x + lx, y + ly, z0 + h)
    tube(f'palmTrunk{x:+.0f}{y:+.0f}', M['trunk'], [PL.p(x, y, z0 - 0.2), PL.p(x + lx * 0.3, y + ly * 0.3, z0 + h * 0.5), PL.p(*top)], 0.22 * S).data.use_fill_caps = True
    for j in range(11):
        a = 2 * math.pi * j / 11 + rng.uniform(-0.15, 0.15)
        L, droop = rng.uniform(2.6, 3.2), rng.uniform(1.0, 1.6)
        ca, sa = math.cos(a), math.sin(a)
        rows = []
        for k in range(7):
            t = k / 6
            w = 0.38 * math.sin(math.pi * min(1.0, t * 1.15)) + 0.04
            cx, cy = top[0] + ca * L * t, top[1] + sa * L * t
            cz = top[2] + 0.5 * t - droop * t * t
            rows.append([FRONDS.verts.new(PL.p(cx - sa * w * s, cy + ca * w * s, cz - 0.12 * abs(s) * w)) for s in (-1.0, 0.0, 1.0)])
        for r0, r1 in zip(rows, rows[1:]):
            for i in range(2):
                FRONDS.faces.new((r0[i], r0[i + 1], r1[i + 1], r1[i]))
    for j in range(4):
        a = 2 * math.pi * j / 4 + 0.4
        round_blob('nut', top[0] + 0.25 * math.cos(a), top[1] + 0.25 * math.sin(a), top[2] - 0.3, 0.17)


for x, y, h, lean in ((-11.5, 12.0, 8.5, -0.8), (9.6, 13.0, 9.0, -2.0), (14.0, 6.6, 7.6, 2.6), (-15.0, 5.6, 7.2, 0.2), (3.6, 14.6, 8.0, -1.6),
                      (-7.0, -3.4, 7.0, -1.9), (12.6, -4.6, 7.4, -1.2)):   # the last two in front of the boulders
    palm(x, y, h, lean)
finish('palmFronds', FRONDS, M['palm'], smooth_all=True)
placed = 0
for _ in range(1500):                                                  # sea grape at the back of the beach
    if placed >= 26:
        break
    x, y = rng.uniform(-18.0, 18.0), rng.uniform(5.0, 20.0)
    if PL.r(x, y) > PL.reach - 1.6 or any(math.hypot((x - bx) / rx, (y - by) / ry) < 1.05 for bx, by, rx, ry, _, _, _ in BOULDERS):
        continue
    placed += 1
    r = rng.uniform(0.8, 1.4)
    round_blob('grape', x, y, g(x, y) + r * 0.45, r, 0.75)
for x, y, r in ((-11.2, -2.8, 1.2), (-13.6, -3.6, 1.0), (-6.0, -1.6, 0.9), (11.2, -3.4, 1.1), (13.6, -5.4, 0.9), (6.6, -2.8, 0.8), (-8.4, -4.6, 0.8)):
    for k in range(3):                                                 # sea grape between the boulders and the beach
        a = 2 * math.pi * k / 3 + rng.uniform(0.0, 0.8)
        round_blob('grape', x + 0.45 * r * math.cos(a), y + 0.45 * r * math.sin(a), g(x, y) + r * 0.5, r * 0.75, 0.75)

BX, BY, BA = 5.0, -13.5, math.radians(20.0)                             # the sailboat at anchor
ca, sa = math.cos(BA), math.sin(BA)


def at_boat(u, v, z):
    return PL.p(BX + ca * u - sa * v, BY + sa * u + ca * v, SEA + z)


STATIONS = [(-3.4, 0.95, 0.75, -0.1), (-2.5, 1.1, 0.72, -0.3), (-1.2, 1.2, 0.7, -0.4), (0.0, 1.2, 0.72, -0.4), (1.2, 1.1, 0.78, -0.35),
            (2.3, 0.85, 0.88, -0.25), (3.1, 0.5, 0.98, -0.1), (3.7, 0.04, 1.1, 0.4)]  # along the hull: half-beam, sheer, bottom
HULL = bmesh.new()
secs = []
for u, b, zs, zb in STATIONS:
    secs.append([HULL.verts.new(at_boat(u, v, z)) for v, z in ((-b, zs), (-b * 0.95, (zs + zb) / 2 + 0.1), (-b * 0.6, zb), (0.0, zb - 0.12),
                                                                 (b * 0.6, zb), (b * 0.95, (zs + zb) / 2 + 0.1), (b, zs))])
for a, b in zip(secs, secs[1:]):
    for k in range(6):
        HULL.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    HULL.faces.new((a[0], b[0], b[6], a[6]))                           # the deck
HULL.faces.new(secs[0])                                                # the transom
finish('hull', HULL, M['tbHull'], smooth_all=True)
for side in (-1, 1):                                                   # the stripe along the sheer
    tube(f'stripe{side:+d}', M['tbBoatTrim'], [at_boat(u, side * (b + 0.03), zs - 0.14) for u, b, zs, zb in STATIONS[:-1]], 0.05 * S).data.use_fill_caps = True
K.turned_box('hull', BX - ca * 0.9, BY - sa * 0.9, 2.2, 1.4, SEA + 0.7, SEA + 1.25, BA)
K.turned_box('boatTrim', BX - ca * 0.9, BY - sa * 0.9, 2.26, 1.46, SEA + 1.05, SEA + 1.17, BA)
K.turned_box('hull', BX - ca * 0.95, BY - sa * 0.95, 1.8, 1.1, SEA + 1.25, SEA + 1.42, BA)
MU = 0.4
cylinder('mast', M['tbHull'], 0.07 * S, 9.6 * S, at_boat(MU, 0.0, 0.7), segs=10)
for name, pts, r in (('boom', [(MU, 0.0, 1.55), (-3.1, 0.0, 1.45)], 0.05), ('furledSail', [(MU - 0.15, 0.0, 1.72), (-2.9, 0.0, 1.62)], 0.17),
                     ('bowsprit', [(3.6, 0.0, 1.1), (4.6, 0.0, 1.2)], 0.05), ('forestay', [(MU, 0.0, 10.25), (4.6, 0.0, 1.2)], 0.02),
                     ('backstay', [(MU, 0.0, 10.25), (-3.35, 0.0, 0.8)], 0.02)):
    tube(name, M['tbSail'] if name == 'furledSail' else M['tbBoatTrim'], [at_boat(*q) for q in pts], r * S).data.use_fill_caps = True

K.people([(x, y, g(x, y)) for x, y in ((-6.5, -2.8), (-2.0, -3.4), (5.8, -3.6), (-13.5, -1.6), (12.6, 0.4), (4.4, -1.4))] +
         [(1.6, 1.4, SEA - 0.9), (2.8, 0.2, SEA - 0.9), (-5.0, 3.4, SEA - 0.9), (-1.6, -8.6, SEA - 0.9), (8.0, -9.0, SEA - 0.9)],
         PL.people_scale(1.0), seed=1835)
K.build({'wood': M['tbWood'], 'hull': M['tbHull'], 'boatTrim': M['tbBoatTrim']})
ROUND_MATS = {'nut': M['tbNut'], 'grape': M['tbGrape']}
for role, blobs in ROUND.items():
    blob_cloud(f'tb{role}Round', ROUND_MATS[role], blobs, subdivisions=3)
render('the-baths')
