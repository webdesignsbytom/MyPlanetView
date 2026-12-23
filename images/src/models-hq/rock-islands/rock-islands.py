# The Rock Islands of Palau in the high-quality look (hq.py, parts.py), laid out in metres: a cluster of
# the mushroom-shaped limestone islets standing in the lagoon, big and small, each one cut back at the
# waterline into a deep notch by the sea and the chitons grazing it, darkened there and streaked under its
# overhanging lip, the jungle rising over it in a dome of crowns. The turquoise water between them, pale
# over the sandy shallows round each islet and on the sand bars, deep blue in the channels; two small
# white beaches under the trees; kayakers paddling between the islets and a dive boat under its canopy.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P rock-islands.py -- rock-islands-1024.png 1024 rock-islands.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.055, origin=(0.0, 0.0))
S = PL.S


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


# ------------------------------------------------------------------ materials
def darken(mat, fac, lo, hi, dark, amount):
    """Mixes `dark` into the colour as `fac` runs from lo to hi, at most `amount` of it."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base_ = n['Principled BSDF'].inputs['Base Color']
    src = base_.links[0].from_socket
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(fac, r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
    r.inputs['To Max'].default_value = amount
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(r.outputs['Result'], m.inputs['Factor'])
    l.new(src, m.inputs[6])
    m.inputs[7].default_value = lin(dark)
    l.new(m.outputs[2], base_)


def weathering(mat):
    """The limestone dark at the waterline where the sea wets it, streaked where the rain runs down
    from the lip, and darker where it faces down under the overhang."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    geo = n.new('ShaderNodeNewGeometry')
    xyz = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Position'], xyz.inputs['Vector'])
    darken(mat, xyz.outputs['Z'], G + 1.0 * S, G + 0.15 * S, '#3f4236', 0.8)
    nor = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Normal'], nor.inputs['Vector'])
    darken(mat, nor.outputs['Z'], -0.1, -0.7, '#57564e', 0.55)
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (0.9 * S), 1.0 / (0.9 * S), 1.0 / (4.0 * S))
    l.new(geo.outputs['Position'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    nz.inputs['Detail'].default_value = 2.0
    darken(mat, nz.outputs['Fac'], 0.5, 0.7, '#6b6a62', 0.6)


def sea(name, stops):
    """The lagoon's water, its colour running from deep blue to the pale turquoise of the sandy
    shallows by how shallow the ground's vertices are marked (the attribute 'shallow')."""
    mat = material(name, stops[0][1], 0.08, bump=0.06, bump_scale=50, coat=0.6)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    at = n.new('ShaderNodeAttribute')
    at.attribute_name = 'shallow'
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = stops[0][0], lin(stops[0][1])
    els[1].position, els[1].color = stops[-1][0], lin(stops[-1][1])
    for pos, c in stops[1:-1]:
        els.new(pos).color = lin(c)
    l.new(at.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['riSea'] = sea('riSea', ((0.0, '#1a7397'), (0.3, '#2394b0'), (0.55, '#38b2ba'), (0.78, '#6fcabf'), (0.93, '#9ad5c4'), (1.0, '#b3dbc6')))
M['riSand'] = material('riSand', '#ece3c8', 0.9, vary='#ddd2b3', vary_scale=40, bump=0.4, bump_scale=300)
M['riSide'] = material('riSide', '#1c7392', 0.3, vary='#1a6886', vary_scale=10, coat=0.3)
ROCK_ = cavity(material('riRock', '#bab6a9', 0.9, vary='#a9a598', vary_scale=10, bump=0.8, bump_scale=140), 0.05, 0.45)
weathering(ROCK_)
M['riRock'] = ROCK_
GREENS = [material(f'riJungle{k}', c, 0.9, vary=v, vary_scale=9, bump=0.9, bump_scale=130)
          for k, (c, v) in enumerate((('#2f5c28', '#284f22'), ('#3a6a2f', '#325d29'), ('#467634', '#3d692d')))]
M['riKayak0'] = material('riKayak0', '#e6b52c', 0.4, coat=0.4)
M['riKayak1'] = material('riKayak1', '#7cb342', 0.4, coat=0.4)
M['riHull'] = material('riHull', '#f1eee6', 0.45, vary='#e4e0d5', vary_scale=20, coat=0.3)
M['riTrim'] = material('riTrim', '#2a5f9e', 0.5)
M['riCanopy'] = material('riCanopy', '#2f6db0', 0.7, vary='#2a649f', vary_scale=20)
M['riPole'] = material('riPole', '#c9ccd0', 0.35, metallic=0.6)


# ------------------------------------------------------------------ the islets
class Islet:
    """A mushroom islet round (cx, cy): its outline about R across from its middle, stretched by e along
    psi; the jungle's top H metres over the water."""

    def __init__(self, cx, cy, R, H, e, psi, seed):
        rr = random.Random(seed)
        self.cx, self.cy, self.R, self.H, self.e, self.psi = cx, cy, R, H, e, psi
        self.ph = (rr.uniform(0.0, 6.28), rr.uniform(0.0, 6.28), rr.uniform(0.0, 6.28), rr.uniform(0.0, 6.28))
        self.notch = min(1.8, 0.3 * R)                  # how deep the sea has cut in under the lip
        self.lip = min(2.4, 0.9 + 0.2 * R)              # how high the lip overhangs the water
        self.spread = 0.35 + 2.0 / R                    # how far the sandy shallows run out round it

    def plan(self, t):
        p1, p2, p3 = self.ph[:3]
        wobble = 1.0 + 0.1 * math.sin(2 * t + p1) + 0.07 * math.sin(3 * t + p2) + 0.05 * math.sin(5 * t + p3)
        return self.R * wobble * (1.0 + self.e * math.cos(2 * (t - self.psi)))

    def ring(self, r_fn, z, n=72):
        ts = [2 * math.pi * k / n for k in range(n)]
        return [PL.p(self.cx + r_fn(t) * math.cos(t), self.cy + r_fn(t) * math.sin(t), z) for t in ts]

    def build(self, name, green):
        nt, zl, H, R = self.notch, self.lip, self.H, self.R
        p1, p2, p3, p4 = self.ph
        zr = zl + 0.8 + 0.08 * R                        # where the jungle starts, over the bare rock above the lip
        n = max(48, int(2 * math.pi * R / 0.35))
        cut = ((-0.6 * zl, 0.3), (0.0, 0.92), (0.12 * zl, 1.0), (0.32 * zl, 0.86), (0.58 * zl, 0.45), (0.84 * zl, 0.1), (zl, 0.0), (zr, 0.6))
        loft(name + 'Rock', M['riRock'], [self.ring(lambda t: self.plan(t) - nt * c, z, n) for z, c in cut])
        amp = 0.12 + 0.03 * R
        c = 2 * math.pi * R
        n1, n2, n3, n4 = max(3, round(c / 3.2)), max(2, round(c / 4.4)), max(4, round(c / 2.3)), max(5, round(c / 1.7))
        rings = []
        for j in range(19):
            h = min(0.985, j / 18)
            z = zr - 0.25 + h * (H - zr + 0.25)
            shape = (1.0 - max(0.0, (h - 0.25) / 0.75) ** 2.2) ** 0.5

            def rad(t, z=z, h=h, shape=shape):
                lumps = (math.sin(n1 * t + 2.09 * z + p4) * math.sin(n2 * t - 1.57 * z + p1) + 0.45 * math.sin(n3 * t + 2.6 * z + p2)
                         + 0.35 * math.sin(n4 * t - 3.1 * z + p3))
                return max(0.05, self.plan(t) * shape + 0.12 * (1.0 - h) + amp * lumps * min(1.0, 6.0 * h) * shape)
            rings.append(self.ring(rad, z, n))
        loft(name + 'Jungle', green, rings)


ISLETS = [Islet(-4.0, 10.0, 7.5, 13.0, 0.12, 0.2, 1), Islet(13.0, 8.0, 5.5, 11.0, 0.1, 1.1, 2), Islet(-16.0, 0.0, 4.2, 9.0, 0.15, 1.9, 3),
          Islet(13.0, -4.0, 3.6, 7.5, 0.1, 0.4, 4), Islet(-1.0, -5.0, 3.0, 6.5, 0.12, 2.6, 5), Islet(6.0, -9.0, 2.4, 5.0, 0.08, 0.9, 6),
          Islet(-11.0, -11.0, 2.2, 4.5, 0.1, 0.3, 7), Islet(16.0, -13.0, 1.6, 3.5, 0.1, 1.4, 8), Islet(-3.0, -17.0, 2.0, 4.0, 0.12, 0.7, 9),
          Islet(-18.0, 11.5, 3.0, 8.0, 0.1, 2.2, 10), Islet(6.0, 2.0, 1.8, 4.0, 0.1, 0.0, 11),
          Islet(-12.0, -17.5, 2.6, 5.5, 0.12, 1.2, 12), Islet(12.5, -19.0, 1.8, 4.0, 0.1, 2.0, 13)]
BEACHES = []                                        # (middle, half its length and width, its turn), under an islet's lip
for i, t in ((0, -1.75), (2, -0.75)):
    isl = ISLETS[i]
    r = isl.plan(t) + 0.3
    BEACHES.append((isl.cx + r * math.cos(t), isl.cy + r * math.sin(t), 0.45 * isl.R, 1.7, t + math.pi / 2))


def beach(x, y):
    best = -1.0
    for bx, by, a, b, rot in BEACHES:
        u = (x - bx) * math.cos(rot) + (y - by) * math.sin(rot)
        v = -(x - bx) * math.sin(rot) + (y - by) * math.cos(rot)
        best = max(best, 1.0 - (u / a) ** 2 - (v / b) ** 2)
    return best


def ground(x, y):
    return 0.3 * smooth(beach(x, y) / 0.4)


def shallow(x, y):
    """How shallow the lagoon is at (x, y): 1 over sand just awash, 0 in the deep channels."""
    best = 0.0
    for isl in ISLETS:
        dx, dy = x - isl.cx, y - isl.cy
        q = math.hypot(dx, dy) / isl.plan(math.atan2(dy, dx))
        best = max(best, smooth((1.0 + isl.spread - q) / isl.spread))
    bars = math.sin(0.21 * x + 0.13 * y + 0.4) * math.sin(0.17 * y - 0.11 * x - 0.3)
    best = max(best, 0.62 * smooth((bars - 0.35) / 0.5), 0.9 * smooth(beach(x, y) + 0.6))
    return best * (0.92 + 0.08 * math.sin(1.3 * x) * math.sin(1.1 * y))


def pick(z, nz, x, y):
    """The beaches' sand where they stand out of the water, else the lagoon."""
    return 1 if z > 0.04 * S and beach(x / S + PL.ox, y / S + PL.oy) > -0.2 else 0


land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M['riSea'], M['riSand'], M['riSide']], pick, rings=300, segs=900, side=2)
att = land.data.attributes.new('shallow', 'FLOAT', 'POINT')
att.data.foreach_set('value', [shallow(v.co.x / S + PL.ox, v.co.y / S + PL.oy) for v in land.data.vertices])
BEFORE = set(bpy.data.objects)
K = Kit(PL)
for k, isl in enumerate(ISLETS):
    isl.build(f'islet{k}', GREENS[k % 3])


# ------------------------------------------------------------------ the kayaks and the dive boat
def along(cx, cy, a, s, t=0.0):
    return cx + math.cos(a) * s - math.sin(a) * t, cy + math.sin(a) * s + math.cos(a) * t


def hull(name, mat, trim, cx, cy, a, L, W, top, keel, bow, transom):
    """A hull L long and W wide heading a: pointed at the bow, at the stern pointed too or cut square
    (`transom`), its deck `top` over the water, `keel` under it, its sheer rising `bow` at the bow; a
    line of `trim` along both its edges."""
    rings, rails = [], ([], [])
    for i in range(21):
        f = i / 20
        taper = math.sin(math.pi * f) ** 0.6 if not transom else min(1.0, 1.25 * math.sin(math.pi * (0.5 + 0.5 * f)) ** 0.5)
        w = 0.5 * W * max(0.05, taper)
        zt = top + bow * f ** 4
        zb = keel * max(0.15, taper ** 0.5)
        s = (f - 0.5) * L
        zs = 0.4 * zt + 0.6 * zb
        rings.append([PL.p(*along(cx, cy, a, s, t), z) for t, z in ((-w, zt), (-0.9 * w, zs), (0.0, zb), (0.9 * w, zs), (w, zt))])
        rails[0].append(PL.p(*along(cx, cy, a, s, -w), zt + 0.02))
        rails[1].append(PL.p(*along(cx, cy, a, s, w), zt + 0.02))
    loft(name, mat, rings)
    for k, rail in enumerate(rails):
        tube(f'{name}Trim{k}', trim, rail, 0.06 * S)


SPOTS = []
for k, (cx, cy, a) in enumerate(((-6.5, -8.0, math.radians(58.0)), (-8.2, -6.2, math.radians(70.0)), (10.0, -9.5, math.radians(-150.0)))):
    hull(f'kayak{k}', M[f'riKayak{k % 2}'], M['riPole'], cx, cy, a, 3.6, 0.65, 0.2, -0.15, 0.08, False)
    SPOTS.append((*along(cx, cy, a, -0.15), -0.25))               # the paddler sitting in it
    pcx, pcy = along(cx, cy, a, 0.3)
    pa = a + math.pi / 2 + (0.4 if k % 2 else -0.4)            # the paddle across the boat, one blade dipping
    ends = [(pcx + sg * 1.1 * math.cos(pa), pcy + sg * 1.1 * math.sin(pa), ez) for sg, ez in ((-1.0, 0.12), (1.0, 1.0))]
    tube(f'paddle{k}', M['riPole'], [PL.p(*e) for e in ends], 0.045 * S)
    for ex, ey, ez in ends:
        K.turned_box('blade', ex, ey, 0.5, 0.16, ez - 0.05, ez + 0.05, pa)
BX, BY, BA = 4.5, -15.5, math.radians(170.0)
hull('diveBoat', M['riHull'], M['riTrim'], BX, BY, BA, 7.2, 2.3, 0.75, -0.45, 0.35, True)
for s in (-2.6, -0.2):
    for t in (-0.95, 0.95):
        cylinder(f'canopyPole{s}{t}', M['riPole'], 0.04 * S, 1.75 * S, PL.p(*along(BX, BY, BA, s, t), 0.7).to_tuple(), segs=8)
K.solid('canopy', [along(BX, BY, BA, s, t) for s, t in ((-2.8, -1.1), (0.0, -1.1), (0.0, 1.1), (-2.8, 1.1))], 2.45, 2.55)
for s, t in ((-2.3, -0.5), (-1.5, 0.5), (-0.7, -0.5), (-1.5, -0.5)):
    SPOTS.append((*along(BX, BY, BA, s, t), 0.25))
SPOTS.append((*along(BX, BY, BA, 0.7, 0.3), 0.7))                  # the skipper at the wheel
for bx, by, a, b, rot in BEACHES:                              # visitors on the beaches
    for u in (-0.4 * a, 0.35 * a):
        x, y = bx + u * math.cos(rot), by + u * math.sin(rot)
        SPOTS.append((x, y, ground(x, y)))
K.people(SPOTS, PL.people_scale(1.0), seed=1489)
K.build({'blade': M['riPole'], 'canopy': M['riCanopy']})

# turned a little, so the islets' clusters overlap less as seen
R_TURN = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R_TURN @ ob.matrix_world

render('rock-islands')
