# The Great Blue Hole off Belize in the high-quality look (hq.py, parts.py), laid out in metres: the round
# sinkhole, three hundred metres across, sunk in the turquoise shallows of Lighthouse Reef; the water
# falling away at its edge in bands from turquoise through azure to the deep navy of its middle, ragged
# with the spurs and grooves of its wall; the ring of coral round it, olive and tan under the shallow
# water, its heads breaking the surface, the surf breaking white along its windward side; the lagoon
# beyond, pale over its sand, with its patch reefs; a small sandy caye on the ring with its palms and its
# white lighthouse, as on the toon; and a dive boat moored on the rim to its buoy, its divers in the water.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P great-blue-hole.py -- great-blue-hole-1024.png 1024 great-blue-hole.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.0065, origin=(0.0, 0.0))
S = PL.S


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def ramp_of(n, stops):
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = stops[0][0], lin(stops[0][1])
    els[1].position, els[1].color = stops[-1][0], lin(stops[-1][1])
    for pos, c in stops[1:-1]:
        els.new(pos).color = lin(c)
    return ramp


def sea(name, stops, coral):
    """The water, its colour by how deep it is marked on the ground's vertices (the attribute 'depth'):
    pale over sand just awash, turquoise over the reef, through azure to navy down the hole; and the
    coral seen through it in clumps, in the colours `coral`, where the reef grows (the attribute 'reef')."""
    mat = material(name, stops[0][1], 0.1, bump=0.12, bump_scale=60, coat=0.25)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    n['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.3
    at = n.new('ShaderNodeAttribute')
    at.attribute_name = 'depth'
    water = ramp_of(n, stops)
    l.new(at.outputs['Fac'], water.inputs['Fac'])
    geo = n.new('ShaderNodeNewGeometry')
    clumps = n.new('ShaderNodeTexNoise')
    clumps.inputs['Scale'].default_value = 1.0 / (22.0 * S)
    clumps.inputs['Detail'].default_value = 10.0
    clumps.inputs['Roughness'].default_value = 0.7
    l.new(geo.outputs['Position'], clumps.inputs['Vector'])
    mask = n.new('ShaderNodeMapRange')
    mask.clamp = True
    l.new(clumps.outputs['Fac'], mask.inputs['Value'])
    mask.inputs['From Min'].default_value, mask.inputs['From Max'].default_value = 0.4, 0.55
    mask.inputs['To Max'].default_value = 0.9
    rf = n.new('ShaderNodeAttribute')
    rf.attribute_name = 'reef'
    fac = n.new('ShaderNodeMath')
    fac.operation = 'MULTIPLY'
    l.new(mask.outputs['Result'], fac.inputs[0])
    l.new(rf.outputs['Fac'], fac.inputs[1])
    tint = n.new('ShaderNodeTexNoise')
    tint.inputs['Scale'].default_value = 1.0 / (4.0 * S)
    tint.inputs['Detail'].default_value = 4.0
    l.new(geo.outputs['Position'], tint.inputs['Vector'])
    cr = ramp_of(n, coral)
    l.new(tint.outputs['Fac'], cr.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(fac.outputs['Value'], mix.inputs['Factor'])
    l.new(water.outputs['Color'], mix.inputs[6])
    l.new(cr.outputs['Color'], mix.inputs[7])
    l.new(mix.outputs[2], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['gbSea'] = sea('gbSea', ((0.0, '#7fd6cc'), (0.1, '#66cdca'), (0.2, '#52c4c9'), (0.3, '#3dbfd0'), (0.33, '#3dbfd0'), (0.4, '#2399cc'),
                           (0.46, '#2399cc'), (0.52, '#1a70bd'), (0.58, '#1a70bd'), (0.65, '#134fa2'), (0.72, '#134fa2'),
                           (0.8, '#0e3984'), (1.0, '#081f58')),
                 ((0.3, '#5a5236'), (0.5, '#75623f'), (0.7, '#4f5a3d')))
M['gbSide'] = material('gbSide', '#155a86', 0.3, vary='#124f78', vary_scale=10, coat=0.3)
M['gbSand'] = material('gbSand', '#efe6cc', 0.9, vary='#e2d7b8', vary_scale=40, bump=0.3, bump_scale=300)
M['gbFoam'] = material('gbFoam', '#f5f9f7', 0.6, vary='#e3efec', vary_scale=30, bump=0.5, bump_scale=200)
M['gbWash'] = material('gbWash', '#bfe9e2', 0.4, vary='#c2e7e1', vary_scale=30)
M['gbHull'] = material('gbHull', '#f2efe8', 0.4, vary='#e6e2d9', vary_scale=20, coat=0.3)
M['gbDeck'] = material('gbDeck', '#cfc8b8', 0.7)
M['gbTrim'] = material('gbTrim', '#245a9c', 0.5)
M['gbCanopy'] = material('gbCanopy', '#2c69ad', 0.7)
M['gbGlass'] = material('gbGlass', '#27323a', 0.15, coat=0.6)
M['gbPole'] = material('gbPole', '#9aa0a6', 0.4, metallic=0.6)
M['gbBuoy'] = material('gbBuoy', '#e98a2c', 0.5)
M['gbTower'] = cavity(material('gbTower', '#f1eee6', 0.6, vary='#e4e0d6', vary_scale=20), 0.03, 0.6)
M['gbLantern'] = material('gbLantern', '#2d3136', 0.4, metallic=0.4)
M['gbFrond'] = material('gbFrond', '#4f8a35', 0.8, vary='#43792d', vary_scale=10)
M['gbBush'] = material('gbBush', '#4b7a35', 0.9, vary='#41692e', vary_scale=10, bump=0.6, bump_scale=150)

# ------------------------------------------------------------------ the hole, the reef round it, the lagoon
HX, HY, RH = 0.0, 6.0, 150.0                           # the hole's middle and its radius
CAYE = (106.0, 142.0, 22.0, 11.0, math.radians(-38.0))  # the caye on the ring: its middle, its half-length and half-width, its turn
rng = random.Random(1971)
PATCHES = []                                           # the patch reefs out in the lagoon: (x, y, radius)
while len(PATCHES) < 28:
    a, r = rng.uniform(0.0, 2 * math.pi), rng.uniform(RH + 66.0, PL.reach + 10.0)
    PATCHES.append((HX + r * math.cos(a), HY + r * math.sin(a), rng.uniform(5.0, 12.0)))


def caye(x, y):
    cx, cy, a, b, rot = CAYE
    u = (x - cx) * math.cos(rot) + (y - cy) * math.sin(rot)
    v = -(x - cx) * math.sin(rot) + (y - cy) * math.cos(rot)
    return 1.0 - math.hypot(u / a, v / b)


def on_caye(s, t):
    """The point s along the caye's length and t across it."""
    cx, cy, a, b, rot = CAYE
    return cx + s * a * math.cos(rot) - t * b * math.sin(rot), cy + s * a * math.sin(rot) + t * b * math.cos(rot)


WOBBLES = [[random.Random(31 * k + n).uniform(-1.0, 1.0) for k in range(n)] for n in (90, 91, 233)]


def wobble(a, row):
    """A smooth random wobble round the circle at the angle a, -1 to 1; the rows are unrelated, the last the finest."""
    knots = WOBBLES[row]
    u = a / (2 * math.pi) % 1.0 * len(knots)
    i = int(u)
    f = smooth(u - i)
    return knots[i] * (1.0 - f) + knots[(i + 1) % len(knots)] * f


def edge(x, y):
    """How far (x, y) lies out from the hole's ragged edge, in metres (inside it, less than 0): the bands
    down its wall each ragged in their own way."""
    r = math.hypot(x - HX, y - HY)
    a = math.atan2(y - HY, x - HX)
    inner = smooth((RH - r) / 44.0)
    return r - RH + 3.0 * math.sin(3 * a + 0.4) + 2.0 * math.sin(5 * a + 2.1) + 2.2 * wobble(a, 0) + 2.6 * inner * wobble(a, 1) + 0.9 * wobble(a, 2)


def crest(e):
    """The ring of reef round the hole: 1 along its crest, 0 off it."""
    return smooth((e - 4.0) / 6.0) * (1.0 - smooth((e - 40.0) / 12.0))


def patch(x, y):
    return max(smooth(1.0 - math.hypot(x - px, y - py) / pr) for px, py, pr in PATCHES)


def depth(x, y):
    """How deep the water is at (x, y), 0 (sand awash) to 1 (the hole's middle): down the hole's wall in
    four bands, then on to the deep middle; out on the reef and the lagoon, shallow."""
    e = edge(x, y)
    if e < 6.0:
        t = 4.0 * min(1.0, (6.0 - e) / 44.0)
        k = math.floor(t)
        steps = (k + smooth(t - k) ** 3) / 4.0
        return 0.3 + 0.5 * steps + 0.2 * smooth((RH - 40.0 - math.hypot(x - HX, y - HY)) / 80.0)
    lagoon = 0.21 - 0.17 * crest(e) - 0.12 * patch(x, y) + 0.04 * math.sin(0.06 * x + 0.3) * math.sin(0.05 * y - 0.7)
    return max(0.02, min(lagoon, -0.25 * caye(x, y)))


def reef(x, y):
    """Where coral grows: along the ring's crest, on the patch reefs, and along the lip of the hole's wall."""
    e = edge(x, y)
    return max(crest(e), 0.6 * patch(x, y), 0.6 * smooth((e + 8.0) / 6.0) * (1.0 - smooth((e - 2.0) / 4.0)))


def ground(x, y):
    return 1.4 * smooth(caye(x, y) / 0.35)


def pick(z, nz, x, y):
    """The caye's sand where it stands out of the water, else the sea."""
    return 1 if z > 0.15 * S and caye(x / S + PL.ox, y / S + PL.oy) > -0.1 else 0


land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M['gbSea'], M['gbSand'], M['gbSide']], pick, rings=320, segs=960, side=2)
XY = [(v.co.x / S + PL.ox, v.co.y / S + PL.oy) for v in land.data.vertices]
for attr, fn in (('depth', depth), ('reef', reef)):
    land.data.attributes.new(attr, 'FLOAT', 'POINT').data.foreach_set('value', [fn(x, y) for x, y in XY])
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the surf breaking along the windward side of the ring
def arc_piece(role, a0, a1, r0, r1, w0, w1, z):
    """A piece of a band round the hole from a0 to a1, its middle r0 out at a0 and r1 at a1, w0 and w1 wide."""
    pts = [(r0 - w0 / 2, a0), (r1 - w1 / 2, a1), (r1 + w1 / 2, a1), (r0 + w0 / 2, a0)]
    K.solid(role, [(HX + r * math.cos(a), HY + r * math.sin(a)) for r, a in pts], -0.2, z)


for lo, hi, rf in ((-42.0, 36.0, RH + 43.0), (66.0, 120.0, RH + 45.0)):
    lo, hi = math.radians(lo), math.radians(hi)
    n = int((hi - lo) / 0.01)
    for row, (dr, w, z, role) in enumerate(((-5.0, 8.0, 0.1, 'wash'), (0.0, 2.8, 0.2, 'foam'), (4.0, 1.6, 0.15, 'foam'))):
        for k in range(n):
            a0, a1 = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
            m0, m1 = (0.5 + 0.6 * wobble(a + 0.7 * row, 2) for a in (a0, a1))
            fade = min(1.0, 6.0 * min(a0 - lo, hi - a1))
            if min(m0, m1) * fade > 0.2:
                r0, r1 = (rf + dr + 2.5 * wobble(a, 0) for a in (a0, a1))
                arc_piece(role, a0, a1, r0, r1, w * m0 * fade, w * m1 * fade, z)

# ------------------------------------------------------------------ the caye: its palms, its bushes and its lighthouse
for s, t, h in ((-0.55, 0.1, 10.0), (-0.3, -0.35, 11.0), (0.15, 0.4, 9.5), (0.5, -0.1, 10.5), (-0.05, -0.05, 12.0)):
    K.palm(*on_caye(s, t), h, ground(*on_caye(s, t)))
BUSHES = []
for s, t, r in ((-0.7, -0.1, 2.8), (0.65, 0.2, 2.5), (0.3, -0.4, 2.2), (-0.4, 0.4, 2.4)):
    x, y = on_caye(s, t)
    BUSHES.append((PL.p(x, y, ground(x, y) + 0.3 * r), r * S, 0.7))
blob_cloud('bushes', M['gbBush'], BUSHES, subdivisions=2)
LX, LY = on_caye(0.25, 0.0)
zl = ground(LX, LY)
lathe('lighthouse', M['gbTower'], [(r * S, z * S) for r, z in ((2.4, -0.5), (2.4, 1.0), (1.8, 3.0), (1.2, 19.0))], PL.p(LX, LY, zl).to_tuple(), segs=24)
cylinder('gallery', M['gbLantern'], 1.9 * S, 0.4 * S, PL.p(LX, LY, zl + 19.0).to_tuple(), segs=24)
cylinder('lantern', M['gbGlass'], 0.95 * S, 2.0 * S, PL.p(LX, LY, zl + 19.4).to_tuple(), segs=16)
lathe('lanternCap', M['gbLantern'], [(1.25 * S, 0.0), (0.2 * S, 1.5 * S), (0.0, 1.7 * S)], PL.p(LX, LY, zl + 21.4).to_tuple(), segs=16)


# ------------------------------------------------------------------ the dive boat on its mooring, its divers in the water
def along(cx, cy, a, s, t=0.0):
    return cx + math.cos(a) * s - math.sin(a) * t, cy + math.sin(a) * s + math.cos(a) * t


BA = math.radians(236.0)
BX, BY = HX + (RH - 6.0) * math.cos(BA), HY + (RH - 6.0) * math.sin(BA)
BH = BA + math.pi / 2                                  # lying along the rim
L, W, TOP, KEEL = 16.0, 4.6, 1.3, -0.9
rings, rails, deck = [], ([], []), ([], [])
for i in range(21):
    f = i / 20
    w = 0.5 * W * max(0.05, min(1.0, 1.25 * math.sin(math.pi * (0.5 + 0.5 * f)) ** 0.5))
    zt, zb = TOP + 0.6 * f ** 4, KEEL * max(0.15, (2.0 * w / W) ** 0.5)
    s = (f - 0.5) * L
    zs = 0.4 * zt + 0.6 * zb
    rings.append([PL.p(*along(BX, BY, BH, s, t), z) for t, z in ((-w, zt), (-0.9 * w, zs), (0.0, zb), (0.9 * w, zs), (w, zt))])
    for k, side in enumerate((-1.0, 1.0)):
        rails[k].append(PL.p(*along(BX, BY, BH, s, side * w), zt + 0.03))
        deck[k].append(along(BX, BY, BH, s, side * 0.92 * w))
loft('diveBoat', M['gbHull'], rings)
for k, rail in enumerate(rails):
    tube(f'boatTrim{k}', M['gbTrim'], rail, 0.18 * S)
K.solid('deck', deck[0] + deck[1][::-1], TOP - 0.6, TOP - 0.2)
K.solid('cabin', [along(BX, BY, BH, s, t) for s, t in ((-1.5, -1.6), (3.2, -1.4), (3.8, 0.0), (3.2, 1.4), (-1.5, 1.6))], TOP - 0.2, TOP + 2.0)
K.solid('glass', [along(BX, BY, BH, s, t) for s, t in ((-1.3, -1.65), (3.25, -1.45), (3.85, 0.0), (3.25, 1.45), (-1.3, 1.65))], TOP + 1.1, TOP + 1.7)
K.solid('canopy', [along(BX, BY, BH, s, t) for s, t in ((-7.0, -2.1), (-1.5, -2.1), (-1.5, 2.1), (-7.0, 2.1))], TOP + 2.2, TOP + 2.4)
for s in (-6.7, -4.1):
    for t in (-1.9, 1.9):
        cylinder(f'canopyPost{s}{t}', M['gbPole'], 0.07 * S, 2.4 * S, PL.p(*along(BX, BY, BH, s, t), TOP - 0.2).to_tuple(), segs=6)
bx, by = along(BX, BY, BH, L / 2 + 9.0)
blob_cloud('buoy', M['gbBuoy'], [(PL.p(bx, by, 0.15), 0.6 * S, 1.0)], subdivisions=2)
tube('mooringLine', M['gbPole'], [PL.p(*along(BX, BY, BH, L / 2 - 0.4), TOP + 0.5), PL.p(*along(BX, BY, BH, L / 2 + 4.5), 0.2), PL.p(bx, by, 0.2)], 0.06 * S)
SPOTS = [(*along(BX, BY, BH, s, t), TOP - 0.2) for s, t in ((-6.0, -1.0), (-5.2, 1.1), (-3.6, 0.2), (-2.4, -1.2), (2.0, 0.0))]
SPOTS += [(*along(BX, BY, BH, s, t), -1.35) for s, t in ((-10.5, -1.0), (-11.8, 1.5), (-6.0, -4.6), (-3.2, -5.4), (1.0, 4.8))]
K.people(SPOTS, PL.people_scale(1.0), seed=1983)
K.build({'wash': M['gbWash'], 'foam': M['gbFoam'], 'deck': M['gbDeck'], 'cabin': M['gbHull'], 'glass': M['gbGlass'], 'canopy': M['gbCanopy'],
         'palm': M['gbFrond']})

R_TURN = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R_TURN @ ob.matrix_world

render('great-blue-hole')
