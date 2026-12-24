# The Tjibaou Cultural Centre, Nouméa, New Caledonia, in the high-quality look (hq.py, parts.py, scenery.py), laid
# out in metres and seen from the bay: Renzo Piano's ten "cases" in their three villages along the curved spine of
# the Tinu peninsula, each a tall shell of weathered iroko, its curved ribs rising from a ring and leaning in towards
# the top, their tips standing free above the horizontal slats, the slats close at the foot and opening out towards
# the top, an inner ring of shorter staves within; their curved backs to the sea, their open sides to the covered
# walkway on its posts and the long low glazed buildings behind with their timber fins and thin overhanging roofs.
# Round them the lawns and paths, the shore with its scrub along the lagoon, the lagoon pale over the shallows and
# deepening offshore, Cook pines in groups behind, and people.
# The ground is one piece with the base (ground_tile): the lagoon runs out over the edge, matte there.
# Run: blender -b --factory-startup -P new-caledonia.py -- new-caledonia-1024.png 1024 new-caledonia.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1998)
PL = Plan(0.019, origin=(0.0, -2.0))
S = PL.S
LAND = 2.5 * S

M['ncRib'] = cavity(material('ncRib', '#6c6153', 0.8, vary='#5f5548', vary_scale=60, bump=0.3, bump_scale=600), 0.01, 0.5)
M['ncSlat'] = cavity(material('ncSlat', '#ada392', 0.8, vary='#9e9483', vary_scale=60, bump=0.2, bump_scale=600), 0.01, 0.5)
M['ncStave'] = material('ncStave', '#6e6050', 0.85, vary='#615446', vary_scale=60)
M['ncConcrete'] = cavity(material('ncConcrete', '#c9c4ba', 0.85, vary='#bdb8ae', vary_scale=20, bump=0.2, bump_scale=300), 0.01, 0.5)
M['ncRoof'] = material('ncRoof', '#b9bcbd', 0.45, metallic=0.4)
M['ncTimber'] = material('ncTimber', '#9a8570', 0.75, vary='#8b7663', vary_scale=60)
M['ncDeck'] = material('ncDeck', '#a8957c', 0.8, vary='#9a8870', vary_scale=40, bump=0.2, bump_scale=400)
M['ncLawn'] = material('ncLawn', '#6f9a45', 0.92, vary='#648d3e', vary_scale=6, bump=0.15, bump_scale=320)
M['ncSand'] = material('ncSand', '#e3d3ad', 0.9, vary='#d6c59e', vary_scale=12, bump=0.2, bump_scale=300)
M['ncPath'] = material('ncPath', '#cfc6b4', 0.85, vary='#c3baa8', vary_scale=14, bump=0.2, bump_scale=300)
M['ncPine'] = material('ncPine', '#2f4d2c', 0.85, vary='#284426', vary_scale=60, bump=0.6, bump_scale=200)
M['ncPineBark'] = material('ncPineBark', '#6a5847', 0.9)


def lagoon(name):
    """The lagoon, its colour following the mesh's 'depth' attribute (0 at the shore, 1 far out)."""
    mat = material(name, '#2e8fae', 0.22, bump=0.05, bump_scale=70, coat=0.15)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    att = n.new('ShaderNodeAttribute')
    att.attribute_name = 'depth'
    sep = n.new('ShaderNodeSeparateColor')
    l.new(att.outputs['Color'], sep.inputs['Color'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    stops = ((0.0, '#b6e6da'), (0.08, '#7fd3cc'), (0.25, '#45b5c6'), (0.5, '#2a93b8'), (0.8, '#1f74a3'), (1.0, '#1b6596'))
    els[0].position, els[0].color = stops[0][0], lin(stops[0][1])
    els[1].position, els[1].color = stops[-1][0], lin(stops[-1][1])
    for pos, col in stops[1:-1]:
        els.new(pos).color = lin(col)
    l.new(sep.outputs['Red'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['ncLagoon'] = lagoon('ncLagoon')


# ------------------------------------------------------------------ the plan, in metres (x along the spine, y from the bay inland)
def spine(X):
    """The spine's line: the walkway runs along it, the cases stand on its bay side."""
    return -10.0 + X * X / 260.0


def spine_dir(X):
    return Vector((1.0, X / 130.0)).normalized()


# the cases: x along the spine, height, base radius (three sizes, in three villages)
CASES = [(-63.0, 20.0, 5.4), (-51.0, 22.0, 5.8), (-39.0, 20.0, 5.4), (-24.0, 28.0, 6.8), (-8.0, 22.0, 5.8), (6.0, 28.0, 6.8), (19.0, 20.0, 5.4),
         (36.0, 28.0, 6.8), (50.0, 22.0, 5.8), (62.0, 20.0, 5.4)]
CASE_OFF = 7.0                    # how far the cases' centres stand out from the spine
WALK = 6.0                        # the walkway's line behind the spine


def case_centre(X, R):
    d = spine_dir(X)
    n = Vector((d.y, -d.x))                                           # towards the bay
    return X + n.x * (CASE_OFF + R - 5.4), spine(X) + n.y * (CASE_OFF + R - 5.4), math.atan2(n.y, n.x)


def shore(X):
    return -35.0 + X * X / 420.0 + 3.0 * math.sin(X / 28.0 + 0.6) + 1.5 * math.sin(X / 9.0)


def sea_d(X, Y):
    """How far out into the lagoon a point is, metres (negative on land)."""
    return shore(X) - Y + 1.2 * mnoise.noise(Vector((X * 0.05, Y * 0.05, 3.0)))


def to_plan(x, y):
    return x / S + PL.ox, y / S + PL.oy


def H(x, y):
    X, Y = to_plan(x, y)
    s = sea_d(X, Y)
    return 0.0 if s > 0.0 else LAND * sst(0.0, 10.0, -s)


SEA, SAND, LAWN, PATH = range(4)


def near_case(X, Y, extra):
    for cx, h, R in CASES:
        px, py, _a = case_centre(cx, R)
        if math.hypot(X - px, Y - py) < R + extra:
            return True
    return False


def pick(z, nzv, x, y):
    X, Y = to_plan(x, y)
    s = sea_d(X, Y)
    if s > 0.0:
        return SEA
    if s > -4.0:
        return SAND
    if near_case(X, Y, 2.5) or abs(Y - spine(X) - 2.0) < 2.2 or abs(Y - spine(X) - WALK) < 3.0:
        return PATH
    return LAWN


land = Land(base=H)
land.mats = [M['ncLagoon'], M['ncSand'], M['ncLawn'], M['ncPath']]
land.pick = pick
land.build(rings=320, segs=1100)
depth = land.ob.data.color_attributes.new('depth', 'FLOAT_COLOR', 'POINT')
for vert, c in zip(land.ob.data.vertices, depth.data):
    s = sea_d(*to_plan(vert.co.x, vert.co.y))
    c.color = (sst(0.0, 40.0, s) if s > 0.0 else 0.0, 0.0, 0.0, 1.0)


def gz(X, Y):
    return land.z(*PL.xy(X, Y)) / S


# ------------------------------------------------------------------ sweeping tubes and slats into one mesh per material
MESHES = {}


def sweep(key, pts, ru, rv=None, sides=6, up=None):
    """A tube or a flat slat through points (metres, absolute z): its section ru across `up`, rv along it."""
    bm = MESHES.setdefault(key, bmesh.new())
    rv = ru if rv is None else rv
    P = [PL.p(*p) for p in pts]
    t = (P[1] - P[0]).normalized()
    ref = Vector(up) if up else (Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0)))
    u = (ref - t * ref.dot(t)).normalized()
    rings = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        u = (u - t * u.dot(t)).normalized()
        v = t.cross(u)
        rings.append([bm.verts.new(p + S * (rv * math.cos(2 * math.pi * k / sides + math.pi / sides) * u
                                             + ru * math.sin(2 * math.pi * k / sides + math.pi / sides) * v)) for k in range(sides)])
    for A, B in zip(rings, rings[1:]):
        for k in range(sides):
            bm.faces.new((A[k], A[(k + 1) % sides], B[(k + 1) % sides], B[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


# ------------------------------------------------------------------ the cases
def case(k, X, Hc, R):
    cx, cy, phi = case_centre(X, R)
    z0 = gz(cx, cy) + 0.6
    span = math.radians(124.0)
    nr = int(R * 3.0)

    def rad(z):
        return R * (1.0 - 0.3 * (max(z, 0.0) / Hc) ** 2.2)

    def at(a, r, z):
        return (cx + r * math.cos(a), cy + r * math.sin(a), z0 + z)

    tops = []
    for j in range(nr + 1):                                          # the ribs, leaning in towards their tips, which stand free
        a = phi - span + 2 * span * j / nr
        top = Hc * (0.5 + 0.5 * math.cos((a - phi) * 0.78)) * rng.uniform(0.97, 1.03)
        tops.append(top)
        zs = [0.0, 0.2, 0.4, 0.6, 0.75, 0.86, 0.94, 1.0]
        sweep('rib', [at(a, rad(f * top) - 0.14 * R * f ** 5, f * top) for f in zs], 0.22, 0.42, sides=4, up=(math.cos(a), math.sin(a), 0.0))
    nsl = 18
    for i in range(nsl):                                             # the slats: close at the foot, opening out above, stopping short of the tips
        z = 1.0 + (0.7 * Hc - 1.0) * (i / (nsl - 1)) ** 1.3
        live = [j for j in range(nr + 1) if tops[j] * 0.72 > z]
        if len(live) < 3:
            continue
        a0 = phi - span + 2 * span * live[0] / nr
        a1 = phi - span + 2 * span * live[-1] / nr
        m = max(4, int((a1 - a0) / math.radians(5)))
        sweep('slat', [at(a0 + (a1 - a0) * q / m, rad(z) + 0.32, z) for q in range(m + 1)], 0.07, 0.26, sides=4, up=(0, 0, 1))
    for j in range(nr):                                              # the inner staves
        a = phi - span * 0.92 + 1.84 * span * (j + 0.5) / nr
        h2 = 0.5 * Hc * (0.8 + 0.2 * math.cos(a - phi))
        sweep('stave', [at(a, 0.66 * R, 0.0), at(a, 0.64 * R, 0.6 * h2), at(a, 0.58 * R, h2)], 0.12, sides=5)
    lathe(f'ncCaseFloor{k}', M['ncConcrete'], [((R + 0.6) * S, -0.6 * S), ((R + 0.6) * S, 0.6 * S), (0.0, 0.6 * S)], PL.p(cx, cy, z0 - 0.6), segs=48)
    return cx, cy, z0


for k, (X, Hc, R) in enumerate(CASES):
    cx, cy, z0 = case(k, X, Hc, R)
    land.occupy(*PL.xy(cx, cy), (R + 2.0) * S)

# ------------------------------------------------------------------ the walkway and the low glazed buildings behind it
K = Kit(PL)


def along(off, X):
    d = spine_dir(X)
    n = Vector((-d.y, d.x))                                          # inland
    return X + n.x * off, spine(X) + n.y * off, math.atan2(d.y, d.x)


XS = [-80.0 + 4.0 * k for k in range(41)]
for X0, X1 in zip(XS, XS[1:]):
    xa, ya, a = along(WALK, (X0 + X1) / 2)
    ln = math.hypot(X1 - X0, spine(X1) - spine(X0)) + 0.1
    za = gz(xa, ya)
    if -66.0 < (X0 + X1) / 2 < 66.0 and math.hypot(xa - PL.ox, ya - PL.oy) < 70.0:
        K.turned_box('roof', xa, ya, ln, 4.6, za + 3.8, za + 4.0, a)            # the walkway's roof
        K.turned_box('timber', xa, ya, ln, 4.2, za + 3.55, za + 3.8, a)
        K.turned_box('deck', xa, ya, ln, 3.4, za - 0.2, za + 0.25, a)
        for s_ in (-1.6, 1.6):
            px, py, _ = along(WALK + s_, X0)
            K.box('timber', px - 0.12, py - 0.12, px + 0.12, py + 0.12, gz(px, py) - 0.2, gz(px, py) + 3.6)
# the low buildings: glass walls behind timber fins under their thin overhanging roofs
BLOCKS = [(-62.0, -34.0), (-28.0, -6.0), (0.0, 26.0), (32.0, 60.0)]
for b0, b1 in BLOCKS:
    n = int((b1 - b0) / 4.0)
    for k in range(n):
        Xm = b0 + (b1 - b0) * (k + 0.5) / n
        xa, ya, a = along(WALK + 9.0, Xm)
        if math.hypot(xa - PL.ox, ya - PL.oy) > 66.0:
            continue
        za = gz(xa, ya)
        ln = (b1 - b0) / n + 0.08
        K.turned_box('concrete', xa, ya, ln, 10.0, za - 0.3, za + 0.4, a)
        K.turned_box('glass', xa, ya, ln, 9.0, za + 0.4, za + 4.6, a)
        K.turned_box('roof', xa, ya, ln + 0.4, 12.0, za + 4.6, za + 4.9, a)
        for j in range(3):                                           # the timber fins before the glass
            fx, fy, _ = along(WALK + 4.35, b0 + (b1 - b0) * (k + (j + 0.5) / 3) / n)
            K.turned_box('timber', fx, fy, 0.18, 0.7, za + 0.4, za + 4.6, a)
for X in (-57.0, -45.0, -31.0, -16.0, -1.0, 12.5, 27.5, 43.0, 56.0):           # decks from each case to the walkway
    xa, ya, a = along(2.0, X)
    K.turned_box('deck', xa, ya, 2.4, 9.0, gz(xa, ya) - 0.2, gz(xa, ya) + 0.3, a + math.pi / 2)

K.build({'roof': M['ncRoof'], 'timber': M['ncTimber'], 'deck': M['ncDeck'], 'concrete': M['ncConcrete'], 'glass': M['window']}, name='nc')
for key, mat in (('rib', M['ncRib']), ('slat', M['ncSlat']), ('stave', M['ncStave'])):
    finish(f'nc{key}', MESHES[key], mat, smooth_sides=False)

# ------------------------------------------------------------------ Cook pines in groups behind, scrub along the shore, grass
PINE_BLOBS = []


def cook_pine(X, Y, h, seed):
    pr = random.Random(seed)
    z0 = gz(X, Y)
    x, y = PL.xy(X, Y)
    tube(f'ncPineTrunk{seed}', M['ncPineBark'], [(x, y, G + z0 * S - 0.004), (x, y, G + (z0 + h) * S)], 0.35 * S)
    z = 0.18 * h
    while z < h:                                                     # short tiers of branches all the way up, a narrow column
        r = (1.4 + 0.9 * (1.0 - z / h)) * pr.uniform(0.8, 1.15)
        for q in range(3):
            a = pr.uniform(0, 2 * math.pi)
            PINE_BLOBS.append((PL.p(X + r * 0.6 * math.cos(a), Y + r * 0.6 * math.sin(a), z0 + z), r * 0.55 * S, 0.45))
        z += pr.uniform(1.1, 1.6)
    PINE_BLOBS.append((PL.p(X, Y, z0 + h + 0.4), 0.6 * S, 1.2))
    land.occupy(x, y, 2.5 * S)


PINES = [(-48.0, 36.0, 30.0), (-43.0, 42.0, 27.0), (-18.0, 24.0, 32.0), (-12.0, 31.0, 29.0), (-7.0, 26.0, 31.0), (24.0, 28.0, 32.0),
         (29.0, 35.0, 28.0), (50.0, 38.0, 28.0), (-60.0, 12.0, 24.0), (64.0, 16.0, 24.0)]
for k, (X, Y, h) in enumerate(PINES):
    cook_pine(X, Y, h, 300 + k)
blob_cloud('ncPineCrowns', M['ncPine'], PINE_BLOBS)


def scrub(x, y):
    X, Y = to_plan(x, y)
    s = sea_d(X, Y)
    if near_case(X, Y, 4.0):
        return -1.0
    return min(-s - 4.5, 11.0 + s) / 3.0


def keep_clear(x, y, r):
    X, Y = to_plan(x, y)
    return near_case(X, Y, 3.0 + r / S) or abs(Y - spine(X) - WALK) < 8.0 + r / S


def forest(x, y):
    X, Y = to_plan(x, y)
    return (Y - spine(X) - WALK - 20.0) / 4.0


wood(land, forest, kind='broadleaf', size=0.04, density=1.4, cap=160, seed=23, edge=0.4, gaps=0.25, colours=('#36602f', '#45703a', '#2f5429'))
wood(land, scrub, kind='broadleaf', size=0.03, density=1.6, cap=120, seed=31, edge=0.3, gaps=0.3, colours=('#3f6a33', '#4f7a3a', '#34592c'), avoid=keep_clear)


def lawn(x, y):
    return 0.5 if pick(0, 1, x, y) == LAWN else -1.0


grass_drifts(land, lawn, size=0.02, cap=420, seed=47, colours=('#6f8f3e', '#809a48', '#5e8237'), avoid=keep_clear)

# ------------------------------------------------------------------ people on the walkway and the paths
SHIRTS = ('red', 'blue', 'yellow', 'green', 'white')
for k, X in enumerate((-60.0, -48.0, -20.0, -12.0, 2.0, 16.0, 30.0, 50.0, 66.0)):
    xa, ya, _ = along(WALK if k % 2 else 2.0, X + rng.uniform(-2.0, 2.0))
    x, y = PL.xy(xa, ya)
    person(f'ncPerson{k}', x, y, rng.uniform(0, 6), SHIRTS[k % 5], z=G + land.z(x, y), scale=PL.people_scale(2.0))

TURN = Matrix.Rotation(math.radians(-24.0), 4, 'Z')
for ob in bpy.data.objects:
    if ob not in BEFORE:
        ob.matrix_world = TURN @ ob.matrix_world
render('new-caledonia')
