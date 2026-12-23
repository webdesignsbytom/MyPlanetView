# The Valley of Geysers, among the Volcanoes of Kamchatka, in the high-quality look (hq.py, parts.py), laid
# out in metres, as a museum model cut from the valley: the Geysernaya river meandering across the front
# over gravel and between boulders, a brown bear standing in its shallows with a fish in its jaws; on the
# far bank the sinter apron built up by the hot water, stepped into rimstone terraces of cream, ochre,
# orange and rust, water standing behind their rims and green mats where it cools; Velikan erupting from
# its vent on a low sinter mound, its column of boiling water breaking into a billow of steam drifting
# down the valley, two smaller geysers playing beside it, turquoise and green hot pools steaming on the
# terraces; the wooden boardwalk on its posts winding down from the helipad to a viewing platform, with
# visitors along it, and the tour helicopter on its pad; stone birches, alder thickets and tall grass on
# the banks; and at the back the low slope of a volcano, cut museum-style, alder below and dark scree
# in its gullies, snow lying in streaks high up, steaming fumaroles crusted with sulphur.
# The ground is one piece with the base (ground_tile): its side cut through beds of volcanic tuff under
# the soil, the river running out over the edge at both sides.
# Run: blender -b --factory-startup -P kamchatka.py -- kamchatka-1024.png 1024 kamchatka.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise

setup(base=False)
PL = Plan(0.026)
S = PL.S
rng = random.Random(1941)                      # the year the valley was found

WATER = 1.0                                    # the river's surface over the base
STEP = 0.9                                     # how high each rimstone terrace stands over the one below
LIP = 0.16                                     # how high the rims holding the water stand, in steps
GEYSERS = ((-16.0, 8.0, 1.7, 17.0, 24.0), (16.0, 14.0, 1.2, 9.0, 13.0), (33.0, -1.0, 0.9, 3.5, 6.0))   # where, the vent's radius, how high its jet and the steam over it
POOLS = ((-30.0, 1.0, 3.0, 'kPool'), (-2.0, 6.0, 2.3, 'kPoolGreen'), (5.0, -8.0, 2.0, 'kPool'), (25.0, 5.0, 1.8, 'kPoolDeep'),
         (-27.0, 17.0, 2.6, 'kPoolGreen'), (2.0, 21.0, 2.2, 'kPool'), (-8.0, 22.0, 1.6, 'kPoolDeep'))
MOUNDS = ((-16.0, 8.0, 9.0, 1.6), (16.0, 14.0, 6.0, 1.0), (33.0, -1.0, 4.0, 0.7))   # the sinter the geysers have built round their vents
FANS = ((-16.0, 8.0, 9.0), (16.0, 14.0, 7.0), (33.0, -1.0, 5.0), (-30.0, 1.0, 5.0), (5.0, -8.0, 4.0), (-2.0, 6.0, 4.0))   # aprons spreading downhill from the hot water
PAD = (30.0, 27.0, 8.5)                        # the helipad: where, and its radius
GULLY_U = (-38.0, -20.0, -3.0, 13.0)           # the gullies down the volcano's slope at the back
FUMAROLES = ((-26.0, 38.0), (-9.0, 46.0), (9.0, 40.0))
BW = [(24.5, 20.5), (24.0, 11.0), (19.0, 3.0), (10.0, -3.0), (0.0, -5.0), (-7.0, -2.0)]   # the boardwalk, from the helipad down to its platform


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
    """Grassland: tall grass in tufts, paler and drier in patches, lusher in the hollows."""
    mat = material(name, base, 0.95, vary=light, vary_scale=14, bump=0.9, bump_scale=900)
    mix_in(mat, ranged(mat, noise(mat, 9.0), 0.55, 0.68, 0.5), dry)
    mix_in(mat, ranged(mat, noise(mat, 5.0), 0.58, 0.7, 0.45), lush)
    mix_in(mat, ranged(mat, noise(mat, 0.35, 1.0, 6.0), 0.5, 0.62, 0.45), lush)
    return mat


def sinter(name, base, light, streak):
    """Sinter: the hot water's crust, in thin layers, streaked down the slope where the water runs."""
    mat = material(name, base, 0.7, vary=light, vary_scale=14, bump=0.35, bump_scale=300)
    mix_in(mat, ranged(mat, noise(mat, 0.6, 0.15, 2.0), 0.55, 0.68, 0.45), streak)
    return mat


def snowy(name):
    """Dark scree, with snow lying on it in streaks down the slope above the snow line, its edges soft."""
    mat = material(name, '#544e49', 0.9, vary='#5f5852', vary_scale=20, bump=0.8, bump_scale=500)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], sep.inputs[0])
    both = n.new('ShaderNodeMath')
    both.operation = 'MULTIPLY'
    l.new(ranged(mat, sep.outputs['Z'], G + 24.0 * S, G + 30.0 * S, 1.0), both.inputs[0])
    l.new(ranged(mat, noise(mat, 6.0, 3.0, 2.0), 0.5, 0.55, 1.0), both.inputs[1])   # in long streaks down the slope
    mix_in(mat, both.outputs[0], '#eef2f4')
    return cavity(mat, 0.03, 0.5)


def spray(name, alpha):
    """Steam: white, `alpha` of it opaque face on, fading to nothing at its edges, so the puffs melt
    into each other."""
    mat = material(name, '#fafbfa', 0.6, emission=('#f4f6f5', 0.3))
    n, l = mat.node_tree.nodes, mat.node_tree.links
    lw = n.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.5
    fade = n.new('ShaderNodeMapRange')
    fade.clamp = True
    l.new(lw.outputs['Facing'], fade.inputs['Value'])
    fade.inputs['From Max'].default_value = 0.8
    fade.inputs['To Min'].default_value, fade.inputs['To Max'].default_value = alpha, 0.0
    l.new(fade.outputs['Result'], n['Principled BSDF'].inputs['Alpha'])
    return mat


M['kGrass'] = grass('kGrass', '#5f8a3a', '#6d9744', '#93a35a', '#4b7430')
M['kSinter'] = sinter('kSinter', '#ddd3bb', '#cfc4a8', '#c7b896')
M['kOchre'] = sinter('kOchre', '#c19146', '#b2813b', '#a87436')
M['kRust'] = sinter('kRust', '#92552d', '#9e6433', '#7f4a28')
M['kOrange'] = sinter('kOrange', '#c8782f', '#d18b3e', '#b46a2a')
M['kAlgae'] = sinter('kAlgae', '#617d35', '#71893f', '#566f30')
M['kWet'] = material('kWet', '#7d5a33', 0.12, vary='#8a6a3c', vary_scale=10, coat=0.7)
M['kScree'] = cavity(material('kScree', '#4c4744', 0.9, vary='#5a544f', vary_scale=20, bump=0.8, bump_scale=500), 0.03, 0.5)
M['kSnow'] = snowy('kSnow')
M['kGravel'] = material('kGravel', '#8c867b', 0.9, vary='#9d978b', vary_scale=40, bump=0.8, bump_scale=900)
M['kRiver'] = material('kRiver', '#4c7f86', 0.06, vary='#426f78', vary_scale=10, bump=0.15, bump_scale=60, coat=0.4)
M['kSulphur'] = material('kSulphur', '#c9b24c', 0.8, vary='#d6c26a', vary_scale=20, bump=0.3, bump_scale=300)
M['kSlope'] = grass('kSlope', '#4f6e33', '#5a7a3a', '#7d8650', '#3f5c2a')
M['kSoil'] = material('kSoil', '#4b3929', 0.95, vary='#3f3023', vary_scale=30, bump=0.8, bump_scale=400)
M['kTuff1'] = cavity(material('kTuff1', '#8a785c', 0.9, vary='#7e6d53', vary_scale=8, bump=0.8, bump_scale=250), 0.02, 0.5)
M['kTuff2'] = cavity(material('kTuff2', '#6b655d', 0.9, vary='#625c55', vary_scale=8, bump=0.8, bump_scale=250), 0.02, 0.5)
M['kTuff3'] = cavity(material('kTuff3', '#9d8963', 0.9, vary='#917e5b', vary_scale=8, bump=0.8, bump_scale=250), 0.02, 0.5)
M['kRiverCut'] = material('kRiverCut', '#2d4a50', 0.3, coat=0.3)
M['kPale'] = sinter('kPale', '#c9c4ba', '#bab4a9', '#d8d3c8')
M['kPool'] = material('kPool', '#3fb5b2', 0.04, vary='#2fa2a8', vary_scale=6, coat=0.8)
M['kPoolGreen'] = material('kPoolGreen', '#4d9c78', 0.04, vary='#3f8c6c', vary_scale=6, coat=0.8)
M['kPoolDeep'] = material('kPoolDeep', '#2c8fb0', 0.04, vary='#2580a2', vary_scale=6, coat=0.8)
M['kJet'] = material('kJet', '#f5f7f7', 0.4, vary='#e6ecec', vary_scale=20, emission=('#ffffff', 0.25))
M['kSteam'] = spray('kSteam', 0.55)
M['kWisp'] = spray('kWisp', 0.3)
M['kFoam'] = material('kFoam', '#f2f2ee', 0.5, vary='#e2e2dc', vary_scale=40)
M['kBoulder'] = cavity(material('kBoulder', '#55504b', 0.85, vary='#615b55', vary_scale=30, bump=0.8, bump_scale=300), 0.02, 0.5)
M['kDeck'] = material('kDeck', '#8b6b47', 0.8, vary='#7e6040', vary_scale=30, bump=0.2, bump_scale=300)
M['kRail'] = material('kRail', '#6a5136', 0.8)
M['kPad'] = material('kPad', '#8a857b', 0.85, vary='#7d786f', vary_scale=20, bump=0.3, bump_scale=300)
M['kPadMark'] = material('kPadMark', '#efeee6', 0.6)
M['kHeli'] = material('kHeli', '#e4e6e2', 0.35, vary='#d9dcd8', vary_scale=10, coat=0.3)
M['kHeliBlue'] = material('kHeliBlue', '#2d5a86', 0.35, coat=0.3)
M['kGlass'] = material('kGlass', '#2a3a46', 0.08, coat=0.8)
M['kRotor'] = material('kRotor', '#3d4043', 0.5)
M['kTyre'] = material('kTyre', '#2b2b2b', 0.9)
M['kBear'] = material('kBear', '#5a3e27', 0.9, vary='#6a4a2f', vary_scale=40, bump=0.6, bump_scale=900)
M['kBearDark'] = material('kBearDark', '#2a1f18', 0.5)
M['kFish'] = material('kFish', '#a9b1b1', 0.3, vary='#8f9a9a', vary_scale=60)
M['kAlder'] = material('kAlder', '#3d5e2c', 0.85, vary='#4a6c34', vary_scale=40, bump=0.6, bump_scale=300)
M['kBirch'] = material('kBirch', '#6c9140', 0.85, vary='#7c9f4a', vary_scale=40, bump=0.6, bump_scale=300)
M['kBark'] = material('kBark', '#d3ccbd', 0.8, vary='#bdb6a7', vary_scale=60)
M['kTuft'] = material('kTuft', '#789543', 0.95, vary='#86a04c', vary_scale=20, bump=0.8, bump_scale=600)


# ------------------------------------------------------------------ the plan: u across, v away from the camera
def xy(u, v):
    return 0.7071 * (u + v), 0.7071 * (v - u)


def uv(x, y):
    return 0.7071 * (x - y), 0.7071 * (x + y)


def P(u, v, z):
    return PL.p(*xy(u, v), z)


def nz2(u, v, f, seed):
    return mnoise.noise(Vector((u * f, v * f, seed)))


def seg_d(u, v, pts):
    """How far a point is from a polyline."""
    best = 1e9
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        du, dv = u1 - u0, v1 - v0
        t = max(0.0, min(1.0, ((u - u0) * du + (v - v0) * dv) / (du * du + dv * dv)))
        best = min(best, math.hypot(u - u0 - t * du, v - v0 - t * dv))
    return best


# ------------------------------------------------------------------ the ground: the river, the terraces, the geyser field, the volcano's slope
def river_v(u):
    """Where the river's middle runs across the front, `u` metres along."""
    return -35.0 + 4.5 * math.sin(u * 0.055 + 0.8) + 1.5 * mnoise.noise(Vector((u * 0.04, 0.0, 3.0)))


def river_hw(u):
    return 4.6 + 0.9 * mnoise.noise(Vector((u * 0.05, 0.0, 5.0)))


def back_v(u):
    """Where the volcano's slope starts to climb at the back, further back on the right, behind the helipad."""
    return 25.0 + 11.0 * sst(8.0, 34.0, u) + 3.0 * mnoise.noise(Vector((u * 0.05, 0.0, 15.0)))


def gully_d(u, v):
    """How far a point is from the nearest gully down the volcano's slope."""
    return min(abs(u - g - 3.0 * math.sin(v * 0.08 + g)) for g in GULLY_U)


def apron(u, v):
    """How much of the sinter apron covers a point: fans spreading downhill from the hot water, stopping
    at the river's bank."""
    best = 0.0
    for fu, fv, w in FANS:
        down = fv - v
        width = w + 0.3 * max(0.0, down)
        best = max(best, (1 - sst(0.65 * width, width, abs(u - fu) + 2.0 * nz2(u, v, 0.1, fu))) * sst(-w, -0.3 * w, down)
                   * (1 - sst(14.0, 26.0, down + 4.0 * nz2(u, v, 0.08, fv))))
    return best * sst(0.5, 2.5, v - river_v(u) - river_hw(u))


def rise(u, v):
    """The far side's ground before it is stepped: climbing from the river to the geyser field, the sinter
    mounds round the vents, and the volcano's slope behind, higher to the left, cut by gullies."""
    z = WATER + 0.7 + 7.5 * sst(0.0, 32.0, v - river_v(u) - river_hw(u) + 2.5 * nz2(u, v, 0.04, 7.0))
    vs = back_v(u)
    z += 20.0 * sst(vs, vs + 30.0, v) ** 1.3 + 7.0 * (1 - sst(-45.0, -5.0, u)) * sst(vs + 6.0, vs + 30.0, v)
    z -= 2.5 * (1 - sst(1.5, 5.0, gully_d(u, v))) * sst(vs, vs + 8.0, v)
    for mu, mv, r, h in MOUNDS:
        z += h * (1 - sst(0.0, r, math.hypot(u - mu, v - mv))) ** 1.5
    return z + 0.5 * nz2(u, v, 0.08, 1.0) + 0.2 * nz2(u, v, 0.3, 2.0)


def stepped(z, u, v):
    """The rimstone terraces: the ground stepped into level pools, each held up by a low rim at its foot
    and climbing to the next over a short steep riser, the rims winding across the slope. Returns the
    height and how far across its step a point is (0 at its rim, 1 at the top of the riser above)."""
    w = 0.9 * nz2(u, v, 0.12, 9.0) + 0.35 * nz2(u, v, 0.4, 10.0)
    q = z / STEP + w
    i = math.floor(q)
    f = q - i
    return (i - w + LIP * (1 - sst(0.0, 0.12, f)) + (1 + LIP) * sst(0.8, 1.0, f)) * STEP, f


def ground0(u, v):
    """The ground before the pools, the vents and the helipad are set into it."""
    dv = v - river_v(u)
    hw = river_hw(u)
    if dv < 0.0:                                                        # the near bank, rising a little to the front edge
        z = WATER + 0.7 + 2.0 * sst(hw, hw + 12.0, -dv) + 0.5 * nz2(u, v, 0.08, 1.0) + 0.2 * nz2(u, v, 0.3, 2.0)
    else:
        z = rise(u, v)
        a = apron(u, v)
        if a > 0.0:
            z += (stepped(z, u, v)[0] - z) * min(1.0, 1.6 * a)
    return z + (WATER - 0.05 - z) * (1 - sst(hw - 0.8, hw + 1.2, abs(dv)))


HOLLOWS = [(gu, gv, r, ground0(gu, gv), 1.4, 'kPoolDeep') for gu, gv, r, _, _ in GEYSERS]   # where, radius, rim level, depth, water
HOLLOWS += [(pu, pv, r, ground0(pu, pv), 0.9, mat) for pu, pv, r, mat in POOLS]
SOURCES = [(hu, hv, r) for hu, hv, r, _, _, _ in HOLLOWS]
PAD_Z = ground0(PAD[0], PAD[1])


def height(u, v):
    z = ground0(u, v)
    for hu, hv, r, level, depth, _ in HOLLOWS:                          # each pool levelled, with a raised rim round it
        d = math.hypot(u - hu, v - hv)
        if d < 2.4 * r:
            z += (level - z) * (1 - sst(1.3 * r, 2.4 * r, d))
            z += 0.3 * (1 - sst(0.0, 0.45 * r, abs(d - r))) - depth * (1 - sst(0.45 * r, 0.95 * r, d))
    d = math.hypot(u - PAD[0], v - PAD[1])
    if d < PAD[2] + 5.0:                                                # levelled for the helipad
        z += (PAD_Z - z) * (1 - sst(PAD[2] + 0.5, PAD[2] + 5.0, d))
    return z


def world_h(x, y):
    return height(*uv(x / S, y / S)) * S


def pick(z, nz, x, y):
    u, v = uv(x / S, y / S)
    dv = v - river_v(u)
    hw = river_hw(u)
    if abs(dv) < hw - 0.7:
        return 10
    if abs(dv) < hw + 0.5 + 1.5 * nz2(u, v, 0.2, 3.0):
        return 9                                                        # gravel along the banks
    D = min(math.hypot(u - su, v - sv) - r for su, sv, r in SOURCES)
    if D < 0.8:
        return 1 if nz2(u, v, 0.6, 4.0) > -0.3 else 18                   # the sinter rims of the pools and vents
    if v > back_v(u) + 3.0 + 2.0 * nz2(u, v, 0.1, 13.0):              # the volcano's slope
        gully = gully_d(u, v) < 3.0
        if z / S > 22.0:
            return 8                                                    # scree with snow lying on it, high up
        if nz < 0.6 or gully:
            return 7
        return 12 if nz2(u, v, 0.1, 12.0) > -0.3 else 7
    if apron(u, v) > 0.3 + 0.2 * nz2(u, v, 0.2, 4.0) and math.hypot(u - PAD[0], v - PAD[1]) > PAD[2] + 1.0:
        f = stepped(rise(u, v), u, v)[1]
        if f < 0.08 and nz2(u, v, 0.5, 5.0) > -0.2:
            return 1                                                    # the pale rims holding the water
        if 0.1 < f < 0.5 and nz2(u, v, 0.15, 6.0) > 0.15:
            return 6                                                    # water standing behind the rims, here and there
        c = D + 9.0 * nz2(u, v, 0.07, 8.0) + 3.0 * nz2(u, v, 0.3, 11.0)   # colouring in patches as the water cools on its way down
        return 18 if c < 2.5 else 1 if c < 6.0 else 2 if c < 11.0 else 4 if c < 16.0 else 3 if c < 22.0 else 5
    if D < 7.0 + 3.0 * nz2(u, v, 0.2, 18.0):
        return 18
    return 9 if nz2(u, v, 0.15, 19.0) > 0.5 else 0


TUFF = (2.0, 4.5, 6.0, 9.5, 12.0, 16.5, 19.0, 24.0, 28.0)              # the tops of the beds of tuff in the cut


def side(z, x, y):
    """Soil under the turf; below it beds of volcanic tuff of three shades; the river's cut where it leaves."""
    u, v = uv(x / S, y / S)
    top = world_h(x, y)
    if abs(v - river_v(u)) < river_hw(u) + 0.3 and z > top - 1.0 * S:
        return 17
    if z > top - 1.3 * S:
        return 13
    zm = z / S + 1.2 * nz2(u, v, 0.05, 6.0)
    return (14, 15, 16, 15, 14, 16, 15, 14, 16, 15)[sum(1 for b in TUFF if zm > b)]


land = ground_tile(world_h, [M['kGrass'], M['kSinter'], M['kOchre'], M['kRust'], M['kOrange'], M['kAlgae'], M['kWet'], M['kScree'],
                             M['kSnow'], M['kGravel'], M['kRiver'], M['kSulphur'], M['kSlope'], M['kSoil'], M['kTuff1'], M['kTuff2'],
                             M['kTuff3'], M['kRiverCut'], M['kPale']], pick, rings=360, segs=1100, side=side, side_rows=60)
K = Kit(PL)
LIMBS, DOTS = {}, {}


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


class Frame:
    """A body's own frame: (back from its front, across to its left, up) in metres times k, to points in
    the model, its front at (u, v) on the plan, facing the plan angle `heading`, standing at z0."""

    def __init__(self, u, v, heading, z0, k=1.0):
        self.u, self.v, self.z0, self.k = u, v, z0, k
        self.fu, self.fv = math.cos(heading), math.sin(heading)

    def p(self, s, a, z):
        k = self.k
        return P(self.u - self.fu * s * k - self.fv * a * k, self.v - self.fv * s * k + self.fu * a * k, self.z0 + z * k)

    def loft(self, bm, secs, n=16, belly=0.9, a0=0.0, index=None):
        """A body lofted round its spine: sections (along, half-width, half-height, height of the middle),
        `a0` across; `index(along, angle)` gives each face its material."""
        rings = []
        for s, hw, hh, zc in secs:
            ring = []
            for j in range(n):
                c, sn = math.cos(2 * math.pi * j / n), math.sin(2 * math.pi * j / n)
                ring.append(bm.verts.new(self.p(s, a0 + hw * c, zc + hh * sn * (belly if sn < 0 else 1.0))))
            rings.append(ring)
        for i, (a_, b_) in enumerate(zip(rings, rings[1:])):
            for j in range(n):
                f = bm.faces.new((a_[j], a_[(j + 1) % n], b_[(j + 1) % n], b_[j]))
                if index:
                    f.material_index = index(secs[i][0], 2 * math.pi * (j + 0.5) / n)
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])

    def limb(self, key, pts, r0, r1, sides=8):
        pipe(LIMBS.setdefault(key, bmesh.new()), [self.p(*q) for q in pts], r0 * self.k, r1 * self.k, sides)

    def dot(self, key, q, r, squat=1.0):
        DOTS.setdefault(key, []).append((self.p(*q), r * self.k * S, squat))

    def plate(self, bm, outline, a0, a1):
        """A flat plate, its outline in (along, up), standing between a0 and a1 across."""
        va = [bm.verts.new(self.p(s, a0, z)) for s, z in outline]
        vb = [bm.verts.new(self.p(s, a1, z)) for s, z in outline]
        bm.faces.new(va)
        bm.faces.new(list(reversed(vb)))
        for i in range(len(va)):
            j = (i + 1) % len(va)
            bm.faces.new((va[i], va[j], vb[j], vb[i]))


# ------------------------------------------------------------------ the pools' water, and the vents'
WATERS = {}
for hu, hv, r, level, _, mat in HOLLOWS:
    bmesh.ops.create_circle(WATERS.setdefault(mat, bmesh.new()), cap_ends=True, segments=40, radius=r * S,
                            matrix=Matrix.Translation(P(hu, hv, level + 0.12)))
for mat, bm in WATERS.items():
    finish(mat + 'Water', bm, M[mat], smooth_sides=False)


# ------------------------------------------------------------------ the eruptions, the steam off the pools and the fumaroles
JET, STEAM, WISP = [], [], []
for k, (gu, gv, r, jet_h, steam_h) in enumerate(GEYSERS):
    z0 = HOLLOWS[k][3]
    sr = random.Random(50 + k)
    n = int(6 + jet_h * 1.5)
    for i in range(n):                                                  # the column of boiling water, leaning a little with the wind
        t = i / (n - 1)
        JET.append((P(gu - 0.08 * jet_h * t * t + sr.uniform(-0.2, 0.2) * t * r, gv + sr.uniform(-0.2, 0.2) * t * r, z0 + jet_h * t),
                    (0.6 * r + 0.06 * jet_h * t + sr.uniform(0.0, 0.2)) * S, 1.0))
    for i in range(int(4 + 3 * r)):                                    # the water falling back round the vent
        a, d = sr.uniform(0.0, 2 * math.pi), sr.uniform(1.2, 2.2) * r
        JET.append((P(gu + d * math.cos(a), gv + d * math.sin(a), z0 + sr.uniform(0.3, 1.2) * r), sr.uniform(0.35, 0.6) * r * S, 0.8))
    n = int(8 + steam_h)
    for i in range(n):                                                  # the steam billowing off it and drifting down the valley
        t = i / (n - 1)
        w = 0.2 * jet_h * (0.4 + 0.8 * t)
        STEAM.append((P(gu - 0.55 * steam_h * t ** 1.4 + sr.uniform(-0.6, 0.6) * w, gv + 0.2 * steam_h * t + sr.uniform(-0.6, 0.6) * w,
                        z0 + 0.6 * jet_h + steam_h * t + sr.uniform(-0.4, 0.4) * w), w * sr.uniform(0.7, 1.2) * S, sr.uniform(0.7, 1.0)))
for hu, hv, r, level, _, _ in HOLLOWS[len(GEYSERS):]:                    # wisps rising off the hot pools
    for i in range(rng.randint(3, 4)):
        WISP.append((P(hu - 0.6 * i + rng.uniform(-0.5, 0.5), hv + rng.uniform(-0.5, 0.5), level + 0.6 + 1.2 * i), rng.uniform(0.6, 1.3) * S, 0.8))
CRUST = []
for fu, fv in FUMAROLES:                                                # the fumaroles' plumes, and the sulphur crusting their vents
    z0 = height(fu, fv)
    for i in range(14):
        a, d = rng.uniform(0.0, 2 * math.pi), rng.uniform(0.0, 2.2)
        CRUST.append((P(fu + d * math.cos(a), fv + d * math.sin(a), height(fu + d * math.cos(a), fv + d * math.sin(a)) + 0.1), rng.uniform(0.3, 0.7) * S, 0.5))
    for i in range(7):
        t = i / 6
        STEAM.append((P(fu - 4.0 * t * t + rng.uniform(-0.4, 0.4), fv + rng.uniform(-0.4, 0.4), z0 + 0.5 + 10.0 * t), (0.7 + 1.7 * t) * S, 0.85))
blob_cloud('kJets', M['kJet'], JET, subdivisions=2)
blob_cloud('kSteamClouds', M['kSteam'], STEAM, subdivisions=3)
blob_cloud('kWisps', M['kWisp'], WISP, subdivisions=2)
blob_cloud('kSulphurCrust', M['kSulphur'], CRUST, subdivisions=1)


# ------------------------------------------------------------------ the river's riffles and boulders
ICO = bmesh.new()
bmesh.ops.create_icosphere(ICO, subdivisions=1, radius=1.0)
ICO.verts.index_update()
ICO_V = [v.co.copy() for v in ICO.verts]
ICO_F = [[v.index for v in f.verts] for f in ICO.faces]
ICO.free()


def boulder(bm, u, v, r, sr, sz):
    """An angular block of lava about `r` metres across and `sz` of that high, half sunk in the ground."""
    a = sr.uniform(0.0, math.pi)
    ca, sa = math.cos(a), math.sin(a)
    sx, sy = sr.uniform(0.8, 1.2), sr.uniform(0.6, 1.0)
    z = height(u, v)
    vs = []
    for c in ICO_V:
        x_, y_ = (c.x * sx + sr.uniform(-0.2, 0.2)) * r, (c.y * sy + sr.uniform(-0.2, 0.2)) * r
        vs.append(bm.verts.new(P(u + x_ * ca - y_ * sa, v + x_ * sa + y_ * ca, z + (c.z * sz + sr.uniform(-0.15, 0.15) + 0.1) * r)))
    for f in ICO_F:
        bm.faces.new([vs[i] for i in f])


BEAR_AT = (-22.0, river_v(-22.0) + 0.3 * river_hw(-22.0))              # the bear, in the shallows on the far side
ROCKS, FOAM = bmesh.new(), []
u = -PL.reach
while u < PL.reach:
    rv, hw = river_v(u), river_hw(u)
    if PL.r(*xy(u, rv)) < PL.reach - 3.0 and abs(u - BEAR_AT[0]) > 5.0:
        if rng.random() < 0.55:                                         # a riffle: broken water across the stream
            for j in range(rng.randint(3, 7)):
                o, a = rng.uniform(-hw + 0.8, hw - 0.8), rng.uniform(-1.0, 1.0)
                FOAM.append((P(u + a, rv + o, WATER + 0.02), rng.uniform(0.25, 0.55) * S, 0.35))
        for side_ in (-1, 1):
            bu, bv = u + rng.uniform(-1.0, 1.0), rv + side_ * (hw + rng.uniform(-1.5, 1.0))
            if rng.random() < 0.7 and PL.r(*xy(bu, bv)) < PL.reach - 2.5:
                boulder(ROCKS, bu, bv, rng.uniform(0.5, 1.3), rng, rng.uniform(0.45, 0.7))
    u += rng.uniform(5.0, 9.0)


# ------------------------------------------------------------------ the brown bear, standing in the shallows with a salmon in its jaws
AS = 1.5                                                                # drawn larger than life, as the people are, so it reads beside them
BH = math.atan2(-0.45, -0.9)
B = Frame(BEAR_AT[0] + math.cos(BH) * 1.1 * AS, BEAR_AT[1] + math.sin(BH) * 1.1 * AS, BH, WATER - 0.3, AS)
BEAR = ((0.0, 0.07, 0.07, 0.84), (0.12, 0.12, 0.11, 0.86), (0.3, 0.2, 0.19, 0.93), (0.48, 0.22, 0.23, 0.97), (0.7, 0.3, 0.33, 0.98),
        (0.95, 0.4, 0.45, 1.0), (1.25, 0.43, 0.44, 0.93), (1.6, 0.42, 0.42, 0.9), (1.95, 0.36, 0.38, 0.88), (2.15, 0.2, 0.22, 0.84),
        (2.25, 0.05, 0.06, 0.82))
BB = bmesh.new()
B.loft(BB, BEAR, 16, 0.9)
finish('kBearBody', BB, M['kBear'], smooth_all=True)
for s, a in ((0.9, 0.2), (0.95, -0.2), (1.75, 0.24), (1.8, -0.24)):
    B.limb('kBear', [(s, a, 0.95), (s + 0.03, a, 0.45), (s, a, 0.0)], 0.17, 0.13, 10)
for side_ in (1, -1):
    B.dot('kBear', (0.42, side_ * 0.15, 1.17), 0.08)                    # its ears
    B.dot('kBearDark', (0.22, side_ * 0.12, 1.01), 0.03)                # its eyes
B.dot('kBearDark', (0.0, 0.0, 0.86), 0.05)
B.limb('kFish', [(0.12, -0.42, 0.78), (0.1, -0.2, 0.74), (0.1, 0.08, 0.74), (0.12, 0.32, 0.8)], 0.075, 0.03)
TAIL = bmesh.new()
TAIL.faces.new([TAIL.verts.new(B.p(*q)) for q in ((0.12, 0.3, 0.8), (0.04, 0.46, 0.93), (0.2, 0.46, 0.69))])
finish('kFishTail', TAIL, M['kFish'], smooth_sides=False)
for k in range(9):                                                      # the water breaking round its legs
    a = 2 * math.pi * k / 9
    FOAM.append((B.p(1.35 + 0.95 * math.cos(a), 0.55 * math.sin(a), 0.2), rng.uniform(0.15, 0.3) * AS * S, 0.35))
blob_cloud('kFoamPatches', M['kFoam'], FOAM, subdivisions=2)


# ------------------------------------------------------------------ the helipad and the helicopter
PZ = PAD_Z + 0.35
K.solid('pad', [xy(PAD[0] + PAD[2] * math.cos(math.pi / 8 + k * math.pi / 4), PAD[1] + PAD[2] * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)],
        PAD_Z - 0.5, PZ)
for k in range(16):                                                     # the white ring painted round it
    t = 2 * math.pi * (k + 0.5) / 16
    K.turned_box('mark', *xy(PAD[0] + 7.2 * math.cos(t), PAD[1] + 7.2 * math.sin(t)), 2.2, 0.45, PZ, PZ + 0.04, t + math.pi / 2 - math.pi / 4)

HD = math.atan2(-0.25, -1.0)                                            # its nose to the left, turned a little to the front
H = Frame(PAD[0] + math.cos(HD) * 5.4, PAD[1] + math.sin(HD) * 5.4, HD, PZ)
FUSE = ((0.0, 0.25, 0.35, 2.2), (0.4, 0.75, 0.8, 2.35), (1.2, 1.1, 1.25, 2.55), (2.4, 1.25, 1.45, 2.7), (5.0, 1.25, 1.5, 2.75),
        (8.5, 1.25, 1.5, 2.75), (10.0, 1.1, 1.35, 2.85), (11.2, 0.55, 0.6, 3.3), (14.5, 0.32, 0.36, 3.55), (17.0, 0.26, 0.32, 3.7),
        (17.6, 0.2, 0.25, 3.75))
HB = bmesh.new()
H.loft(HB, FUSE, 20, 0.85, index=lambda s, t: 2 if s < 1.7 and math.sin(t) > 0.05 else 1 if math.sin(t) < -0.35 else 0)
multi('kHeliBody', HB, [M['kHeli'], M['kHeliBlue'], M['kGlass']], smooth=True)
HW = bmesh.new()
H.loft(HW, ((1.6, 0.15, 0.15, 4.15), (2.4, 0.7, 0.45, 4.35), (5.6, 0.8, 0.5, 4.45), (8.2, 0.7, 0.45, 4.35), (9.4, 0.2, 0.2, 4.15)), 16, 1.0)
for side_ in (1, -1):                                                   # the fuel tanks along its sides
    H.loft(HW, ((2.6, 0.2, 0.2, 1.6), (3.0, 0.52, 0.52, 1.6), (6.1, 0.55, 0.55, 1.6), (6.6, 0.22, 0.22, 1.6)), 14, 1.0, a0=side_ * 1.55)
H.plate(HW, ((16.2, 3.65), (17.7, 3.75), (18.3, 5.9), (17.5, 5.9)), -0.08, 0.08)   # the tail fin
finish('kHeliWhite', HW, M['kHeli'], smooth_all=True)
RB = bmesh.new()
for k in range(5):                                                      # the main rotor's five blades, drooping a little
    t = 2 * math.pi * k / 5 + 0.4
    ca, sa = math.cos(t), math.sin(t)
    q = [(5.4 + r_ * ca - w_ * sa, r_ * sa + w_ * ca, z_) for r_, z_ in ((0.4, 5.3), (10.6, 4.85)) for w_ in (-0.27, 0.27)]
    RB.faces.new([RB.verts.new(H.p(*q[i])) for i in (0, 2, 3, 1)])
for k in range(3):                                                      # the tail rotor
    t = 2 * math.pi * k / 3 + 0.5
    c, s_ = math.cos(t), math.sin(t)
    RB.faces.new([RB.verts.new(H.p(17.9 + r_ * c - w_ * s_, 0.42, 5.1 + r_ * s_ + w_ * c)) for r_, w_ in ((0.2, -0.12), (1.9, -0.1), (1.9, 0.1), (0.2, 0.12))])
finish('kRotors', RB, M['kRotor'], smooth_sides=False)
H.limb('kRotor', [(5.4, 0.0, 4.8), (5.4, 0.0, 5.45)], 0.3, 0.25)
H.limb('kRotor', [(17.9, 0.2, 5.1), (17.9, 0.5, 5.1)], 0.15, 0.12)
for s, a, r in ((1.5, 0.22, 0.33), (1.5, -0.22, 0.33), (6.8, 2.3, 0.5), (6.8, -2.3, 0.5)):   # its wheels and their struts
    H.limb('kTyre', [(s, a - 0.13, r), (s, a + 0.13, r)], r, r, 14)
H.limb('kRotor', [(1.5, 0.0, 0.4), (1.6, 0.0, 1.25)], 0.08, 0.08)
for side_ in (1, -1):
    for s in (6.2, 7.4):
        H.limb('kRotor', [(6.8, side_ * 2.3, 0.55), (s, side_ * 1.15, 1.5)], 0.08, 0.08)
    for s in (3.4, 4.4, 5.4, 6.4, 7.4, 8.4):                            # the cabin's round windows
        H.dot('kGlass', (s, side_ * 1.24, 2.95), 0.22)
    H.dot('kGlass', (2.3, side_ * 0.45, 4.42), 0.28)                    # the engines' intakes


# ------------------------------------------------------------------ the boardwalk on its posts, and the viewing platform
def along(pts, step):
    """Points every `step` metres or so along a polyline."""
    out = []
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        n = max(1, round(math.hypot(u1 - u0, v1 - v0) / step))
        out += [(u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * i / n) for i in range(n)]
    return out + [pts[-1]]


WALK = []
pts_ = along(BW, 0.5)
for i, (u, v) in enumerate(pts_):                                       # each point with the way the boardwalk runs there
    (u0, v0), (u1, v1) = pts_[max(i - 2, 0)], pts_[min(i + 2, len(pts_) - 1)]
    L = math.hypot(u1 - u0, v1 - v0)
    WALK.append((u, v, (u1 - u0) / L, (v1 - v0) / L))
GH = [height(u, v) for u, v, _, _ in WALK]
DZ = [max(sum(GH[max(0, i - 8):i + 9]) / len(GH[max(0, i - 8):i + 9]) + 0.6, GH[i] + 0.45) for i in range(len(WALK))]
DECK = bmesh.new()
rows = [[DECK.verts.new(P(u - s_ * dv, v + s_ * du, z + dz)) for s_, dz in ((-1.0, 0.0), (1.0, 0.0), (1.0, -0.2), (-1.0, -0.2))]
        for (u, v, du, dv), z in zip(WALK, DZ)]
for a_, b_ in zip(rows, rows[1:]):
    for j in range(4):
        DECK.faces.new((a_[j], a_[(j + 1) % 4], b_[(j + 1) % 4], b_[j]))
DECK.faces.new(rows[0])
DECK.faces.new(list(reversed(rows[-1])))
finish('kBoardwalk', DECK, M['kDeck'], smooth_sides=False)
for i in range(0, len(WALK), 4):
    u, v, du, dv = WALK[i]
    for s_ in (-1.0, 1.0):
        K.turned_box('post', *xy(u - s_ * dv, v + s_ * du), 0.16, 0.16, GH[i] - 0.3, DZ[i] + 1.1, math.atan2(dv, du) - math.pi / 4)
for s_ in (-1.0, 1.0):
    pipe(LIMBS.setdefault('kRail', bmesh.new()), [P(u - s_ * dv, v + s_ * du, z + 1.1) for (u, v, du, dv), z in zip(WALK, DZ)], 0.07, 0.07, 5)
_, _, PDU, PDV = WALK[-1]                                               # the platform: which way it faces, its middle, its floor
PU, PV, PDZ = WALK[-1][0] + PDU * 2.5, WALK[-1][1] + PDV * 2.5, DZ[-1]
K.turned_box('deck', *xy(PU, PV), 5.0, 7.0, PDZ - 0.2, PDZ, math.atan2(PDV, PDU) - math.pi / 4)
CORNERS = [(PU + PDU * l_ - PDV * c_, PV + PDV * l_ + PDU * c_) for l_, c_ in ((-2.5, 3.5), (2.5, 3.5), (2.5, -3.5), (-2.5, -3.5))]
pipe(LIMBS['kRail'], [P(pu, pv, PDZ + 1.1) for pu, pv in CORNERS], 0.07, 0.07, 5)
for (u0, v0), (u1, v1) in zip(CORNERS, CORNERS[1:]):
    for t in (0.0, 0.5, 1.0):
        pu, pv = u0 + (u1 - u0) * t, v0 + (v1 - v0) * t
        K.turned_box('post', *xy(pu, pv), 0.16, 0.16, height(pu, pv) - 0.3, PDZ + 1.1, math.atan2(PDV, PDU) - math.pi / 4)


# ------------------------------------------------------------------ stone birches, alder thickets and tall grass
def free(u, v, m):
    """Whether a spot is clear of the river, the sinter, the pools and vents, the boardwalk, the
    helicopter's rotor and the base's edge."""
    return (PL.r(*xy(u, v)) < PL.reach - m and abs(v - river_v(u)) > river_hw(u) + 1.5 and apron(u, v) < 0.1
            and min(math.hypot(u - su, v - sv) - 2.4 * r for su, sv, r in SOURCES) > 2.0 and seg_d(u, v, BW) > 3.0
            and math.hypot(u - PAD[0], v - PAD[1]) > PAD[2] + 4.5 and math.hypot(u - BEAR_AT[0], v - BEAR_AT[1]) > 4.0)


ALDER, CROWNS, TUFTS = [], [], []
placed = 0
while placed < 40:                                                     # alder thickets on the volcano's slope and the banks
    u, v = rng.uniform(-57.0, 57.0), rng.uniform(-57.0, 57.0)
    if not free(u, v, 4.0) or (v > back_v(u) and (height(u, v) > 19.0 or gully_d(u, v) < 4.0)):
        continue
    if v < river_v(u) and abs(u) < 28.0:                                 # nothing tall in front of the river
        continue
    for j in range(rng.randint(5, 9)):
        bu, bv = u + rng.uniform(-3.0, 3.0), v + rng.uniform(-2.5, 2.5)
        ALDER.append((P(bu, bv, height(bu, bv) + 0.6), rng.uniform(1.0, 1.8) * S, 0.6))
    placed += 1
blob_cloud('kAlders', M['kAlder'], ALDER, subdivisions=2)
placed = 0
while placed < 16:                                                     # stone birches, crooked, often several stems together
    u, v = rng.uniform(-57.0, 57.0), rng.uniform(-57.0, 57.0)
    if not free(u, v, 5.0) or height(u, v) > 16.0 or (v < river_v(u) and abs(u) < 30.0):
        continue
    z = height(u, v)
    for j in range(rng.randint(1, 3)):
        h = rng.uniform(5.5, 8.0)
        lu, lv = rng.uniform(-1.0, 1.0), rng.uniform(-1.0, 1.0)
        pts = [P(u + lu * h * 0.18 * t * t + 0.3 * rng.uniform(-1.0, 1.0) * t, v + lv * h * 0.18 * t * t + 0.3 * rng.uniform(-1.0, 1.0) * t, z - 0.2 + h * 0.7 * t)
               for t in (0.0, 0.35, 0.7, 1.0)]
        pipe(LIMBS.setdefault('kBark', bmesh.new()), pts, 0.22, 0.1, 7)
        tu, tv = u + lu * h * 0.18, v + lv * h * 0.18
        for k in range(rng.randint(4, 6)):
            CROWNS.append((P(tu + rng.uniform(-1.6, 1.6), tv + rng.uniform(-1.6, 1.6), z + h * rng.uniform(0.7, 0.95)), rng.uniform(1.3, 2.1) * S, 0.8))
    placed += 1
blob_cloud('kBirchCrowns', M['kBirch'], CROWNS, subdivisions=2)
for k in range(1600):                                                  # tufts of tall grass
    u, v = rng.uniform(-57.0, 57.0), rng.uniform(-57.0, 57.0)
    if len(TUFTS) < 650 and free(u, v, 1.5) and height(u, v) < 19.0 and not (v > back_v(u) and gully_d(u, v) < 4.0):
        TUFTS.append((P(u, v, height(u, v) + 0.15), rng.uniform(0.35, 0.6) * S, 0.65))
blob_cloud('kGrassTufts', M['kTuft'], TUFTS, subdivisions=1)
placed = 0
while placed < 14:                                                     # outcrops of lava breaking through the slopes and banks
    u, v = rng.uniform(-57.0, 57.0), rng.uniform(-57.0, 57.0)
    if not free(u, v, 5.0):
        continue
    for j in range(rng.randint(2, 4)):
        boulder(ROCKS, u + rng.uniform(-2.0, 2.0), v + rng.uniform(-2.0, 2.0), rng.uniform(0.8, 1.8), rng, rng.uniform(0.35, 0.55))
    placed += 1
finish('kBoulders', ROCKS, M['kBoulder'], smooth_sides=False)


# ------------------------------------------------------------------ the visitors
spots = []
for t in (0.06, 0.2, 0.34, 0.47, 0.6, 0.74, 0.86):                     # along the boardwalk
    i = int(t * (len(WALK) - 1))
    u, v, du, dv = WALK[i]
    o = rng.uniform(-0.5, 0.5)
    spots.append((*xy(u - dv * o, v + du * o), DZ[i]))
for l_, c_ in ((1.8, -2.6), (1.9, -1.3), (1.7, 0.2), (2.0, 1.4), (1.8, 2.7), (-0.5, -1.5)):   # at the platform's rail, watching Velikan
    spots.append((*xy(PU + PDU * l_ - PDV * c_, PV + PDV * l_ + PDU * c_), PDZ))
for a, d in ((-1.9, 7.0), (-2.3, 6.2)):                                 # the pilot and a guide by the helicopter
    spots.append((*xy(PAD[0] + d * math.cos(a), PAD[1] + d * math.sin(a)), PZ))
K.people(spots, PL.people_scale(), seed=1941)
K.build({'deck': M['kDeck'], 'post': M['kRail'], 'pad': M['kPad'], 'mark': M['kPadMark']})
for key, bm in LIMBS.items():
    finish(key + 'Limbs', bm, M[key], smooth_sides=True)
for key, blobs in DOTS.items():
    blob_cloud(key + 'Dots', M[key], blobs, subdivisions=2)
render('kamchatka')
