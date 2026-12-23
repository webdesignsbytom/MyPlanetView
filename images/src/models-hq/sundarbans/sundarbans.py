# The Sundarbans in the high-quality look (hq.py, parts.py), laid out in metres: the mangrove forest on
# the bank of a broad tidal river, silty grey-green water, at low tide; banks of wet grey-brown mud
# bristling with the trees' breathing roots (pneumatophores); the mangroves along the bank standing on
# their arching stilt roots, the taller sundari and gewa trees behind in a dense dark canopy, and clumps
# of golpata (nipa palm) fronds rising from the mud; a narrow creek winding back into the forest; a Bengal
# tiger padding along the mud, orange with its black stripes; spotted deer (chital) at the creek mouth, a
# stag with his antlers; a forest watchtower of concrete rising over the canopy, visitors on its roofed
# top, reached by a raised wooden walkway from a landing on the bank; and a wooden country boat with its
# curved thatched canopy, its boatman poling it along.
# The ground is one piece with the base (ground_tile): the river runs out over the edge.
# Run: blender -b --factory-startup -P sundarbans.py -- sundarbans-1024.png 1024 sundarbans.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
PL = Plan(0.08)
S = PL.S
rng = random.Random(2203)

AS = 1.5                          # animals drawn larger than life, as the people are, so they read beside them

M['sbMudWet'] = material('sbMudWet', '#5b5044', 0.25, vary='#524739', vary_scale=12, bump=0.3, bump_scale=300, coat=0.2)
M['sbMud'] = material('sbMud', '#6f6353', 0.5, vary='#655a4a', vary_scale=10, bump=0.5, bump_scale=300)
M['sbFloor'] = material('sbFloor', '#7a6d55', 0.9, vary='#7d7a55', vary_scale=10, bump=0.6, bump_scale=300)
M['sbSide1'] = material('sbSide1', '#5e5344', 0.95, vary='#54493b', vary_scale=20, bump=0.4, bump_scale=300)
M['sbSide2'] = material('sbSide2', '#4d4337', 0.95, vary='#443b30', vary_scale=20, bump=0.4, bump_scale=300)
M['sbRiverCut'] = material('sbRiverCut', '#56604f', 0.3, vary='#5c6655', vary_scale=8, coat=0.2)
M['sbBark'] = material('sbBark', '#7a6855', 0.9, vary='#6c5c4a', vary_scale=40, bump=0.6, bump_scale=200)
M['sbRoot'] = material('sbRoot', '#8a7660', 0.85, vary='#7c6a55', vary_scale=40, bump=0.4, bump_scale=200)
M['sbPneu'] = material('sbPneu', '#8a7b65', 0.8, vary='#7a6c58', vary_scale=60)
M['sbLeaf1'] = material('sbLeaf1', '#3d6634', 0.85, vary='#47723a', vary_scale=40, bump=0.6, bump_scale=300)
M['sbLeaf2'] = material('sbLeaf2', '#46703a', 0.85, vary='#517b40', vary_scale=40, bump=0.6, bump_scale=300)
M['sbLeaf3'] = material('sbLeaf3', '#5d8442', 0.85, vary='#6a8f4a', vary_scale=40, bump=0.6, bump_scale=300)
M['sbLeaf4'] = material('sbLeaf4', '#6f8a44', 0.85, vary='#7c9650', vary_scale=40, bump=0.6, bump_scale=300)
M['sbGolpata'] = material('sbGolpata', '#4f8338', 0.7, vary='#5c9040', vary_scale=20)
M['sbConcrete'] = material('sbConcrete', '#d3cfc4', 0.85, vary='#c6c1b5', vary_scale=20, bump=0.3, bump_scale=200)
M['sbRoofGreen'] = material('sbRoofGreen', '#3f6b4c', 0.6)
M['sbRail'] = material('sbRail', '#3f6b4c', 0.5)
M['sbPlank'] = material('sbPlank', '#8a6e50', 0.85, vary='#7a6046', vary_scale=30, bump=0.3, bump_scale=200)
M['sbPost'] = material('sbPost', '#5e4e3e', 0.85)
M['sbHull'] = material('sbHull', '#6e5640', 0.8, vary='#5f4935', vary_scale=30, bump=0.3, bump_scale=200)
M['sbHullDark'] = material('sbHullDark', '#3d3128', 0.7)
M['sbCanopy'] = thatch('sbCanopy', '#9c8458', '#6f5a3a')
M['sbPole'] = material('sbPole', '#a08660', 0.8)
M['sbEye'] = material('sbEye', '#1a1714', 0.3)
M['sbWhite'] = material('sbWhite', '#ece6da', 0.7)
M['sbAntler'] = material('sbAntler', '#8a7a64', 0.7)


def river(name):
    """The tidal river: glossy, rippled, silty water whose colour follows the mesh's 'depth', a
    muddy brown at the bank, grey-green out in the stream."""
    mat = material(name, '#5a6052', 0.18, bump=0.08, bump_scale=50, coat=0.15)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    att = n.new('ShaderNodeAttribute')
    att.attribute_name = 'depth'
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin('#6f6852')
    els[1].position, els[1].color = 1.0, lin('#46554a')
    els.new(0.3).color = lin('#5a6052')
    l.new(att.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


def coat(name, base, mark, kind, size_m, heading=0.0, rough=0.7):
    """An animal's coat: a tiger's black stripes across its body (wave bands turned to run across
    `heading`), or a chital's white spots (voronoi cells), `size_m` apart."""
    mat = material(name, base, rough)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    coord = n.new('ShaderNodeTexCoord')
    mapping = n.new('ShaderNodeMapping')
    mapping.inputs['Rotation'].default_value = (0.0, 0.0, -heading)
    l.new(coord.outputs['Object'], mapping.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    els = ramp.color_ramp.elements
    if kind == 'stripes':
        tex = n.new('ShaderNodeTexWave')
        tex.inputs['Scale'].default_value = 0.314 / (size_m * S)
        tex.inputs['Distortion'].default_value = 5.0
        tex.inputs['Detail'].default_value = 2.0
        l.new(mapping.outputs['Vector'], tex.inputs['Vector'])
        l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
        els[0].position, els[0].color = 0.0, lin(base)
        els[1].position, els[1].color = 0.78, lin(mark)
    else:
        tex = n.new('ShaderNodeTexVoronoi')
        tex.inputs['Scale'].default_value = 1.0 / (size_m * S)
        l.new(mapping.outputs['Vector'], tex.inputs['Vector'])
        l.new(tex.outputs['Distance'], ramp.inputs['Fac'])
        els[0].position, els[0].color = 0.0, lin(mark)
        els[1].position, els[1].color = 0.22, lin(base)
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['sbRiver'] = river('sbRiver')


# ------------------------------------------------------------------ the river, the creek, the banks
def bank_y(x):
    """The far bank's water's edge."""
    return -9.5 + 0.06 * x + 1.0 * math.sin(x / 6.0)


CREEK = [(-5.0, -10.5), (-5.5, -6.5), (-7.5, -3.0), (-7.0, 1.0), (-9.0, 5.0), (-8.5, 9.0), (-10.5, 13.0), (-11.0, 18.0)]


def segment_d(x, y, a, b):
    """Distance from (x, y) to the segment a-b, and how far along it."""
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(x - ax - t * dx, y - ay - t * dy), t


def creek_d(x, y):
    """How far a point is from the creek's water (negative in it); the creek narrows as it winds in."""
    best = 99.0
    for i, (a, b) in enumerate(zip(CREEK, CREEK[1:])):
        d, t = segment_d(x, y, a, b)
        best = min(best, d - (1.9 - 0.13 * (i + t)))
    return best


def bank_d(x, y):
    """How far inland a point is from the water (negative in the river or the creek)."""
    return min(y - bank_y(x), creek_d(x, y))


def nz2(x, y, f, seed):
    return noise.noise(Vector((x * f, y * f, seed)))


def height(x, y):
    d = bank_d(x, y)
    if d < 0.0:
        return 0.0
    return 0.55 * sst(0.0, 3.5, d) + 0.3 * sst(3.5, 8.0, d) + (0.12 * nz2(x, y, 0.3, 1.0) + 0.05 * nz2(x, y, 1.1, 2.0)) * sst(0.5, 2.5, d)


def pick(z, nz, x, y):
    mx, my = x / S, y / S
    d = bank_d(mx, my)
    if d < 0.0:
        return 0
    if d < 1.0 + 0.3 * nz2(mx, my, 0.5, 3.0):
        return 1
    if d < 4.0 + 0.8 * nz2(mx, my, 0.3, 4.0):
        return 2
    return 3


def side(z, x, y):
    if z > -1.1 * S and bank_d(x / S, y / S) < 0.0:
        return 6
    return 4 if int(z / S / 0.6) % 2 == 0 else 5


land = ground_tile(lambda x, y: height(x / S, y / S) * S, [M['sbRiver'], M['sbMudWet'], M['sbMud'], M['sbFloor'], M['sbSide1'], M['sbSide2'], M['sbRiverCut']],
                   pick, rings=320, segs=1000, side=side, side_rows=10)
depth = land.data.color_attributes.new('depth', 'FLOAT_COLOR', 'POINT')
for v, c in zip(land.data.vertices, depth.data):
    k = min(1.0, max(0.0, -bank_d(v.co.x / S, v.co.y / S) / 6.0))
    c.color = (k, k, k, 1.0)
K = Kit(PL)


def pipe(bm, pts, r0, r1, sides=6):
    """A tapering round pipe along world points into a shared mesh (roots, trunks, spikes)."""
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


def rod(name, mat, p0, p1, r0, r1, segs=12):
    """A round tapering piece from p0 to p1 (world points)."""
    d = p1 - p0
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    cylinder(name, mat, r0, d.length, (0, 0, 0), segs=segs, r2=r1, matrix=Matrix.Translation(p0) @ rot)


# ------------------------------------------------------------------ the watchtower and its walkway
TOWER = (8.0, 0.5)
TW, LEVELS = 3.2, (1.8, 5.0, 8.2, 11.4)
TOP = LEVELS[-1]
tx, ty = TOWER
tz = height(tx, ty)
H = TW / 2
for sx_ in (-1, 1):
    for sy_ in (-1, 1):
        cx, cy = tx + sx_ * H, ty + sy_ * H
        K.box('concrete', cx - 0.18, cy - 0.18, cx + 0.18, cy + 0.18, tz - 0.3, tz + TOP + 2.2)
for i, lv in enumerate(LEVELS):
    K.box('concrete', tx - H - 0.18, ty - H - 0.18, tx + H + 0.18, ty + H + 0.18, tz + lv - 0.25, tz + lv)      # each landing's slab
    if i < len(LEVELS) - 1:                                                                   # a flight of stairs up to the next
        K.side_prism('concrete', tx, ty + 0.9 * (1 if i % 2 else -1), 1 if i % 2 else -1, 0, 0.9,
                     [(-1.1, tz + lv), (1.1, tz + LEVELS[i + 1] - 0.2), (1.1, tz + LEVELS[i + 1] - 0.5), (-1.1, tz + lv - 0.3)])
    for zr in (0.45, 0.95):                                                                   # rails round each landing
        z0r, z1r = tz + lv + zr, tz + lv + zr + 0.07
        K.box('rail', tx - H - 0.2, ty - H - 0.2, tx + H + 0.2, ty - H - 0.12, z0r, z1r)
        K.box('rail', tx - H - 0.2, ty + H + 0.12, tx + H + 0.2, ty + H + 0.2, z0r, z1r)
        K.box('rail', tx - H - 0.2, ty - H - 0.2, tx - H - 0.12, ty + H + 0.2, z0r, z1r)
        K.box('rail', tx + H + 0.12, ty - H - 0.2, tx + H + 0.2, ty + H + 0.2, z0r, z1r)
EAVE = H + 0.7
K.box('roof', tx - EAVE, ty - EAVE, tx + EAVE, ty + EAVE, tz + TOP + 2.2, tz + TOP + 2.35)
roof = bmesh.new()                                                                            # the hipped roof, to a point
corners = [roof.verts.new(PL.p(tx + ax * EAVE, ty + ay * EAVE, tz + TOP + 2.35)) for ax, ay in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
apex = roof.verts.new(PL.p(tx, ty, tz + TOP + 3.5))
for k in range(4):
    roof.faces.new((corners[k], corners[(k + 1) % 4], apex))
roof.faces.new(list(reversed(corners)))
finish('sbTowerRoof', roof, M['sbRoofGreen'], smooth_sides=False)

WZ = tz + LEVELS[0]                                                    # the raised walkway from the landing to the tower's first floor
wx0, wy0, wy1 = 8.6, bank_y(8.6) + 0.3, ty - H
K.box('plank', wx0 - 0.7, wy0, wx0 + 0.7, wy1, WZ - 0.12, WZ)
K.box('plank', wx0 - 1.2, wy0 - 1.8, wx0 + 1.2, wy0, WZ - 0.12, WZ)                         # the landing stage over the water
for side_ in (-0.68, 0.68):
    K.box('rail', wx0 + side_ - 0.03, wy0, wx0 + side_ + 0.03, wy1, WZ + 0.85, WZ + 0.92)
y = wy0 - 1.6
while y < wy1:
    for side_ in (-0.62, 0.62):
        zb = min(height(wx0 + side_, y), 0.0) - 0.4
        cylinder(f'sbWalkPost{y:.1f}{side_}', M['sbPost'], 0.08 * S, (WZ - zb) * S, PL.p(wx0 + side_, y, zb), segs=8)
    y += 1.6


# ------------------------------------------------------------------ the mangroves
TRUNKS, ROOTS = bmesh.new(), bmesh.new()
CROWNS = {'sbLeaf1': [], 'sbLeaf2': [], 'sbLeaf3': [], 'sbLeaf4': []}


def clear_of_works(x, y, gap):
    """Away from the tower, the walkway and the rim."""
    if math.hypot(x - tx, y - ty) < H + 1.8 + gap:
        return False
    if abs(x - wx0) < 1.3 + gap and wy0 - 2.5 < y < wy1:
        return False
    return True


def mangrove(x, y, h, r, stilts, mats, tr):
    """A mangrove: its trunk, standing (if `stilts`) on a ring of stilt roots arching out and down into
    the mud, and its crown of foliage in a few clumps."""
    z = height(x, y)
    lean = Vector((tr.uniform(-0.4, 0.4), tr.uniform(-0.4, 0.4), 0.0))
    base = Vector((x, y, z + (1.1 if stilts else -0.3)))
    top = Vector((x, y, z + h * (0.8 if stilts else 0.7))) + lean
    pipe(TRUNKS, [PL.p(*base), PL.p(*((base + top) / 2)), PL.p(*top)], 0.24 + 0.02 * h, 0.14, 7)
    if stilts:
        for k in range(stilts):
            a = 2 * math.pi * k / stilts + tr.uniform(-0.3, 0.3)
            hr = tr.uniform(1.4, 2.4)
            reach = tr.uniform(1.0, 1.7)
            pts = []
            for t in (0.0, 0.25, 0.5, 0.75, 1.0):
                pts.append(PL.p(x + math.cos(a) * reach * t, y + math.sin(a) * reach * t, z + hr * (1 - t * t) - 0.15 * t))
            pipe(ROOTS, pts, 0.07, 0.06, 5)
    for k in range(tr.randint(6, 8)):                                    # a broad crown of clumps
        a = tr.uniform(0, 2 * math.pi)
        far = r * tr.uniform(0.2, 0.6)
        CROWNS[tr.choice(mats)].append((PL.p(top.x + math.cos(a) * far, top.y + math.sin(a) * far, top.z + h * tr.uniform(-0.12, 0.14)), r * tr.uniform(0.45, 0.62) * S, 0.55))
    for k in range(0 if stilts else 3):                                   # inland trees: a skirt of lower clumps
        a = 2 * math.pi * k / 3 + tr.uniform(-0.5, 0.5)
        CROWNS[tr.choice(mats)].append((PL.p(top.x + math.cos(a) * r * 0.5, top.y + math.sin(a) * r * 0.5, top.z - h * 0.2), r * 0.45 * S, 0.6))
    CROWNS[mats[0]].append((PL.p(top.x, top.y, top.z + h * 0.18), r * 0.55 * S, 0.55))


TREES = []
tries = 0
while tries < 6000:
    tries += 1
    x, y = rng.uniform(-18.0, 18.0), rng.uniform(-14.0, 18.0)
    d = bank_d(x, y)
    edge = d < 4.5
    r = rng.uniform(2.0, 2.5) if edge else rng.uniform(2.6, 3.3)
    if d < 1.8 or PL.r(x, y) > PL.reach - 1.3 * r - 0.8 or not clear_of_works(x, y, 0.0):
        continue
    gap = 2.6 if edge else 3.0
    if any(math.hypot(x - a, y - b) < gap for a, b in TREES):
        continue
    TREES.append((x, y))
    if edge:
        mangrove(x, y, rng.uniform(4.5, 6.5), r, rng.randint(7, 10), ('sbLeaf2', 'sbLeaf3', 'sbLeaf4'), rng)
    else:
        mangrove(x, y, rng.uniform(8.0, 11.0), r, 0, ('sbLeaf1', 'sbLeaf2', 'sbLeaf1'), rng)
placed = 0
while placed < 70:                                                       # the understory: goran shrubs between the trunks
    x, y = rng.uniform(-17.0, 17.0), rng.uniform(-10.0, 17.0)
    if bank_d(x, y) < 3.0 or PL.r(x, y) > PL.reach - 1.6 or not clear_of_works(x, y, 0.5):
        continue
    r = rng.uniform(0.6, 1.1)
    CROWNS[rng.choice(('sbLeaf3', 'sbLeaf4', 'sbLeaf2'))].append((PL.p(x, y, height(x, y) + r * 0.5), r * S, 0.7))
    placed += 1
finish('sbTrunks', TRUNKS, M['sbBark'], smooth_sides=True)
finish('sbStilts', ROOTS, M['sbRoot'], smooth_sides=True)
for mat, blobs in CROWNS.items():
    blob_cloud(mat + 'Crowns', M[mat], blobs, subdivisions=2)


def golpata(bm, x, y, tr):
    """A clump of golpata (nipa palm): long feathery fronds rising stiffly from the mud and arching out."""
    z = height(x, y) - 0.1
    for k in range(tr.randint(6, 9)):
        a = tr.uniform(0, 2 * math.pi)
        L = tr.uniform(3.0, 4.2)
        lift = tr.uniform(1.4, 2.0)
        ca, sa = math.cos(a), math.sin(a)
        prev = None
        for i in range(11):
            t = i / 10
            p = Vector((x + ca * L * 0.45 * t, y + sa * L * 0.45 * t, z + L * (lift * t - 1.1 * t * t) * 0.6))
            w = 0.38 * math.sin(math.pi * min(1.0, t * 1.1)) * min(1.0, t * 4)
            cur = [bm.verts.new(PL.p(*q)) for q in (p + Vector((-sa * w, ca * w, -0.2 * w)), p, p + Vector((sa * w, -ca * w, -0.2 * w)))]
            if prev:
                bm.faces.new((prev[0], prev[1], cur[1], cur[0]))
                bm.faces.new((prev[1], prev[2], cur[2], cur[1]))
            prev = cur


TIGER = (-1.5, bank_y(-1.5) + 1.5)
DEER = [(-11.0, -9.1, 200, False, False), (-12.8, -8.0, 150, True, True), (-9.6, -7.6, 230, False, True), (-13.5, -10.2, 170, False, False)]
fronds = bmesh.new()
placed = 0
while placed < 12:
    x, y = rng.uniform(-17.0, 17.0), rng.uniform(-12.0, 16.0)
    d = bank_d(x, y)
    if not 0.6 < d < 2.2 or PL.r(x, y) > PL.reach - 2.6 or not clear_of_works(x, y, 1.0):
        continue
    if math.hypot(x - TIGER[0], y - TIGER[1]) < 4.0 or any(math.hypot(x - a, y - b) < 3.0 for a, b, *_ in DEER):
        continue
    golpata(fronds, x, y, rng)
    placed += 1
finish('sbGolpata', fronds, M['sbGolpata'], smooth_sides=False)

spikes = bmesh.new()
placed = 0
while placed < 2600:
    x, y = rng.uniform(-18.5, 18.5), rng.uniform(-15.0, 18.5)
    d = bank_d(x, y)
    if d < 0.25 or PL.r(x, y) > PL.reach - 0.3 or (d > 5.0 and rng.random() < 0.75):
        continue
    if math.hypot(x - TIGER[0], y - TIGER[1]) < 1.6:
        continue
    z = height(x, y) - 0.05
    h = rng.uniform(0.25, 0.5)
    lx, ly = rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05)
    pipe(spikes, [PL.p(x, y, z), PL.p(x + lx, y + ly, z + h)], 0.045, 0.012, 4)
    placed += 1
finish('sbPneumatophores', spikes, M['sbPneu'], smooth_sides=False)


# ------------------------------------------------------------------ the tiger and the deer
TIG = [  # (along the body from the nose, half-width, half-height, height of the middle above the ground)
    (0.0, 0.06, 0.06, 0.74), (0.08, 0.12, 0.1, 0.77), (0.2, 0.17, 0.15, 0.81), (0.32, 0.18, 0.16, 0.81), (0.45, 0.16, 0.17, 0.77),
    (0.62, 0.21, 0.25, 0.7), (0.9, 0.2, 0.23, 0.68), (1.2, 0.18, 0.21, 0.67), (1.48, 0.2, 0.23, 0.69), (1.68, 0.16, 0.19, 0.71), (1.78, 0.07, 0.09, 0.75)]
TH = math.radians(195)
M['sbTiger'] = coat('sbTiger', '#c8732c', '#1d1915', 'stripes', 0.22, TH)


def loft(name, mat, secs, x, y, z0, heading, n=14, belly=0.8):
    """A body lofted round its spine: sections (along, half-width, half-height, height of the middle)."""
    fx, fy = math.cos(heading), math.sin(heading)
    sx, sy = -fy, fx
    bm = bmesh.new()
    rings = []
    for s, hw, hh, zc in secs:
        px, py = x - fx * s * AS, y - fy * s * AS
        rings.append([bm.verts.new(PL.p(px + sx * hw * AS * math.cos(2 * math.pi * k / n), py + sy * hw * AS * math.cos(2 * math.pi * k / n),
                                        z0 + zc * AS + hh * AS * math.sin(2 * math.pi * k / n) * (belly if math.sin(2 * math.pi * k / n) < 0 else 1.0))) for k in range(n)])
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a_[k], a_[j], b_[j], b_[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    finish(name, bm, mat, smooth_all=True)
    return fx, fy, sx, sy


EYES, WHITES = [], []
x, y = TIGER
z0 = height(x, y)
fx, fy, sx, sy = loft('sbTigerBody', M['sbTiger'], TIG, x, y, z0, TH)
for along, side_, stride in ((0.6, 1, 0.18), (0.6, -1, -0.12), (1.5, 1, -0.15), (1.5, -1, 0.16)):   # legs mid-stride
    px, py = x - fx * along * AS, y - fy * along * AS
    hip = PL.p(px + sx * side_ * 0.12 * AS, py + sy * side_ * 0.12 * AS, z0 + 0.6 * AS)
    knee = PL.p(px + sx * side_ * 0.13 * AS + fx * stride * 0.4 * AS, py + sy * side_ * 0.13 * AS + fy * stride * 0.4 * AS, z0 + 0.3 * AS)
    paw = PL.p(px + sx * side_ * 0.13 * AS + fx * stride * AS, py + sy * side_ * 0.13 * AS + fy * stride * AS, z0 + 0.04 * AS)
    rod(f'sbTigerLeg{along}{side_}a', M['sbTiger'], hip, knee, 0.085 * AS * S, 0.07 * AS * S)
    rod(f'sbTigerLeg{along}{side_}b', M['sbTiger'], knee, paw, 0.07 * AS * S, 0.06 * AS * S)
    WHITES.append((paw + Vector((fx, fy, 0)) * 0.04 * AS * S, 0.075 * AS * S, 0.5))
px, py = x - fx * 1.76 * AS, y - fy * 1.76 * AS
tail = [PL.p(px - fx * d_ * AS, py - fy * d_ * AS, z0 + h_ * AS) for d_, h_ in ((0.0, 0.74), (0.3, 0.55), (0.6, 0.36), (0.85, 0.3), (1.0, 0.4))]
tube('sbTigerTail', M['sbTiger'], tail, 0.045 * AS * S)
for side_ in (1, -1):
    px, py = x - fx * 0.26 * AS, y - fy * 0.26 * AS
    EYES.append((PL.p(px + sx * side_ * 0.12 * AS + fx * 0.05 * AS, py + sy * side_ * 0.12 * AS + fy * 0.05 * AS, z0 + 0.88 * AS), 0.022 * AS * S, 1.0))
    WHITES.append((PL.p(px + sx * side_ * 0.07 * AS + fx * 0.17 * AS, py + sy * side_ * 0.07 * AS + fy * 0.17 * AS, z0 + 0.74 * AS), 0.07 * AS * S, 0.8))
    ear = PL.p(x - fx * 0.32 * AS + sx * side_ * 0.12 * AS, y - fy * 0.32 * AS + sy * side_ * 0.12 * AS, z0 + 0.95 * AS)
    EYES.append((ear, 0.05 * AS * S, 0.5))

DEER_BODY = [(0.0, 0.1, 0.12, 0.8), (0.15, 0.15, 0.19, 0.78), (0.5, 0.15, 0.19, 0.77), (0.85, 0.14, 0.18, 0.8), (1.0, 0.07, 0.09, 0.84)]
for k, (x, y, a, stag, grazing) in enumerate(DEER):
    hd = math.radians(a)
    mat = coat(f'sbChital{k}', '#a9643a', '#efe6d6', 'spots', 0.1, hd)
    z0 = height(x, y)
    fx, fy, sx, sy = loft(f'sbChital{k}', mat, DEER_BODY, x, y, z0, hd, 12)
    for along, side_ in ((0.1, 1), (0.1, -1), (0.88, 1), (0.88, -1)):
        px, py = x - fx * along * AS, y - fy * along * AS
        rod(f'sbChital{k}Leg{along}{side_}', mat, PL.p(px + sx * side_ * 0.08 * AS, py + sy * side_ * 0.08 * AS, z0 + 0.68 * AS),
            PL.p(px + sx * side_ * 0.08 * AS, py + sy * side_ * 0.08 * AS, z0 - 0.02), 0.04 * AS * S, 0.025 * AS * S, 8)
    neck = PL.p(x + fx * 0.02 * AS, y + fy * 0.02 * AS, z0 + 0.88 * AS)
    if grazing:
        head0 = PL.p(x + fx * 0.38 * AS, y + fy * 0.38 * AS, z0 + 0.35 * AS)
        nose = PL.p(x + fx * 0.55 * AS, y + fy * 0.55 * AS, z0 + 0.08 * AS)
    else:
        head0 = PL.p(x + fx * 0.22 * AS, y + fy * 0.22 * AS, z0 + 1.28 * AS)
        nose = PL.p(x + fx * 0.46 * AS, y + fy * 0.46 * AS, z0 + 1.16 * AS)
    rod(f'sbChital{k}Neck', mat, neck, head0, 0.075 * AS * S, 0.06 * AS * S, 10)
    rod(f'sbChital{k}Head', mat, head0, nose, 0.065 * AS * S, 0.032 * AS * S, 10)
    for side_ in (1, -1):
        EYES.append((head0 + Vector((sx * side_, sy * side_, 0)) * 0.05 * AS * S + (nose - head0) * 0.25, 0.018 * AS * S, 1.0))
        ear0 = head0 + Vector((sx * side_ * 0.05 * AS * S, sy * side_ * 0.05 * AS * S, 0.04 * AS * S))
        ear = bmesh.new()
        ear.faces.new([ear.verts.new(p) for p in (ear0 - Vector((fx, fy, 0)) * 0.04 * AS * S, ear0 + Vector((fx, fy, 0)) * 0.04 * AS * S,
                                                  ear0 + Vector((sx * side_, sy * side_, 0.5)) * 0.14 * AS * S)])
        finish(f'sbChital{k}Ear{side_}', ear, mat, smooth_sides=False)
        if stag:                                                          # three-tined antlers sweeping up and back
            base = head0 + Vector((sx * side_ * 0.03 * AS * S, sy * side_ * 0.03 * AS * S, 0.05 * AS * S))
            beam = [base + Vector((-fx * u * 0.25 + sx * side_ * u * 0.12, -fy * u * 0.25 + sy * side_ * u * 0.12, u * 0.75)) * AS * S for u in (0.0, 0.25, 0.5, 0.75)]
            tube(f'sbChital{k}Antler{side_}', M['sbAntler'], beam, 0.014 * AS * S)
            for u in (0.15, 0.5):
                b0 = base + Vector((-fx * u * 0.25 + sx * side_ * u * 0.12, -fy * u * 0.25 + sy * side_ * u * 0.12, u * 0.75)) * AS * S
                rod(f'sbChital{k}Tine{side_}{u}', M['sbAntler'], b0, b0 + Vector((fx * 0.12, fy * 0.12, 0.1)) * AS * S, 0.012 * AS * S, 0.006 * AS * S, 6)
    px, py = x - fx * 1.0 * AS, y - fy * 1.0 * AS
    WHITES.append((PL.p(px, py, z0 + 0.8 * AS), 0.05 * AS * S, 1.2))
blob_cloud('sbEyes', M['sbEye'], EYES, subdivisions=1)
blob_cloud('sbWhites', M['sbWhite'], WHITES, subdivisions=1)


# ------------------------------------------------------------------ the country boat
def nouka(name, x, y, a, L, Bm):
    """A wooden country boat: a long narrow hull sweeping up to a high bow and stern, a dark rubbing
    strake along its sheer, and its curved thatched canopy amidships."""
    ca, sa = math.cos(a), math.sin(a)
    hull, strake = bmesh.new(), bmesh.new()
    secs, tops = [], []
    for i in range(21):
        s = i / 20
        u = (s - 0.5) * L
        e = abs(2 * s - 1)
        half = max(0.04, Bm / 2 * (1 - e ** 2.2))
        sheer = 0.45 + 0.9 * e ** 3
        keel = -0.3 + 0.7 * e ** 3
        prof = [(-half, sheer - 0.1), (-half * 0.85, (sheer + keel) / 2), (0.0, keel), (half * 0.85, (sheer + keel) / 2), (half, sheer - 0.1)]
        secs.append([hull.verts.new(PL.p(x + ca * u - sa * v, y + sa * u + ca * v, w)) for v, w in prof])
        tops.append([strake.verts.new(PL.p(x + ca * u - sa * v * 1.03, y + sa * u + ca * v * 1.03, w)) for v, w in ((-half, sheer - 0.12), (-half, sheer),
                                                                                                                    (half, sheer), (half, sheer - 0.12))])
    for s0, s1 in zip(secs, secs[1:]):
        for j in range(4):
            hull.faces.new((s0[j], s1[j], s1[j + 1], s0[j + 1]))
    for s0, s1 in zip(tops, tops[1:]):
        for j in range(3):
            if j != 1:
                strake.faces.new((s0[j], s1[j], s1[j + 1], s0[j + 1]))
    finish(name, hull, M['sbHull'], smooth_sides=True)
    finish(name + 'Strake', strake, M['sbHullDark'], smooth_sides=True)
    K.turned_box('plank', x, y, L * 0.5, Bm * 0.6, 0.15, 0.22, a)
    canopy = bmesh.new()
    arcs = []
    for u in (-0.15 * L, 0.12 * L):
        arcs.append([canopy.verts.new(PL.p(x + ca * u - sa * Bm * 0.48 * math.cos(t), y + sa * u + ca * Bm * 0.48 * math.cos(t), 0.3 + 1.0 * math.sin(t)))
                     for t in [math.pi * k / 10 for k in range(11)]])
    for k in range(10):
        canopy.faces.new((arcs[0][k], arcs[1][k], arcs[1][k + 1], arcs[0][k + 1]))
    finish(name + 'Canopy', canopy, M['sbCanopy'], smooth_sides=True)


BOAT = (-1.0, -13.4, math.radians(12))
nouka('sbBoat', *BOAT, 7.5, 1.5)
bx, by, ba = BOAT
stern = (bx - math.cos(ba) * 2.9, by - math.sin(ba) * 2.9)
rod('sbPole', M['sbPole'], PL.p(stern[0] - 0.9, stern[1] - 0.6, -1.0), PL.p(stern[0] + 0.25, stern[1] + 0.15, 3.4), 0.035 * S, 0.03 * S, 6)

# ------------------------------------------------------------------ the people
spots = [(stern[0], stern[1], 0.2), (tx - 0.8, ty - 0.7, tz + TOP), (tx + 0.6, ty - 0.9, tz + TOP), (tx + 0.4, ty + 0.6, tz + TOP), (wx0, wy0 - 0.8, WZ),
         (wx0 - 0.2, (wy0 + wy1) / 2, WZ)]
K.people([(x, y, z) for x, y, z in spots], PL.people_scale(), seed=2203)
K.build({'concrete': M['sbConcrete'], 'rail': M['sbRail'], 'roof': M['sbRoofGreen'], 'plank': M['sbPlank']})
render('sundarbans')
