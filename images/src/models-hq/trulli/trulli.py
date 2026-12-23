# The trulli of Alberobello in the high-quality look (hq.py, parts.py), laid out in metres with the hill
# rising to the north, then turned a little so it is seen from below, up the lanes of the Rione Monti:
# terraced rows of whitewashed trulli climbing the slope, square and round, of one, two or three cones,
# their thick walls with small arched doors, little windows and chimneys, a few with flat roof terraces;
# their cones of grey limestone slabs (chiancarelle) laid in rough courses, each topped with a white
# pinnacle of its own shape, some painted with white symbols; souvenir shops with cloths hung by their
# doors and tables of wares; the lanes of pale stone climbing between them with their steps, little
# gardens behind low white walls with fig trees; below the village the red earth with its dry-stone walls
# and gnarled olive trees in groups; visitors in the lanes.
# The ground is one piece with the base (ground_tile): red earth over beds of limestone and clay.
# Run: blender -b --factory-startup -P trulli.py -- trulli-1024.png 1024 trulli.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise

setup(base=False)
PL = Plan(0.028, origin=(0.0, 4.0))
S = PL.S
rng = random.Random(1797)                      # the year Alberobello became a free town
LANES = [-30.0, -10.0, 10.0, 30.0]             # the lanes climbing the hill, about where they run
FRONT = -34.0                                  # the lowest houses; the fields below
SLOPE = 0.075                                  # the hill's rise, metres a metre


def mix_in(mat, fac, colour):
    """Mixes `colour` (a hex colour) into the material's colour by the socket `fac`."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base_ = n['Principled BSDF'].inputs['Base Color']
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(fac, m.inputs['Factor'])
    l.new(base_.links[0].from_socket, m.inputs[6])
    m.inputs[7].default_value = lin(colour)
    l.new(m.outputs[2], base_)


def ranged(mat, src, lo, hi, amount):
    """The socket `src` mapped from lo..hi onto 0..amount."""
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


def grass(name, base, light, dry, lush):
    """Grass: paler and drier in patches, lusher in the hollows, in tufts close to."""
    mat = material(name, base, 0.95, vary=light, vary_scale=14, bump=0.9, bump_scale=900)
    mix_in(mat, ranged(mat, noise(mat, 6.0), 0.55, 0.68, 0.5), dry)
    mix_in(mat, ranged(mat, noise(mat, 3.0), 0.58, 0.7, 0.45), lush)
    return mat


def limestone(name, base, dark, light):
    """A cone's slabs: each its own grey, weathered and lichened darker in patches."""
    mat = material(name, base, 0.9, vary=light, vary_scale=80, bump=0.5, bump_scale=300)
    mix_in(mat, ranged(mat, noise(mat, 1.6), 0.52, 0.7, 0.55), dark)
    return mat


M['tuWhite'] = material('tuWhite', '#f1eee6', 0.9, vary='#e6e2d7', vary_scale=30, bump=0.25, bump_scale=400)
M['tuRoofA'] = limestone('tuRoofA', '#8c8a83', '#5f5d57', '#a19f97')
M['tuRoofB'] = limestone('tuRoofB', '#98958c', '#6a675f', '#aaa79e')
M['tuRoofC'] = limestone('tuRoofC', '#7f7d77', '#57554f', '#94918a')
M['tuDoorBrown'] = material('tuDoorBrown', '#5b4230', 0.6)
M['tuDoorGreen'] = material('tuDoorGreen', '#4f6a4f', 0.6)
M['tuDoorBlue'] = material('tuDoorBlue', '#4b6478', 0.6)
M['tuCloth1'] = material('tuCloth1', '#3f6fa1', 0.9)
M['tuCloth2'] = material('tuCloth2', '#d4ae4a', 0.9)
M['tuCloth3'] = material('tuCloth3', '#5f8a5a', 0.9)
M['tuCloth4'] = material('tuCloth4', '#e9e2d0', 0.9)
M['tuWares'] = material('tuWares', '#c8a26a', 0.5, coat=0.3)
M['tuWood'] = material('tuWood', '#7a5c40', 0.75)
M['tuShade'] = material('tuShade', '#3a3633', 0.9)
M['tuStep'] = material('tuStep', '#d9d2c3', 0.85, vary='#cfc7b6', vary_scale=60, bump=0.2, bump_scale=400)
M['tuPave'] = masonry('tuPave', '#d5cebf', '#a39b8a', scale=70, rough=0.85, vary='#cac2b2')
M['tuAlley'] = material('tuAlley', '#c9c1af', 0.9, vary='#beb6a3', vary_scale=120, bump=0.4, bump_scale=900)
M['tuGrass'] = grass('tuGrass', '#7f8a4a', '#8a9452', '#a39a5c', '#6c7b3e')
M['tuStony'] = material('tuStony', '#b6ab95', 0.95, vary='#a99e88', vary_scale=160, bump=0.9, bump_scale=900)
M['tuEarth'] = material('tuEarth', '#9a6b4a', 0.95, vary='#8f6244', vary_scale=30, bump=0.8, bump_scale=600)
M['tuSoil'] = material('tuSoil', '#7e5a40', 0.95, vary='#734f37', vary_scale=30, bump=0.8, bump_scale=400)
M['tuBed'] = material('tuBed', '#d8d0bf', 0.9, vary='#cec5b2', vary_scale=10, bump=0.6, bump_scale=300)
M['tuBed2'] = material('tuBed2', '#a7744f', 0.9, vary='#9c6b48', vary_scale=10, bump=0.6, bump_scale=300)
M['tuDry'] = masonry('tuDry', '#cfc8b8', '#6f6a60', scale=110, rough=0.9, vary='#bcb4a3')
M['tuOlive'] = material('tuOlive', '#7f8c62', 0.85, vary='#899670', vary_scale=40, bump=0.6, bump_scale=300)
M['tuOlive2'] = material('tuOlive2', '#93a07a', 0.85, vary='#9caa84', vary_scale=40, bump=0.6, bump_scale=300)
M['tuFig'] = material('tuFig', '#55783a', 0.85, vary='#5f8341', vary_scale=40, bump=0.6, bump_scale=300)
M['tuBark'] = material('tuBark', '#6a5d4f', 0.9)


# ------------------------------------------------------------------ the plan: the lanes, the rows of houses up them, the gardens between
def nz2(x, y, f, seed):
    return mnoise.noise(Vector((x * f, y * f, seed)))


def hsh(a, b, c):
    """A steady pseudo-random number in 0..1 from three numbers."""
    return math.sin(a * 12.9898 + b * 78.233 + c * 37.719) * 43758.5453 % 1.0


def lane_x(k, y):
    """The middle of lane k at y: the lanes wander a little as they climb."""
    return LANES[k] + 1.0 * math.sin(y / 22.0 + 1.7 * k)


def height(x, y):
    return SLOPE * (y + 60.0) + 0.25 * nz2(x, y, 0.08, 1.0)


HOUSES, GARDENS = [], []                       # (box, front x, side of the lane, cells along it); (front x, y0, y1, side)
for k in range(4):
    for sd in (-1, 1):
        y = FRONT + rng.uniform(0.0, 2.5)
        while y < 60.0:
            cells = [rng.uniform(4.8, 6.0) for _ in range(rng.choice((1, 1, 2, 2, 3)))]
            w = sum(cells)
            xf = lane_x(k, y + w / 2) + sd * (1.9 + rng.uniform(0.0, 0.4))
            xb = xf + sd * rng.uniform(5.8, 6.6)
            box = (min(xf, xb), y, max(xf, xb), y + w)
            if all(PL.r(px, py) < PL.reach - 3.0 for px in (box[0], box[2]) for py in (box[1], box[3])):
                HOUSES.append((box, xf, sd, cells))
                y += w
                if rng.random() < 0.18:
                    gap = rng.uniform(2.4, 3.4)
                    GARDENS.append((xf, y, y + gap, sd))
                    y += gap
            else:
                y += 2.0

CELLS = set()                                  # two-metre squares in and round the houses: the alleys' paving
for (x0, y0, x1, y1), *_ in HOUSES:
    for i in range(int((x0 - 2.5) // 2), int((x1 + 2.5) // 2) + 1):
        for j in range(int((y0 - 2.5) // 2), int((y1 + 2.5) // 2) + 1):
            CELLS.add((i, j))


def in_village(x, y):
    return (int(x // 2), int(y // 2)) in CELLS


def on_lane(x, y, m=1.9):
    return y > FRONT - 4.0 and any(abs(x - lane_x(k, y)) < m for k in range(4))


# ------------------------------------------------------------------ the ground: the lanes' paving, the alleys, the red earth round the village
def world_h(x, y):
    return height(x / S + PL.ox, y / S + PL.oy) * S


def pick(z, nz, x, y):
    x, y = x / S + PL.ox, y / S + PL.oy
    if on_lane(x, y):
        return 0
    if in_village(x, y):
        return 1
    f = nz2(x, y, 0.09, 3.0)
    return 2 if f > 0.1 else 3 if f < -0.28 else 4


def side(z, x, y):
    """Red soil over beds of limestone and clay."""
    if z > world_h(x, y) - 0.8 * S:
        return 5
    return 7 if int((z / S + nz2(x / S, y / S, 0.05, 6.0)) // 1.4) % 2 else 6


land = ground_tile(world_h, [M['tuPave'], M['tuAlley'], M['tuGrass'], M['tuStony'], M['tuEarth'], M['tuSoil'], M['tuBed'], M['tuBed2']],
                   pick, rings=300, segs=900, side=side, side_rows=50)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
LIMBS = {}


# ------------------------------------------------------------------ small parts
def pipe(bm, pts, r0, r1, sides=8):
    """A tapering round pipe along points in the model into a shared mesh, its radii in metres."""
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = t.cross(Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))).normalized()
        b = t.cross(a)
        r = (r0 + (r1 - r0) * i / (len(pts) - 1)) * S
        rings.append([bm.verts.new(p + (a * math.cos(2 * math.pi * k / sides) + b * math.sin(2 * math.pi * k / sides)) * r) for k in range(sides)])
    for ra, rb in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new((ra[k], ra[j], rb[j], rb[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def limb(key, pts, r0, r1, sides=8):
    pipe(LIMBS.setdefault(key, bmesh.new()), pts, r0, r1, sides)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ring(x, y, r, n=28):
    return [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def turned(bm, prof, cx, cy, z, segs=14):
    """A solid of revolution from (radius, height) pairs in metres, into a shared mesh."""
    rings = [[bm.verts.new(PL.p(cx + r * math.cos(2 * math.pi * j / segs), cy + r * math.sin(2 * math.pi * j / segs), z + h)) for j in range(segs)]
             for r, h in prof]
    for ra, rb in zip(rings, rings[1:]):
        for j in range(segs):
            bm.faces.new((ra[j], ra[(j + 1) % segs], rb[(j + 1) % segs], rb[j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def cone_roof(bm, cx, cy, z0, R, H):
    """A trullo's cone of limestone slabs laid in rough courses, each course stepping in on the one under
    it, its slabs' edges standing out unevenly, their joints staggered; closed at the top."""
    n, segs = max(6, round(H / 0.42)), 44
    rings = []
    for k in range(n + 1):
        f = k / n
        r = 0.36 + (R - 0.36) * (1.0 - f) ** 0.9
        lips = [0.03 + 0.08 * hsh(k, j, cx + cy) for j in range(segs)]
        for dz in (0.0, 0.09):                                          # the course's foot, then the top of its slabs' edge
            ring_ = []
            for j in range(segs):
                a = 2 * math.pi * (j + 0.5 * (k % 2)) / segs
                rr = r * (1.0 + 0.03 * nz2(cx + 3.0 * math.cos(a), cy + 3.0 * math.sin(a), 0.5, 0.37 * k)) + lips[j]
                ring_.append(bm.verts.new(PL.p(cx + rr * math.cos(a), cy + rr * math.sin(a), z0 + H * f + dz + 0.03 * hsh(j, k, cy))))
            rings.append(ring_)
    for ra, rb in zip(rings, rings[1:]):
        for j in range(segs):
            bm.faces.new((ra[j], ra[(j + 1) % segs], rb[(j + 1) % segs], rb[j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


PINNACLES = [                                  # the pinnacles' shapes: a ball, a bell, a disc and ball, a spinning top
    [(0.36, 0.0), (0.36, 0.3), (0.42, 0.34), (0.42, 0.42), (0.14, 0.46), (0.12, 0.62), (0.24, 0.72), (0.27, 0.86), (0.22, 1.0), (0.1, 1.08), (0.02, 1.1)],
    [(0.36, 0.0), (0.36, 0.3), (0.42, 0.34), (0.42, 0.42), (0.12, 0.46), (0.14, 0.6), (0.3, 0.7), (0.32, 0.8), (0.12, 0.95), (0.08, 1.2), (0.02, 1.25)],
    [(0.36, 0.0), (0.36, 0.3), (0.42, 0.34), (0.42, 0.42), (0.12, 0.46), (0.12, 0.62), (0.36, 0.66), (0.36, 0.74), (0.12, 0.78), (0.12, 0.9), (0.22, 0.98), (0.02, 1.08)],
    [(0.36, 0.0), (0.36, 0.3), (0.42, 0.34), (0.42, 0.42), (0.1, 0.46), (0.3, 0.75), (0.08, 1.05), (0.02, 1.2)]]


def symbol(cx, cy, z0, R, H, kind, a):
    """A whitewashed symbol painted on the cone's side facing the plan angle a: a cross, a ringed cross or
    a three-pronged sign."""
    bm = K.bm('white')
    f = 0.4
    r = 0.36 + (R - 0.36) * (1.0 - f) ** 0.9 + 0.13
    ca, sa, ln = math.cos(a), math.sin(a), math.hypot(R, H)
    t, d, nn = Vector((-sa, ca, 0.0)), Vector((-ca * R / ln, -sa * R / ln, H / ln)), Vector((ca * H / ln, sa * H / ln, R / ln))
    c = Vector((cx + ca * r, cy + sa * r, z0 + H * f))

    def plate(u, v, w, l):
        vs = [bm.verts.new(PL.p(*(c + t * (u + su * w / 2) + d * (v + sv * l / 2) + nn * sn))) for sn in (0.0, 0.05)
              for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for q in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
            bm.faces.new([vs[i] for i in q])

    if kind == 0:
        plate(0.0, 0.0, 0.24, 1.5)
        plate(0.0, 0.25, 1.0, 0.24)
    elif kind == 1:
        plate(0.0, 0.0, 0.22, 1.3)
        plate(0.0, 0.0, 1.0, 0.22)
        for i in range(10):
            plate(0.62 * math.cos(2 * math.pi * i / 10), 0.62 * math.sin(2 * math.pi * i / 10), 0.3, 0.3)
    else:
        plate(0.0, 0.0, 0.22, 1.5)
        plate(0.0, -0.45, 1.0, 0.22)
        for u in (-0.45, 0.45):
            plate(u, -0.15, 0.2, 0.6)


# ------------------------------------------------------------------ the trulli
DOORS = ('doorBrown', 'doorGreen', 'doorBlue')
CLOTHS = ('cloth1', 'cloth2', 'cloth3', 'cloth4')
CAM = math.radians(250.0)                      # the plan angle towards the camera, where the painted symbols face
for (x0, y0, x1, y1), xf, sd, cells in HOUSES:
    zb = height(xf, (y0 + y1) / 2)
    zt = zb + rng.uniform(2.7, 3.4)
    xc, dep = (x0 + x1) / 2, x1 - x0
    roof_key = rng.choice(('roofA', 'roofB', 'roofC'))
    if len(cells) == 1 and rng.random() < 0.3:                          # a round trullo standing on its own
        R = min(cells[0], dep) / 2 - 0.2
        yc = y0 + cells[0] / 2
        K.solid('white', ring(xc, yc, R + 0.2), zb - 1.6, zt)
        K.band('white', ring(xc, yc, R + 0.2), zt - 0.3, zt, 0.12)
        cones, front = [(xc, yc, R - 0.25)], xc - sd * (R + 0.2)
    else:
        K.box('white', x0, y0, x1, y1, zb - 1.6, zt)
        K.band('white', rect(x0, y0, x1, y1), zt - 0.3, zt, 0.12)
        cones, front, yy = [], xf, y0
        for c in cells:
            if len(cells) > 1 and rng.random() < 0.2:                   # a flat roof terrace behind its parapet
                for bx0, by0, bx1, by1 in ((x0, yy, x1, yy + 0.25), (x0, yy + c - 0.25, x1, yy + c), (x0, yy, x0 + 0.25, yy + c), (x1 - 0.25, yy, x1, yy + c)):
                    K.box('white', bx0, by0, bx1, by1, zt, zt + 0.55)
            else:
                cones.append((xc, yy + c / 2, min(c, dep) / 2 - 0.4))
            yy += c
    for cx, cy, R in cones:
        H = R * rng.uniform(1.5, 1.8)
        cone_roof(K.bm(roof_key), cx, cy, zt, R, H)
        turned(K.bm('white'), rng.choice(PINNACLES), cx, cy, zt + H + 0.05)
        if rng.random() < 0.35:
            symbol(cx, cy, zt, R, H, rng.randrange(3), CAM + rng.uniform(-0.3, 0.3))
    yd = y0 + cells[0] / 2                                              # the door, in the first cell, facing the lane
    K.opening(rng.choice(DOORS), front, yd, zb, 1.05, 2.05, -sd, 0, 'round', 0.35)
    shop = len(cells) > 1 and rng.random() < 0.45
    for yw in [y0 + sum(cells[:i]) + cells[i] / 2 for i in range(1, len(cells))] + ([] if shop else [yd + 1.6]):
        K.window(front, yw, zb + 1.0, 0.6, 0.75, -sd, 0, 'rect', frame='white', glass='glass', sill=True, bars=False, depth=0.3)
    if shop:                                                            # a souvenir shop: cloths hung by its door, a table of wares
        for yy in (yd + 0.9, yd - 1.7):
            xa, xz = sorted((front - sd * 0.03, front - sd * 0.14))
            K.box(rng.choice(CLOTHS), xa, yy, xz, yy + 0.8, zb + 0.4, zb + 1.85)
        xa, xz = sorted((front - sd * 0.5, front - sd * 1.2))
        K.box('wood', xa, yd + 1.9, xz, yd + 3.1, zb, zb + 0.8)
        for i in range(4):
            K.blob('wares', (xa + xz) / 2 + rng.uniform(-0.15, 0.15), yd + 2.1 + 0.27 * i, zb + 0.92, 0.14)
    if rng.random() < 0.55:                                             # a chimney at a back corner
        cxk = x1 - 0.9 if sd > 0 else x0 + 0.1
        cyk = y1 - 1.0 if rng.random() < 0.5 else y0 + 0.2
        K.box('white', cxk, cyk, cxk + 0.8, cyk + 0.8, zt - 0.2, zt + 1.7)
        K.box('white', cxk - 0.15, cyk - 0.15, cxk + 0.95, cyk + 0.95, zt + 1.7, zt + 1.85)
        K.opening('shade', cxk + 0.4, cyk, zt + 1.15, 0.4, 0.3, 0, -1, 'rect', 0.2)

# ------------------------------------------------------------------ the gardens behind low white walls, each with a fig tree
CROWNS = {'tuFig': [], 'tuOlive': [], 'tuOlive2': []}
for xf, ya, yb, sd in GARDENS:
    zb = height(xf, (ya + yb) / 2)
    xa, xz = sorted((xf, xf + sd * 0.4))
    K.box('white', xa, ya, xz, yb, zb - 0.4, zb + 1.1)
    tx, ty = xf + sd * 3.2, (ya + yb) / 2
    CROWNS['tuFig'].append((PL.p(tx, ty, zb + 2.8), 1.7 * S, 0.8))
    CROWNS['tuFig'].append((PL.p(tx + 0.6 * sd, ty + 0.4, zb + 3.3), 1.2 * S, 0.8))
    limb('tuBark', [PL.p(tx, ty, zb - 0.2), PL.p(tx + 0.2, ty, zb + 1.4), PL.p(tx, ty + 0.2, zb + 2.6)], 0.2, 0.1, 6)

# ------------------------------------------------------------------ the lanes' steps
for k in range(4):
    for i in range(16):
        y = FRONT + 7.5 * i
        xl = lane_x(k, y)
        if PL.r(xl, y) < PL.reach - 3.0:
            h = height(xl, y)
            K.box('pave', xl - 1.9, y, xl + 1.9, y + 0.32, h - 0.3, h + 0.14)


# ------------------------------------------------------------------ below the village: dry-stone walls and olive trees in groups
def drywall(pts):
    """A dry-stone wall along points, broken where it meets a lane, kept inside the base."""
    bm = K.bm('dry')
    prof = [(-0.5, -0.3), (0.5, -0.3), (0.38, 0.9), (0.2, 1.1), (-0.2, 1.1), (-0.38, 0.9)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        if max(PL.r(ax, ay), PL.r(bx, by)) > PL.reach - 2.5 or on_lane(ax, ay, 2.6) or on_lane(bx, by, 2.6):
            continue
        ln = math.hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / ln, (bx - ax) / ln
        ha, hb = height(ax, ay), height(bx, by)
        va = [bm.verts.new(PL.p(ax + nx * o, ay + ny * o, ha + z)) for o, z in prof]
        vb = [bm.verts.new(PL.p(bx + nx * o, by + ny * o, hb + z)) for o, z in prof]
        for j in range(len(prof)):
            q = (j + 1) % len(prof)
            bm.faces.new((va[j], va[q], vb[q], vb[j]))
        bm.faces.new(va)
        bm.faces.new(list(reversed(vb)))


drywall([(-52.0 + 1.5 * i, FRONT - 5.0 + 1.2 * math.sin(i * 0.17)) for i in range(70)])
for x in (-41.0, -20.0, 20.0, 41.0):
    drywall([(x + 0.8 * math.sin(i * 0.4), FRONT - 5.0 - 1.5 * i) for i in range(12)])


def country(x, y, m):
    """Whether (x, y) is open country with m metres to spare: off the lanes and out of the village, inside
    the base, and not straight below the village where it would hide the houses."""
    if PL.r(x, y) > PL.reach - m - 1.0 or on_lane(x, y, 1.9 + m) or in_village(x, y):
        return False
    return not (y < FRONT and abs(x) < 20.0)


def olive(x, y, s):
    """A gnarled olive: its trunk twisting and splitting into leaning limbs, its silvery crown in soft clumps."""
    g = height(x, y)
    key = rng.choice(('tuOlive', 'tuOlive2'))
    lean = rng.uniform(0.0, 2 * math.pi)
    for i in range(rng.choice((2, 3))):
        a = lean + 2.1 * i + rng.uniform(-0.4, 0.4)
        dx, dy = math.cos(a), math.sin(a)
        limb('tuBark', [PL.p(x, y, g - 0.2), PL.p(x + 0.25 * dx + rng.uniform(-0.15, 0.15), y + 0.25 * dy + rng.uniform(-0.15, 0.15), g + 0.7 * s),
                        PL.p(x + 0.8 * dx * s, y + 0.8 * dy * s, g + 1.5 * s), PL.p(x + 1.3 * dx * s, y + 1.3 * dy * s, g + 2.2 * s)], 0.3 * s, 0.1 * s, 7)
        CROWNS[key].append((PL.p(x + 1.4 * dx * s, y + 1.4 * dy * s, g + 2.7 * s), 1.5 * s * S, 0.7))
    CROWNS[key].append((PL.p(x, y, g + 3.0 * s), 1.6 * s * S, 0.7))


GROVES, TREES = [], []
for _ in range(4000):
    if len(GROVES) == 10:
        break
    cx, cy = rng.uniform(-PL.reach, PL.reach) + PL.ox, rng.uniform(-PL.reach, PL.reach) + PL.oy
    if country(cx, cy, 3.0) and all(math.hypot(cx - a, cy - b) > 11.0 for a, b in GROVES):
        GROVES.append((cx, cy))
for cx, cy in GROVES:
    for _ in range(rng.randint(3, 6)):
        x, y = cx + rng.uniform(-6.0, 6.0), cy + rng.uniform(-6.0, 6.0)
        if country(x, y, 2.5) and all(math.hypot(x - a, y - b) > 4.8 for a, b in TREES):
            TREES.append((x, y))
            olive(x, y, rng.uniform(0.85, 1.15))
for key, blobs in CROWNS.items():
    blob_cloud(key + 'Crowns', M[key], blobs, subdivisions=2)

# ------------------------------------------------------------------ visitors in the lanes
spots = []
for _ in range(44):
    k, y = rng.randrange(4), rng.uniform(FRONT, 45.0)
    x = lane_x(k, y) + rng.uniform(-1.0, 1.0)
    if PL.r(x, y) < PL.reach - 3.0:
        spots.append((x, y, height(x, y)))
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1797)

K.build({'white': M['tuWhite'], 'roofA': M['tuRoofA'], 'roofB': M['tuRoofB'], 'roofC': M['tuRoofC'], 'doorBrown': M['tuDoorBrown'],
         'doorGreen': M['tuDoorGreen'], 'doorBlue': M['tuDoorBlue'], 'cloth1': M['tuCloth1'], 'cloth2': M['tuCloth2'], 'cloth3': M['tuCloth3'],
         'cloth4': M['tuCloth4'], 'wood': M['tuWood'], 'wares': M['tuWares'], 'pave': M['tuStep'], 'shade': M['tuShade'], 'glass': M['glass'],
         'dry': M['tuDry']})
for key, bm in LIMBS.items():
    finish(key + 'Limbs', bm, M[key], smooth_sides=True)

# laid out with the hill rising to the north: turned a little so the lanes climb away from the viewer
R = Matrix.Rotation(math.radians(-25.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('trulli')
