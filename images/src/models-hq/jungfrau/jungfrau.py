# The Jungfrau and the Aletsch Glacier in the high-quality look (hq.py, parts.py, scenery.py), laid out in
# metres, as a museum model of the head of the glacier, the heights much foreshortened: three snowy massifs
# round it, the Jungfrau on the left, the Monch at the back and the Eiger on the right, their crests,
# spurs, ribs and couloirs dark rock under snow on the shelves and gentler slopes, scree at their feet; at
# the glacier's head on the Jungfraujoch the Sphinx, a knob of rock carrying the Sphinx Observatory, its
# white blocks, its silver dome with its slit and its steel terrace with visitors at the rail; below it the
# firn, a trodden track down it with walkers, and the Aletsch Glacier sweeping from it in a curve between
# the mountains, wider and narrower as it goes, white ice crowned in the middle, two medial moraines
# wandering down it as dark bands of rubble, irregular fields of crevasses at its margins and across its
# bend, blue meltwater pools on it, roped parties of hikers crossing it; its tongue narrowing to a dirty
# snout with an ice cave, the milky meltwater stream winding from it over the gravel of the outwash to the
# front of the base; lateral moraines along the valley, and beyond them alpine meadow with tussock grass in
# drifts, boulders, and woods of spruce and larch with ragged edges.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping
# over the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P jungfrau.py -- jungfrau-1024.png 1024 jungfrau.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
PL = Plan(0.02)
S = PL.S
rng = random.Random(1912)                      # the year the Jungfrau Railway reached the Jungfraujoch

GLACIER = [(-4.0, 40.0), (-2.0, 26.0), (4.0, 12.0), (12.0, 0.0), (18.0, -14.0), (18.0, -28.0), (12.0, -40.0), (6.0, -52.0),
           (2.0, -80.0)]                       # the glacier's middle line from its head, and past its snout the valley's
S_END = 84.0                                   # how far down it the ice ends, in its snout
MEDIAL = ((-0.34, 0.0), (0.3, 2.1))            # the medial moraines: where across the ice, and the phase of their wandering
SPH = (-5.0, 47.0)                             # the Sphinx: its knob's middle on the plan
TRACK = [(-5.0, 43.0), (-7.0, 37.0), (-3.0, 31.0), (-6.0, 25.0), (-2.0, 19.0)]
PEAKS = (((-28.0, 22.0), 0.55, 0.95, 4), ((14.0, 36.0), 0.46, 0.85, 9), ((44.0, 8.0), 0.42, 0.8, 13))   # the Jungfrau, the Monch, the Eiger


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


def rubble(name, base, light, dark):
    """Moraine rubble, grey, darker in patches."""
    mat = material(name, base, 0.9, vary=light, vary_scale=300, bump=1.0, bump_scale=700)
    mix_in(mat, ranged(mat, noise(mat, 0.35, 1.0, 1.0), 0.55, 0.66, 0.5), dark)
    mix_in(mat, ranged(mat, noise(mat, 3.0), 0.56, 0.68, 0.4), dark)
    return mat


M['gIce'] = material('gIce', '#e2ebef', 0.3, vary='#d2e0e6', vary_scale=10, bump=0.3, bump_scale=150, coat=0.3)
M['gDirty'] = material('gDirty', '#b7bfc1', 0.5, vary='#a9b2b5', vary_scale=40, bump=0.4, bump_scale=300)
M['gMoraine'] = rubble('gMoraine', '#6f6b66', '#7b7771', '#5c5955')
M['gCrev'] = material('gCrev', '#5c93b5', 0.2, vary='#6aa0c0', vary_scale=10, coat=0.5)
M['gPool'] = material('gPool', '#3d9fd0', 0.05, vary='#4aaad8', vary_scale=10, coat=0.8)
M['gSnow'] = material('gSnow', '#f2f5f7', 0.6, vary='#e8eef1', vary_scale=20, bump=0.2, bump_scale=200)
M['gTrack'] = material('gTrack', '#d3d9dd', 0.7, vary='#c9d0d5', vary_scale=40)
M['gRock'] = cavity(material('gRock', '#5f5b56', 0.85, vary='#68645e', vary_scale=10, bump=0.7, bump_scale=200), 0.03, 0.5)
mix_in(M['gRock'], ranged(M['gRock'], noise(M['gRock'], 8.0, 2.0), 0.45, 0.7, 0.6), '#4b4844')
M['gLatMor'] = rubble('gLatMor', '#857f77', '#928c83', '#6d6862')
M['gPortal'] = material('gPortal', '#2f5f7c', 0.3, coat=0.4)
M['gMelt'] = material('gMelt', '#8fb9bf', 0.3, vary='#9cc2c7', vary_scale=10, bump=0.05, bump_scale=60)
M['gOutwash'] = rubble('gOutwash', '#9a958c', '#a8a399', '#837f78')
M['gStone'] = cavity(material('gStone', '#6e6a65', 0.9, vary='#7a766f', vary_scale=40, bump=0.9, bump_scale=500), 0.03, 0.5)
M['sphWhite'] = material('sphWhite', '#e7e9ea', 0.5, vary='#dfe2e4', vary_scale=20)
M['sphSilver'] = material('sphSilver', '#cdd2d6', 0.3, metallic=0.7)
M['sphGlass'] = material('sphGlass', '#4a5d6b', 0.08, coat=0.8)
M['sphDeck'] = material('sphDeck', '#8d9196', 0.6, metallic=0.3)
M['sphRail'] = material('sphRail', '#b9bec3', 0.4, metallic=0.5)
M['sphDark'] = material('sphDark', '#3a3f45', 0.6)
M['gRope'] = material('gRope', '#2f6fb8', 0.6)


# ------------------------------------------------------------------ the plan: u across, v away from the camera
def xy(u, v):
    return 0.7071 * (u + v), 0.7071 * (v - u)


def uv(x, y):
    return 0.7071 * (x - y), 0.7071 * (x + y)


def P(u, v, z):
    return PL.p(*xy(u, v), z)


def nz2(u, v, f, seed):
    return mnoise.noise(Vector((u * f, v * f, seed)))


def nz3(a, b, seed):
    return mnoise.noise(Vector((a, b, seed)))


def seg_d(u, v, pts):
    """How far a point is from a polyline."""
    best = 1e9
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        du, dv = u1 - u0, v1 - v0
        t = max(0.0, min(1.0, ((u - u0) * du + (v - v0) * dv) / (du * du + dv * dv)))
        best = min(best, math.hypot(u - u0 - t * du, v - v0 - t * dv))
    return best


# ------------------------------------------------------------------ the glacier: where along it a point is, how far across, and how broad it is there
SEG_LEN = [math.hypot(u1 - u0, v1 - v0) for (u0, v0), (u1, v1) in zip(GLACIER, GLACIER[1:])]
SEG_S = [sum(SEG_LEN[:i]) for i in range(len(SEG_LEN))]


def gl(u, v):
    """(how far down the glacier, how far across it from its middle line), for a point."""
    best = (1e9, 0.0, 0.0)
    for i, ((u0, v0), (u1, v1)) in enumerate(zip(GLACIER, GLACIER[1:])):
        du, dv = u1 - u0, v1 - v0
        t = max(0.0, min(1.0, ((u - u0) * du + (v - v0) * dv) / (du * du + dv * dv)))
        pu, pv = u - u0 - t * du, v - v0 - t * dv
        d = math.hypot(pu, pv)
        if d < best[0]:
            best = (d, SEG_S[i] + t * SEG_LEN[i], math.copysign(d, dv * pu - du * pv))
    return best[1], best[2]


def gl_point(s, d):
    """The point `s` metres down the glacier's middle line and `d` across it."""
    i = max(k for k in range(len(SEG_S)) if SEG_S[k] <= s)
    t = min(1.0, (s - SEG_S[i]) / SEG_LEN[i])
    (u0, v0), (u1, v1) = GLACIER[i], GLACIER[i + 1]
    du, dv = (u1 - u0) / SEG_LEN[i], (v1 - v0) / SEG_LEN[i]
    return u0 + (u1 - u0) * t + dv * d, v0 + (v1 - v0) * t - du * d


def hw(s):
    """The valley's half-breadth `s` metres down the glacier: broad under the firn, narrower below, swelling at the bend."""
    return (14.0 - 4.0 * sst(20.0, 60.0, s)) * (1.0 + 0.08 * math.sin(s * 0.08 + 0.8)) + 1.5 * sst(52.0, 60.0, s) * (1.0 - sst(68.0, 76.0, s))


def tongue(s):
    """How much of the valley's breadth the ice fills `s` metres down it: all of it, narrowing to nothing at the snout."""
    return math.sqrt(sst(-0.5, 10.0, S_END - s))


def surf(s):
    """The height of the glacier's middle line `s` metres down it: the firn rising steeply to the saddle at its head."""
    return 6.0 - 0.04 * s + 16.0 * (1 - sst(8.0, 36.0, s))


def base(s):
    """The level beside the ice `s` metres down: level with it, dropping away round the tongue so the snout stands proud."""
    return max(surf(s) - 2.0 * sst(S_END - 12.0, S_END, s), 0.6)


CL = [(gl_point(s, 0.0)[1], base(s)) for s in range(0, int(S_END) + 41, 2)]   # the valley floor's level down the middle line, by v


def floor_at(v):
    """The valley floor's level across from v, smooth over the whole valley, so the slopes never step where
    the nearest stretch of the middle line changes."""
    for (va, ba), (vb, bb) in zip(CL, CL[1:]):
        if vb <= v <= va:
            return ba + (bb - ba) * (va - v) / (va - vb)
    return CL[0][1] if v > CL[0][0] else CL[-1][1]


def sphinx(u, v):
    """The Sphinx's knob of rock on the saddle, steep-sided, flat enough on top for the observatory."""
    r = math.hypot(u - SPH[0], v - SPH[1]) * (1 + 0.1 * nz2(u, v, 0.4, 5.0))
    return 8.0 * math.exp(-(r / 6.0) ** 4)


def medial(s, k):
    """Where across the ice medial moraine k runs, `s` metres down, as a share of the ice's half-breadth: wandering."""
    o, ph = MEDIAL[k]
    return o + 0.12 * math.sin(s * 0.07 + ph) + 0.05 * nz3(s * 0.04, k, 30.0)


def crevassed(s, d):
    """How deep a crevasse cuts the ice (0 to 1): irregular fields of broken, wandering cracks at the margins
    and across the bend, mostly across the flow and slanting at the margins, never in rows."""
    i = hw(s) * tongue(s)
    if i < 1.0:
        return 0.0
    q = abs(d) / i
    field = max(sst(0.62, 0.85, q), sst(52.0, 58.0, s) * (1.0 - sst(70.0, 76.0, s)))
    field *= sst(-0.15, 0.2, nz3(s * 0.05, d * 0.05, 31.0)) * sst(14.0, 20.0, s) * (1.0 - sst(0.94, 1.0, q))
    if field <= 0.0:
        return 0.0
    crack = 1.0 - abs(nz3(s * 0.45 + 0.3 * d * q, d * 0.12, 32.0))
    return sst(0.82, 0.9, crack) * field


def stream_w(s):
    """The meltwater stream's half-breadth `s` metres down the valley."""
    return 0.9 + 0.02 * (s - S_END)


POOLS = [(*gl_point(s, d * hw(s)), r) for s, d, r in ((30.0, 0.15, 1.6), (40.0, -0.15, 1.9), (55.0, 0.12, 2.0), (68.0, -0.05, 1.6), (48.0, 0.55, 1.3))]
STREAM = [gl_point(s, 2.6 * math.sin((s - S_END) * 0.19) * sst(S_END, S_END + 5.0, s) + 0.8 * nz3(s * 0.09, 0.0, 36.0)) for s in range(int(S_END) - 2, 129)]
PORTAL = gl_point(S_END - 1.5, 0.0)            # the ice cave in the snout the stream runs from


def valley(u, v):
    """The ground in metres before the mountains: the glacier, crowned, its medial moraines standing as low
    ridges, cut by crevasses, ending in its snout; the outwash below it with the meltwater stream winding
    through it; the lateral moraines along the valley and the meadow rising from them; the Sphinx's knob;
    all down to the rim's level at the edge."""
    s, d = gl(u, v)
    V, ad = hw(s), abs(d)
    i, b = V * tongue(s), base(s)
    z = b
    if ad < i:
        q = ad / i
        z += (surf(s) - b) * (1.0 - q ** 4) + 1.2 * (1.0 - q * q) * tongue(s)
        k = min(abs(d - medial(s, j) * i) for j in (0, 1))
        z += 0.6 * math.exp(-(k / 1.3) ** 2) * sst(14.0, 28.0, s) - 0.8 * crevassed(s, d)
    elif ad < V:
        z += 0.3 * nz2(u, v, 0.25, 4.0) * sst(0.0, 2.0, ad - i)        # the outwash's gravel bars
    else:
        z += (floor_at(v) - b) * sst(V + 3.0, V + 18.0, ad)
        z += 1.8 * math.exp(-((ad - V - 1.6) / 1.8) ** 2) + 5.0 * (1.0 - math.exp(-max(0.0, ad - V - 3.0) / 12.0))
        z += (1.2 * (1.0 - abs(nz2(u, v, 0.06, 1.0))) ** 2 + 0.5 * nz2(u, v, 0.15, 2.0)) * sst(V + 4.0, V + 10.0, ad)
    if s > S_END - 2.0:
        z -= 0.5 * (1.0 - sst(stream_w(s) - 0.3, stream_w(s) + 0.8, seg_d(u, v, STREAM)))
    for pu, pv, pr in POOLS:
        dp = math.hypot(u - pu, v - pv)
        if dp < pr + 1.5:
            z -= 0.3 * (1 - sst(pr, pr + 1.5, dp))
    z += sphinx(u, v)
    return max(0.0, z) * (1.0 - sst(PL.reach - 14.0, PL.reach - 1.5, math.hypot(u, v)))


def plan(X, Y):
    """A point of the tile on the plan, in metres (u, v)."""
    return uv(X / S, Y / S)


land = Land(base=lambda X, Y: valley(*plan(X, Y)) * S, grass=('#61793d', '#6b8343'), earth='#6d6356')
for (pu, pv), radius, top, seed in PEAKS:
    mountain(land, PL.xy(*xy(pu, pv)), radius, top, seed=seed, snowline=0.24, ribs=8)


class Glacier:
    """The glacier and its valley cut through the mountains' feet: the ice, the firn and its track, the
    moraines, the crevasses and pools, the snout and its ice cave, the outwash and its stream, the Sphinx's
    rock; trees and grass kept off them."""
    order = 2

    def __init__(self):
        self.i = {k: land.mat(M[k]) for k in ('gIce', 'gDirty', 'gMoraine', 'gCrev', 'gPool', 'gSnow', 'gTrack', 'gRock', 'gLatMor', 'gPortal', 'gMelt', 'gOutwash')}

    def band(self, u, v):
        s, d = gl(u, v)
        return 1.0 - sst(hw(s) + 1.0, hw(s) + 7.0, abs(d))

    def shape(self, X, Y, z):
        b = land.base(X, Y)
        return z - (z - b) * self.band(*plan(X, Y))

    def pick(self, z, nzv, X, Y):
        u, v = plan(X, Y)
        if sphinx(u, v) > 1.0:
            return self.i['gRock']
        for pu, pv, pr in POOLS:
            if math.hypot(u - pu, v - pv) + 0.3 * nz2(u, v, 0.8, 8.0) < pr:
                return self.i['gPool']
        s, d = gl(u, v)
        V, ad = hw(s), abs(d)
        i = V * tongue(s)
        if ad < i + 0.6 * nz2(u, v, 0.3, 9.0) * tongue(s):
            if s < 16.0 + 3.0 * nz2(u, v, 0.1, 10.0):                   # the firn under the saddle, and its trodden track
                return self.i['gTrack'] if seg_d(u, v, TRACK) < 0.9 + 0.2 * nz2(u, v, 0.5, 11.0) else self.i['gSnow']
            if math.hypot(u - PORTAL[0], v - PORTAL[1]) < 2.2 and z / S < base(s) + 2.0:
                return self.i['gPortal']                                # the ice cave
            if crevassed(s, d) > 0.35:
                return self.i['gCrev']
            k = min(abs(d - medial(s, j) * i) for j in (0, 1)) - 0.6 * nz2(u, v, 0.15, 12.0)
            if k < 0.8 * sst(14.0, 28.0, s):
                return self.i['gMoraine']                               # the medial moraines' rubble
            if k < 2.2 * sst(14.0, 28.0, s) or ad > i - 1.2 or s > S_END - 8.0:
                return self.i['gDirty']                                 # dirty ice by them, at the margins and on the snout
            return self.i['gIce']
        if s > S_END - 4.0 and seg_d(u, v, STREAM) < stream_w(s) + 0.1:
            return self.i['gMelt']                                      # the meltwater stream
        if ad < V:
            return None if s > S_END + 8.0 and nz2(u, v, 0.12, 19.0) > 0.22 else self.i['gOutwash']   # gravel, grass taking hold on it lower down
        if ad < V + 1.5 + 1.5 * nz2(u, v, 0.12, 18.0):
            return self.i['gLatMor']
        return None

    def clear(self, X, Y, r):
        u, v = plan(X, Y)
        return self.band(u, v) < 0.05 and sphinx(u, v) < 0.5

    def dress(self):
        return None


land.add(Glacier())
land.build()


def height(u, v):
    """The finished ground's height at (u, v) on the plan, in metres."""
    return land.z(*PL.xy(*xy(u, v))) / S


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


ICO = bmesh.new()
bmesh.ops.create_icosphere(ICO, subdivisions=1, radius=1.0)
ICO.verts.index_update()
ICO_V = [v.co.copy() for v in ICO.verts]
ICO_F = [[v.index for v in f.verts] for f in ICO.faces]
ICO.free()


def stone(bm, u, v, z, r, sz):
    """An angular stone about `r` metres across and `sz` of that high, its middle at height z."""
    a = rng.uniform(0.0, math.pi)
    ca, sa = math.cos(a), math.sin(a)
    sx, sy = rng.uniform(0.8, 1.2), rng.uniform(0.6, 1.0)
    vs = []
    for c in ICO_V:
        x_, y_ = (c.x * sx + rng.uniform(-0.2, 0.2)) * r, (c.y * sy + rng.uniform(-0.2, 0.2)) * r
        vs.append(bm.verts.new(P(u + x_ * ca - y_ * sa, v + x_ * sa + y_ * ca, z + (c.z * sz + rng.uniform(-0.15, 0.15)) * r)))
    for f in ICO_F:
        bm.faces.new([vs[i] for i in f])


# ------------------------------------------------------------------ the Sphinx Observatory: white blocks on the knob, the steel terrace round them, the silver dome
SX, SY = xy(*SPH)
T = height(*SPH)
K.box('white', SX - 4.5, SY - 3.5, SX + 4.5, SY + 3.5, T - 2.5, T + 4.0)            # the lower block, its band of windows
K.box('glass', SX - 4.55, SY - 3.55, SX + 4.55, SY + 3.55, T + 1.2, T + 3.0)
K.box('white', SX - 4.6, SY - 3.6, SX + 4.6, SY + 3.6, T + 3.0, T + 3.3)
K.box('deck', SX - 7.0, SY - 6.0, SX + 7.0, SY + 6.0, T + 3.9, T + 4.2)             # the terrace on its roof, on struts
for cx, cy in ((SX - 6.5, SY - 5.5), (SX + 6.5, SY - 5.5), (SX - 6.5, SY + 5.5), (SX + 6.5, SY + 5.5)):
    limb('sphRail', [PL.p(cx, cy, T + 3.9), PL.p(0.5 * (cx + SX), 0.5 * (cy + SY), T - 1.0)], 0.15, 0.15, 6)
rail = [(SX - 6.9, SY - 5.9), (SX + 6.9, SY - 5.9), (SX + 6.9, SY + 5.9), (SX - 6.9, SY + 5.9)]
for (x0, y0), (x1, y1) in zip(rail, rail[1:] + rail[:1]):
    limb('sphRail', [PL.p(x0, y0, T + 5.25), PL.p(x1, y1, T + 5.25)], 0.05, 0.05, 5)
    for k in range(12):
        t = k / 12
        limb('sphRail', [PL.p(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, T + 4.2), PL.p(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, T + 5.25)], 0.035, 0.035, 4)
K.box('white', SX - 3.0, SY - 3.0, SX + 3.0, SY + 3.0, T + 4.2, T + 7.2)            # the upper block, the dome's drum
K.box('glass', SX - 3.05, SY - 3.05, SX + 3.05, SY + 3.05, T + 5.0, T + 6.2)
DOME_Z, DOME_R = T + 7.2, 3.0
blob_cloud('sphDome', M['sphSilver'], [(PL.p(SX, SY, DOME_Z), DOME_R * S, 1.0)], subdivisions=4)
limb('sphDark', [PL.p(SX + (DOME_R + 0.03) * math.sin(a) * 0.7071, SY - (DOME_R + 0.03) * math.sin(a) * 0.7071, DOME_Z + (DOME_R + 0.03) * math.cos(a))
                 for a in [i * 0.1 for i in range(-14, 15)]], 0.22, 0.22, 6)                 # the dome's slit
limb('sphRail', [PL.p(SX + 2.2, SY + 2.2, T + 7.2), PL.p(SX + 2.2, SY + 2.2, T + 10.5)], 0.06, 0.04, 5)   # a mast
spots = [(SX + x, SY + y, T + 4.2) for x, y in ((-6.2, -5.0), (-3.5, -5.3), (0.5, -5.4), (4.0, -5.2), (6.2, -3.5), (6.3, 1.0), (-6.3, -1.5), (-6.0, 3.0))]

# ------------------------------------------------------------------ the medial moraines' rubble, boulders on the lateral moraines and the outwash
STONES = bmesh.new()
placed = 0
for _ in range(6000):
    if placed == 400:
        break
    s, j = rng.uniform(18.0, S_END - 6.0), rng.randrange(2)
    d = (medial(s, j) + rng.gauss(0.0, 0.025)) * hw(s) * tongue(s)
    u, v = gl_point(s, d)
    if PL.r(*xy(u, v)) > PL.reach - 1.5 or crevassed(s, d) > 0.2:
        continue
    r = rng.uniform(0.2, 0.5)
    stone(STONES, u, v, height(u, v) - 0.1 * r, r, rng.uniform(0.45, 0.7))
    placed += 1
placed = 0
for _ in range(3000):
    if placed == 160:
        break
    s = rng.uniform(5.0, 124.0)
    u, v = gl_point(s, rng.choice((-1, 1)) * (hw(s) + rng.uniform(0.5, 4.0)) if s < S_END else rng.uniform(-0.9, 0.9) * hw(s))   # by the moraines; strewn over the outwash
    r = rng.uniform(0.3, 1.0)
    if PL.r(*xy(u, v)) > PL.reach - r - 1.0 or sphinx(u, v) > 0.5:
        continue
    stone(STONES, u, v, height(u, v) - 0.15 * r, r, rng.uniform(0.5, 0.7))
    placed += 1
finish('gStones', STONES, M['gStone'], smooth_sides=False)

# ------------------------------------------------------------------ woods of spruce and larch on the meadows in front, tussock grass in drifts
for (wu, wv), r_, seed in (((-48.0, -22.0), 0.36, 5), ((52.0, -28.0), 0.3, 6), ((-30.0, -50.0), 0.24, 7)):
    wood(land, (*PL.xy(*xy(wu, wv)), r_), kind='conifer', size=0.03, seed=seed, colours=('#2f5233', '#3a5f3a', '#5f7a40'))
grass_drifts(land, seed=8, cap=300)

# ------------------------------------------------------------------ people: on the Sphinx's terrace, walking the firn's track, and roped parties on the glacier
for u, v in ((-6.2, 41.0), (-6.6, 36.0), (-4.0, 31.5), (-5.2, 26.5), (-2.8, 21.0)):
    spots.append((*xy(u, v), height(u, v)))
for s0, d0, n in ((30.0, -0.05, 4), (60.0, 0.1, 3)):
    team = []
    for k in range(n):
        u, v = gl_point(s0 + 3.0 * k, (d0 + 0.02 * (k % 2)) * hw(s0))
        team.append((u, v, height(u, v)))
        spots.append((*xy(u, v), height(u, v)))
    for (u0, v0, z0), (u1, v1, z1) in zip(team, team[1:]):             # the rope between them
        limb('gRope', [P(u0, v0, z0 + 1.3), P(0.5 * (u0 + u1), 0.5 * (v0 + v1), 0.5 * (z0 + z1) + 0.4), P(u1, v1, z1 + 1.3)], 0.05, 0.05, 4)
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1912)
K.build({'white': M['sphWhite'], 'glass': M['sphGlass'], 'deck': M['sphDeck']})
for key, bm in LIMBS.items():
    finish(key + 'Limbs', bm, M[key], smooth_sides=True)
render('jungfrau')
