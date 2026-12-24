# Mount Karthala in the high-quality look (hq.py, parts.py), laid out in metres, cut like a museum model:
# the great caldera at the volcano's summit, filling the tile. Its walls drop steeply to the floor,
# here sheer, there leaning back, broken into buttresses and spurs between deep gullies; their chunky
# beds of old lava thicken, thin, dip and break off; in places a stretch of wall has slumped away and
# lies heaped in a cone of talus below its scar. The floor is dark lava: raised lobes of younger flow
# with rough fronts over the cracked older floor, blocks fallen on it, a few small spatter cones, and
# vents on mounds crusted yellow with sulphur, steaming. In the floor the pit crater, its own walls in
# the same beds, holds a small green lake that steams. Outside, the rim is rough lava and scoria: three
# dark flows run down the slopes, thick, with steep rough fronts and sides, lumpy clinker tops and
# rubble along their edges; two scoria cones of red-brown and dark cinders rise from the slope, each with
# a crater in its top; giant heath grows in a few close groves and low heath in rough drifts, bare
# scoria between; the slopes fall away low to the edge all round. Along the rim at the front a trail,
# where a guide leads hikers.
# Run: blender -b --factory-startup -P karthala.py -- karthala-1024.png 1024 karthala.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
rng = random.Random(1918)
PL = Plan(0.018, origin=(0.0, 0.0))
S = PL.S
C0 = 0.0                                                               # the caldera's middle, this far back
A, B = 62.0, 50.0                                                      # its half-width across and from front to back
ZF = 7.0                                                               # its floor
Z_EDGE = 1.5                                                           # the ground at the tile's edge
PIT = (18.0, 14.0)                                                     # the pit crater in the floor
RP = 17.0
ZP = 1.0                                                               # the pit's bottom
ZL = ZP + 0.5                                                          # its lake
LAKE = (PIT[0], PIT[1] + 4.5)
SLUMPS = ((0.55, 0.2, 9.0), (2.3, 0.17, 7.0), (1.45, 0.1, 5.0))        # (angle round the caldera, half-width, how far the wall fell back)
FUMAROLES = ((-28.0, 28.0, 3.5), (-16.0, -4.0, 2.8), (36.0, 26.0, 3.2))
SPATTER = ((-32.0, 8.0, 5.0, 3.5), (-4.0, 27.0, 4.0, 2.6), (44.0, 2.0, 4.5, 3.0), (-46.0, -10.0, 4.0, 2.4))   # (s, d, radius, height)
FLOWS = ((-2.55, 7.5), (-1.55, 8.5), (-0.5, 7.5))                     # the lava flows down the outer slopes: (angle, half-width at the foot)
FLOW_H = 2.8                                                          # how thick they are


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def nz(a, b, c):
    return noise.noise(Vector((a, b, c)))


def st(x, y):
    """Across the picture (s) and back from the camera (d)."""
    return x * 0.848 - y * 0.53, x * 0.53 + y * 0.848


def xy(s, d):
    return s * 0.848 + d * 0.53, -s * 0.53 + d * 0.848


# ------------------------------------------------------------------ materials
def lake_water(name, base, sheen):
    """The pit's lake: opaque green, still, the sky's sheen at a glancing view."""
    mat = material(name, base, 0.08, bump=0.08, bump_scale=1.0 / (2.0 * S), coat=0.4)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    weight = n.new('ShaderNodeLayerWeight')
    weight.inputs['Blend'].default_value = 0.35
    mx = n.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    mx.inputs['A'].default_value = lin(base)
    mx.inputs['B'].default_value = lin(sheen)
    l.new(weight.outputs['Facing'], mx.inputs['Factor'])
    l.new(mx.outputs['Result'], bsdf.inputs['Base Color'])
    return mat


def misty(name, colour, opacity):
    """A soft, see-through white for the steam."""
    mat = material(name, colour, 1.0)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    clear = n.new('ShaderNodeBsdfTransparent')
    mix = n.new('ShaderNodeMixShader')
    mix.inputs[0].default_value = opacity
    l.new(clear.outputs[0], mix.inputs[1])
    l.new(n['Principled BSDF'].outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], n['Material Output'].inputs['Surface'])
    return mat


def rock(name, base, dark, scale, bump, ao):
    return cavity(material(name, base, 0.88, vary=dark, vary_scale=1.0 / (scale * S), bump=bump, bump_scale=1.0 / (1.5 * S)), ao, 0.6)


M['kaFloor'] = rock('kaFloor', '#47423e', '#3d3935', 5.0, 0.6, 0.05)
M['kaFlow'] = cavity(material('kaFlow', '#302d2b', 0.6, vary='#292624', vary_scale=1.0 / (4.0 * S), bump=0.8, bump_scale=1.0 / (1.0 * S)), 0.06, 0.55)
M['kaCrack'] = material('kaCrack', '#1f1c1a', 0.9)
M['kaSpatter'] = rock('kaSpatter', '#3d3734', '#332e2b', 2.0, 0.8, 0.06)
M['kaScree'] = rock('kaScree', '#6d665e', '#615a53', 3.0, 0.6, 0.05)
M['kaSulphur'] = cavity(material('kaSulphur', '#d2bd4c', 0.9, vary='#c0aa40', vary_scale=1.0 / (1.0 * S), bump=0.5, bump_scale=1.0 / (0.6 * S)), 0.04, 0.7)
M['kaCrust'] = rock('kaCrust', '#a59d80', '#968e72', 1.5, 0.5, 0.04)
M['kaPit'] = rock('kaPit', '#7a7166', '#6d655b', 3.0, 0.5, 0.05)
M['kaPath'] = material('kaPath', '#a09584', 0.95, vary='#928877', vary_scale=1.0 / (2.0 * S))
M['kaCrest'] = rock('kaCrest', '#5d5751', '#524d48', 3.0, 0.7, 0.06)
M['kaRough'] = rock('kaRough', '#615a52', '#544e48', 4.0, 0.8, 0.06)
M['kaLavaOut'] = cavity(material('kaLavaOut', '#34302d', 0.8, vary='#2a2725', vary_scale=1.0 / (2.0 * S), bump=1.0, bump_scale=1.0 / (0.5 * S)), 0.09, 0.4)
M['kaFlowEdge'] = rock('kaFlowEdge', '#4e4741', '#423c37', 1.0, 1.0, 0.06)
M['kaCinder'] = cavity(material('kaCinder', '#6b4838', 0.92, vary='#4a3a33', vary_scale=1.0 / (5.0 * S), bump=0.7, bump_scale=1.0 / (0.6 * S)), 0.06, 0.6)
M['kaCinderDark'] = rock('kaCinderDark', '#3d3431', '#342c2a', 2.0, 0.8, 0.06)
M['kaHeath'] = material('kaHeath', '#4d5c34', 0.9, vary='#3f4b2b', vary_scale=1.0 / (1.0 * S), bump=1.0, bump_scale=1.0 / (0.3 * S))
M['kaClinker'] = rock('kaClinker', '#34302d', '#2c2926', 1.0, 0.8, 0.04)
M['kaCutSoil'] = material('kaCutSoil', '#584737', 0.95, vary='#4b3d30', vary_scale=1.0 / (1.0 * S), bump=0.4, bump_scale=1.0 / (0.3 * S))
M['kaCutRock'] = cavity(material('kaCutRock', '#5a5550', 0.9, vary='#4f4a46', vary_scale=1.0 / (3.0 * S), bump=0.6, bump_scale=1.0 / (0.5 * S)), 0.05, 0.7)
M['kaCutRock2'] = cavity(material('kaCutRock2', '#69635c', 0.9, vary='#5d5852', vary_scale=1.0 / (3.0 * S), bump=0.6, bump_scale=1.0 / (0.5 * S)), 0.05, 0.7)
WALL_MATS = [rock('kaBedDark', '#524c47', '#48433f', 3.0, 0.8, 0.06), rock('kaBedGrey', '#5e5751', '#544e49', 3.0, 0.7, 0.06),
             rock('kaBedBrown', '#6a6056', '#5f564d', 3.0, 0.6, 0.06), rock('kaBedAsh', '#736b62', '#686058', 3.0, 0.5, 0.06)]
M['kaBlock'] = rock('kaBlock', '#4f4a45', '#45413d', 1.5, 0.6, 0.04)
M['kaLake'] = lake_water('kaLake', '#7fa04a', '#c9dba0')
M['kaSteam'] = misty('kaSteam', '#f7f8f9', 0.14)
M['kaGiant1'] = material('kaGiant1', '#4b6131', 0.85, vary='#42552b', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.6 * S))
M['kaGiant2'] = material('kaGiant2', '#5a6e37', 0.85, vary='#4f6131', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.6 * S))


# ------------------------------------------------------------------ the caldera's outline: buttresses and gullies, slump scars
def wrap(a):
    return math.atan2(math.sin(a), math.cos(a))


def ribs(a):
    """How far a buttress stands out (0..1) and how deep a gully cuts in (0..1) at angle a: on the walls
    the camera sees, the sides and the back."""
    c, s_ = math.cos(a), math.sin(a)
    v = nz(c * 6.0, s_ * 6.0, 3.9) + 0.5 * nz(c * 13.0, s_ * 13.0, 4.1)
    seen = smooth((s_ + 0.3) / 0.6)
    return smooth((v + 0.05) / 0.45) * seen, smooth(1.0 - abs(v) / 0.3) * seen


def slump(a):
    return sum(dp * smooth(1.0 - abs(wrap(a - sa)) / hw) for sa, hw, dp in SLUMPS)


def cal_r(a):
    """The caldera's wall: how far it stands from the middle at angle a."""
    c, s_ = math.cos(a), math.sin(a)
    rib = ribs(a)
    return ((1.0 / math.sqrt((c / A) ** 2 + (s_ / B) ** 2)) * (1.0 + 0.035 * nz(c * 2.5, s_ * 2.5, 3.0) + 0.012 * nz(c * 9.0, s_ * 9.0, 3.3))
            - 3.0 * rib[0] + 3.5 * rib[1] + slump(a))


def crest(a):
    """The rim's height, low at the front so the floor shows over it, high at the back; and how far it dips
    at the wall where a gully or a slump scar cuts it."""
    c, s_ = math.cos(a), math.sin(a)
    return 27.0 + 12.0 * s_ - 7.0 * c * c + 2.0 * nz(c * 3.0, s_ * 3.0, 4.0), 2.0 * ribs(a)[1] + 0.45 * slump(a)


def lean(a):
    """How far the wall's foot stands out from its top: sheer here, leaning back there."""
    c, s_ = math.cos(a), math.sin(a)
    return 1.0 + 4.0 * smooth((nz(c * 2.5, s_ * 2.5, 4.6) + 0.1) / 0.4) + 0.8 * slump(a)


def pit_r(a):
    c, s_ = math.cos(a), math.sin(a)
    return RP * (1.0 + 0.05 * nz(c * 2.0, s_ * 2.0, 3.6) + 0.02 * nz(c * 6.0, s_ * 6.0, 3.8))


def wall_top(a):
    top, dip = crest(a)
    return top - dip - 0.15


def edge_room(a):
    """How far from the caldera's wall to the tile's edge, out along angle a."""
    b = C0 * math.sin(a)
    return -b + math.sqrt(b * b - C0 * C0 + PL.reach ** 2) - cal_r(a)


SLUMP_CONES = []                                                       # the talus fallen from each slump: (s, d, height, radius)
for sl in SLUMPS:
    top, dip = crest(sl[0])
    h = 0.4 * (top - dip - ZF)
    SLUMP_CONES.append((cal_r(sl[0]) * math.cos(sl[0]), C0 + cal_r(sl[0]) * math.sin(sl[0]), h, 2.0 * h))


def ramp(v):
    """0 to 1 over v in 0..1: rounding over at the start, straight, then easing out in a long apron."""
    e1, e2 = 0.12, 0.35
    k = 1.0 / (1.0 - (e1 + e2) / 2.0)
    if v < e1:
        return k * v * v / (2.0 * e1)
    if v < 1.0 - e2:
        return k * (e1 / 2.0 + v - e1)
    return 1.0 - k * (1.0 - v) ** 2 / (2.0 * e2)


def slope_z(s, d, a, dist):
    """The outer slope, bare: from the crest down to the tile's edge, rounding over at the top, steepest
    high up, then a long apron that runs out low at the edge."""
    top, dip = crest(a)
    hc = top - dip * (1.0 - smooth(dist / 10.0))
    v = min(1.0, dist / (edge_room(a) - 0.5))
    return (Z_EDGE + (hc - Z_EDGE) * (1.0 - ramp(v))
            + (0.6 * nz(s * 0.06, d * 0.06, 2.6) + 0.35 * nz(s * 0.2, d * 0.2, 2.7) + 0.2 * nz(s * 0.5, d * 0.5, 2.8)) * smooth(dist / 3.0))


CONES = []                                                             # the scoria cones on the outer slopes: (s, d, radius, height, the slope under the middle)
for ca, cd, cr, ch in ((-2.0, 15.0, 11.5, 7.5), (-1.05, 14.5, 10.5, 6.5)):
    cs, cdd = (cal_r(ca) + cd) * math.cos(ca), C0 + (cal_r(ca) + cd) * math.sin(ca)
    CONES.append((cs, cdd, cr, ch, slope_z(cs, cdd, ca, cd)))


# ------------------------------------------------------------------ the ground: the caldera's floor and talus, the pit, the rim, the slopes falling to the edge
def talus(a):
    """How high the talus is heaped along the wall's foot."""
    return 6.0 * (0.65 + 0.6 * nz(math.cos(a) * 3.0, math.sin(a) * 3.0, 4.4))


def lobe(s, d):
    """The younger lava's lobes over the older floor, their fronts ragged."""
    return smooth((nz(s * 0.035, d * 0.035, 2.1) + 0.05 + 0.04 * nz(s * 0.3, d * 0.3, 2.15)) / 0.05)


def crack(s, d):
    return smooth(1.0 - abs(nz(s * 0.05, d * 0.05, 2.9)) / 0.025) * (1.0 - lobe(s, d))


def floor_z(s, d):
    lb = lobe(s, d)
    return (ZF + 0.6 * nz(s * 0.05, d * 0.05, 2.0) + 0.3 * nz(s * 0.15, d * 0.15, 2.05)
            + lb * (1.9 + 0.6 * nz(s * 0.2, d * 0.2, 2.2) + 0.3 * nz(s * 0.6, d * 0.6, 2.3)) - 0.5 * crack(s, d))


def cone_shape(t, h, crater):
    """A cone's height at t (0 at its middle, 1 at its foot), a crater in its top."""
    if t >= 1.0:
        return 0.0
    z = h * (1.0 - t) ** 0.9
    if t < crater:
        z -= 0.85 * h * (1.0 - t / crater)
    return max(0.0, z)


def mounds(s, d):
    """The spatter cones and the vents' mounds on the floor."""
    z = 0.0
    for cs, cd, r, h in SPATTER:
        z = max(z, cone_shape(math.hypot(s - cs, d - cd) / r, h, 0.35))
    for fs, fd, fr in FUMAROLES:
        t = math.hypot(s - fs, d - fd) / (1.6 * fr)
        if t < 1.0:
            z = max(z, 2.6 * (1.0 - t) ** 0.8 + 0.5 * nz(s * 0.9, d * 0.9, 2.7) * (1.0 - t))
    return z + 0.3 * nz(s * 0.8, d * 0.8, 2.6) * min(1.0, z)


def flow_out(s, d, a, rho, dist, room):
    """How far onto one of the lava flows down the outer slopes: 1 on its top, 0 off it. A flow wells out
    below the crest, widens down the slope in lobes, and stops short of the edge in a steep front; its
    sides are steep too."""
    best = 0.0
    for fa, fw in FLOWS:
        da = wrap(a - fa)
        if abs(da) < 0.6:
            length = room - 8.0
            lat = (da - 0.1 * nz(dist * 0.05, fa, 5.1)) * rho                                   # meandering a little
            grow = 0.25 + 0.95 * smooth(dist / length)
            w = (fw + 2.5 * nz(s * 0.09, d * 0.09, 5.3) + 1.0 * nz(s * 0.3, d * 0.3, 5.4)) * grow   # in lobes, ragged
            front = length - dist - 5.0 * (lat / max(w, 1.0)) ** 2 + 3.0 * nz(s * 0.1, d * 0.1, 5.5)   # a rounded tongue, lobed
            start = dist - 4.0 + 2.0 * nz(s * 0.15, d * 0.15, 5.6)
            best = max(best, smooth((w - abs(lat)) / 0.9) * smooth(front / 0.9) * smooth(start / 3.0) * smooth((room - dist - 3.0) / 1.0))
    return best


def scoria(s, d, z):
    """The scoria cones over the slope z: steep cinder flanks easing out at the foot, a crater in the top,
    its rim uneven; the slope under each levelled a little so its crater sits square."""
    for cs, cd, cr, ch, base in CONES:
        t = math.hypot(s - cs, d - cd) / cr
        if t < 1.0:
            th = math.atan2(d - cd, s - cs)
            h = ch * (1.0 + 0.1 * nz(math.cos(th) * 1.5, math.sin(th) * 1.5, cs * 0.1))
            rc = 0.37 * (1.0 + 0.08 * nz(math.cos(th) * 2.0, math.sin(th) * 2.0, cd * 0.1))
            if t > rc:
                shape = h * ((1.0 - t) / (1.0 - rc)) ** 1.05
            else:
                shape = h - 0.55 * h * (1.0 - (t / rc) ** 2)
            level = base + (z - base) * (1.0 - 0.65 * smooth((1.0 - t) / 0.5))
            z = max(z, level + shape + 0.25 * nz(s * 0.5, d * 0.5, 5.9) * (1.0 - t))
    return z


GROVES = []                                                            # the giant heath's groves on the slopes at the sides and back: (s, d, radius)
for ga, gd, gr in ((2.95, 9.5, 10.0), (0.12, 9.0, 9.0), (2.25, 11.0, 11.0), (0.95, 11.0, 10.0), (1.6, 12.0, 8.0)):
    GROVES.append(((cal_r(ga) + gd) * math.cos(ga), C0 + (cal_r(ga) + gd) * math.sin(ga), gr))


def grove(s, d):
    """Where the giant heath stands close: inside one of the groves, its outline ragged."""
    return max(1.0 - math.hypot(s - gs, d - gd) / (gr * (1.0 + 0.3 * nz(s * 0.08, d * 0.08, 8.0 + k))) for k, (gs, gd, gr) in enumerate(GROVES))


def drift(s, d):
    """Where the low heath lies in drifts: round the groves and out on its own."""
    return max(nz(s * 0.03, d * 0.03, 8.8) + 0.4 * nz(s * 0.1, d * 0.1, 8.9) - 0.22, grove(s, d) + 0.35)


def ground(s, d):
    a = math.atan2(d - C0, s)
    rho = math.hypot(s, d - C0)
    rb = cal_r(a)
    if rho < rb:
        heap = max([talus(a) * smooth((rho / rb - 0.86) / 0.14) ** 2]
                   + [h * max(0.0, 1.0 - math.hypot(s - cs, d - cd) / r) ** 1.3 for cs, cd, h, r in SLUMP_CONES])
        z = floor_z(s, d) + max(heap, mounds(s, d))
        rp = math.hypot(s - PIT[0], d - PIT[1])
        if rp < RP + 3.0:
            pr = pit_r(math.atan2(d - PIT[1], s - PIT[0]))
            bowl = ZP + 3.2 * smooth((math.hypot(s - LAKE[0], d - LAKE[1]) / pr - 0.3) / 0.7) ** 1.5 + 0.3 * nz(s * 0.4, d * 0.4, 2.4)
            if rp < pr:
                return bowl
            return bowl + (z - bowl) * smooth((rp - pr) / 0.5)
        return z
    dist = rho - rb
    if dist < 0.6:
        top, dip = crest(a)
        foot = floor_z(s, d) + talus(a)
        return foot + (top - dip - foot) * smooth(dist / 0.6)
    z = slope_z(s, d, a, dist)
    fo = flow_out(s, d, a, rho, dist, edge_room(a))
    if fo > 0.0:                                                       # the flow's top: lumpy clinker
        z += fo * (FLOW_H + 1.1 * nz(s * 0.35, d * 0.35, 5.7) + 0.7 * abs(nz(s * 0.9, d * 0.9, 5.8)) + 0.25 * nz(s * 2.5, d * 2.5, 5.85))
    return scoria(s, d, z)


def g(x, y):
    return ground(*st(x, y))


def on_path(s, d):
    """The trail along the rim at the front and right."""
    a = math.atan2(d - C0, s)
    if not -1.45 < a < -0.3:
        return False
    return abs(math.hypot(s, d - C0) - cal_r(a) - 2.4 - 0.4 * nz(s * 0.1, d * 0.1, 7.5)) < 0.8


KINDS = ['floor', 'flow', 'crack', 'spatter', 'scree', 'sulphur', 'crust', 'pit', 'path', 'crest', 'rough', 'lavaOut', 'flowEdge', 'scoria', 'cinder',
         'cutSoil', 'cutRock', 'cutRock2']
MATS = [M['kaFloor'], M['kaFlow'], M['kaCrack'], M['kaSpatter'], M['kaScree'], M['kaSulphur'], M['kaCrust'], M['kaPit'], M['kaPath'], M['kaCrest'],
        M['kaRough'], M['kaLavaOut'], M['kaFlowEdge'], M['kaCinder'], M['kaCinderDark'], M['kaCutSoil'], M['kaCutRock'], M['kaCutRock2']]


def pick(z, nzv, x, y):
    s, d = st(x / S, y / S)
    a = math.atan2(d - C0, s)
    rho = math.hypot(s, d - C0)
    rb = cal_r(a)
    if rho < rb + 0.6:
        if math.hypot(s - PIT[0], d - PIT[1]) < RP + 2.0 and z / S < ZF - 0.8:
            return KINDS.index('sulphur' if z / S < ZL + 0.45 else 'pit')
        for fs, fd, fr in FUMAROLES:
            t = math.hypot(s - fs, d - fd) / fr
            if t < 1.6:
                return KINDS.index('sulphur' if t < 1.2 and nz(s * 0.7, d * 0.7, 7.2) > -0.15 else 'crust')
        for c in SPATTER:
            if math.hypot(s - c[0], d - c[1]) < c[2]:
                return KINDS.index('spatter')
        if rho / rb > 0.84 + 0.03 * nz(s * 0.1, d * 0.1, 7.0) or z / S > floor_z(s, d) + 1.0:
            return KINDS.index('scree')
        if crack(s, d) > 0.5:
            return KINDS.index('crack')
        return KINDS.index('flow' if lobe(s, d) > 0.5 else 'floor')
    if on_path(s, d):
        return KINDS.index('path')
    dist = rho - rb
    for c in CONES:                                                    # red-brown cinders, dark in the crater's floor
        t = math.hypot(s - c[0], d - c[1]) / c[2]
        if t < 0.93 + 0.06 * nz(s * 0.3, d * 0.3, 7.6):
            return KINDS.index('cinder' if t < 0.22 else 'scoria')
    fo = flow_out(s, d, a, rho, dist, edge_room(a))
    if fo > 0.06:                                                      # the flow's top, and its steep rubbly sides and front
        return KINDS.index('flowEdge' if fo < 0.9 and nzv < 0.8 else 'lavaOut')
    if dist < 3.5 + 1.5 * nz(s * 0.08, d * 0.08, 7.4) or nzv < 0.6:
        return KINDS.index('crest')
    return KINDS.index('rough')


def rim_side(z, x, y):
    """The tile's side: soil under the ground, then dark volcanic rock in uneven beds."""
    zm = z / S
    a = math.atan2(y, x)
    c, s = math.cos(a), math.sin(a)
    if g(x / S, y / S) - zm < 1.2 + 0.4 * nz(c * 6.0, s * 6.0, 6.0):
        return KINDS.index('cutSoil')
    return KINDS.index('cutRock2' if math.floor((zm + 1.5 * nz(c * 3.0, s * 3.0, 6.5) + 0.8 * nz(c * 9.0, s * 9.0, 6.7)) / 3.0) % 2 else 'cutRock')


ground_tile(lambda x, y: g(x / S, y / S) * S, MATS, pick, rings=360, segs=1600, side=rim_side, side_rows=30)
K = Kit(PL)


# ------------------------------------------------------------------ the walls: in chunky beds of old lava, the hard flows standing out over the soft
BEDS = []                                                              # (bottom, how far it stands out, its rock)
z, last = ZP - 2.0, -1
while z < 48.0:
    kind = rng.choice([k for k in range(4) if k != last])
    BEDS.append((z, (0.9, 0.6, 0.3, 0.15)[kind] + rng.uniform(-0.08, 0.08), kind))
    z += rng.uniform(3.0, 7.0)
    last = kind


def bed_at(z, bounds):
    k = 0
    while k + 1 < len(bounds) and bounds[k + 1] <= z:
        k += 1
    return k


def strata_wall(name, centre, radius, bottom, top, slope, seed, nc, rows):
    """A wall standing round `centre` at radius(a), from `bottom` up to top(a), facing in, its foot slope(a)
    further in than its top: its beds dipping, thickening and thinning, breaking off where they pinch
    out, changing rock along the way, each standing out by its own depth, the hard ones jointed into
    columns, the top rounding back."""
    bm = bmesh.new()
    grid = []
    for k in range(nc):
        a = 2 * math.pi * k / nc
        c, s_ = math.cos(a), math.sin(a)
        R, z1, ln = radius(a), top(a), slope(a)
        dip = 2.2 * nz(c * 1.5, s_ * 1.5, seed) + 0.6 * nz(c * 5.0, s_ * 5.0, seed + 1.0)
        bounds, tones = [], []
        for i, bed in enumerate(BEDS):
            z = bed[0] + dip + 2.6 * nz(c * 2.2, s_ * 2.2, seed + 0.37 * i)
            bounds.append(max(bounds[-1], z) if bounds else z)
            tones.append((bed[2] + (1 if nz(c * 3.0, s_ * 3.0, seed + 5.0 + i) > 0.2 else 0)) % 4)
        col = []
        for j in range(rows + 1):
            z = bottom + (z1 - bottom) * j / rows
            b = bed_at(z, bounds)
            out = BEDS[b][1] + 0.3 * nz(c * 12.0, s_ * 12.0, seed + 2.0 + b) + 0.35 * nz(c * 25.0, s_ * 25.0, z * 0.4)
            if BEDS[b][1] > 0.5:
                out += 0.6 * abs(nz(c * 20.0, s_ * 20.0, seed + 3.0 + b))
            out = out * (1.0 - smooth((z - z1 + 1.2) / 1.2)) + ln * (1.0 - j / rows) ** 1.3
            col.append(bm.verts.new(PL.p(*xy(centre[0] + (R - out - 0.12) * c, centre[1] + (R - out - 0.12) * s_), z)))
        grid.append((col, bounds, tones))
    for k in range(nc):
        (p, bounds, tones), q = grid[k], grid[(k + 1) % nc][0]
        for j in range(rows):
            f = bm.faces.new((p[j], q[j], q[j + 1], p[j + 1]))
            f.material_index = tones[bed_at(((p[j].co.z + p[j + 1].co.z) / 2 - G) / S, bounds)]
    multi(name, bm, WALL_MATS, smooth=True)


strata_wall('calderaWall', (0.0, C0), cal_r, ZF - 2.0, wall_top, lean, 11.0, 1100, 90)
strata_wall('pitWall', PIT, pit_r, ZP + 2.0, lambda a: floor_z(PIT[0] + pit_r(a) * math.cos(a), PIT[1] + pit_r(a) * math.sin(a)) - 0.1,
            lambda a: 0.5, 21.0, 320, 16)


# ------------------------------------------------------------------ the pit's green lake, and the steam off it and the vents
bm = bmesh.new()
ring = [bm.verts.new(PL.p(*xy(LAKE[0] + 11.0 * math.cos(2 * math.pi * k / 96), LAKE[1] + 11.0 * math.sin(2 * math.pi * k / 96)), ZL)) for k in range(96)]
bm.faces.new(ring)
finish('pitLake', bm, M['kaLake'])
STEAM = []
for k in range(6):                                                     # off the lake, rising and drifting to the right
    t = k / 5
    STEAM.append((PL.p(*xy(LAKE[0] - 2.0 + 10.0 * t + rng.uniform(-1.0, 1.0), LAKE[1] + 2.0 * t), ZL + 1.5 + 9.0 * t), (2.6 + 2.8 * t) * S, 0.55))
for fs, fd, fr in FUMAROLES:                                           # and off the vents' mounds
    for k in range(3):
        STEAM.append((PL.p(*xy(fs + 1.2 * k, fd + 0.4 * k), floor_z(fs, fd) + 3.6 + 2.4 * k), (0.6 + 0.35 * k) * fr / 3.0 * S, 1.6))
blob_cloud('steam', M['kaSteam'], STEAM, subdivisions=3)


# ------------------------------------------------------------------ blocks fallen from the walls onto the talus and strewn over the floor and the rim
BLOCKS = bmesh.new()


def block(into, x, y, r):
    """A block of lava, its foot sunk in the ground, added to the mesh `into`."""
    tmp = bmesh.new()
    for _ in range(14):
        a, b, f = rng.uniform(0.0, 2 * math.pi), math.acos(rng.uniform(-1.0, 1.0)), rng.uniform(0.8, 1.0)
        tmp.verts.new((f * math.sin(b) * math.cos(a), f * math.sin(b) * math.sin(a), f * math.cos(b)))
    hull = bmesh.ops.convex_hull(tmp, input=list(tmp.verts))
    bmesh.ops.delete(tmp, geom=list({v for v in hull['geom_interior'] + hull['geom_unused'] if isinstance(v, bmesh.types.BMVert)}), context='VERTS')
    base = min(g(x + r * i, y + r * j) for i in (-0.7, 0.7) for j in (-0.7, 0.7))
    squat = rng.uniform(0.6, 0.9)
    bmesh.ops.transform(tmp, matrix=Matrix.Translation(PL.p(x, y, base + 0.2 * r * squat)) @ Matrix.Rotation(rng.uniform(0.0, math.pi), 4, 'Z')
                        @ Matrix.Diagonal((r * S, r * rng.uniform(0.7, 0.95) * S, r * squat * S, 1.0)), verts=tmp.verts)
    me = bpy.data.meshes.new('blockTmp')
    tmp.to_mesh(me)
    tmp.free()
    into.from_mesh(me)
    bpy.data.meshes.remove(me)


for _ in range(80):                                                    # on the talus
    a = rng.uniform(0.0, 2 * math.pi)
    rr = cal_r(a) * rng.uniform(0.84, 0.94)
    block(BLOCKS, *xy(rr * math.cos(a), C0 + rr * math.sin(a)), rng.uniform(0.8, 2.2))
for _ in range(16):                                                    # in the pit
    a = rng.uniform(0.0, 2 * math.pi)
    rr = pit_r(a) * rng.uniform(0.7, 0.85)
    block(BLOCKS, *xy(PIT[0] + rr * math.cos(a), PIT[1] + rr * math.sin(a)), rng.uniform(0.5, 1.1))
n = 0
for _ in range(3000):                                                  # over the floor
    if n >= 55:
        break
    a = rng.uniform(0.0, 2 * math.pi)
    rr = cal_r(a) * 0.8 * math.sqrt(rng.random())
    s, d = rr * math.cos(a), C0 + rr * math.sin(a)
    if math.hypot(s - PIT[0], d - PIT[1]) < RP + 3.0 or mounds(s, d) > 0.0:
        continue
    block(BLOCKS, *xy(s, d), rng.uniform(0.5, 1.4))
    n += 1
finish('fallenBlocks', BLOCKS, M['kaBlock'], smooth_sides=False)
CLINKER = bmesh.new()
edge_n, top_n = 0, 0
for _ in range(20000):                                                 # rubble along the flows' edges and fronts, a few chunks on their tops
    if edge_n >= 45 and top_n >= 20:
        break
    a, rr = rng.uniform(0.0, 2 * math.pi), PL.reach * math.sqrt(rng.random())
    x, y = rr * math.cos(a), rr * math.sin(a)
    s, d = st(x, y)
    ca = math.atan2(d - C0, s)
    rho = math.hypot(s, d - C0)
    fo = flow_out(s, d, ca, rho, rho - cal_r(ca), edge_room(ca))
    if 0.1 < fo < 0.6 and edge_n < 45:
        block(CLINKER, x, y, rng.uniform(0.6, 1.3))
        edge_n += 1
    elif fo > 0.98 and top_n < 20:
        block(CLINKER, x, y, rng.uniform(0.4, 0.9))
        top_n += 1
finish('clinker', CLINKER, M['kaClinker'], smooth_sides=False)


# ------------------------------------------------------------------ the giant heath in a few close groves, low heath in rough drifts, bare scoria between
def clear(s, d, r, giant):
    """Whether a bush of radius r here stands clear of the rim, the trail, the cones and the flows; the
    giant heath also off the front of the rim, where it would hide the caldera."""
    ca = math.atan2(d - C0, s)
    dist = math.hypot(s, d - C0) - cal_r(ca)
    if dist < 4.0 or abs(dist - 2.4) < 2.4 + r and -1.5 < ca < -0.25 or giant and math.sin(ca) < -0.2 and dist < 14.0:
        return False
    if any(math.hypot(s - c[0], d - c[1]) < c[2] + r for c in CONES):
        return False
    for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        ps, pd = s + 1.3 * r * i, d + 1.3 * r * j
        pa = math.atan2(pd - C0, ps)
        prho = math.hypot(ps, pd - C0)
        if flow_out(ps, pd, pa, prho, prho - cal_r(pa), edge_room(pa)) > 0.0:
            return False
    return True


def thicket(mask, radii, spacing, cap, giant):
    """Bushes packed close where mask(s, d) > 0: their (x, y, r, ground), between two greens by tone."""
    out = ([], [])
    grid = {}
    for _ in range(cap * 60):
        if len(out[0]) + len(out[1]) >= cap:
            break
        a, rr = rng.uniform(0.0, 2 * math.pi), PL.reach * math.sqrt(rng.random())
        x, y = rr * math.cos(a), rr * math.sin(a)
        s, d = st(x, y)
        r = rng.uniform(*radii)
        if mask(s, d) < 0.0 or rr + r > PL.reach - 1.0 or not clear(s, d, r, giant):
            continue
        cx, cy = int(x // 8.0), int(y // 8.0)
        if any(math.hypot(x - p[0], y - p[1]) < spacing * (r + p[2]) for i in (-1, 0, 1) for j in (-1, 0, 1)
               for p in grid.get((cx + i, cy + j), ())):
            continue
        grid.setdefault((cx, cy), []).append((x, y, r))
        base = min(g(x + 0.6 * r * i, y + 0.6 * r * j) for i in (-1, 1) for j in (-1, 1))
        out[0 if nz(s * 0.05, d * 0.05, 8.6) + rng.uniform(-0.12, 0.12) > 0.0 else 1].append((x, y, r, base))
    return out


for name, bushes in zip(('kaGiant1', 'kaGiant2'), thicket(grove, (2.2, 3.6), 0.55, 700, True)):
    blob_cloud(name + 'Blobs', M[name], [(PL.p(x, y, base + 0.85 * r), r * S, 0.85) for x, y, r, base in bushes], subdivisions=3)
LOW = []
for bushes in thicket(drift, (1.5, 2.6), 0.5, 1400, False):           # each clump a low mound, lumpy on top, the clumps run together
    for x, y, r, base in bushes:
        LOW.append((PL.p(x, y, base + 0.2 * r), r * S, 0.55))
        for _ in range(3):
            a = rng.uniform(0.0, 2 * math.pi)
            LOW.append((PL.p(x + 0.5 * r * math.cos(a), y + 0.5 * r * math.sin(a), base + rng.uniform(0.35, 0.5) * r), rng.uniform(0.45, 0.6) * r * S, 0.7))
blob_cloud('lowHeath', M['kaHeath'], LOW, subdivisions=3)


# ------------------------------------------------------------------ the guide and the hikers along the rim trail
SPOTS = []
for a in (-1.32, -1.26, -1.21, -1.15, -1.08, -0.92):
    x, y = xy((cal_r(a) + 2.4) * math.cos(a), C0 + (cal_r(a) + 2.4) * math.sin(a))
    SPOTS.append((x, y, g(x, y)))
K.people(SPOTS, PL.people_scale(1.5), seed=1918)
render('karthala')
