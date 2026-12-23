# The Heart of Neolithic Orkney in the high-quality look (hq.py, parts.py), laid out in metres:
# Skara Brae, the Stone Age village by the Bay of Skaill, standing for the whole group. Its houses
# sunk into the grassy humps of their midden, rounded square rooms walled in thin courses of Orkney
# flagstone, open to the sky but one still under its turf roof: in each the square hearth with its
# ash, the stone dresser of two shelves against the back wall facing the door, a box bed of upright
# slabs on either side and little slab tanks in the floor. The passage that joins them winds along
# the front, roofed with its flat lintel slabs by its mouth; short passages run from it to each
# door, the back houses' between the front ones. Round the humps the visitors' gravel path; behind,
# the curving sea wall of coursed flagstone, the sand and the flat rocks of the shore and the bay;
# at the back on the right Skaill House, the laird's harled house of the 1600s with its slate roof,
# its gables and chimneys.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P skara-brae.py -- skara-brae-1024.png 1024 skara-brae.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.078, origin=(0.5, 5.2))
S = PL.S
TURF = 0.35                                            # the turf's level round the site
A, B, T = 2.9, 2.7, 1.0                                # a house's inner half length (along x) and width (along y), its walls' thickness
AO, BO = A + T, B + T
P = 3.2                                                # the rooms' roundness (a superellipse's power)
GAP = 0.07                                             # the door's half gap, as an angle round the room
# the houses: centre and floor level; every door faces south, onto the passage. The front row, then the back row
HOUSES = [(-11.2, 0.0, 0.0), (-2.0, -0.3, 0.0), (7.0, 0.0, 0.0), (-6.6, 8.0, 0.4), (2.5, 8.0, 0.4)]
ROOFED = HOUSES[4]                                     # the one still under its turf roof
SX0, SX1 = -12.6, 10.8                                 # the passage's west mouth and its closed east end
SPINE = 1.05                                           # its walls' height
SKX0, SKX1, SKY0, SKY1 = 11.0, 17.8, 5.0, 8.6          # Skaill House's walls
LAWN = 0.5                                             # its lawn's level
EAVE, RISE = LAWN + 4.7, 2.6
# the midden's humps round and between the houses: centre, half sizes, height
HUMPS = [(-6.4, -8.9, 3.0, 1.6, 1.6), (2.6, -9.0, 3.2, 1.6, 1.5), (-15.2, -3.5, 2.4, 3.2, 1.8), (-15.0, 4.5, 2.2, 3.0, 2.3),
         (-13.2, 7.4, 2.2, 2.2, 2.2), (12.6, -2.2, 2.2, 3.4, 2.0), (8.9, 6.8, 1.9, 2.4, 2.2)]


def flagstone(name, base, joint, vary, w, h):
    """Orkney flagstone: thin slabs about w x h metres laid in courses, each its own shade, the joints
    tight and only a little darker than the stone."""
    mat = ashlar(name, base, joint, vary, w, h, S)
    for node in mat.node_tree.nodes:
        if node.bl_idname == 'ShaderNodeTexBrick':
            node.inputs['Mortar Size'].default_value = 0.025 * S
            node.inputs['Color2'].default_value = (0.78, 0.77, 0.75, 1.0)
            node.offset = 0.37
    return cavity(mat, 0.03, 0.5)


M['skFlag'] = flagstone('skFlag', '#8c8273', '#c2bbaf', '#9c9283', 0.8, 0.14)
M['skSea'] = flagstone('skSea', '#857d71', '#bdb6aa', '#948b7e', 1.0, 0.2)
M['skSlab'] = cavity(material('skSlab', '#a49c8d', 0.85, vary='#968e80', vary_scale=20, bump=0.3, bump_scale=200), 0.02, 0.5)
M['skRock'] = cavity(material('skRock', '#6e675d', 0.8, vary='#7c7468', vary_scale=14, bump=0.4, bump_scale=160), 0.03, 0.5)
M['skAsh'] = material('skAsh', '#d5cfc3', 0.95, vary='#c8c1b3', vary_scale=40, bump=0.2, bump_scale=300)
M['skBed'] = material('skBed', '#7a603f', 0.95, vary='#6c5435', vary_scale=40, bump=0.4, bump_scale=300)
M['skGrass'] = material('skGrass', '#6f9a46', 0.9, vary='#7ca852', vary_scale=12, bump=0.3, bump_scale=200)
M['skLawn'] = material('skLawn', '#7eaa50', 0.85, vary='#88b35a', vary_scale=8, bump=0.15, bump_scale=200)
M['skFloor'] = material('skFloor', '#6f5d48', 0.95, vary='#7b6851', vary_scale=30, bump=0.3, bump_scale=260)
M['skPath'] = material('skPath', '#c4baa4', 0.95, vary='#b9af99', vary_scale=60, bump=0.3, bump_scale=320)
M['skSand'] = material('skSand', '#dccda1', 0.95, vary='#d1c194', vary_scale=30, bump=0.2, bump_scale=300)
M['skFoam'] = material('skFoam', '#e6eef0', 0.4, vary='#d3e3ea', vary_scale=20)
M['skDeep'] = material('skDeep', '#2a5f86', 0.3)
M['skHarl'] = cavity(material('skHarl', '#dad8d1', 0.9, vary='#cfccc4', vary_scale=10, bump=0.15, bump_scale=220), 0.03, 0.55)
M['skSlate'] = cavity(material('skSlate', '#5a5f67', 0.7, vary='#656a72', vary_scale=14, bump=0.15, bump_scale=200), 0.02, 0.6)
M['skTrim'] = cavity(material('skTrim', '#eceae4', 0.7, vary='#e2dfd7', vary_scale=14), 0.02, 0.6)
M['skPlinth'] = cavity(material('skPlinth', '#8e8a82', 0.85, vary='#9a958c', vary_scale=16, bump=0.2, bump_scale=200), 0.02, 0.5)
M['skGlass'] = material('skGlass', '#2f3a44', 0.2, vary='#3b4852', vary_scale=4)
M['skDoor'] = material('skDoor', '#3d4a3b', 0.6)
M['skPot'] = material('skPot', '#9a6c50', 0.8)


# ------------------------------------------------------------------ the ground: the midden's humps with the houses and passages sunk in them, the path, Skaill House's lawn, the beach, the bay
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def spine_y(x):
    """The winding passage's middle line."""
    return -5.9 + 0.45 * math.sin((x + 3.0) / 4.5)


def sea_y(x):
    """The sea wall's line: round the back of the village, then on east behind Skaill House."""
    if x < 6.0:
        return 13.0 - 0.014 * (x + 2.0) ** 2
    return 12.1 - 0.224 * (x - 6.0) + 0.012 * (x - 6.0) ** 2


def edge_y(x):
    """The water's edge beyond the sand."""
    return sea_y(x) + 3.3 + 0.45 * math.sin(x / 2.1 + 1.0)


def sup(cx, cy, a, b, t):
    """The point at angle t round a rounded square room (a superellipse)."""
    c, s = math.cos(t), math.sin(t)
    return cx + a * math.copysign(abs(c) ** (2 / P), c), cy + b * math.copysign(abs(s) ** (2 / P), s)


def house_q(X, Y, hx, hy, a, b):
    return ((abs(X - hx) / a) ** P + (abs(Y - hy) / b) ** P) ** (1.0 / P)


def wall_top(t, hx, hy, fl):
    """A house wall's top at angle t round the room: low by the door (south) so the room shows, high at
    the back; the turf-roofed house's level all round."""
    if (hx, hy) == ROOFED[:2]:
        return fl + 2.05
    return fl + 1.55 + 0.5 * math.sin(t) + 0.05 * math.sin(3.0 * t + hx)


def floor_at(X, Y):
    """The floor's level where (X, Y) is inside a house, a passage to a door or the winding passage
    (rising out of its mouth), else None."""
    for hx, hy, fl in HOUSES:
        if house_q(X, Y, hx, hy, AO - 0.3, BO - 0.3) <= 1.0:
            return fl
    sy = spine_y(X)
    for hx, hy, fl in HOUSES:
        if abs(X - hx) < 0.8 and sy < Y < hy:
            return fl * smooth((Y - sy - 1.4) / max(hy - BO - sy - 1.4, 0.5))
    if SX0 - 0.6 < X < SX1 + 0.4 and abs(Y - sy) < 1.1:
        return 0.8 * smooth((SX0 + 1.4 - X) / 2.0)
    return None


def terrace_w(X, Y):
    """How far (X, Y) is on Skaill House's level lawn (1) rather than the turf (0)."""
    dx = max(SKX0 - 0.8 - X, 0.0, X - SKX1 - 1.6)
    dy = max(SKY0 - 2.2 - Y, 0.0, Y - SKY1 - 2.0)
    return smooth(1.0 - math.hypot(dx, dy) / 1.2)


def mound(X, Y):
    """The turf before the walls cut into it: the midden's general rise and its humps, falling to
    the turf behind the sea wall; the lawn."""
    r = (((X + 1.5) / 16.5) ** 4 + ((Y - 2.5) / 11.8) ** 4) ** 0.25
    h = TURF + (1.75 - TURF) * smooth((1.04 - r) / 0.3)
    for x, y, rx, ry, hh in HUMPS:
        h = max(h, hh * smooth(1.0 - ((X - x) / rx) ** 2 - ((Y - y) / ry) ** 2))
    h = TURF + (h - TURF) * smooth((sea_y(X) - 0.6 - Y) / 3.0)
    w = terrace_w(X, Y)
    return h * (1.0 - w) + LAWN * w


def height_m(X, Y):
    sy = sea_y(X)
    if Y > sy + 0.3:                                                       # the sand, then the bay
        e = edge_y(X)
        if Y < e:
            return 0.25 - 0.3 * (Y - sy) / (e - sy)
        return -0.05 - 0.3 * smooth((Y - e) / 0.5)
    f = floor_at(X, Y)
    if f is not None:
        return f
    h = mound(X, Y)
    for hx, hy, fl in HOUSES:                                              # the turf never over a wall's top beside it
        q = house_q(X, Y, hx, hy, AO, BO)
        t = math.atan2((Y - hy) / BO, (X - hx) / AO)
        h = min(h, wall_top(t, hx, hy, fl) - 0.12 + 0.6 * max(q - 1.0, 0.0) * BO)
    d = math.hypot(max(SX0 - X, 0.0, X - SX1 - 0.6), max(abs(Y - spine_y(X)) - 1.4, 0.0))
    return min(h, SPINE - 0.12 + 0.6 * d)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y > sea_y(X) + 0.3:
        e = edge_y(X)
        if Y < e:
            return 3
        if Y < e + 0.45 or e + 1.4 < Y < e + 1.6:                         # the waves breaking at the edge, and a line further out
            return 6
        return 4
    if floor_at(X, Y) is not None and z < 0.95 * S:
        return 1
    if SKX0 - 0.6 < X < SKX1 + 0.6 and SKY0 - 1.8 < Y < SKY0 + 0.2:        # the gravel before Skaill House's door
        return 2
    rp = math.hypot((X + 1.0) / 17.0, (Y - 1.0) / 11.9)
    if abs(rp - 1.0) < 0.047 and Y < 3.4:
        return 2
    if terrace_w(X, Y) > 0.5:
        return 7
    return 0


def rim_side(k):
    """The rim's side: the water's in deep water's colour, the rest as the ground above it."""
    return 5 if k in (4, 6) else k


land = ground_tile(lambda x, y: height_m(*plan_of(x, y)) * S,
                   [M['skGrass'], M['skFloor'], M['skPath'], M['skSand'], M['water'], M['skDeep'], M['skFoam'], M['skLawn']], pick,
                   rings=320, segs=960, side=lambda z, x, y: rim_side(pick(z, 1.0, x, y)))
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def skin(role, rings, closed):
    """Joins outline rings into one solid; `closed` joins the last ring back to the first, else the
    first and last rings are capped."""
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(*p)) for p in ring] for ring in rings]
    n = len(rings[0])
    pairs = list(zip(vs, vs[1:])) + ([(vs[-1], vs[0])] if closed else [])
    for a, b in pairs:
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))
    if not closed:
        bm.faces.new(vs[0][::-1])
        bm.faces.new(vs[-1])


# ------------------------------------------------------------------ the houses
def house(hx, hy, fl):
    """A house's walls of flagstone courses round the room, a gap for its door to the south; inside,
    the hearth with its ash, the dresser against the back wall, a box bed either side, two tanks."""
    rings = []
    for k in range(73):
        t = -math.pi / 2 + GAP + (2 * math.pi - 2 * GAP) * k / 72
        xi, yi = sup(hx, hy, A, B, t)
        xo, yo = sup(hx, hy, AO, BO, t)
        top = wall_top(t, hx, hy, fl)
        rings.append([(xi, yi, -0.3), (xo, yo, -0.3), (xo, yo, top), (xi, yi, top)])
    skin('stone', rings, False)
    if (hx, hy) == ROOFED[:2]:
        return
    cy = hy + 0.15                                                         # the hearth: a kerb of four slabs, the ash inside
    K.box('slab', hx - 0.7, cy - 0.7, hx + 0.7, cy - 0.58, fl - 0.1, fl + 0.28)
    K.box('slab', hx - 0.7, cy + 0.58, hx + 0.7, cy + 0.7, fl - 0.1, fl + 0.28)
    K.box('slab', hx - 0.68, cy - 0.6, hx - 0.56, cy + 0.6, fl - 0.1, fl + 0.22)
    K.box('slab', hx + 0.56, cy - 0.6, hx + 0.68, cy + 0.6, fl - 0.1, fl + 0.22)
    K.box('ash', hx - 0.6, cy - 0.6, hx + 0.6, cy + 0.6, fl - 0.1, fl + 0.06)
    yb = hy + B                                                            # the dresser: three uprights, two shelves
    for u in (-1.15, 0.0, 1.15):
        K.box('slab', hx + u - 0.08, yb - 0.55, hx + u + 0.08, yb + 0.1, fl - 0.1, fl + 1.5)
    for z in (0.68, 1.48):
        K.box('slab', hx - 1.32, yb - 0.6, hx + 1.32, yb + 0.05, fl + z, fl + z + 0.12)
    for sv in (-1, 1):                                                     # the box beds against the side walls
        xf, xw = hx + sv * (A - 1.06), hx + sv * (A + 0.15)                # the front slab's middle, the wall behind
        K.box('slab', xf - 0.06, hy - 0.98, xf + 0.06, hy + 0.98, fl - 0.1, fl + 0.8)
        for v in (-1.01, 1.01):
            K.box('slab', min(xf, xw) - 0.06, hy + v - 0.06, max(xf, xw) + 0.06, hy + v + 0.06, fl - 0.1, fl + 0.9)
            K.box('slab', xf - 0.1, hy + v - 0.1, xf + 0.1, hy + v + 0.1, fl - 0.1, fl + 1.15)
        K.box('bed', min(xf, xw) + 0.02, hy - 0.98, max(xf, xw) - 0.02, hy + 0.98, fl - 0.1, fl + 0.42)
    for tx, ty in ((hx - 1.45, hy + 1.75), (hx + 1.55, hy - 1.55)):         # the tanks set in the floor
        K.box('slab', tx - 0.35, ty - 0.28, tx + 0.35, ty - 0.22, fl - 0.1, fl + 0.2)
        K.box('slab', tx - 0.35, ty + 0.22, tx + 0.35, ty + 0.28, fl - 0.1, fl + 0.2)
        K.box('slab', tx - 0.35, ty - 0.25, tx - 0.29, ty + 0.25, fl - 0.1, fl + 0.2)
        K.box('slab', tx + 0.29, ty - 0.25, tx + 0.35, ty + 0.25, fl - 0.1, fl + 0.2)


def dome(role, cx, cy, a, b, z0, rise, n=48, m=7):
    """A low rounded turf roof over a house, its edge just over the walls."""
    bm = K.bm(role)
    rings = []
    for i in range(m):
        f = math.cos(0.5 * math.pi * i / m)
        z = z0 + rise * math.sin(0.5 * math.pi * i / m)
        rings.append([bm.verts.new(PL.p(*sup(cx, cy, a * f, b * f, 2 * math.pi * k / n), z)) for k in range(n)])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((r0[k], r0[j], r1[j], r1[k]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])


for hx, hy, fl in HOUSES:
    house(hx, hy, fl)
rx, ry, rfl = ROOFED                                                       # the roofed house: turf over it, a lintel over its door, wall above
dome('turf', rx, ry, AO + 0.2, BO + 0.2, rfl + 2.0, 1.05)
K.box('slab', rx - 0.95, ry - BO - 0.1, rx + 0.95, ry - B + 0.1, rfl + 1.25, rfl + 1.45)
K.box('stone', rx - 0.85, ry - BO + 0.05, rx + 0.85, ry - B - 0.05, rfl + 1.45, rfl + 2.02)


# ------------------------------------------------------------------ the winding passage, its lintel roof by the mouth, the passages to the doors
def spine_wall(x0, x1, side):
    n = max(2, round((x1 - x0) / 0.3))
    rings = []
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        y = spine_y(x)
        top = SPINE + 0.05 * math.sin(x * 0.8)
        rings.append([(x, y + side * 0.8, -0.3), (x, y + side * 1.4, -0.3), (x, y + side * 1.4, top), (x, y + side * 0.8, top)])
    skin('stone', rings, False)


def lintel(x, w):
    """A flat slab across the winding passage, turned with it."""
    K.turned_box('slab', x, spine_y(x), w, 3.3, SPINE - 0.05, SPINE + 0.14, math.atan(0.1 * math.cos((x + 3.0) / 4.5)))


spine_wall(SX0, SX1, -1)                                                   # the front wall, whole
cuts = sorted(h[0] for h in HOUSES)                                        # the back wall, open at every passage to a door
for x0, x1 in zip([SX0] + [c + 0.62 for c in cuts], [c - 0.62 for c in cuts] + [SX1]):
    spine_wall(x0, x1, 1)
sy1 = spine_y(SX1)
K.box('stone', SX1 - 0.2, sy1 - 1.35, SX1 + 0.6, sy1 + 1.35, -0.3, SPINE + 0.12)    # the east end, closed
for k in range(5):                                                         # the lintel slabs roofing it by its mouth
    lintel(-12.15 + 0.93 * k, 0.86)
for x in (-4.4, 5.2):                                                      # and a slab still over it here and there
    lintel(x, 0.9)
for hx, hy, fl in HOUSES:
    sy = spine_y(hx)
    top = 1.42 if fl > 0.0 else 0.92                                       # the back houses' passages squeezing between the front ones
    for s in (-1, 1):
        xa, xb = sorted((hx + s * 0.62, hx + s * 1.15))
        K.box('stone', xa, sy + 1.2, xb, hy - BO + 0.4, -0.3, top)
    if fl > 0.0:
        for y in (0.6, 1.5):
            K.box('slab', hx - 1.25, y - 0.42, hx + 1.25, y + 0.42, 1.5, 1.7)


# ------------------------------------------------------------------ the sea wall, its coping, the shore's flat rocks
def clipped(poly):
    """A plan outline cut to the base's circle, so the wall runs out to the rim and no further."""
    cut = clip_to_plinth([((x - PL.ox) * S, (y - PL.oy) * S) for x, y in poly], margin=0.008)
    return [(x / S + PL.ox, y / S + PL.oy) for x, y in cut]


for k in range(84):
    x0, x1 = -21.0 + 0.5 * k, -20.5 + 0.5 * k
    if min(PL.r(x0, sea_y(x0)), PL.r(x1, sea_y(x1))) > PL.reach:
        continue
    xc = (x0 + x1) / 2
    top = max(mound(xc, sea_y(xc) - 1.0) + 0.35, 1.15)                      # standing a little over the turf it holds back
    wall = clipped([(x0, sea_y(x0) - 0.45), (x1, sea_y(x1) - 0.45), (x1, sea_y(x1) + 0.45), (x0, sea_y(x0) + 0.45)])
    cope = clipped([(x0, sea_y(x0) - 0.55), (x1, sea_y(x1) - 0.55), (x1, sea_y(x1) + 0.55), (x0, sea_y(x0) + 0.55)])
    if len(wall) > 2 and len(cope) > 2:
        K.solid('wall', wall, -0.6, top)
        K.solid('slab', cope, top - 0.04, top + 0.1)
rng = random.Random(11)
for k in range(30):
    x = -17.0 + 33.0 * k / 29 + rng.uniform(-0.4, 0.4)
    y = edge_y(x) + rng.uniform(-0.7, 0.5)
    w, d, z1 = rng.uniform(0.7, 1.8), rng.uniform(0.4, 1.0), rng.uniform(0.05, 0.3)
    a = math.atan(edge_y(x + 0.5) - edge_y(x - 0.5)) + rng.uniform(-0.4, 0.4)
    if PL.r(x, y) < PL.reach - 1.3:
        K.turned_box('rock', x, y, w, d, -0.5, z1, a)
        if w > 1.3:                                                        # a thinner slab lying on the bigger ones
            K.turned_box('rock', x + 0.15, y + 0.1, w * 0.55, d * 0.6, z1 - 0.05, z1 + 0.13, a + 0.25)

# ------------------------------------------------------------------ Skaill House: harled walls, gables with skews and chimneys, slate roof, a wallhead gable over the door
xm, ym = (SKX0 + SKX1) / 2, (SKY0 + SKY1) / 2
K.box('harl', SKX0, SKY0, SKX1, SKY1, LAWN - 0.4, EAVE)
K.box('plinth', SKX0 - 0.08, SKY0 - 0.08, SKX1 + 0.08, SKY1 + 0.08, LAWN - 0.4, LAWN + 0.45)
K.prism_x('slate', SKX0 + 0.3, SKX1 - 0.3, coursed_profile(SKY0 - 0.12, SKY1 + 0.12, EAVE - 0.11, ym, EAVE + RISE, 8, lip=0.1))
for gx0, gx1 in ((SKX0 - 0.02, SKX0 + 0.45), (SKX1 - 0.45, SKX1 + 0.02)):
    K.prism_x('harl', gx0, gx1, [(SKY0 - 0.02, EAVE - 0.1), (SKY1 + 0.02, EAVE - 0.1), (SKY1 + 0.02, EAVE + 0.32),
                                 (ym, EAVE + RISE + 0.42), (SKY0 - 0.02, EAVE + 0.32)])
zt = EAVE + RISE + 1.2
for cx in (SKX0 + 0.22, SKX1 - 0.22):                                      # the chimneys on the gables: stack, cap, pots
    K.box('harl', cx - 0.32, ym - 0.65, cx + 0.32, ym + 0.65, EAVE + RISE - 1.2, zt - 0.1)
    K.box('trim', cx - 0.4, ym - 0.73, cx + 0.4, ym + 0.73, zt - 0.18, zt)
    for py in (ym - 0.4, ym, ym + 0.4):
        cylinder('skPot', M['skPot'], 0.11 * S, 0.45 * S, PL.p(cx, py, zt - 0.05), segs=12)
K.prism_y('harl', SKY0 - 0.02, SKY0 + 0.5, [(xm - 1.2, EAVE - 0.2), (xm + 1.2, EAVE - 0.2), (xm, EAVE + 1.45)])
K.prism_y('slate', SKY0 + 0.3, ym, coursed_profile(xm - 1.3, xm + 1.3, EAVE - 0.1, xm, EAVE + 1.3, 4, lip=0.1))
K.window(xm, SKY0 - 0.02, EAVE - 0.15, 0.6, 0.7, 0, -1, sill=False)
for x in (xm - 2.2, xm, xm + 2.2):                                         # the front: three windows upstairs, two and the door below
    K.window(x, SKY0, LAWN + 3.0, 0.8, 1.1, 0, -1)
for x in (xm - 2.2, xm + 2.2):
    K.window(x, SKY0, LAWN + 0.9, 0.8, 1.15, 0, -1)
for z in (LAWN + 0.9, LAWN + 3.0):                                         # the west gable's windows
    K.window(SKX0, ym, z, 0.7, 1.1, -1, 0)
K.opening('trim', xm, SKY0, LAWN + 0.05, 1.5, 2.3, 0, -1, 'rect', 0.24)
K.opening('door', xm, SKY0, LAWN + 0.05, 1.1, 2.1, 0, -1, 'rect', 0.3)
K.box('trim', xm - 0.95, SKY0 - 0.22, xm + 0.95, SKY0 + 0.05, LAWN + 2.31, LAWN + 2.47)
K.box('plinth', xm - 0.9, SKY0 - 0.6, xm + 0.9, SKY0 + 0.05, LAWN - 0.2, LAWN + 0.15)

# ------------------------------------------------------------------ visitors on the path and at Skaill House
spots = []
for f in (1.41, 1.47, 1.56, 1.6, 1.69):
    t = math.pi * f
    x, y = -1.0 + 17.0 * math.cos(t), 1.0 + 11.9 * math.sin(t)
    spots.append((x, y, height_m(x, y)))
spots += [(12.0, 3.6, LAWN), (17.0, 3.4, LAWN)]
K.people(spots, PL.people_scale(), seed=3100)
K.build({'stone': M['skFlag'], 'slab': M['skSlab'], 'wall': M['skSea'], 'rock': M['skRock'], 'ash': M['skAsh'], 'bed': M['skBed'],
         'turf': M['skGrass'], 'harl': M['skHarl'], 'slate': M['skSlate'], 'trim': M['skTrim'], 'plinth': M['skPlinth'],
         'glass': M['skGlass'], 'door': M['skDoor']})

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('skara-brae')
