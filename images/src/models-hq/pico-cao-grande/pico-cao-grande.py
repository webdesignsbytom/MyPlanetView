# Pico Cão Grande in the high-quality look (hq.py, parts.py), laid out in metres with north up, the needle
# drawn a little smaller than life against the forest, then turned so it is seen from the road to the south:
# the volcanic needle of phonolite rising sheer from its forested mound, leaning a little, fluted with
# columns and grooves, stepped with ledges, moss and ferns green on its ledges, in its grooves and on its
# rounded top, rain-streaked darker down its walls; round it the rainforest of Obo, a dense canopy of
# smooth crowns in five greens with taller trees standing out of it; a stream winding from the mound down
# its valley to the front of the base; the ochre dirt road along the front, the viewpoint beside it with its
# railing, visitors and a parked car, a little bridge where it crosses the stream; an oil-palm plantation on
# the right and the plantation house (roça) in its yard by the road, with its veranda and its tin roof.
# The ground is one piece with the base (ground_tile), level with the rim all round: its side cut flat and
# matte through the stream where it leaves the base, and through dark soil over red laterite.
# Run: blender -b --factory-startup -P pico-cao-grande.py -- pico-cao-grande-1024.png 1024 pico-cao-grande.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise

setup(base=False)
PL = Plan(0.02)
S = PL.S
rng = random.Random(663)                       # the needle's height above the sea, in metres

NEEDLE = (0.0, 14.0)                           # the needle's foot on the plan
NH = 68.0                                      # its height over its foot
ROAD = [(-78.0, -30.0), (-40.0, -38.0), (-15.0, -45.0), (10.0, -41.0), (35.0, -47.0), (60.0, -37.0), (78.0, -18.0)]
STREAM = [(-9.0, 1.0), (-16.0, -6.0), (-21.0, -14.0), (-26.0, -22.0), (-24.0, -32.0), (-29.0, -42.0), (-35.0, -55.0), (-40.0, -66.0), (-44.0, -76.0)]
VIEW = (-18.0, -40.5, -6.0, -35.5)             # the viewpoint's lay-by: x0, y0, x1, y1
YARD = (33.0, -40.0, 55.0, -24.0)              # the plantation house's yard
HOUSE = (38.0, -33.0, 50.0, -26.0)             # the house itself
PALMS = [(26.0, -20.0), (58.0, -26.0), (66.0, -4.0), (34.0, -2.0)]   # the oil-palm plantation's corners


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
    mix_in(mat, ranged(mat, noise(mat, 9.0), 0.55, 0.68, 0.5), dry)
    mix_in(mat, ranged(mat, noise(mat, 5.0), 0.58, 0.7, 0.45), lush)
    return mat


M['pcRock'] = cavity(material('pcRock', '#5d5a55', 0.85, vary='#67635c', vary_scale=12, bump=0.8, bump_scale=160), 0.03, 0.5)
mix_in(M['pcRock'], ranged(M['pcRock'], noise(M['pcRock'], 6.0, 2.5), 0.5, 0.7, 0.5), '#46433f')     # rain streaks, darker
mix_in(M['pcRock'], ranged(M['pcRock'], noise(M['pcRock'], 9.0), 0.56, 0.7, 0.35), '#7a6f60')        # weathered warmer in patches
M['pcMoss'] = material('pcMoss', '#4d6f33', 0.9, vary='#5b7d3b', vary_scale=40, bump=0.8, bump_scale=400)
mix_in(M['pcMoss'], ranged(M['pcMoss'], noise(M['pcMoss'], 2.0), 0.55, 0.7, 0.5), '#3b5a2a')
M['pcFloor'] = grass('pcFloor', '#3f5a2c', '#476332', '#4f6633', '#36502a')
M['pcGrass'] = grass('pcGrass', '#6a8d42', '#739649', '#86964f', '#5b7f39')
M['pcRoad'] = material('pcRoad', '#b08a55', 0.95, vary='#a68150', vary_scale=60, bump=0.6, bump_scale=700)
mix_in(M['pcRoad'], ranged(M['pcRoad'], noise(M['pcRoad'], 1.5), 0.55, 0.7, 0.4), '#9b7848')
M['pcYard'] = material('pcYard', '#a38763', 0.95, vary='#9a7f5c', vary_scale=60, bump=0.5, bump_scale=700)
M['pcWater'] = material('pcWater', '#5d7a6c', 0.3, vary='#668476', vary_scale=8, bump=0.05, bump_scale=60)
M['pcWaterCut'] = material('pcWaterCut', '#4a6357', 0.6)
M['pcMud'] = material('pcMud', '#6f5f45', 0.95, vary='#665740', vary_scale=40, bump=0.6, bump_scale=400)
M['pcSoil'] = material('pcSoil', '#5e4a36', 0.95, vary='#544230', vary_scale=30, bump=0.8, bump_scale=400)
M['pcBed'] = material('pcBed', '#8a6a48', 0.9, vary='#806243', vary_scale=10, bump=0.6, bump_scale=300)
M['pcStone'] = material('pcStone', '#857d72', 0.9, vary='#7b7368', vary_scale=40, bump=0.8, bump_scale=500)
M['pcShade'] = material('pcShade', '#2b2622', 0.8)
M['pcBeans'] = material('pcBeans', '#6b4a35', 0.9, vary='#5f412e', vary_scale=200, bump=0.8, bump_scale=1500)
M['pcSign'] = material('pcSign', '#3f6a52', 0.6)
M['pcConc'] = material('pcConc', '#a6a196', 0.9, vary='#9c978c', vary_scale=40)
CANOPY = ('pcLeaf1', 'pcLeaf2', 'pcLeaf3', 'pcLeaf4', 'pcLeaf5')
for key, col, var in zip(CANOPY, ('#264d27', '#305b2b', '#3b6830', '#477536', '#53823c'), ('#2b5329', '#35612f', '#416e35', '#4d7b3a', '#5a8841')):
    M[key] = material(key, col, 0.85, vary=var, vary_scale=40, bump=0.6, bump_scale=300)
M['pcFrond'] = material('pcFrond', '#4f7d36', 0.8, vary='#5a883d', vary_scale=60)
M['pcPalmHeart'] = material('pcPalmHeart', '#3c6129', 0.85)
M['pcBark'] = material('pcBark', '#5a4a3a', 0.9)
M['pcPalmBark'] = material('pcPalmBark', '#6b5a45', 0.9, vary='#74624c', vary_scale=200, bump=0.8, bump_scale=900)
M['pcWall'] = material('pcWall', '#dcc58f', 0.85, vary='#d3bc86', vary_scale=30, bump=0.2, bump_scale=400)
M['pcTin'] = banded(material('pcTin', '#8e979b', 0.45, vary='#868f93', vary_scale=30, metallic=0.5), 'X', 900.0, strength=0.25)
M['pcShutter'] = material('pcShutter', '#4f6f86', 0.6)
M['pcTimber'] = material('pcTimber', '#6b5240', 0.8)
M['pcCar'] = material('pcCar', '#e8e8e4', 0.35, coat=0.5)
M['pcTyre'] = material('pcTyre', '#2b2b2b', 0.8)
M['pcRail'] = material('pcRail', '#7c6650', 0.8)


# ------------------------------------------------------------------ the ground: the mound, the hills, the stream's valley, the road and its clearings
def nz2(x, y, f, seed):
    return mnoise.noise(Vector((x * f, y * f, seed)))


def seg_d(x, y, pts):
    """Distance from (x, y) to a line through points."""
    d = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        d = min(d, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return d


def in_box(x, y, b, m=0.0):
    return b[0] - m < x < b[2] + m and b[1] - m < y < b[3] + m


def in_poly(x, y, pts):
    inside = False
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            inside = not inside
    return inside


def hills(x, y):
    """The land without the stream's channel: the mound under the needle, rolling hills, the valley the stream has cut."""
    h = 2.0 + 13.0 * math.exp(-(math.hypot(x - NEEDLE[0], y - NEEDLE[1] + 4.0) / 36.0) ** 2) + 1.8 * nz2(x, y, 0.035, 1.0)
    return h - 3.0 * math.exp(-(seg_d(x, y, STREAM) / 7.0) ** 2) * sst(-12.0, 4.0, -y)


def height(x, y):
    edge = 1.0 - sst(PL.reach - 16.0, PL.reach - 1.5, PL.r(x, y))        # down to the rim's level at the edge
    flat = max(1.0 - sst(3.5, 6.0, seg_d(x, y, ROAD)), 1.0 - sst(0.0, 3.0, max(VIEW[0] - x, x - VIEW[2], VIEW[1] - y, y - VIEW[3])),
               1.0 - sst(0.0, 4.0, max(YARD[0] - x, x - YARD[2], YARD[1] - y, y - YARD[3])))
    h = hills(x, y) * edge + (0.6 * nz2(x, y, 0.09, 2.0) + 0.25 * nz2(x, y, 0.25, 3.0)) * (1.0 - flat) * edge   # the forest floor's lumps, smoothed for the road
    return h - 0.8 * (1.0 - sst(1.2, 2.4, seg_d(x, y, STREAM))) * (1.0 - flat)


def world_h(x, y):
    return height(x / S + PL.ox, y / S + PL.oy) * S


def pick(z, nz, x, y):
    x, y = x / S + PL.ox, y / S + PL.oy
    ds, dr = seg_d(x, y, STREAM), seg_d(x, y, ROAD)
    if ds < 1.4 + 0.3 * nz2(x, y, 0.5, 4.0) and dr > 2.6:
        return 4
    if ds < 2.6 + 0.4 * nz2(x, y, 0.4, 7.0) and dr > 2.6:
        return 5                                                        # the stream's muddy banks
    if dr < 2.6 + 0.3 * nz2(x, y, 0.4, 5.0):
        return 2
    if in_box(x, y, YARD, 0.8 * nz2(x, y, 0.3, 6.0)):
        return 3
    if in_box(x, y, VIEW, 0.6 * nz2(x, y, 0.3, 8.0)) or dr < 5.0 + 0.8 * nz2(x, y, 0.2, 9.0) or in_poly(x, y, PALMS):
        return 1                                                        # grass at the verges, the lay-by and under the palms
    return 0


def side(z, x, y):
    """The stream where it leaves the base, cut flat and matte; dark soil over red laterite, the line between them wavering."""
    x, y = x / S + PL.ox, y / S + PL.oy
    top = height(x, y) * S
    if seg_d(x, y, STREAM) < 1.8 and z > top - 0.9 * S:
        return 8
    return 6 if z > top - (1.0 + 0.3 * nz2(x, y, 0.05, 6.0)) * S else 7


land = ground_tile(world_h, [M['pcFloor'], M['pcGrass'], M['pcRoad'], M['pcYard'], M['pcWater'], M['pcMud'], M['pcSoil'], M['pcBed'], M['pcWaterCut']],
                   pick, rings=320, segs=960, side=side, side_rows=12)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
LIMBS = {}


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


# ------------------------------------------------------------------ the needle
def needle():
    """The needle: a column of rock rising from its flared foot, narrowing a little and leaning as it rises,
    its walls fluted with columns and grooves, stepped with broken ledges, its top rounded; moss and ferns on
    the ledges, down the lower grooves and over the top."""
    bm = bmesh.new()
    segs, rows = 72, 70
    foot = height(*NEEDLE)
    rings, flute = [], {}
    for i in range(rows + 1):
        z = -6.0 + (NH + 6.0) * i / rows
        tz = max(0.0, z) / NH
        r = 11.0 * (1.0 - 0.32 * tz) * (1.0 + 0.4 * (1.0 - sst(0.0, 0.16, tz)))
        r *= math.sqrt(max(0.02, 1.0 - max(0.0, (tz - 0.86) / 0.14) ** 2))   # the rounded top
        cx, cy = NEEDLE[0] + 3.0 * tz * tz, NEEDLE[1] + 1.5 * tz * tz
        ring_ = []
        for j in range(segs):
            a = 2 * math.pi * j / segs
            ca, sa = math.cos(a), math.sin(a)
            f = z / 7.0 + 1.0 * nz2(z, 0.0, 0.04, 40.0) + 0.5 * nz2(2.0 * ca, 2.0 * sa, 0.6, 43.0)
            ledge = 0.7 * sst(0.7, 0.95, f - math.floor(f)) * sst(0.05, 0.12, tz) * sst(0.1, 0.45, nz2(3.0 * ca + 0.05 * z, 3.0 * sa, 0.5, 44.0))
            fl = math.sin(9 * a + 0.5 * tz) + 0.5 * math.sin(17 * a + 1.3)
            rr = (r - ledge) * (1.0 + 0.065 * fl + 0.08 * nz2(2.0 * ca, 2.0 * sa + 0.07 * z, 1.0, 41.0))
            v = bm.verts.new(PL.p(cx + rr * ca, cy + 0.84 * rr * sa, foot + z))
            flute[v] = fl
            ring_.append(v)
        rings.append(ring_)
    for ra, rb in zip(rings, rings[1:]):
        for j in range(segs):
            k = (j + 1) % segs
            bm.faces.new((ra[j], ra[k], rb[k], rb[j]))
    bm.faces.new(list(reversed(rings[0])))
    cap = bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        c = f.calc_center_median()
        zf = ((c.z - G) / S - foot) / NH
        groove = sum(flute[v] for v in f.verts) / len(f.verts)
        mossy = f.normal.z > 0.5 or zf > 0.9 or f is cap
        mossy = mossy or (zf < 0.45 and groove < -0.9 and nz2(c.x / S, zf * 40.0, 0.3, 42.0) > -0.1)
        f.material_index = 1 if mossy else 0
    multi('pcNeedle', bm, [M['pcRock'], M['pcMoss']], smooth=True)


needle()

# ------------------------------------------------------------------ the rainforest: a dense canopy of smooth crowns in five greens, taller trees out of it
CROWNS = {key: [] for key in CANOPY}
GRID = {}


def road_y(x):
    """The road's y at x, for telling the land in front of it from the forest behind."""
    for (ax, ay), (bx, by) in zip(ROAD, ROAD[1:]):
        if ax <= x <= bx:
            return ay + (by - ay) * (x - ax) / (bx - ax)
    return ROAD[0][1] if x < ROAD[0][0] else ROAD[-1][1]


def room_for(x, y, cr):
    """Whether a crown cr metres round may stand at (x, y): inside the base, clear of the needle, the road
    and its verges, the lay-by, the yard and the palms, and leaving the stream open in places."""
    if PL.r(x, y) > PL.reach - 1.35 * cr - 0.8:
        return False
    if math.hypot(x - NEEDLE[0], (y - NEEDLE[1]) / 0.84) < 15.0 + 0.3 * cr:
        return False
    if seg_d(x, y, ROAD) < 4.2 + 0.6 * cr or in_box(x, y, VIEW, cr + 1.0) or in_box(x, y, YARD, cr + 1.0):
        return False
    if in_poly(x, y, PALMS) or any(in_poly(x + cr * math.cos(a), y + cr * math.sin(a), PALMS) for a in (0.0, 1.57, 3.14, 4.71)):
        return False
    return seg_d(x, y, STREAM) > 0.7 * cr + 1.2


def crowded(x, y, cr):
    gx, gy = int(x // 8), int(y // 8)
    return any(math.hypot(x - ox, y - oy) < 0.52 * (cr + oc) for i in (-1, 0, 1) for j in (-1, 0, 1) for ox, oy, oc in GRID.get((gx + i, gy + j), ()))


trees = 0
for _ in range(40000):
    if trees == 470:
        break
    x, y = rng.uniform(-PL.reach, PL.reach), rng.uniform(-PL.reach, PL.reach)
    front = y < road_y(x)                                               # in front of the road: lower, younger forest
    tall = not front and rng.random() < 0.08
    cr = rng.uniform(5.5, 7.0) if tall else (rng.uniform(2.6, 3.8) if front else rng.uniform(3.6, 5.2))
    if not room_for(x, y, cr) or crowded(x, y, cr) or (front and rng.random() < 0.6):
        continue
    GRID.setdefault((int(x // 8), int(y // 8)), []).append((x, y, cr))
    trees += 1
    g = height(x, y)
    top = g + 0.72 * cr + (rng.uniform(6.0, 9.0) if tall else (rng.uniform(1.0, 2.5) if front else rng.uniform(2.0, 5.0)))   # crowns low on short trunks, close over the floor
    shade = (nz2(x, y, 0.035, 70.0) * 1.6 + 0.5) * 5.0 + rng.uniform(-0.8, 0.8)
    key = CANOPY[rng.choice((3, 4))] if tall else CANOPY[max(0, min(4, int(shade)))]
    CROWNS[key].append((PL.p(x, y, top), cr * S, 0.72))
    for _ in range(rng.randint(1, 2)):
        a = rng.uniform(0.0, 2 * math.pi)
        CROWNS[key].append((PL.p(x + 0.5 * cr * math.cos(a), y + 0.5 * cr * math.sin(a), top + rng.uniform(-0.3, 0.15) * cr), rng.uniform(0.62, 0.75) * cr * S, 0.72))
    limb('pcBark', [PL.p(x, y, g - 0.3), PL.p(x, y, top - 0.5 * cr)], 0.06 * cr + 0.2, 0.04 * cr + 0.12, 6)
    a = rng.uniform(0.0, 2 * math.pi)                                   # the undergrowth between the trunks
    CROWNS[CANOPY[0]].append((PL.p(x + 0.8 * cr * math.cos(a), y + 0.8 * cr * math.sin(a), g + 0.35 * cr), 0.45 * cr * S, 0.75))
for key, blobs in CROWNS.items():
    blob_cloud(key + 'Crowns', M[key], blobs, subdivisions=2)

# ------------------------------------------------------------------ the oil palms, in staggered rows: tall trunks, arching fronds
FRONDS = bmesh.new()


def frond(base_, a, p0, ln):
    """One arching frond from the crown: a strip, its leaflets drooping either side of the midrib."""
    up = Vector((0.0, 0.0, 1.0))
    hor = Vector((math.cos(a), math.sin(a), 0.0))
    across = hor.cross(up).normalized()
    c, pts = base_.copy(), []
    for i in range(7):
        t = i / 6
        pts.append((c.copy(), 0.65 * math.sin(math.pi * min(1.0, 0.15 + 0.95 * t)) ** 0.6 * S))
        pitch = p0 - (p0 + 0.7) * t
        c += (hor * math.cos(pitch) + up * math.sin(pitch)) * ln / 6 * S
    rows_ = [[FRONDS.verts.new(q - across * w - up * 0.3 * w), FRONDS.verts.new(q), FRONDS.verts.new(q + across * w - up * 0.3 * w)] for q, w in pts]
    for ra, rb in zip(rows_, rows_[1:]):
        FRONDS.faces.new((ra[0], ra[1], rb[1], rb[0]))
        FRONDS.faces.new((ra[1], ra[2], rb[2], rb[1]))


ang = math.atan2(PALMS[1][1] - PALMS[0][1], PALMS[1][0] - PALMS[0][0])
PALM_AT = []
for i in range(-2, 12):
    for j in range(-2, 12):
        u, v = 7.5 * i + 3.75 * (j % 2), 6.5 * j
        x = PALMS[0][0] + u * math.cos(ang) - v * math.sin(ang) + rng.uniform(-0.6, 0.6)
        y = PALMS[0][1] + u * math.sin(ang) + v * math.cos(ang) + rng.uniform(-0.6, 0.6)
        if in_poly(x, y, PALMS) and PL.r(x, y) < PL.reach - 6.0:
            PALM_AT.append((x, y))
for x, y in PALM_AT:
    g, h = height(x, y), rng.uniform(6.0, 8.5)
    lx, ly = rng.gauss(0.0, 0.25), rng.gauss(0.0, 0.25)
    limb('pcPalmBark', [PL.p(x, y, g - 0.3), PL.p(x + 0.5 * lx, y + 0.5 * ly, g + 0.55 * h), PL.p(x + lx, y + ly, g + h)], 0.42, 0.32, 8)
    top = PL.p(x + lx, y + ly, g + h)
    K.blob('heart', x + lx, y + ly, g + h + 0.2, 0.75, 0.9)
    a0 = rng.uniform(0.0, 2 * math.pi)
    for k in range(16):
        frond(top, a0 + 2.4 * k, (0.95 if k < 6 else 0.45) + rng.uniform(-0.15, 0.15), rng.uniform(3.2, 3.8) if k < 6 else rng.uniform(4.2, 5.2))
finish('pcFronds', FRONDS, M['pcFrond'], smooth_sides=True)

# ------------------------------------------------------------------ the plantation house (roca): ochre walls on a stone plinth, a tin roof, a veranda to the road
zb = height(44.0, -30.0)
K.box('stone', 37.8, -33.2, 50.2, -25.8, zb - 0.5, zb + 0.6)
K.box('wall', 38.0, -33.0, 50.0, -26.0, zb + 0.6, zb + 4.4)
K.hip('tin', 38.0, -33.0, 50.0, -26.0, zb + 4.4, 2.6, over=0.6)
K.box('stone', 37.6, -36.2, 50.4, -33.0, zb - 0.4, zb + 0.6)                  # the veranda's floor, its steps
K.box('stone', 43.0, -37.2, 45.0, -36.2, zb - 0.4, zb + 0.2)
K.prism_x('tin', 37.4, 50.6, [(-33.0, zb + 4.25), (-36.6, zb + 3.55), (-36.6, zb + 3.43), (-33.0, zb + 4.13)])
for x in (37.8, 39.9, 42.0, 46.0, 48.1, 50.2):
    K.box('timber', x - 0.12, -36.05, x + 0.12, -35.81, zb + 0.6, zb + 3.6)
for x0, x1 in ((37.8, 42.0), (46.0, 50.2)):
    K.box('timber', x0, -36.0, x1, -35.86, zb + 1.45, zb + 1.57)
for x in (39.5, 41.4, 46.6, 48.5):                                            # windows and their open shutters, the door
    K.box('shade', x - 0.5, -33.08, x + 0.5, -32.98, zb + 1.5, zb + 3.2)
    for s0, s1 in ((-1.05, -0.52), (0.52, 1.05)):
        K.box('shutter', x + s0, -33.12, x + s1, -33.0, zb + 1.5, zb + 3.2)
K.box('shutter', 43.4, -33.1, 44.6, -32.98, zb + 0.6, zb + 3.0)
for y in (-31.4, -27.6):
    K.box('shade', 37.92, y - 0.5, 38.02, y + 0.5, zb + 1.5, zb + 3.2)
    for s0, s1 in ((-1.05, -0.52), (0.52, 1.05)):
        K.box('shutter', 37.88, y + s0, 38.0, y + s1, zb + 1.5, zb + 3.2)
K.box('stone', 51.5, -39.0, 54.5, -34.0, zb, zb + 0.8)                       # the cocoa drying table, beans spread on it
K.box('beans', 51.6, -38.9, 54.4, -34.1, zb + 0.8, zb + 0.86)

# ------------------------------------------------------------------ the viewpoint: its railing and sign, a parked car; the bridge over the stream
zv = height(-12.0, -38.0)
for k in range(9):
    x = -17.5 + 11.0 * k / 8
    K.box('rail', x - 0.07, -35.5, x + 0.07, -35.36, zv, zv + 1.0)
for z0 in (0.45, 0.9):
    K.box('rail', -17.5, -35.5, -6.5, -35.36, zv + z0, zv + z0 + 0.12)
K.box('rail', -16.6, -36.0, -16.45, -35.85, zv, zv + 1.3)
K.box('sign', -17.4, -36.02, -15.7, -35.88, zv + 1.3, zv + 2.0)
K.box('car', -13.2, -40.1, -8.8, -38.3, zv + 0.35, zv + 1.25)
K.box('car', -12.4, -40.0, -9.6, -38.4, zv + 1.25, zv + 1.95)
K.box('glass', -12.45, -40.05, -9.55, -38.35, zv + 1.35, zv + 1.85)
for x in (-12.4, -9.6):
    for y0, y1 in ((-40.2, -39.95), (-38.45, -38.2)):
        limb('pcTyre', [PL.p(x, y0, zv + 0.36), PL.p(x, y1, zv + 0.36)], 0.36, 0.36, 10)
BR = min(((STREAM[k][0] + (STREAM[k + 1][0] - STREAM[k][0]) * t / 20, STREAM[k][1] + (STREAM[k + 1][1] - STREAM[k][1]) * t / 20)
          for k in range(len(STREAM) - 1) for t in range(21)), key=lambda q: seg_d(q[0], q[1], ROAD))   # where the stream passes under the road
k = max(i for i in range(len(ROAD) - 1) if ROAD[i][0] <= BR[0])
ra = math.atan2(ROAD[k + 1][1] - ROAD[k][1], ROAD[k + 1][0] - ROAD[k][0])
zr = height(*BR)
for sd in (-1, 1):
    K.turned_box('conc', BR[0] - sd * 3.1 * math.sin(ra), BR[1] + sd * 3.1 * math.cos(ra), 6.0, 0.4, zr - 0.6, zr + 0.75, ra)

# ------------------------------------------------------------------ visitors at the railing and on the road, people at the house and in the palms
spots = [(rng.uniform(-16.5, -7.5), rng.uniform(-37.0, -36.1)) for _ in range(6)]
spots += [(x, road_y(x) + rng.uniform(-1.5, 1.5)) for x in (-30.0, -2.0, 4.0, 22.0)]
spots += [(rng.uniform(39.0, 49.0), rng.uniform(-35.6, -33.6), zb + 0.6) for _ in range(2)]
spots += [(rng.uniform(35.0, 55.0), rng.uniform(-39.5, -34.5)) for _ in range(3)]
spots += [(x + 1.5, y) for x, y in PALM_AT[3:12:5]]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1470)

K.build({'stone': M['pcStone'], 'wall': M['pcWall'], 'tin': M['pcTin'], 'timber': M['pcTimber'], 'shade': M['pcShade'], 'shutter': M['pcShutter'],
         'beans': M['pcBeans'], 'rail': M['pcRail'], 'sign': M['pcSign'], 'car': M['pcCar'], 'glass': M['glass'], 'conc': M['pcConc'],
         'heart': M['pcPalmHeart']})
for key, bm in LIMBS.items():
    finish(key + 'Limbs', bm, M[key], smooth_sides=True)

# laid out with north up: turned so it is seen from the road, a little west of south, the viewpoint on the left and the roca on the right
R = Matrix.Rotation(math.radians(-35.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('pico-cao-grande')
