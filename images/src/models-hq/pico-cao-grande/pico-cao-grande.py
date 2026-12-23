# Pico Cão Grande in the high-quality look (hq.py, parts.py), laid out in metres with north up, the needle
# drawn a little smaller than life against the forest, then turned so it is seen from the road to the south:
# the volcanic needle of phonolite rising sheer from its forested mound, leaning a little, fluted with
# columns and grooves, stepped with ledges, moss and ferns green on its ledges, in its grooves and on its
# rounded top, rain-streaked darker down its walls; round it the rainforest of Obo, a dense canopy of
# smooth crowns in five greens with taller trees standing out of it; a stream winding from the mound down
# its valley to the front of the base; the ochre dirt road along the front, the viewpoint beside it with its
# railing, visitors and a parked car, a little bridge where it crosses the stream; an oil-palm plantation on
# the right and the plantation house (roça) in its yard by the road, with its veranda and its tin roof.
# The ground is one piece with the base (ground_tile): its side cut flat and matte through the stream where
# it leaves the base, and through soil over beds of laterite and dark volcanic rock.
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
NH = 60.0                                      # its height over its foot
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
M['pcBed2'] = material('pcBed2', '#4a4642', 0.9, vary='#433f3b', vary_scale=10, bump=0.6, bump_scale=300)
CANOPY = ('pcLeaf1', 'pcLeaf2', 'pcLeaf3', 'pcLeaf4', 'pcLeaf5')
for key, col, var in zip(CANOPY, ('#2f5a2a', '#3d6b30', '#4f7d38', '#5f8c3f', '#6e9a46'), ('#346030', '#437236', '#56843e', '#669345', '#76a14c')):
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
    h -= 3.0 * math.exp(-(seg_d(x, y, STREAM) / 7.0) ** 2) * sst(-12.0, 4.0, -y)
    return h * (1.0 - 0.3 * sst(PL.reach - 12.0, PL.reach - 2.0, PL.r(x, y)))


def height(x, y):
    h = hills(x, y)
    flat = max(1.0 - sst(3.5, 6.0, seg_d(x, y, ROAD)), 1.0 - sst(0.0, 3.0, max(VIEW[0] - x, x - VIEW[2], VIEW[1] - y, y - VIEW[3])),
               1.0 - sst(0.0, 4.0, max(YARD[0] - x, x - YARD[2], YARD[1] - y, y - YARD[3])))
    h += (0.6 * nz2(x, y, 0.09, 2.0) + 0.25 * nz2(x, y, 0.25, 3.0)) * (1.0 - flat)              # the forest floor's lumps, smoothed for the road
    return h - 0.8 * (1.0 - sst(1.2, 2.4, seg_d(x, y, STREAM))) * (1.0 - flat)


def world_h(x, y):
    return height(x / S + PL.ox, y / S + PL.oy) * S


def pick(z, nz, x, y):
    x, y = x / S + PL.ox, y / S + PL.oy
    ds = seg_d(x, y, STREAM)
    if ds < 1.4 + 0.3 * nz2(x, y, 0.5, 4.0) and seg_d(x, y, ROAD) > 2.6:
        return 4
    if ds < 2.6 and seg_d(x, y, ROAD) > 2.6:
        return 5                                                        # the stream's muddy banks
    if seg_d(x, y, ROAD) < 2.6 + 0.3 * nz2(x, y, 0.4, 5.0):
        return 2
    if in_box(x, y, YARD, 0.5 * nz2(x, y, 0.3, 6.0)):
        return 3
    if in_box(x, y, VIEW) or seg_d(x, y, ROAD) < 5.0 or in_poly(x, y, PALMS):
        return 1                                                        # grass at the verges, the lay-by and under the palms
    return 0


def side(z, x, y):
    """The stream where it leaves the base, cut flat and matte; soil over beds of laterite and dark volcanic rock."""
    top = world_h(x, y)
    if seg_d(x / S, y / S, STREAM) < 1.8 and z > top - 0.9 * S:
        return 9
    if z > top - 0.9 * S:
        return 6
    return 8 if int((z / S + 0.8 * nz2(x / S, y / S, 0.05, 6.0)) // 1.6) % 2 else 7


land = ground_tile(world_h, [M['pcFloor'], M['pcGrass'], M['pcRoad'], M['pcYard'], M['pcWater'], M['pcMud'], M['pcSoil'], M['pcBed'], M['pcBed2'],
                             M['pcWaterCut']], pick, rings=320, segs=960, side=side, side_rows=50)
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
    its walls fluted with columns and grooves, stepped with ledges, its top rounded; moss and ferns on the
    ledges, down the lower grooves and over the top."""
    bm = bmesh.new()
    segs, rows = 72, 70
    foot = height(*NEEDLE)
    rings, phase = [], []
    for i in range(rows + 1):
        t = i / rows
        z = -6.0 + (NH + 6.0) * t
        tz = max(0.0, z) / NH
        r = 11.0 * (1.0 - 0.32 * tz) * (1.0 + 0.4 * (1.0 - sst(0.0, 0.16, tz)))
        r *= math.sqrt(max(0.02, 1.0 - max(0.0, (tz - 0.86) / 0.14) ** 2))   # the rounded top
        f = z / 6.5 + 0.6 * nz2(z, 0.0, 0.05, 40.0)
        r -= 0.7 * sst(0.7, 0.95, f - math.floor(f)) * sst(0.05, 0.12, tz)    # the ledges, a step in every few metres
        cx, cy = NEEDLE[0] + 3.0 * tz * tz, NEEDLE[1] + 1.5 * tz * tz
        ring_, ph_ = [], []
        for j in range(segs):
            a = 2 * math.pi * j / segs
            fl = math.sin(9 * a + 0.5 * tz) + 0.5 * math.sin(17 * a + 1.3)
            rr = r * (1.0 + 0.045 * fl + 0.08 * nz2(2.0 * math.cos(a), 2.0 * math.sin(a) + 0.07 * z, 1.0, 41.0))
            ring_.append(bm.verts.new(PL.p(cx + rr * math.cos(a), cy + 0.84 * rr * math.sin(a), foot + z)))
            ph_.append(fl)
        rings.append(ring_)
        phase.append(ph_)
    for i, (ra, rb) in enumerate(zip(rings, rings[1:])):
        for j in range(segs):
            k = (j + 1) % segs
            bm.faces.new((ra[j], ra[k], rb[k], rb[j]))
    bm.faces.new(list(reversed(rings[0])))
    cap = bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        zf = (f.calc_center_median().z / S - foot) / NH
        groove = min(phase[min(rows, int(round((v.co.z / S - foot + 6.0) / (NH + 6.0) * rows)))][0] for v in f.verts[:1])
        mossy = f.normal.z > 0.42 or zf > 0.9 or f is cap
        mossy = mossy or (zf < 0.45 and groove < -0.9 and nz2(f.calc_center_median().x / S, zf * 40.0, 0.3, 42.0) > -0.1)
        f.material_index = 1 if mossy else 0
    multi('pcNeedle', bm, [M['pcRock'], M['pcMoss']], smooth=True)


needle()
