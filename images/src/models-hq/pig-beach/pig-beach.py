# Pig Beach in the high-quality look (hq.py, parts.py), laid out in metres: Big Major Cay in the Exumas,
# its beach of white coral sand curving round turquoise shallows, palest over the sand and deepening
# offshore; the swimming pigs, pink, ginger and dark, some lying and rooting on the sand, others paddling
# out with their snouts up to the boats, each with its round body, its snout, flopping ears, short legs and
# curled tail; three tour boats moored in the shallows, white hulls with a blue band under the sheer, a
# canopy on its frame and outboard motors at the stern; visitors wading among the pigs and on the sand;
# coconut palms leaning out over the beach, and the cay's low scrub and sea grape behind, with grey
# limestone rocks at both points of the beach.
# The ground is one piece with the base (ground_tile): the sea runs out over the edge.
# Run: blender -b --factory-startup -P pig-beach.py -- pig-beach-1024.png 1024 pig-beach.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
PL = Plan(0.115)
S = PL.S
rng = random.Random(7618)

PS = 1.5                          # pigs drawn larger than life, as the people are, so they read beside them

M['pbSand'] = material('pbSand', '#f1ebdc', 0.9, vary='#e9e0cb', vary_scale=5, bump=0.3, bump_scale=500)
M['pbSandWet'] = material('pbSandWet', '#d6cdb8', 0.55, vary='#cec4ae', vary_scale=10, bump=0.2, bump_scale=500)
M['pbDune'] = material('pbDune', '#c9bf98', 0.95, vary='#b8b083', vary_scale=16, bump=0.5, bump_scale=500)
M['pbScrubGround'] = material('pbScrubGround', '#8f9a5c', 0.95, vary='#7f8a50', vary_scale=16, bump=0.6, bump_scale=600)
M['pbSide1'] = material('pbSide1', '#b3a688', 0.95, vary='#a6997c', vary_scale=20, bump=0.4, bump_scale=300)
M['pbSide2'] = material('pbSide2', '#9d9074', 0.95, vary='#908468', vary_scale=20, bump=0.4, bump_scale=300)
M['pbSeaCut'] = material('pbSeaCut', '#1a8db0', 0.3, vary='#2196b6', vary_scale=8, coat=0.2)
M['pbLime'] = cavity(material('pbLime', '#aaa497', 0.9, vary='#7f7a70', vary_scale=25, bump=1.0, bump_scale=700), 0.04, 0.45)
M['pbPigPink'] = material('pbPigPink', '#e2b19f', 0.6, vary='#d9a592', vary_scale=20, sss=0.1)
M['pbPigGinger'] = material('pbPigGinger', '#c98f63', 0.65, vary='#bb8258', vary_scale=20)
M['pbPigDark'] = material('pbPigDark', '#4e423c', 0.65, vary='#5d5048', vary_scale=20)
M['pbPigTan'] = material('pbPigTan', '#d6b893', 0.65, vary='#c9aa84', vary_scale=20)
M['pbSnout'] = material('pbSnout', '#c98d7e', 0.5)
M['pbEye'] = material('pbEye', '#1d1a16', 0.3)
M['pbFoam'] = material('pbFoam', '#e2f6f2', 0.4)
M['pbTrunk'] = material('pbTrunk', '#8c7a64', 0.9, vary='#7a6a56', vary_scale=40, bump=0.8, bump_scale=120)
M['pbFrond'] = material('pbFrond', '#4f8a3a', 0.7, vary='#5f9a44', vary_scale=20)
M['pbFrondDry'] = material('pbFrondDry', '#9a8a56', 0.8)
M['pbNut'] = material('pbNut', '#6b7a30', 0.6)
M['pbScrub'] = material('pbScrub', '#4f7a38', 0.85, vary='#5c8640', vary_scale=40, bump=0.6, bump_scale=300)
M['pbSeaGrape'] = material('pbSeaGrape', '#7a9e48', 0.8, vary='#8aaa52', vary_scale=40, bump=0.6, bump_scale=300)
M['pbGrass'] = material('pbGrass', '#a9a866', 0.95, vary='#999858', vary_scale=40)
M['pbHull'] = material('pbHull', '#f2f3f0', 0.35, vary='#e8e9e5', vary_scale=10)
M['pbHullBlue'] = material('pbHullBlue', '#2a64a0', 0.45)
M['pbDeck'] = material('pbDeck', '#d9d6cc', 0.7)
M['pbCanopy'] = material('pbCanopy', '#3d86b8', 0.7)
M['pbSteel'] = material('pbSteel', '#c8ccd0', 0.3, metallic=0.8)
M['pbMotor'] = material('pbMotor', '#2b2d30', 0.4)


def sea(name):
    """The sea: glossy, rippled water whose colour follows the mesh's 'depth' (0 at the shore, 1 well
    out), palest over the white sand and deepening to turquoise and blue, with patches of sea grass."""
    mat = material(name, '#5fd6d2', 0.2, bump=0.06, bump_scale=60, coat=0.2)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    att = n.new('ShaderNodeAttribute')
    att.attribute_name = 'depth'
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    stops = ((0.0, '#d2f5ec'), (0.1, '#9ee9de'), (0.35, '#4fd3d4'), (0.65, '#1fb0cc'), (1.0, '#1486b5'))
    els[0].position, els[0].color = stops[0][0], lin(stops[0][1])
    els[1].position, els[1].color = stops[-1][0], lin(stops[-1][1])
    for pos, col in stops[1:-1]:
        els.new(pos).color = lin(col)
    l.new(att.outputs['Fac'], ramp.inputs['Fac'])
    coord = n.new('ShaderNodeTexCoord')
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 4.0
    tex.inputs['Detail'].default_value = 4.0
    l.new(coord.outputs['Object'], tex.inputs['Vector'])
    patch = n.new('ShaderNodeValToRGB')
    patch.color_ramp.elements[0].position, patch.color_ramp.elements[0].color = 0.58, (0, 0, 0, 1)
    patch.color_ramp.elements[1].position, patch.color_ramp.elements[1].color = 0.68, (0.45, 0.45, 0.45, 1)
    l.new(tex.outputs['Fac'], patch.inputs['Fac'])
    band = n.new('ShaderNodeMapRange')
    band.inputs['From Min'].default_value = 0.3
    band.inputs['From Max'].default_value = 0.5
    l.new(att.outputs['Fac'], band.inputs['Value'])
    mask = n.new('ShaderNodeMath')
    mask.operation = 'MULTIPLY'
    l.new(patch.outputs['Color'], mask.inputs[0])
    l.new(band.outputs['Result'], mask.inputs[1])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs['B'].default_value = lin('#3f8f86')
    l.new(mask.outputs['Value'], mix.inputs['Factor'])
    l.new(ramp.outputs['Color'], mix.inputs['A'])
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    return mat


M['pbSea'] = sea('pbSea')


# ------------------------------------------------------------------ the cove
def shore_y(x):
    return -2.5 + 0.02 * x * x - 0.7 * math.sin(x / 4.5)


def out(x, y):
    """How far out to sea a point is (negative on land)."""
    return shore_y(x) - y


def nz2(x, y, f, seed):
    return noise.noise(Vector((x * f, y * f, seed)))


BEACH = 6.0                       # the beach's depth from the water's edge


def height(x, y):
    d = out(x, y)
    if d > 0.0:
        return 0.0
    z = 0.6 * sst(0.0, -BEACH, d) + 1.0 * sst(-BEACH + 1.0, -BEACH - 6.0, d)
    return z + (0.25 * nz2(x, y, 0.2, 1.0) + 0.1 * nz2(x, y, 0.6, 2.0)) * sst(-BEACH + 1.0, -BEACH - 3.0, d)


def beach_edge(x, y):
    return -BEACH + 1.0 * nz2(x, y, 0.3, 5.0)


def pick(z, nz, x, y):
    mx, my = x / S, y / S
    d = out(mx, my)
    if d > 0.0:
        return 0
    if d > -0.9:
        return 2
    if d > beach_edge(mx, my):
        return 1
    return 4 if d < beach_edge(mx, my) - 2.0 + nz2(mx, my, 0.4, 6.0) else 3


def side(z, x, y):
    if z > -1.1 * S and out(x / S, y / S) > 0.0:
        return 7
    return 5 if int(z / S / 0.6) % 2 == 0 else 6


land = ground_tile(lambda x, y: height(x / S, y / S) * S, [M['pbSea'], M['pbSand'], M['pbSandWet'], M['pbDune'], M['pbScrubGround'],
                                                            M['pbSide1'], M['pbSide2'], M['pbSeaCut']], pick, rings=320, segs=1000, side=side, side_rows=10)
depth = land.data.color_attributes.new('depth', 'FLOAT_COLOR', 'POINT')
for v, c in zip(land.data.vertices, depth.data):
    k = min(1.0, max(0.0, out(v.co.x / S, v.co.y / S) / 9.5))
    c.color = (k, k, k, 1.0)
K = Kit(PL)


def rod(name, mat, p0, p1, r0, r1, segs=12):
    """A round tapering piece from p0 to p1 (world points)."""
    d = p1 - p0
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    cylinder(name, mat, r0, d.length, (0, 0, 0), segs=segs, r2=r1, matrix=Matrix.Translation(p0) @ rot)


# ------------------------------------------------------------------ the pigs
PIG = [  # (along the body from the snout, half-width, half-height, height of the middle above the ground)
    (0.0, 0.07, 0.06, 0.4), (0.06, 0.08, 0.075, 0.41), (0.2, 0.13, 0.13, 0.44), (0.36, 0.18, 0.19, 0.48), (0.55, 0.23, 0.25, 0.5),
    (0.8, 0.25, 0.27, 0.5), (1.0, 0.24, 0.26, 0.5), (1.15, 0.2, 0.22, 0.5), (1.25, 0.12, 0.14, 0.52), (1.29, 0.03, 0.04, 0.53)]


def pig(name, x, y, heading, mat, swim=False, lie=False):
    """A pig: its round body lofted along its length, its snout disc, its eyes and flopping ears, short
    legs and a curled tail. Swimming, it lies low in the water with only its back showing, its head held
    up and a ring of foam round it; lying, it rests on the sand on its side, its legs out."""
    z0 = 0.0 if swim else height(x, y)
    fx, fy = math.cos(heading), math.sin(heading)
    sx, sy = -fy, fx
    rings, secs = [], []
    bm = bmesh.new()
    n = 14
    for s, hw, hh, zc in PIG:
        if swim:
            zc = zc - 0.45 + 0.36 * max(0.0, 1.0 - s / 0.45)             # the back just out of the water, the head up
        elif lie:
            zc = zc - 0.22
        px, py = x - fx * s * PS, y - fy * s * PS
        secs.append((px, py, hw * PS, hh * PS, zc * PS))
        rings.append([bm.verts.new(PL.p(px + sx * hw * PS * math.cos(2 * math.pi * k / n) * (0.85 if lie else 1.0), py + sy * hw * PS * math.cos(2 * math.pi * k / n),
                                        z0 + zc * PS + hh * PS * math.sin(2 * math.pi * k / n))) for k in range(n)])
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a_[k], a_[j], b_[j], b_[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    finish(name, bm, M[mat], smooth_all=True)
    px, py, hw, hh, zc = secs[0]
    rod(name + 'Snout', M['pbSnout'], PL.p(px + fx * 0.02, py + fy * 0.02, z0 + zc), PL.p(px + fx * 0.05 * PS, py + fy * 0.05 * PS, z0 + zc), 0.065 * PS * S,
        0.065 * PS * S, 14)
    px, py, hw, hh, zc = secs[2]
    for side_ in (1, -1):
        EYES.append((PL.p(px + sx * side_ * hw * 0.62 + fx * 0.03, py + sy * side_ * hw * 0.62 + fy * 0.03, z0 + zc + hh * 0.55), 0.028 * PS * S, 1.0))
    px, py, hw, hh, zc = secs[3]
    for side_ in (1, -1):                                                # the ears: flaps from the top of the head, flopping forward
        root = Vector((px + sx * side_ * hw * 0.55, py + sy * side_ * hw * 0.55, z0 + zc + hh * 0.85))
        tip = root + Vector((fx * 0.22 * PS + sx * side_ * 0.1 * PS, fy * 0.22 * PS + sy * side_ * 0.1 * PS, -0.02 * PS))
        w = Vector((sx * 0.09 * PS, sy * 0.09 * PS, 0.03 * PS))
        ear = bmesh.new()
        ear.faces.new([ear.verts.new(PL.p(*p)) for p in (root - w, root + w, tip)])
        finish(f'{name}Ear{side_}', ear, M[mat], smooth_sides=False)
    if not swim:
        for along, side_ in ((0.5, 1), (0.5, -1), (1.05, 1), (1.05, -1)):
            px, py = x - fx * along * PS, y - fy * along * PS
            if lie:                                                      # lying on its side, the legs out along the sand
                top = PL.p(px + sx * side_ * 0.1 * PS, py + sy * side_ * 0.1 * PS, z0 + 0.12 * PS)
                foot = PL.p(px + sx * side_ * 0.45 * PS + fx * 0.08 * PS, py + sy * side_ * 0.45 * PS + fy * 0.08 * PS, z0 + 0.06 * PS)
            else:
                top = PL.p(px + sx * side_ * 0.13 * PS, py + sy * side_ * 0.13 * PS, z0 + 0.36 * PS)
                foot = PL.p(px + sx * side_ * 0.14 * PS, py + sy * side_ * 0.14 * PS, z0 - 0.02)
            rod(f'{name}Leg{along}{side_}', M[mat], top, foot, 0.065 * PS * S, 0.05 * PS * S, 10)
        px, py, hw, hh, zc = secs[-1]
        tail = [PL.p(px - fx * 0.02 * PS + sx * 0.03 * PS * math.sin(t) - fx * 0.04 * PS * math.cos(t), py - fy * 0.02 * PS + sy * 0.03 * PS * math.sin(t)
                     - fy * 0.04 * PS * math.cos(t), z0 + zc + 0.04 * PS * (1 + math.sin(t * 1.3))) for t in (0.0, 1.2, 2.4, 3.6, 4.8)]
        tube(name + 'Tail', M[mat], tail, 0.016 * PS * S)
    else:
        g = PL.p(x - fx * 0.62 * PS, y - fy * 0.62 * PS, 0.015)               # a ripple of foam round it at the waterline
        ring = Matrix.Translation(g) @ Matrix.Rotation(heading, 4, 'Z') @ Matrix.Diagonal(Vector((0.8 * PS * S, 0.36 * PS * S, 1.0, 1.0)))
        annulus(name + 'Foam', M['pbFoam'], 1.0, 0.75, 0.0, 0.004 * S, segs=40, matrix=ring)


EYES = []
for k, (x, y, a, mat, lie) in enumerate(((-4.0, -0.8, 20, 'pbPigPink', False), (-1.0, 0.6, -150, 'pbPigGinger', True), (2.4, -1.0, -70, 'pbPigTan', False),
                                          (5.0, 0.8, 200, 'pbPigDark', False), (-6.6, 1.2, -40, 'pbPigPink', True), (0.8, 2.0, 120, 'pbPigPink', False),
                                          (7.2, -0.3, -100, 'pbPigGinger', False))):
    pig(f'pbPig{k}', x, y, math.radians(a), mat, lie=lie)
for k, (x, y, a, mat) in enumerate(((4.6, -5.8, -60, 'pbPigPink'), (2.0, -4.6, -40, 'pbPigGinger'), (-1.0, -7.0, -100, 'pbPigTan'), (-4.6, -5.2, -150, 'pbPigPink'),
                                     (-1.6, -4.4, -110, 'pbPigDark'), (3.0, -8.4, 10, 'pbPigPink'), (-3.0, -8.6, -80, 'pbPigGinger'))):
    pig(f'pbSwimmer{k}', x, y, math.radians(a), mat, swim=True)
blob_cloud('pbEyes', M['pbEye'], EYES, subdivisions=1)


# ------------------------------------------------------------------ the boats
class Frame:
    def __init__(self, x, y, fx, fy, z):
        self.x, self.y, self.fx, self.fy, self.z = x, y, fx, fy, z
        self.a = math.atan2(fy, fx)

    def at(self, u, v):
        return self.x + u * self.fx - v * self.fy, self.y + u * self.fy + v * self.fx


def hull(name, x, y, a, L, Bm, D, z0=-0.35):
    """A speedboat's hull, L long and Bm wide: a pointed bow raised a little, the sheer running back to a
    broad square transom, a blue band along under the sheer and white below, and its deck inside."""
    ca, sa = math.cos(a), math.sin(a)
    white, blue, deck = bmesh.new(), bmesh.new(), bmesh.new()
    secs_w, secs_b, secs_d = [], [], []
    for i in range(17):
        s = i / 16
        u = (s - 0.5) * L
        bow = max(0.0, s - 0.5) / 0.5
        half = max(0.03, Bm / 2 * (1 - bow) ** 1.4)
        sheer = z0 + D + 0.35 * bow * bow
        keel = z0 + 0.4 * bow ** 1.6
        band = sheer - 0.22
        prof = [(-half, band), (-half * 0.95, keel + (band - keel) * 0.5), (-half * 0.45, keel + 0.08), (0.0, keel), (half * 0.45, keel + 0.08),
                (half * 0.95, keel + (band - keel) * 0.5), (half, band)]
        secs_w.append([white.verts.new(PL.p(x + ca * u - sa * v, y + sa * u + ca * v, w)) for v, w in prof])
        secs_b.append([blue.verts.new(PL.p(x + ca * u - sa * v * k_, y + sa * u + ca * v * k_, w)) for v, w, k_ in ((-half, band, 1.0), (-half, sheer, 1.02),
                                                                                                                   (half, sheer, 1.02), (half, band, 1.0))])
        dz = z0 + D - 0.15 + 0.2 * bow * bow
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
    finish(name, white, M['pbHull'], smooth_sides=True)
    finish(name + 'Band', blue, M['pbHullBlue'], smooth_sides=True)
    finish(name + 'Deck', deck, M['pbDeck'], smooth_sides=False)
    return Frame(x, y, ca, sa, z0 + D)


def tour_boat(name, x, y, a, L, motors):
    """A tour boat: its hull, a console amidships, a canopy on its four-post frame over the seats, and
    its outboard motors on the transom."""
    Bm = L * 0.33
    F = hull(name, x, y, a, L, Bm, 1.0)
    K.turned_box('console', *F.at(0.02 * L, 0.0), L * 0.1, Bm * 0.4, F.z - 0.15, F.z + 0.75, F.a)
    K.turned_box('screen', *F.at(0.08 * L, 0.0), L * 0.02, Bm * 0.4, F.z + 0.75, F.z + 1.05, F.a)
    for u in (-0.32, -0.02):
        for v in (-0.4, 0.4):
            px, py = F.at(u * L, v * Bm)
            cylinder(f'{name}Post{u}{v}', M['pbSteel'], 0.03 * S, 1.75 * S, PL.p(px, py, F.z - 0.15), segs=8)
    K.turned_box('canopy', *F.at(-0.17 * L, 0.0), L * 0.38, Bm * 0.9, F.z + 1.6, F.z + 1.7, F.a)
    for v in [0.0] if motors == 1 else [-0.18, 0.18]:
        px, py = F.at(-0.53 * L, v * Bm)
        K.turned_box('motor', px, py, 0.4, 0.32, F.z - 0.35, F.z + 0.5, F.a)
        K.turned_box('motorCap', px, py, 0.5, 0.38, F.z + 0.5, F.z + 0.7, F.a)


tour_boat('pbBoat0', 6.8, -7.6, math.radians(-110), 5.5, 2)
tour_boat('pbBoat1', -7.0, -6.8, math.radians(-70), 5.0, 2)
tour_boat('pbBoat2', -2.0, -10.6, math.radians(175), 5.0, 1)


# ------------------------------------------------------------------ coconut palms, scrub and sea grape, the limestone points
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


def palm(name, x, y, h, lean, seed):
    """A coconut palm: its ringed trunk curving out towards the sea, its crown of arching fronds, a
    couple of dry ones hanging, and its cluster of nuts."""
    pr = random.Random(seed)
    z = height(x, y)
    la = math.radians(-90 + pr.uniform(-25, 25))
    pts = []
    for t in (0.0, 0.25, 0.5, 0.75, 1.0):
        off = lean * t * t
        pts.append(Vector((x + math.cos(la) * off, y + math.sin(la) * off, z - 0.3 + h * t)))
    tube(name + 'Trunk', M['pbTrunk'], [PL.p(*p) for p in pts], 0.2 * S)
    top = pts[-1]
    green, dry = bmesh.new(), bmesh.new()
    for k in range(13):
        a = 2 * math.pi * k / 13 + pr.uniform(-0.15, 0.15)
        up = k % 3
        frond(green, top, a, pr.uniform(3.0, 3.6), (0.75, 0.45, 0.25)[up], (1.0, 0.85, 0.75)[up])
    for k in range(2):
        a = pr.uniform(0, 2 * math.pi)
        frond(dry, top - Vector((0, 0, 0.3)), a, 2.4, -0.6, 0.3)
    finish(name + 'Fronds', green, M['pbFrond'], smooth_sides=False)
    finish(name + 'Dry', dry, M['pbFrondDry'], smooth_sides=False)
    for k in range(5):
        a = 2 * math.pi * k / 5
        NUTS.append((PL.p(top.x + 0.25 * math.cos(a), top.y + 0.25 * math.sin(a), top.z - 0.35), 0.15 * S, 1.0))


NUTS = []
PALMS = ((-8.0, 3.5, 6.8, 1.4), (-4.5, 6.0, 8.0, 1.1), (-1.0, 4.5, 7.2, 1.6), (2.5, 6.5, 8.2, 1.0), (5.8, 4.0, 7.2, 1.4), (8.8, 2.6, 6.4, 1.5))
for k, (x, y, h, lean) in enumerate(PALMS):
    palm(f'pbPalm{k}', x, y, h, lean, 30 + k)
blob_cloud('pbNuts', M['pbNut'], NUTS, subdivisions=1)


def clear(x, y, gap, rim):
    """Back from the sand, away from the rim and the palms' trunks."""
    if out(x, y) > beach_edge(x, y) + 0.4 or PL.r(x, y) > PL.reach - rim:
        return False
    return all(math.hypot(x - p[0], y - p[1]) > gap + 0.3 for p in PALMS)


CROWNS = {'pbScrub': [], 'pbSeaGrape': []}
placed = 0
while placed < 34:
    x, y = rng.uniform(-12.5, 12.5), rng.uniform(-1.0, 12.5)
    if not clear(x, y, 1.0, 2.4):
        continue
    kind = 'pbSeaGrape' if out(x, y) > beach_edge(x, y) - 2.5 else rng.choice(('pbScrub', 'pbScrub', 'pbSeaGrape'))
    for j in range(rng.randint(3, 6)):
        bx, by = x + rng.uniform(-0.9, 0.9), y + rng.uniform(-0.9, 0.9)
        r = rng.uniform(0.45, 0.85)
        CROWNS[kind].append((PL.p(bx, by, height(bx, by) + r * 0.4), r * S, 0.7))
    placed += 1
for mat, blobs in CROWNS.items():
    blob_cloud(mat + 'Bushes', M[mat], blobs, subdivisions=2)

grass = bmesh.new()
placed = 0
while placed < 500:
    x, y = rng.uniform(-12.5, 12.5), rng.uniform(-2.0, 12.5)
    if not clear(x, y, 0.5, 0.6):
        continue
    z = height(x, y) - 0.04
    h, r = rng.uniform(0.3, 0.55), rng.uniform(0.2, 0.35)
    for j in range(6):
        a = 2 * math.pi * j / 6 + rng.uniform(-0.3, 0.3)
        ca, sa = math.cos(a), math.sin(a)
        grass.faces.new((grass.verts.new(PL.p(x + ca * 0.06 - sa * 0.04, y + sa * 0.06 + ca * 0.04, z)), grass.verts.new(PL.p(x + ca * 0.06 + sa * 0.04, y + sa * 0.06 - ca * 0.04, z)),
                         grass.verts.new(PL.p(x + ca * r, y + sa * r, z + h))))
    placed += 1
finish('pbGrass', grass, M['pbGrass'], smooth_sides=False)

rocks = bmesh.new()                                                     # ironshore: low flat-topped limestone, pitted and jagged
for cx, cy, n in ((-11.0, -0.8, 7), (11.2, 0.2, 6)):
    for j in range(n):
        x, y = cx + rng.uniform(-1.3, 1.3), cy + rng.uniform(-1.8, 1.8)
        if PL.r(x, y) > PL.reach - 1.1:
            continue
        r, h, z = rng.uniform(0.55, 0.95), rng.uniform(0.9, 1.4), max(height(x, y), 0.0) - 0.1
        seed = rng.uniform(0, 100)
        ico = bmesh.ops.create_icosphere(rocks, subdivisions=3, radius=1.0)
        for v in ico['verts']:
            d = v.co.copy()
            rough = 1.0 + 0.22 * noise.noise(d * 1.6 + Vector((seed, 0, 0))) + 0.1 * noise.noise(d * 5.0 + Vector((0, seed, 0)))
            top = min(d.z, 0.55 + 0.08 * noise.noise(d * 4.0 + Vector((0, 0, seed))))
            v.co = PL.p(x + d.x * r * rough, y + d.y * r * rough, z + max(top, -0.3) * h * rough)
finish('pbRocks', rocks, M['pbLime'], smooth_sides=False)

# ------------------------------------------------------------------ the visitors
spots = [(-2.6, -0.4, None), (3.6, 1.4, None), (-0.2, -1.5, None), (-7.6, 2.8, None), (5.2, -6.6, -0.5), (3.9, -7.0, -0.5), (-5.6, -6.6, -0.5), (-0.8, -9.2, -0.5),
         (1.4, -6.0, -0.45)]
K.people([(x, y, height(x, y) if z is None else z) for x, y, z in spots], PL.people_scale(), seed=7618)
K.build({'console': M['pbHull'], 'screen': M['pbMotor'], 'canopy': M['pbCanopy'], 'motor': M['pbMotor'], 'motorCap': M['pbHull']})
render('pig-beach')
