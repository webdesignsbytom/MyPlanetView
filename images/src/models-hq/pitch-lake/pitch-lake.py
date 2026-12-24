# Pitch Lake in the high-quality look (hq.py, parts.py), laid out in metres, after the toon: some sixty
# metres of Trinidad's lake of natural asphalt at La Brea. Its surface swells in soft rounded humps of
# pitch like elephant skin, charcoal to black with a tarry sheen, a dull dusty bloom only on the highest
# tops, wrinkled into folds along the creases between them; rainwater lies greenish-brown in a network
# of channels along the creases (some run dry, glossy black), fresh pitch oozes up black and glistening
# in places, and there are a few larger pools with reeds. A worker digs fresh pitch from a pit into a
# planked handcart on spoked wheels, its load and the cut blocks beside it dulled grey, and a guide
# leads a walking group across the humps. Along the back the edge: grass, scrub and coconut palms, the
# visitor centre's hut with its veranda and the path down from it.
# Run: blender -b --factory-startup -P pitch-lake.py -- pitch-lake-1024.png 1024 pitch-lake.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
PL = Plan(0.05, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1595)


def pitch_skin():
    """The lake's pitch, coloured by height: black and glistening down at the creases, charcoal on the
    humps' flanks, a dull dusty grey bloom only on their highest tops; a soft tarry sheen throughout."""
    mat = material('plPitch', '#2a2826', 0.5, bump=0.3, bump_scale=1.0 / (0.35 * S), coat=0.2)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], sep.inputs['Vector'])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0 / (3.0 * S)
    wobble = n.new('ShaderNodeMath')
    wobble.operation = 'MULTIPLY_ADD'
    l.new(tex.outputs['Fac'], wobble.inputs[0])
    wobble.inputs[1].default_value = 0.5 * S
    l.new(sep.outputs['Z'], wobble.inputs[2])
    up = n.new('ShaderNodeMapRange')                              # 0 at the water, 1 high on the humps
    up.inputs['From Min'].default_value = G + 0.3 * S
    up.inputs['From Max'].default_value = G + 1.35 * S
    l.new(wobble.outputs['Value'], up.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.0, lin('#141312')
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 1.0, lin('#4b4844')
    for pos, hexc in ((0.15, '#1d1c1a'), (0.5, '#292725'), (0.82, '#34322f')):
        e = ramp.color_ramp.elements.new(pos)
        e.color = lin(hexc)
    l.new(up.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    rough = n.new('ShaderNodeMapRange')
    rough.inputs['To Min'].default_value = 0.2
    rough.inputs['To Max'].default_value = 0.65
    l.new(up.outputs['Result'], rough.inputs['Value'])
    l.new(rough.outputs['Result'], bsdf.inputs['Roughness'])
    return mat


M['plPitch'] = pitch_skin()
M['plWet'] = material('plWet', '#1c1b1a', 0.15, bump=0.2, bump_scale=1.0 / (0.4 * S), coat=0.7)
M['plClay'] = material('plClay', '#4a4234', 0.9)
M['plLump'] = material('plLump', '#5e5a54', 0.95, vary='#4f4c47', vary_scale=1.0 / (0.3 * S), bump=0.6, bump_scale=1.0 / (0.08 * S))
M['plWater'] = material('plWater', '#5d5a3a', 0.04, vary='#525836', vary_scale=1.0 / (6.0 * S), coat=0.4)
M['plGrass'] = material('plGrass', '#6d8a45', 0.9, vary='#7c9650', vary_scale=1.0 / (3.0 * S), bump=0.3, bump_scale=1.0 / (0.4 * S))
M['plSoil'] = material('plSoil', '#8c7a5c', 0.95, vary='#7f6e53', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.3 * S))
M['plShrub'] = material('plShrub', '#4e6a36', 0.9, vary='#5d7a3f', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.6 * S))
M['plTree'] = material('plTree', '#3f5d30', 0.9, vary='#52703a', vary_scale=1.0 / (3.0 * S), bump=0.4, bump_scale=1.0 / (0.8 * S))
M['plTrunk'] = material('plTrunk', '#857767', 0.9, vary='#6f6354', vary_scale=1.0 / (0.6 * S), bump=0.5, bump_scale=1.0 / (0.15 * S))
M['plFrond'] = material('plFrond', '#5d7f35', 0.7, vary='#6c8c3e', vary_scale=1.0 / (2.0 * S))
M['plFrondDry'] = material('plFrondDry', '#a08a5a', 0.8)
M['plNut'] = material('plNut', '#7a6a3a', 0.6)
M['plReed'] = material('plReed', '#8d8f4e', 0.8, vary='#757a40', vary_scale=1.0 / (1.0 * S))
M['plWall'] = material('plWall', '#dcd2bb', 0.8, vary='#cfc5ad', vary_scale=1.0 / (2.0 * S))
M['plTimber'] = material('plTimber', '#6b5440', 0.8, vary='#5c4836', vary_scale=1.0 / (0.5 * S))
M['plRoof'] = banded(material('plRoof', '#5f7b66', 0.55, metallic=0.4), 'X', 1.0 / (0.15 * S), 0.12)
M['plIron'] = material('plIron', '#4b4e51', 0.5, metallic=0.6)
M['plGlass'] = material('plGlass', '#33403f', 0.15, coat=0.5)
M['plSign'] = material('plSign', '#e9e2cf', 0.7)


# ------------------------------------------------------------------ the lake: humps of pitch, the channels between them, pools
def edge_y(X):
    """Where the lake meets the land along the back."""
    return 15.0 + 3.0 * math.sin(X / 8.0 + 0.5) + 1.5 * math.sin(X / 3.3 + 1.0)


def land(X, Y):
    """How far onto the land (negative out on the lake)."""
    return Y - edge_y(X) + 0.8 * noise.noise((X / 3.0, Y / 3.0, 1.0))


CELL = 6.5
HUMPS = {}                                                        # the humps, hashed by 6.5 m squares: middle, how high it swells
for i in range(-8, 8):
    for j in range(-8, 8):
        HUMPS[(i, j)] = (CELL * (i + rng.uniform(0.05, 0.95)), CELL * (j + rng.uniform(0.05, 0.95)), rng.uniform(0.5, 1.4))


def hump(X, Y):
    """The nearest hump, how far (X, Y) lies from the crease with the next, and from the hump's middle."""
    X, Y = X + 1.8 * noise.noise((X / 5.0, Y / 5.0, 21.0)), Y + 1.8 * noise.noise((X / 5.0, Y / 5.0, 22.0))   # bent, so the creases wander
    ci, cj = math.floor(X / CELL), math.floor(Y / CELL)
    d1, d2, near = 1e9, 1e9, None
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            Q = HUMPS.get((ci + di, cj + dj))
            if Q:
                d = math.hypot(X - Q[0], Y - Q[1])
                if d < d1:
                    d1, d2, near = d, d1, Q
                elif d < d2:
                    d2 = d
    return near, (d2 - d1) / 2.0, d1


POOLS = ((-4.0, -13.0, 4.6), (9.0, -7.0, 3.4), (-15.0, 5.0, 3.8), (2.0, 8.5, 2.8), (-19.0, -9.0, 2.6), (17.0, -1.0, 3.0))   # the larger pools: where, how wide
PIT = (-11.0, -3.0)                                               # where the worker digs
HUT = (4.5, 17.8, 15.5, 24.8)                                     # the hut's yard


def pool(X, Y):
    """How much (X, Y) lies in one of the larger pools, 0 to 1."""
    deep = 0.0
    for px, py, r in POOLS:
        d = math.hypot(X - px, Y - py) * (1.0 + 0.18 * noise.noise((X / 1.8, Y / 1.8, px)))
        deep = max(deep, sst(r, r - 1.2, d))
    return deep


def pit(X, Y):
    return sst(1.4, 0.9, math.hypot((X - PIT[0]) / 1.3, Y - PIT[1]))


def pitch(X, Y):
    """The lake's surface: each hump a broad rounded swelling, folded into wrinkles along its creases,
    the creases sunk here and there into channels that hold the rain."""
    (_, _, h), edge, d1 = hump(X, Y)
    wet = sst(-0.15, 0.1, noise.noise((X / 9.0, Y / 9.0, 5.0)))     # where the creases run full
    dome = h * sst(0.0, 0.7, edge / (edge + d1 + 0.01))
    folds = 0.06 * math.sin(2 * math.pi * (edge + 0.3 * noise.noise((X / 2.0, Y / 2.0, 3.0))) / 0.8) * sst(0.6, 1.0, edge) * sst(2.8, 1.4, edge)
    crease = -(0.05 + 0.45 * wet) * sst(0.75, 0.15, edge)
    return (0.2 + dome + folds + crease + 0.08 * noise.noise((X / 6.0, Y / 6.0, 2.0)) + 0.02 * noise.noise((X / 0.8, Y / 0.8, 4.0))
            - 0.75 * pool(X, Y) - 0.5 * pit(X, Y))


def path(X, Y):
    """How far from the path down from the hut onto the lake."""
    ax, ay, bx, by = 10.0, 19.0, 7.0, 13.0
    t = min(1.0, max(0.0, ((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
    return math.hypot(X - ax - t * (bx - ax), Y - ay - t * (by - ay))


def H(X, Y):
    e = land(X, Y)
    ground = 0.45 + 0.35 * sst(0.0, 8.0, e) + 0.12 * noise.noise((X / 4.0, Y / 4.0, 6.0))
    return pitch(X, Y) + (ground - pitch(X, Y)) * sst(-0.8, 0.9, e)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    Z = z / S
    if land(X, Y) > 0.3:
        if path(X, Y) < 1.1 or (HUT[0] < X < HUT[2] and HUT[1] < Y < HUT[3]):
            return 4
        return 3
    if Z < -0.05:
        return 2
    if pit(X, Y) > 0.3 or noise.noise((X / 2.2, Y / 2.2, 17.0)) > 0.5:   # fresh pitch glistening black where it oozes up
        return 1
    return 0


def side(z, x, y):
    X, Y = plan_of(x, y)
    if land(X, Y) > 0.3:
        if z < 0.0:
            return 2
        return 4
    if z < -0.035 + 0.01 * noise.noise((X / 3.0, Y / 3.0, 9.0)):    # the pitch lies on clay
        return 2
    return 1


ground = ground_tile(lambda x, y: H(*plan_of(x, y)) * S,
                     [M['plPitch'], M['plWet'], M['plClay'], M['plGrass'], M['plSoil']],
                     pick, rings=320, segs=1000, side=side, side_rows=24)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
K.clipped('water', [(PL.reach * math.cos(2 * math.pi * k / 160), PL.reach * math.sin(2 * math.pi * k / 160)) for k in range(160)], -1.0, 0.0)


def limb(bm, p0, p1, r0, r1, segs=8):
    """A tapered round stem from p0 to p1, in metres."""
    a, b = PL.p(*p0), PL.p(*p1)
    d = b - a
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r0 * S, radius2=r1 * S, depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ rot)


SHAPES = {}


def part(mat):
    return SHAPES.setdefault(mat, bmesh.new())


# ------------------------------------------------------------------ reeds round the pools
for px, py, r in POOLS:
    for _ in range(int(3 * r)):
        a = rng.uniform(0.0, 2 * math.pi)
        cx, cy = px + (r - 0.9) * math.cos(a), py + (r - 0.9) * math.sin(a)
        if PL.r(cx, cy) < PL.reach - 1.0:
            for _ in range(rng.randint(8, 14)):
                x, y = cx + rng.uniform(-0.5, 0.5), cy + rng.uniform(-0.5, 0.5)
                h = rng.uniform(0.9, 1.6)
                limb(part(M['plReed']), (x, y, -0.3), (x + rng.uniform(-0.25, 0.25), y + rng.uniform(-0.25, 0.25), h), 0.05, 0.01, 5)

# ------------------------------------------------------------------ the edge: grass, scrub and trees, coconut palms


def clear(X, Y, m):
    return path(X, Y) > 1.6 + m and not (HUT[0] - m < X < HUT[2] + m and HUT[1] - m < Y < HUT[3] + m)


bushes = []
while len(bushes) < 330:
    X, Y = rng.uniform(-30.0, 30.0), rng.uniform(5.0, 30.0)
    r = rng.uniform(0.7, 1.6)
    if PL.r(X, Y) < PL.reach - 1.3 * r - 0.2 and land(X, Y) > 1.0 + r and clear(X, Y, r) and noise.noise((X / 5.0, Y / 5.0, 12.0)) > -0.3:
        for _ in range(3):
            bx, by = X + rng.uniform(-0.5, 0.5) * r, Y + rng.uniform(-0.5, 0.5) * r
            bushes.append((PL.p(bx, by, H(bx, by) + 0.4 * r), r * rng.uniform(0.6, 1.0) * S, rng.uniform(0.6, 0.8)))
blob_cloud('scrub', M['plShrub'], bushes, subdivisions=3)

crowns = []
for X, Y, h in ((-23.0, 13.0, 5.5), (-12.0, 21.0, 6.5), (-4.0, 24.5, 6.0), (18.0, 19.0, 5.0), (0.5, 20.0, 5.0)):
    z = H(X, Y)
    limb(part(M['plTrunk']), (X, Y, z - 0.3), (X + 0.2, Y, z + 0.6 * h), 0.25, 0.18, 10)
    for _ in range(5):
        a, d = rng.uniform(0.0, 2 * math.pi), rng.uniform(0.6, 1.5)
        crowns.append((PL.p(X + d * math.cos(a), Y + d * math.sin(a), z + h * rng.uniform(0.7, 0.85)), rng.uniform(1.4, 2.0) * S, 0.7))
blob_cloud('trees', M['plTree'], crowns, subdivisions=3)


def frond(bm, base, a, L, lift, droop):
    """A coconut frond: its midrib arching out and down from the crown, leaflets along both sides
    hanging down in a V."""
    ca, sa = math.cos(a), math.sin(a)
    prev = None
    for i in range(13):
        t = i / 12
        p = base + Vector((ca * L * t, sa * L * t, L * (lift * t - droop * t * t)))
        w = 0.55 * math.sin(math.pi * min(1.0, t * 1.15)) + 0.05
        left = p + Vector((-sa * w, ca * w, -0.35 * w))
        right = p + Vector((sa * w, -ca * w, -0.35 * w))
        cur = [bm.verts.new(PL.p(*q)) for q in (left, p, right)]
        if prev:
            bm.faces.new((prev[0], prev[1], cur[1], cur[0]))
            bm.faces.new((prev[1], prev[2], cur[2], cur[1]))
        prev = cur


NUTS = []
FRONDS, DRY = bmesh.new(), bmesh.new()


def palm(name, x, y, h, lean, seed):
    """A coconut palm: its trunk curving as it rises, its crown of arching fronds, a couple of dry ones
    hanging, and its cluster of nuts."""
    pr = random.Random(seed)
    z = H(x, y)
    la = pr.uniform(0.0, 2 * math.pi)
    pts = []
    for t in (0.0, 0.25, 0.5, 0.75, 1.0):
        pts.append(Vector((x + math.cos(la) * lean * t * t, y + math.sin(la) * lean * t * t, z - 0.3 + h * t)))
    tube(name + 'Trunk', M['plTrunk'], [PL.p(*p) for p in pts], 0.2 * S)
    top = pts[4]
    for k in range(13):
        a = 2 * math.pi * k / 13 + pr.uniform(-0.15, 0.15)
        frond(FRONDS, top, a, pr.uniform(3.0, 3.6), pr.uniform(0.25, 0.75), pr.uniform(0.75, 1.0))
    for _ in range(2):
        frond(DRY, top - Vector((0, 0, 0.3)), pr.uniform(0, 2 * math.pi), 2.4, -0.6, 0.3)
    for k in range(5):
        a = 2 * math.pi * k / 5
        NUTS.append((PL.p(top.x + 0.25 * math.cos(a), top.y + 0.25 * math.sin(a), top.z - 0.35), 0.15 * S, 1.0))


PALMS = ((-17.0, 18.5, 8.5, 1.2), (-8.5, 18.0, 9.5, 1.6), (-1.0, 17.5, 8.0, 1.0), (3.0, 23.0, 10.0, 1.3), (17.5, 15.5, 8.5, 1.5),
         (-21.0, 12.0, 7.5, 1.4), (20.0, 10.5, 7.0, 1.1))
for k, (x, y, h, lean) in enumerate(PALMS):
    palm(f'plPalm{k}', x, y, h, lean, 30 + k)
finish('plFronds', FRONDS, M['plFrond'], smooth_sides=False)
finish('plDry', DRY, M['plFrondDry'], smooth_sides=False)
blob_cloud('plNuts', M['plNut'], NUTS, subdivisions=1)

# ------------------------------------------------------------------ the visitor centre's hut: a timber building on a low base, its veranda facing the lake
X0, Y0, X1, Y1 = 6.0, 19.5, 14.0, 24.0
FZ = max(H(X0, Y0), H(X1, Y0), H(X0, Y1), H(X1, Y1)) + 0.1
K.box('timber', X0 - 0.2, Y0 - 2.6, X1 + 0.2, Y1 + 0.2, FZ - 1.0, FZ + 0.3)          # its base and the veranda's deck
K.box('wall', X0, Y0, X1, Y1, FZ + 0.3, FZ + 3.2)
for k in range(4):                                                # windows along the front, a door between
    x = X0 + 1.2 + 1.9 * k
    K.opening('glass', x, Y0, FZ + 1.2, 1.2, 1.1, 0.0, -1.0, 'rect', 0.12)
K.opening('timber', 10.0, Y0, FZ + 0.3, 1.1, 2.2, 0.0, -1.0, 'rect', 0.15)
for k in range(5):                                                # the veranda's posts and rail
    x = X0 + 2.0 * k
    K.box('timber', x - 0.1, Y0 - 2.5, x + 0.1, Y0 - 2.3, FZ + 0.3, FZ + 2.9)
K.box('timber', X0, Y0 - 2.5, X1, Y0 - 2.4, FZ + 1.1, FZ + 1.2)
K.hip('roof', X0 - 0.5, Y0 - 3.0, X1 + 0.5, Y1 + 0.5, FZ + 2.9, 1.8)
K.box('sign', 8.6, Y0 - 3.4, 11.4, Y0 - 3.3, FZ + 0.8, FZ + 1.7)                     # its name board on two posts
for x in (8.8, 11.2):
    K.box('timber', x - 0.06, Y0 - 3.45, x + 0.06, Y0 - 3.3, FZ - 0.4, FZ + 0.8)

# ------------------------------------------------------------------ the worker's pit, the handcart, the cut blocks
CX, CY, CA = -13.0, -2.4, 0.3                                     # the handcart, facing the pit, drawn a little large as the people are
CS = 1.4
cz = H(CX, CY)


def cart(u, v, w):
    """A point of the cart: u ahead, v to its left, w up, in its own metres."""
    return CX + CS * (u * math.cos(CA) - v * math.sin(CA)), CY + CS * (u * math.sin(CA) + v * math.cos(CA)), cz + CS * w


def board(role, u0, u1, v0, v1, w0, w1):
    cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    x, y, _ = cart(cu, cv, 0.0)
    K.turned_box(role, x, y, CS * (u1 - u0), CS * (v1 - v0), cz + CS * w0, cz + CS * w1, CA)


board('timber', -0.8, 0.8, -0.5, 0.5, 0.55, 0.6)                 # its floor and four plank sides
for v in (-0.5, 0.45):
    board('timber', -0.8, 0.8, v, v + 0.05, 0.6, 0.95)
for u in (-0.8, 0.75):
    board('timber', u, u + 0.05, -0.45, 0.45, 0.6, 0.95)
for u in (-0.6, 0.0, 0.6):                                        # iron straps round it
    board('iron', u - 0.03, u + 0.03, -0.53, 0.53, 0.58, 0.97)
for sgn in (-1.0, 1.0):
    hub = cart(0.0, 0.66 * sgn, 0.42)
    rim = [cart(0.42 * math.cos(2 * math.pi * k / 18), 0.66 * sgn, 0.42 + 0.42 * math.sin(2 * math.pi * k / 18)) for k in range(18)]
    for k in range(18):                                           # its iron-tyred wheel, spoked
        limb(part(M['plIron']), rim[k], rim[(k + 1) % 18], 0.045 * CS, 0.045 * CS, 6)
    for k in range(0, 18, 3):
        limb(part(M['plTimber']), hub, rim[k], 0.025 * CS, 0.02 * CS, 5)
    limb(part(M['plIron']), cart(0.0, 0.6 * sgn, 0.42), cart(0.0, 0.74 * sgn, 0.42), 0.07 * CS, 0.07 * CS, 10)
    limb(part(M['plTimber']), cart(-0.6, 0.35 * sgn, 0.6), cart(-1.9, 0.38 * sgn, 0.72), 0.04 * CS, 0.035 * CS, 6)   # its handles
    limb(part(M['plTimber']), cart(-0.7, 0.35 * sgn, 0.58), cart(-0.75, 0.35 * sgn, 0.0), 0.03 * CS, 0.03 * CS, 6)  # and the legs it rests on
limb(part(M['plIron']), cart(0.0, -0.6, 0.42), cart(0.0, 0.6, 0.42), 0.04 * CS, 0.04 * CS, 8)
for _ in range(11):                                               # its load of pitch, dulled grey
    x, y, z = cart(rng.uniform(-0.55, 0.55), rng.uniform(-0.3, 0.3), rng.uniform(0.9, 1.0))
    K.blob('lump', x, y, z, rng.uniform(0.16, 0.26) * CS, 0.75)
for k in range(6):                                                # cut blocks stacked by the pit
    bx, by = PIT[0] + 1.6 + 0.65 * (k % 3), PIT[1] - 1.8 + 0.7 * (k // 3)
    K.turned_box('lump', bx, by, 0.55, 0.45, H(bx, by) - 0.05, H(bx, by) + 0.35, rng.uniform(-0.2, 0.2))
limb(part(M['plTimber']), (PIT[0] + 1.1, PIT[1] + 1.0, H(PIT[0] + 1.1, PIT[1] + 1.0) + 0.05), (PIT[0] + 1.9, PIT[1] + 1.6, H(PIT[0] + 1.9, PIT[1] + 1.6) + 0.15), 0.035, 0.03, 6)

# ------------------------------------------------------------------ the people: the worker by his pit, the guide leading a walking group across the humps
GROUP = ((4.2, 3.0), (5.6, 4.4), (6.4, 3.4), (7.0, 5.2), (7.9, 4.1), (8.6, 5.6), (6.3, 6.3), (9.2, 4.6))
spots = [(PIT[0] - 0.6, PIT[1] + 1.4, max(0.0, H(PIT[0] - 0.6, PIT[1] + 1.4)))]
for x, y in GROUP:
    spots.append((x, y, max(0.0, H(x, y))))
K.people(spots, PL.people_scale(), seed=21)

for mat, bm in SHAPES.items():
    finish(f'{mat.name}Shapes', bm, mat, smooth_all=True)
K.build({'water': M['plWater'], 'timber': M['plTimber'], 'wall': M['plWall'], 'glass': M['plGlass'], 'roof': M['plRoof'], 'sign': M['plSign'],
         'iron': M['plIron'], 'lump': M['plLump']})

# turned a little, as the toon is
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [ground] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('pitch-lake')
