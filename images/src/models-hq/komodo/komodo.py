# Komodo National Park in the high-quality look (hq.py, parts.py), laid out in metres: a cove on Komodo,
# its beach of soft coral-pink sand (white coral sand tinted by red shell fragments) curving round the
# turquoise sea, pale over the sand and deepening offshore over darker reefs; Komodo dragons on the sand in
# the middle of the beach, each with its heavy body, its long flat head and forked yellow tongue, its splayed
# legs and long dragging tail, its rough skin of dark grey-brown scales, two of them walking with their heads
# raised; a ranger with his forked stick and the visitors he guides; the island's dry savanna behind, low
# slopes of golden grass in tufts, clumps of shrubs, boulders and gnarled shade trees; the tall lontar palms,
# each crown a ball of stiff round fan leaves on long stalks, with a skirt of dead ones; a wooden jetty on its
# piles with a wooden tourist boat moored alongside, and a smaller boat at anchor.
# The ground is one piece with the base (ground_tile): the sea runs out over the edge.
# Run: blender -b --factory-startup -P komodo.py -- komodo-1024.png 1024 komodo.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
PL = Plan(0.085)
S = PL.S
rng = random.Random(4520)

DECK = 1.1                        # the jetty's deck over the sea
DS = 1.5                          # dragons drawn larger than life, as the people are, so they read beside them

M['kmSand'] = material('kmSand', '#e4a593', 0.9, vary='#e9b4a4', vary_scale=5, bump=0.3, bump_scale=500)
M['kmSandWet'] = material('kmSandWet', '#c9a69a', 0.55, vary='#c19e92', vary_scale=10, bump=0.2, bump_scale=500)
M['kmGrass'] = material('kmGrass', '#c3a35e', 0.95, vary='#b39352', vary_scale=16, bump=0.6, bump_scale=600)
M['kmGreen'] = material('kmGreen', '#9a9c55', 0.95, vary='#8a8f4c', vary_scale=16, bump=0.6, bump_scale=600)
M['kmDirt'] = material('kmDirt', '#b08d63', 0.95, vary='#a38158', vary_scale=20, bump=0.5, bump_scale=500)
M['kmSide1'] = material('kmSide1', '#9a7f5e', 0.95, vary='#8c7254', vary_scale=20, bump=0.4, bump_scale=300)
M['kmSide2'] = material('kmSide2', '#82694d', 0.95, vary='#775f45', vary_scale=20, bump=0.4, bump_scale=300)
M['kmSeaCut'] = material('kmSeaCut', '#147a99', 0.3, vary='#1b86a3', vary_scale=8, coat=0.2)
M['kmRock'] = material('kmRock', '#7d7468', 0.9, vary='#6c6459', vary_scale=14, bump=0.9, bump_scale=200)
M['kmSkin'] = cavity(rubble('kmSkin', '#565048', '#2b2723', 0.07, 0.07, S, vary='#6a6153', joint=0.2), 0.02, 0.5)
M['kmEye'] = material('kmEye', '#1d1a16', 0.3)
M['kmTongue'] = material('kmTongue', '#e2c13c', 0.5)
M['kmTuft'] = material('kmTuft', '#d0b36b', 0.95, vary='#c2a35b', vary_scale=40)
M['kmTuft2'] = material('kmTuft2', '#b89c58', 0.95, vary='#a98d4e', vary_scale=40)
M['kmPalmTrunk'] = material('kmPalmTrunk', '#5e564d', 0.9, vary='#4f4840', vary_scale=40, bump=0.7, bump_scale=200)
M['kmFan'] = material('kmFan', '#5f8a3c', 0.7, vary='#6f9846', vary_scale=20, bump=0.3, bump_scale=200)
M['kmStalk'] = material('kmStalk', '#6d7a3e', 0.8)
M['kmDeadFan'] = material('kmDeadFan', '#8c7650', 0.85, vary='#7c6744', vary_scale=20)
M['kmLeaf'] = material('kmLeaf', '#5f7f3a', 0.85, vary='#6c8c42', vary_scale=40, bump=0.6, bump_scale=300)
M['kmLeafDry'] = material('kmLeafDry', '#8a8a45', 0.85, vary='#9a9550', vary_scale=40, bump=0.6, bump_scale=300)
M['kmBark'] = material('kmBark', '#6a5646', 0.9, vary='#5c4a3c', vary_scale=40, bump=0.5, bump_scale=200)
M['kmWood'] = material('kmWood', '#8a6e52', 0.85, vary='#7a6048', vary_scale=30, bump=0.3, bump_scale=200)
M['kmPile'] = material('kmPile', '#5e5043', 0.85, vary='#52463b', vary_scale=20)
M['kmHull'] = material('kmHull', '#eeefec', 0.4, vary='#e4e5e1', vary_scale=10)
M['kmHullBlue'] = material('kmHullBlue', '#2c5f8f', 0.45)
M['kmDeck'] = material('kmDeck', '#9a7a58', 0.8, vary='#8c6d4e', vary_scale=30)
M['kmRoof'] = material('kmRoof', '#2f6f9f', 0.6)
M['kmGlass'] = material('kmGlass', '#2a3a44', 0.15, coat=0.6)
M['kmStick'] = material('kmStick', '#7a6248', 0.8)


def sea(name):
    """The sea: glossy, rippled water whose colour follows the mesh's 'depth' (0 at the shore, 1 well
    out), pale over the sand and deepening to blue, with darker reefs."""
    mat = material(name, '#45c4cb', 0.2, bump=0.06, bump_scale=60, coat=0.2)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    att = n.new('ShaderNodeAttribute')
    att.attribute_name = 'depth'
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    stops = ((0.0, '#b7ebe2'), (0.08, '#7dd8d0'), (0.3, '#36bdca'), (0.6, '#1697bd'), (1.0, '#0d6f9e'))
    els[0].position, els[0].color = stops[0][0], lin(stops[0][1])
    els[1].position, els[1].color = stops[-1][0], lin(stops[-1][1])
    for pos, col in stops[1:-1]:
        els.new(pos).color = lin(col)
    l.new(att.outputs['Fac'], ramp.inputs['Fac'])
    coord = n.new('ShaderNodeTexCoord')
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 5.0
    tex.inputs['Detail'].default_value = 4.0
    l.new(coord.outputs['Object'], tex.inputs['Vector'])
    patch = n.new('ShaderNodeValToRGB')
    patch.color_ramp.elements[0].position, patch.color_ramp.elements[0].color = 0.55, (0, 0, 0, 1)
    patch.color_ramp.elements[1].position, patch.color_ramp.elements[1].color = 0.66, (0.5, 0.5, 0.5, 1)
    l.new(tex.outputs['Fac'], patch.inputs['Fac'])
    band = n.new('ShaderNodeMapRange')
    band.inputs['From Min'].default_value = 0.15
    band.inputs['From Max'].default_value = 0.35
    l.new(att.outputs['Fac'], band.inputs['Value'])
    mask = n.new('ShaderNodeMath')
    mask.operation = 'MULTIPLY'
    l.new(patch.outputs['Color'], mask.inputs[0])
    l.new(band.outputs['Result'], mask.inputs[1])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs['B'].default_value = lin('#2b6f73')
    l.new(mask.outputs['Value'], mix.inputs['Factor'])
    l.new(ramp.outputs['Color'], mix.inputs['A'])
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    return mat


M['kmSea'] = sea('kmSea')


# ------------------------------------------------------------------ the cove
def shore_y(x):
    return -9.0 + 0.02 * x * x - 0.9 * math.sin(x / 5.5)


def out(x, y):
    """How far out to sea a point is (negative on land)."""
    return shore_y(x) - y


def nz2(x, y, f, seed):
    return noise.noise(Vector((x * f, y * f, seed)))


BEACH = 9.0                       # the beach's depth from the water's edge


def height(x, y):
    d = out(x, y)
    if d > 0.0:
        return 0.0
    z = 0.8 * sst(0.0, -BEACH, d) + 1.4 * sst(-BEACH, -BEACH - 14.0, d)
    return z + (0.35 * nz2(x, y, 0.15, 1.0) + 0.15 * nz2(x, y, 0.4, 2.0)) * sst(-BEACH, -BEACH - 3.0, d)


TRAIL = [(-5.5, -0.5), (-6.0, 2.5), (-4.5, 6.5), (-5.5, 10.0), (-4.5, 17.0)]
JX0, JY0 = 9.0, shore_y(9.0) + 1.0        # the jetty, from the beach straight out
JLEN = 6.5
JA = math.radians(-95.0)


def segment_d(x, y, a, b):
    """Distance from (x, y) to the segment a-b."""
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(x - ax - t * dx, y - ay - t * dy)


def on_trail(x, y, w):
    return any(segment_d(x, y, a, b) < w for a, b in zip(TRAIL, TRAIL[1:]))


def beach_edge(x, y):
    return -BEACH + 1.2 * nz2(x, y, 0.3, 5.0)


def pick(z, nz, x, y):
    mx, my = x / S, y / S
    d = out(mx, my)
    if d > 0.0:
        return 0
    if d > -1.2:
        return 2
    if d > beach_edge(mx, my):
        return 1
    if on_trail(mx, my, 0.8):
        return 5
    return 4 if nz2(mx, my, 0.2, 7.0) + 0.3 * nz2(mx, my, 0.7, 8.0) > 0.25 else 3


def side(z, x, y):
    if z > -1.1 * S and out(x / S, y / S) > 0.0:
        return 8
    return 6 if int(z / S / 0.7) % 2 == 0 else 7


land = ground_tile(lambda x, y: height(x / S, y / S) * S, [M['kmSea'], M['kmSand'], M['kmSandWet'], M['kmGrass'], M['kmGreen'], M['kmDirt'],
                                                            M['kmSide1'], M['kmSide2'], M['kmSeaCut']], pick, rings=320, segs=1000, side=side, side_rows=10)
depth = land.data.color_attributes.new('depth', 'FLOAT_COLOR', 'POINT')
for v, c in zip(land.data.vertices, depth.data):
    k = min(1.0, max(0.0, out(v.co.x / S, v.co.y / S) / 9.0))
    c.color = (k, k, k, 1.0)
K = Kit(PL)


def rod(name, mat, p0, p1, r0, r1, segs=12):
    """A round tapering piece from p0 to p1 (world points)."""
    d = p1 - p0
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    cylinder(name, mat, r0, d.length, (0, 0, 0), segs=segs, r2=r1, matrix=Matrix.Translation(p0) @ rot)


# ------------------------------------------------------------------ Komodo dragons
SPINE = [  # (along the body from the snout, half-width, half-height, height of the middle above the ground)
    (0.0, 0.03, 0.03, 0.16), (0.12, 0.08, 0.06, 0.2), (0.3, 0.12, 0.09, 0.24), (0.45, 0.13, 0.11, 0.27), (0.65, 0.15, 0.14, 0.27),
    (0.9, 0.22, 0.17, 0.27), (1.2, 0.27, 0.19, 0.26), (1.5, 0.28, 0.19, 0.25), (1.75, 0.24, 0.17, 0.24), (1.95, 0.19, 0.15, 0.2),
    (2.2, 0.14, 0.12, 0.14), (2.5, 0.1, 0.09, 0.1), (2.8, 0.07, 0.06, 0.07), (3.05, 0.04, 0.04, 0.05), (3.25, 0.015, 0.015, 0.03)]


def dragon(name, x, y, heading, sway, seed, walk=0, tongue=False):
    """A Komodo dragon on the sand: its body lofted round a sinuous spine, its legs splayed out to the
    sides, its eyes and, if `tongue`, its forked tongue flicking. Walking, it stands higher on its legs,
    one front leg and the opposite hind leg striding forward, its head raised."""
    dr = random.Random(seed)
    z0 = height(x, y)
    lift = 0.07 * DS * walk
    pts = []
    yaw = heading
    px, py = x, y
    for i, (s, hw, hh, zc) in enumerate(SPINE):
        if i:
            step = (s - SPINE[i - 1][0]) * DS
            yaw += sway * math.sin(s * 2.4 + dr.uniform(-0.2, 0.2)) * step / DS
            px, py = px - step * math.cos(yaw), py - step * math.sin(yaw)
        head = 0.3 * walk * max(0.0, 1.0 - s / 0.8)
        pts.append((px, py, yaw, hw * DS, hh * DS, (zc + head) * DS + lift * min(1.0, max(0.0, (2.3 - s) / 0.6))))
    bm = bmesh.new()
    n = 14
    rings = []
    for px, py, yaw, hw, hh, zc in pts:
        sx, sy = -math.sin(yaw), math.cos(yaw)
        ring = []
        for k in range(n):
            a = 2 * math.pi * k / n
            flat = 0.75 if math.sin(a) < 0 else 1.0
            ring.append(bm.verts.new(PL.p(px + sx * hw * math.cos(a), py + sy * hw * math.cos(a), z0 + zc + hh * math.sin(a) * flat)))
        rings.append(ring)
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a_[k], a_[j], b_[j], b_[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    finish(name, bm, M['kmSkin'], smooth_all=True)
    for i, side_ in ((5, 1), (5, -1), (8, 1), (8, -1)):                  # legs: shoulder, elbow out to the side, foot
        px, py, yaw, hw, hh, zc = pts[i]
        fx, fy = math.cos(yaw), math.sin(yaw)                            # toward the head
        sx, sy = -math.sin(yaw) * side_, math.cos(yaw) * side_
        fwd = (0.12 if i == 5 else -0.08) * DS
        fwd += walk * (0.22 if (i == 5) == (side_ > 0) else -0.18) * DS
        sh = PL.p(px + sx * hw * 0.7, py + sy * hw * 0.7, z0 + zc - 0.02 * DS)
        el = PL.p(px + sx * (hw + 0.24 * DS) + fx * fwd * 0.5, py + sy * (hw + 0.24 * DS) + fy * fwd * 0.5, z0 + 0.2 * DS + lift)
        ft = PL.p(px + sx * (hw + 0.28 * DS) + fx * (fwd + 0.1 * DS), py + sy * (hw + 0.28 * DS) + fy * (fwd + 0.1 * DS), z0 + 0.03 * DS)
        rod(f'{name}Leg{i}{side_}a', M['kmSkin'], sh, el, 0.09 * DS * S, 0.075 * DS * S)
        rod(f'{name}Leg{i}{side_}b', M['kmSkin'], el, ft, 0.075 * DS * S, 0.055 * DS * S)
        FEET.append((ft + Vector((fx * 0.06 * DS * S, fy * 0.06 * DS * S, 0.0)), 0.1 * DS * S, 0.4))
    px, py, yaw, hw, hh, zc = pts[2]
    for side_ in (1, -1):
        EYES.append((PL.p(px - math.sin(yaw) * side_ * hw * 0.8, py + math.cos(yaw) * side_ * hw * 0.8, z0 + zc + hh * 0.62), 0.022 * DS * S, 1.0))
    if tongue:
        px, py, yaw, hw, hh, zc = pts[0]
        fx, fy = math.cos(yaw), math.sin(yaw)
        base = PL.p(px, py, z0 + zc - 0.01)
        tip = PL.p(px + fx * 0.25 * DS, py + fy * 0.25 * DS, z0 + zc - 0.03)
        rod(f'{name}Tongue', M['kmTongue'], base, tip, 0.016 * DS * S, 0.013 * DS * S, 6)
        for side_ in (1, -1):
            rod(f'{name}Fork{side_}', M['kmTongue'], tip, tip + Vector(((fx - math.sin(yaw) * side_ * 0.6) * 0.09 * DS * S, (fy + math.cos(yaw) * side_ * 0.6) * 0.09 * DS * S, 0.0)),
                0.012 * DS * S, 0.008 * DS * S, 6)


FEET, EYES = [], []
dragon('kmDragon0', -2.5, -6.6, math.radians(-120), 0.9, 1, walk=1, tongue=True)
dragon('kmDragon1', -7.5, -1.8, math.radians(170), -0.7, 2)
dragon('kmDragon2', 3.5, -7.8, math.radians(-75), 0.6, 3, walk=1, tongue=True)
dragon('kmDragon3', 4.5, -1.5, math.radians(-10), -1.0, 4)
dragon('kmDragon4', -10.0, -3.8, math.radians(-100), 0.8, 5)
blob_cloud('kmFeet', M['kmSkin'], FEET, subdivisions=1)
blob_cloud('kmEyes', M['kmEye'], EYES, subdivisions=1)


# ------------------------------------------------------------------ lontar palms
def fan(bm, c, d, p, R=1.1, pleats=20):
    """A stiff round fan leaf, two-thirds of a circle, its base at c, facing along d x p, its pleats
    folded a little up and down."""
    nrm = d.cross(p).normalized()
    centre = bm.verts.new(c)
    arc = []
    for k in range(pleats + 1):
        phi = -1.9 + 3.8 * k / pleats
        ray = d * math.cos(phi) + p * math.sin(phi)
        arc.append(bm.verts.new(c + ray * R * S * (0.92 + 0.08 * (k % 2)) + nrm * (0.05 if k % 2 else -0.05) * S))
    for a_, b_ in zip(arc, arc[1:]):
        bm.faces.new((centre, a_, b_))


def lontar(name, x, y, h, seed):
    """A lontar palm: its tall straight trunk, a sparse ball of stiff round fan leaves each on its long
    stalk radiating out, gaps between them, and a skirt of a few dead brown ones hanging below."""
    lr = random.Random(seed)
    z = height(x, y)
    top = Vector((x + lr.uniform(-0.3, 0.3), y + lr.uniform(-0.3, 0.3), z + h))
    rod(name + 'Trunk', M['kmPalmTrunk'], PL.p(x, y, z - 0.3), PL.p(*top), 0.3 * S, 0.22 * S, 14)
    green, dead = bmesh.new(), bmesh.new()
    golden = math.pi * (3 - math.sqrt(5))
    for k in range(13):
        up = 0.95 - 1.2 * k / 12                                            # spread evenly over the ball, a little more above
        a = golden * k + lr.uniform(-0.2, 0.2)
        d = Vector((math.cos(a) * math.sqrt(max(0.0, 1 - up * up)), math.sin(a) * math.sqrt(max(0.0, 1 - up * up)), up)).normalized()
        base = top + d * 1.9
        STALKS.append((PL.p(*top), PL.p(*base)))
        p = d.cross(Vector((0, 0, 1)))
        p = p.normalized() if p.length > 0.1 else Vector((1, 0, 0))
        fan(green, PL.p(*base), d, p.cross(d).normalized() * 0.3 + p * 0.95)
    for k in range(5):
        a = 2 * math.pi * k / 5 + lr.uniform(-0.2, 0.2)
        d = Vector((math.cos(a) * 0.3, math.sin(a) * 0.3, -0.95)).normalized()
        fan(dead, PL.p(*(top + Vector((math.cos(a) * 0.3, math.sin(a) * 0.3, -0.4)))), d, Vector((-math.sin(a), math.cos(a), 0.0)), 0.9, 12)
    finish(name + 'Fans', green, M['kmFan'], smooth_sides=False)
    finish(name + 'Skirt', dead, M['kmDeadFan'], smooth_sides=False)


STALKS = []
PALMS = ((-10.5, 2.5, 8.5), (-7.0, 8.5, 9.5), (5.5, 5.0, 9.0), (10.5, 0.5, 8.0), (1.0, 10.0, 9.0))
for k, (x, y, h) in enumerate(PALMS):
    lontar(f'kmLontar{k}', x, y, h, 50 + k)
for k, (p0, p1) in enumerate(STALKS):
    rod(f'kmStalk{k}', M['kmStalk'], p0, p1, 0.05 * S, 0.035 * S, 5)


# ------------------------------------------------------------------ the savanna: grass tufts, shrubs in clumps, gnarled shade trees, boulders
def gnarled(name, x, y, h, r, seed):
    """A gnarled shade tree: its twisting trunk, its boughs and its broad flat crown."""
    gr = random.Random(seed)
    z = height(x, y)
    pts = [(x, y, z - 0.3)]
    cx, cy = x, y
    for f in (0.25, 0.5, 0.7):
        cx, cy = cx + gr.uniform(-0.45, 0.45), cy + gr.uniform(-0.45, 0.45)
        pts.append((cx, cy, z + h * f))
    tube(name + 'Trunk', M['kmBark'], [PL.p(*p) for p in pts], 0.26 * S)
    for j in range(4):
        a = 2 * math.pi * j / 4 + gr.uniform(-0.4, 0.4)
        ex, ey = cx + r * 0.7 * math.cos(a), cy + r * 0.7 * math.sin(a)
        tube(f'{name}Bough{j}', M['kmBark'], [PL.p(cx, cy, z + h * 0.7), PL.p((cx + ex) / 2, (cy + ey) / 2, z + h * 0.78 + gr.uniform(-0.2, 0.3)),
                                              PL.p(ex, ey, z + h * 0.88)], 0.1 * S)
        for i in range(3):
            CROWNS[('kmLeaf', 'kmLeafDry')[(i + j) % 3 == 0]].append((PL.p(ex + gr.uniform(-0.7, 0.7), ey + gr.uniform(-0.7, 0.7), z + h * 0.92 + gr.uniform(-0.2, 0.3)),
                                                                       r * gr.uniform(0.35, 0.48) * S, 0.5))
    CROWNS['kmLeaf'].append((PL.p(cx, cy, z + h * 0.98), r * 0.5 * S, 0.45))


CROWNS = {'kmLeaf': [], 'kmLeafDry': []}
TREES = ((-12.0, 5.5, 4.6, 2.1), (8.0, 10.5, 5.0, 2.3), (12.5, 3.5, 4.4, 2.0), (-3.0, 13.0, 4.8, 2.1))
for k, (x, y, h, r) in enumerate(TREES):
    gnarled(f'kmTree{k}', x, y, h, r, 90 + k)


def clear(x, y, gap, rim):
    """Away from the beach, the trail, the rim and the trees' trunks."""
    if out(x, y) > beach_edge(x, y) - 0.6 or on_trail(x, y, gap) or PL.r(x, y) > PL.reach - rim:
        return False
    return all(math.hypot(x - t[0], y - t[1]) > gap + 0.4 for t in TREES + PALMS)


TUFTS = {'kmTuft': bmesh.new(), 'kmTuft2': bmesh.new()}
placed = 0
while placed < 1500:
    x, y = rng.uniform(-17.5, 17.5), rng.uniform(-7.0, 17.5)
    if not clear(x, y, 0.9, 0.8):
        continue
    bm = TUFTS[rng.choice(('kmTuft', 'kmTuft2'))]
    z = height(x, y) - 0.05
    h, r = rng.uniform(0.35, 0.7), rng.uniform(0.25, 0.45)
    for j in range(7):
        a = 2 * math.pi * j / 7 + rng.uniform(-0.3, 0.3)
        ca, sa = math.cos(a), math.sin(a)
        lean = rng.uniform(0.4, 1.0)
        bm.faces.new((bm.verts.new(PL.p(x + ca * 0.08 - sa * 0.05, y + sa * 0.08 + ca * 0.05, z)), bm.verts.new(PL.p(x + ca * 0.08 + sa * 0.05, y + sa * 0.08 - ca * 0.05, z)),
                      bm.verts.new(PL.p(x + ca * r * lean, y + sa * r * lean, z + h * rng.uniform(0.75, 1.0)))))
    placed += 1
for mat, bm in TUFTS.items():
    finish(mat + 'Tufts', bm, M[mat], smooth_sides=False)

placed = 0
while placed < 16:
    x, y = rng.uniform(-16.0, 16.0), rng.uniform(-5.0, 16.0)
    if not clear(x, y, 1.8, 2.6):
        continue
    for j in range(rng.randint(3, 5)):
        bx, by = x + rng.uniform(-1.2, 1.2), y + rng.uniform(-1.2, 1.2)
        r = rng.uniform(0.5, 0.95)
        CROWNS[rng.choice(('kmLeaf', 'kmLeafDry'))].append((PL.p(bx, by, height(bx, by) + r * 0.45), r * S, 0.75))
    placed += 1
for mat, blobs in CROWNS.items():
    blob_cloud(mat + 'Crowns', M[mat], blobs, subdivisions=2)
ROCKS = []
placed = 0
while placed < 9:
    x, y = rng.uniform(-16.0, 16.0), rng.uniform(-5.0, 16.0)
    if not clear(x, y, 1.5, 1.4):
        continue
    r = rng.uniform(0.4, 0.9)
    ROCKS.append((PL.p(x, y, height(x, y) + r * 0.15), r * S, 0.6))
    placed += 1
blob_cloud('kmBoulders', M['kmRock'], ROCKS, subdivisions=2)


# ------------------------------------------------------------------ the jetty and the boats
def jetty_at(u, v):
    return JX0 + u * math.cos(JA) - v * math.sin(JA), JY0 + u * math.sin(JA) + v * math.cos(JA)


K.turned_box('deck', *jetty_at(JLEN / 2, 0.0), JLEN, 1.9, DECK - 0.22, DECK, JA)
for i in range(1, 4):
    for v in (-0.85, 0.85):
        x, y = jetty_at(2.0 * i, v)
        cylinder(f'kmPile{i}{v}', M['kmPile'], 0.12 * S, (DECK + 0.4) * S, PL.p(x, y, min(height(x, y), 0.0) - 0.4), segs=10)


class Frame:
    def __init__(self, x, y, fx, fy, z):
        self.x, self.y, self.fx, self.fy, self.z = x, y, fx, fy, z
        self.a = math.atan2(fy, fx)

    def at(self, u, v):
        return self.x + u * self.fx - v * self.fy, self.y + u * self.fy + v * self.fx


def hull(name, x, y, a, L, Bm, D, z0=-0.4):
    """A boat's hull, L long and Bm wide: a pointed bow raised high, the sheer sweeping down to the waist
    and up a little to a rounded stern, a blue band along under the sheer and white below."""
    ca, sa = math.cos(a), math.sin(a)
    white, blue, deck = bmesh.new(), bmesh.new(), bmesh.new()
    secs_w, secs_b, secs_d = [], [], []
    for i in range(17):
        s = i / 16
        u = (s - 0.5) * L
        bow = max(0.0, s - 0.55) / 0.45
        stern = max(0.0, 0.18 - s) / 0.18
        half = max(0.03, Bm / 2 * (1 - bow) ** 1.3 * (1 - 0.35 * stern * stern))
        sheer = z0 + D + 0.7 * bow * bow + 0.2 * stern
        keel = z0 + 0.5 * bow ** 1.5 + 0.25 * stern
        band = sheer - 0.28
        prof = [(-half, band), (-half * 0.96, keel + (band - keel) * 0.45), (-half * 0.5, keel + 0.06), (0.0, keel), (half * 0.5, keel + 0.06),
                (half * 0.96, keel + (band - keel) * 0.45), (half, band)]
        secs_w.append([white.verts.new(PL.p(x + ca * u - sa * v, y + sa * u + ca * v, w)) for v, w in prof])
        secs_b.append([blue.verts.new(PL.p(x + ca * u - sa * v * k_, y + sa * u + ca * v * k_, w)) for v, w, k_ in ((-half, band, 1.0), (-half, sheer, 1.02),
                                                                                                                   (half, sheer, 1.02), (half, band, 1.0))])
        dz = z0 + D - 0.18 + 0.3 * bow * bow
        secs_d.append([deck.verts.new(PL.p(x + ca * u - sa * v, y + sa * u + ca * v, dz)) for v in (-half * 0.93, half * 0.93)])
    for s0, s1 in zip(secs_w, secs_w[1:]):
        for j in range(len(s0) - 1):
            white.faces.new((s0[j], s1[j], s1[j + 1], s0[j + 1]))
    for s0, s1 in zip(secs_b, secs_b[1:]):
        for j in range(3):
            blue.faces.new((s0[j], s1[j], s1[j + 1], s0[j + 1]))
    for s0, s1 in zip(secs_d, secs_d[1:]):
        deck.faces.new((s0[0], s1[0], s1[1], s0[1]))
    white.faces.new(list(reversed(secs_w[0])))
    blue.faces.new(list(reversed(secs_b[0])))
    white.faces.new(secs_w[-1])
    blue.faces.new(secs_b[-1])
    finish(name, white, M['kmHull'], smooth_sides=True)
    finish(name + 'Deck', deck, M['kmDeck'], smooth_sides=False)
    finish(name + 'Band', blue, M['kmHullBlue'], smooth_sides=True)
    return Frame(x, y, ca, sa, z0 + D)


def tour_boat(name, x, y, a, L, cabin=True):
    """A wooden boat: its hull with its planked deck inside the bulwarks, and, if `cabin`, its cabin with
    windows under a roof, both set inside the hull's full-beam middle."""
    Bm = L * 0.3
    F = hull(name, x, y, a, L, Bm, 1.25)
    if cabin:
        K.turned_box('hullWhite', *F.at(-0.12 * L, 0.0), L * 0.36, Bm * 0.6, F.z - 0.1, F.z + 1.45, F.a)
        for side_ in (-1, 1):
            nx, ny = -F.fy * side_, F.fx * side_
            for u in (-0.24, -0.12, 0.0):
                K.opening('glass', *F.at(u * L, side_ * Bm * 0.3), F.z + 0.7, L * 0.08, 0.5, nx, ny, 'rect', 0.08)
        K.opening('glass', *F.at(0.06 * L, 0.0), F.z + 0.75, Bm * 0.45, 0.45, F.fx, F.fy, 'rect', 0.08)
        K.turned_box('roof', *F.at(-0.12 * L, 0.0), L * 0.42, Bm * 0.72, F.z + 1.45, F.z + 1.57, F.a)
    else:
        K.turned_box('roof', *F.at(-0.05 * L, 0.0), L * 0.14, Bm * 0.5, F.z - 0.1, F.z + 0.55, F.a)


tour_boat('kmBoat0', *jetty_at(5.3, -2.5), JA, 6.5)
tour_boat('kmBoat1', -7.5, -12.8, math.radians(165), 5.0, cabin=False)

# ------------------------------------------------------------------ the ranger and the visitors
RANGER = (-5.0, -6.2)
z = height(*RANGER)
tube('kmStick', M['kmStick'], [PL.p(RANGER[0] + 0.35, RANGER[1] - 0.15, z), PL.p(RANGER[0] + 0.6, RANGER[1] - 0.3, z + 2.1)], 0.035 * S)
for side_ in (-1, 1):
    tube(f'kmStickFork{side_}', M['kmStick'], [PL.p(RANGER[0] + 0.6, RANGER[1] - 0.3, z + 2.1), PL.p(RANGER[0] + 0.6 + side_ * 0.14, RANGER[1] - 0.36, z + 2.38)],
         0.028 * S)
spots = [RANGER, (6.5, -5.0), (7.6, -4.1), (7.2, -6.3), (8.4, -5.3), (-6.3, 0.5), (-5.6, 5.0), jetty_at(3.0, 0.3)]
K.people([(x, y, height(x, y) if out(x, y) < 0 else DECK) for x, y in spots], PL.people_scale(), seed=4520)
K.build({'deck': M['kmWood'], 'hullWhite': M['kmHull'], 'roof': M['kmRoof'], 'glass': M['kmGlass']})
render('komodo')
