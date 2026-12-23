# The Jungfrau and the Aletsch Glacier in the high-quality look (hq.py, parts.py), laid out in metres, as
# a museum model of the head of the glacier, the heights much foreshortened: across the back three peaks,
# the Jungfrau on the left, the Monch in the middle and the Eiger on the right, their faces dark rock in
# buttresses, ribs and bands of cliff, snowfields lying in coherent sheets on the shelves between the bands,
# filling the couloirs and broad along the crests; the Eiger's face the dark, hollowed North Face with its
# icefields and the White Spider; on the saddle of the Jungfraujoch between the Jungfrau and the Monch the
# Sphinx, a knob of rock carrying the Sphinx Observatory, its white blocks, its silver dome with its slit
# and its steel terrace with visitors at the rail; the peaks' ridges running down both sides of the valley
# and their spurs ending at the glacier; below the saddle the firn, a trodden track down it with walkers,
# and the Aletsch Glacier sweeping from it in a broad curve, wider and narrower as it goes, white ice
# crowned in the middle, two medial moraines wandering down it as dark bands of rubble, irregular fields of
# crevasses at its margins and across its bend, blue meltwater pools on it, and roped parties of hikers
# crossing it; its tongue narrowing to a dirty snout with an ice cave, the milky meltwater stream winding
# from it over the gravel of the outwash to the front of the base; lateral moraines along the valley, and
# beyond them its slopes, alpine meadow with drifts of dwarf pine, knolls of rock and scree, and woods of
# spruce and larch with ragged, uneven edges.
# The ground is one piece with the base (ground_tile), level with the rim all round: its side cut flat and
# matte through the meltwater stream where it leaves the base, and through soil over rock under the slopes.
# Run: blender -b --factory-startup -P jungfrau.py -- jungfrau-1024.png 1024 jungfrau.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise

setup(base=False)
PL = Plan(0.02)
S = PL.S
rng = random.Random(1912)                      # the year the Jungfrau Railway reached the Jungfraujoch

GLACIER = [(-12.0, 80.0), (-11.0, 58.0), (-8.0, 40.0), (-2.0, 24.0), (8.0, 10.0), (20.0, -2.0), (29.0, -16.0), (31.0, -30.0), (26.0, -42.0),
           (18.0, -52.0), (10.0, -62.0), (4.0, -80.0)]           # the glacier's middle line, and past its snout the valley's
S_END = 138.0                                  # how far down it the ice ends, in its snout
MEDIAL = ((-0.34, 0.0), (0.3, 2.1))            # the medial moraines: where across the ice, and the phase of their wandering
SPH = (-12.0, 58.0)                            # the Sphinx: its knob's middle on the plan
TRACK = [(-10.0, 50.0), (-14.0, 45.0), (-9.0, 40.0), (-12.0, 35.0), (-8.0, 31.0)]
WOODS = ((-44.0, -28.0, 14.0), (56.0, -26.0, 8.0), (-20.0, -56.0, 8.0))
RIDGES = (                                     # the crests (u, v, height), how steeply their sides fall, how tall their towers
    ([(-40.0, 42.0, 58.0), (-30.0, 50.0, 40.0), (-22.0, 55.0, 33.0), (-12.0, 58.0, 32.0), (-4.0, 57.0, 33.0), (3.0, 55.0, 38.0),
      (12.0, 50.0, 54.0), (27.0, 45.0, 38.0), (42.0, 40.0, 50.0)], 1.5, 2.0),                       # the Jungfrau, the Jungfraujoch, the Monch, the Eiger
    ([(-40.0, 42.0, 58.0), (-50.0, 26.0, 40.0), (-55.0, 8.0, 30.0), (-57.0, -8.0, 18.0), (-56.0, -24.0, 6.0), (-52.0, -36.0, 0.0)], 1.5, 3.5),   # down the left
    ([(42.0, 40.0, 50.0), (52.0, 24.0, 38.0), (57.0, 6.0, 26.0), (58.0, -10.0, 12.0), (56.0, -22.0, 0.0)], 1.5, 3.5),                           # down the right
    ([(-40.0, 42.0, 58.0), (-34.0, 33.0, 34.0), (-29.0, 27.0, 22.0)], 1.5, 2.5),                    # spurs down to the glacier
    ([(12.0, 50.0, 54.0), (17.0, 40.0, 30.0), (20.0, 32.0, 18.0)], 1.5, 2.5),
    ([(-50.0, 26.0, 40.0), (-38.0, 20.0, 24.0), (-30.0, 16.0, 14.0)], 1.5, 3.0),
    ([(52.0, 24.0, 38.0), (38.0, 20.0, 22.0), (27.0, 16.0, 12.0)], 1.5, 3.0),
    ([(-40.0, 42.0, 58.0), (-47.0, 54.0, 34.0), (-50.0, 60.0, 10.0)], 1.4, 2.0),                    # behind
    ([(12.0, 50.0, 54.0), (14.0, 60.0, 34.0), (15.0, 66.0, 8.0)], 1.4, 2.0),
    ([(42.0, 40.0, 50.0), (47.0, 50.0, 26.0), (49.0, 55.0, 6.0)], 1.4, 2.0))
SEGS = []                                      # each crest's stretches: start, run, rise, length, how far along the crest it starts, ridge
for ri, (pts, *_) in enumerate(RIDGES):
    run = 0.0
    for (u0, v0, h0), (u1, v1, h1) in zip(pts, pts[1:]):
        L = math.hypot(u1 - u0, v1 - v0)
        SEGS.append((u0, v0, h0, u1 - u0, v1 - v0, h1 - h0, L, run, ri))
        run += L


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
M['gScree'] = rubble('gScree', '#8f8b85', '#9a968f', '#77736e')
M['gGrass'] = grass('gGrass', '#61793d', '#6b8343', '#868f52', '#526b35')
M['gLatMor'] = rubble('gLatMor', '#857f77', '#928c83', '#6d6862')
M['gMeltCut'] = material('gMeltCut', '#78a2a8', 0.6)
M['gRockCut'] = cavity(material('gRockCut', '#5e5b56', 0.85, vary='#68655f', vary_scale=8, bump=0.8, bump_scale=250), 0.02, 0.5)
M['gSoilCut'] = material('gSoilCut', '#5a4a3a', 0.95, vary='#4f4133', vary_scale=30, bump=0.8, bump_scale=400)
M['gPortal'] = material('gPortal', '#2f5f7c', 0.3, coat=0.4)
M['gForest'] = grass('gForest', '#4f6b33', '#58743a', '#62783f', '#44602c')
M['gStone'] = cavity(material('gStone', '#6e6a65', 0.9, vary='#7a766f', vary_scale=40, bump=0.9, bump_scale=500), 0.03, 0.5)
M['sphWhite'] = material('sphWhite', '#e7e9ea', 0.5, vary='#dfe2e4', vary_scale=20)
M['sphSilver'] = material('sphSilver', '#cdd2d6', 0.3, metallic=0.7)
M['sphGlass'] = material('sphGlass', '#4a5d6b', 0.08, coat=0.8)
M['sphDeck'] = material('sphDeck', '#8d9196', 0.6, metallic=0.3)
M['sphRail'] = material('sphRail', '#b9bec3', 0.4, metallic=0.5)
M['sphDark'] = material('sphDark', '#3a3f45', 0.6)
M['gSpruce'] = material('gSpruce', '#2f5233', 0.85, vary='#365a39', vary_scale=40, bump=0.6, bump_scale=300)
M['gLarch'] = material('gLarch', '#7b9146', 0.85, vary='#84994c', vary_scale=40, bump=0.6, bump_scale=300)
M['gPine'] = material('gPine', '#3f5e36', 0.85, vary='#466640', vary_scale=40, bump=0.6, bump_scale=300)
M['gRockDark'] = cavity(material('gRockDark', '#423f3b', 0.85, vary='#4a4642', vary_scale=10, bump=0.7, bump_scale=200), 0.03, 0.5)
M['gMelt'] = material('gMelt', '#8fb9bf', 0.3, vary='#9cc2c7', vary_scale=10, bump=0.05, bump_scale=60)
M['gOutwash'] = rubble('gOutwash', '#9a958c', '#a8a399', '#837f78')
M['gBark'] = material('gBark', '#4a3b2e', 0.9)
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
    return (21.0 - 6.0 * sst(30.0, 90.0, s)) * (1.0 + 0.08 * math.sin(s * 0.06 + 0.8)) + 2.0 * sst(92.0, 106.0, s) * (1.0 - sst(116.0, 128.0, s))


def tongue(s):
    """How much of the valley's breadth the ice fills `s` metres down it: all of it, narrowing to nothing at the snout."""
    return math.sqrt(sst(-0.5, 14.0, S_END - s))


def surf(s):
    """The height of the glacier's middle line `s` metres down it: the firn rising steeply to the saddle at its head."""
    return 15.0 - 0.07 * s + 18.0 * (1 - sst(20.0, 50.0, s))


def base(s):
    """The level beside the ice `s` metres down: level with it, dropping away round the tongue so the snout stands proud."""
    return max(surf(s) - 3.0 * sst(S_END - 16.0, S_END, s), 1.2)


def sphinx(u, v):
    """The Sphinx's knob of rock on the saddle, steep-sided, flat enough on top for the observatory."""
    r = math.hypot(u - SPH[0], v - SPH[1]) * (1 + 0.1 * nz2(u, v, 0.4, 5.0))
    return 8.0 * math.exp(-(r / 6.0) ** 4)


def nz3(a, b, seed):
    return mnoise.noise(Vector((a, b, seed)))


def medial(s, k):
    """Where across the ice medial moraine k runs, `s` metres down, as a share of the ice's half-breadth: wandering."""
    o, ph = MEDIAL[k]
    return o + 0.12 * math.sin(s * 0.045 + ph) + 0.05 * nz3(s * 0.03, k, 30.0)


def north_face(u, v):
    """How far into the Eiger's North Face a point lies (0 outside, 1 in its middle): the broad hollow under its summit."""
    return max(0.0, 1.0 - ((u - 42.0) / 11.0) ** 2 - ((v - 31.0) / 8.0) ** 2)


def icefields(u, v):
    """Whether a point of the North Face lies under snow: the White Spider with its legs running out from it,
    the Second Icefield slanting across the face below it, and the First Icefield lower down."""
    du, dv = u - 44.0, v - 33.5
    if math.hypot(du, dv * 1.4) < 2.0 + 0.5 * nz2(u, v, 0.6, 33.0):
        return True
    for k in range(6):
        a = 0.3 + k * math.pi / 3
        along, across = du * math.cos(a) + dv * math.sin(a), abs(dv * math.cos(a) - du * math.sin(a))
        if 1.5 < along < 4.5 and across < 0.1 + 0.25 * (1.0 - along / 5.0):
            return True
    if 35.0 < u < 47.0 and abs(v - 28.0 - 0.15 * (u - 42.0)) < 1.2 + 0.4 * nz2(u, v, 0.4, 34.0):
        return True
    return math.hypot(u - 37.5, (v - 25.5) * 1.3) < 1.3 + 0.3 * nz2(u, v, 0.8, 35.0)


def face(u, v, sg, t, d):
    """A crest's height at a point beside it: the crest, broken into towers and notches, rounded on top under
    its snow; the face falling from it, steep under the crest and easing lower down, in buttresses and ribs
    running down the fall line (fanning out round a summit), cut by couloirs, stepped by broken bands of
    cliff. Returns (height, how deep in a couloir, how snowy: the crest and the couloirs)."""
    u0, v0, h0, du, dv, dh, L, a0, ri = sg
    _, slope, towers = RIDGES[ri]
    a = a0 + t * L
    wu, wv = u - u0 - t * du, v - v0 - t * dv
    across = (du * wv - dv * wu) / L
    c = a + d * math.atan2((du * wu + dv * wv) / L, abs(across) + 1e-6)   # across the fall line: along the crest, or round the crest's end
    side_ = 7.0 if across > 0.0 else 3.0
    crest = h0 + dh * t
    crest += towers * ((1 - abs(nz3(a * 0.22, ri, 50.0))) ** 2 - 0.45) * sst(2.0, 8.0, crest) * sst(3.0, 9.0, a)   # none on the summits
    w = 1.0 + 1.6 * sst(-0.3, 0.5, nz3(a * 0.15, ri, 51.0))            # the snow crest's width
    p = d if d > w else d * d / (2 * w) + w / 2
    p *= 1.0 - 0.3 * sst(6.0, 40.0, p)                                  # easing lower down
    rib = (0.3 * nz3(c * 0.07, d * 0.03, 52.0 + ri + side_) + 0.12 * nz3(c * 0.2, d * 0.08, 53.0 + ri + side_)) * sst(1.0, 6.0, d)
    gully = max(0.0, 1 - 4 * abs(nz3(c * 0.12, d * 0.03, 54.0 + ri + side_))) ** 2 * sst(1.5, 6.0, d)
    z = crest - slope * p * (1 - rib) - 3.0 * gully
    if z <= 0.0:
        return z, 0.0, 0.0
    f = (z + 5.0 * nz2(u, v, 0.03, 55.0)) / 8.0
    f -= math.floor(f)
    banded = sst(-0.1, 0.25, nz2(u, v, 0.04, 56.0))
    z += 1.5 * (sst(0.5, 0.8, f) - f) * sst(3.0, 6.0, z) * banded
    snowy = max(1.0 - sst(w, w + 2.5, d), sst(0.3, 0.5, gully))
    return z + 0.2 * nz2(u, v, 0.35, 59.0) * sst(2.0, 5.0, z), gully, snowy


def mountains(u, v):
    """The mountains' height at a point, how deep it lies in a couloir and how snowy it is: the highest of
    the faces of the crests near it, so that two faces meet in a valley; all of it lower towards the edge of the base."""
    near = []
    for sg in SEGS:
        u0, v0, h0, du, dv, dh, L = sg[:7]
        t = max(0.0, min(1.0, ((u - u0) * du + (v - v0) * dv) / (L * L)))
        d = math.hypot(u - u0 - t * du, v - v0 - t * dv)
        zb = h0 + dh * t - RIDGES[sg[8]][1] * d
        spread = 0.45 * RIDGES[sg[8]][1] * d + RIDGES[sg[8]][2] + 4.0   # how far its face can stray from zb
        if zb + spread > -6.0:
            near.append((zb, spread, sg, t, d))
    if not near:
        return 0.0, 0.0, 0.0
    floor_ = max(zb - spread for zb, spread, *_ in near)
    z, gully, snowy = max((face(u, v, sg, t, d) for zb, spread, sg, t, d in near if zb + spread >= floor_), key=lambda f: f[0])
    z -= 3.5 * north_face(u, v) * sst(8.0, 16.0, z)                    # the North Face, hollowed
    return z * (1 - sst(PL.reach - 16.0, PL.reach - 3.0, math.hypot(u, v))), gully, snowy


def smax(a, b, k):
    """The higher of a and b, the corner between them filled: the snow and scree lying up against the mountains' feet."""
    h = max(k - abs(a - b), 0.0) / k
    return max(a, b) + h * h * k / 4


def crevassed(s, d):
    """How deep a crevasse cuts the ice (0 to 1): irregular fields of broken, wandering cracks at the margins
    and across the bend, mostly across the flow and slanting at the margins, never in rows."""
    i = hw(s) * tongue(s)
    if i < 1.0:
        return 0.0
    q = abs(d) / i
    field = max(sst(0.62, 0.85, q), sst(94.0, 102.0, s) * (1.0 - sst(118.0, 126.0, s)))
    field *= sst(-0.15, 0.2, nz3(s * 0.05, d * 0.05, 31.0)) * sst(20.0, 28.0, s) * (1.0 - sst(0.94, 1.0, q))
    if field <= 0.0:
        return 0.0
    crack = 1.0 - abs(nz3(s * 0.45 + 0.3 * d * q, d * 0.12, 32.0))
    return sst(0.82, 0.9, crack) * field


def stream_w(s):
    """The meltwater stream's half-breadth `s` metres down the valley."""
    return 1.0 + 0.025 * (s - S_END)


def ground(u, v):
    """The glacier, crowned, its medial moraines standing as low ridges, cut by crevasses, ending in its snout;
    the outwash below it with the meltwater stream winding through it; the lateral moraines along the valley;
    the valley's slopes rising from them in knolls."""
    s, d = gl(u, v)
    V, ad = hw(s), abs(d)
    i, b = V * tongue(s), base(s)
    z = b
    if ad < i:
        q = ad / i
        z += (surf(s) - b) * (1.0 - q ** 4) + 1.6 * (1.0 - q * q) * tongue(s)
        k = min(abs(d - medial(s, j) * i) for j in (0, 1))
        z += 0.7 * math.exp(-(k / 1.5) ** 2) * sst(20.0, 40.0, s) - 0.9 * crevassed(s, d)
    elif ad < V:
        z += 0.3 * nz2(u, v, 0.25, 4.0) * sst(0.0, 2.0, ad - i)        # the outwash's gravel bars
    else:
        edge = 1 - sst(PL.reach - 22.0, PL.reach - 1.5, math.hypot(u, v))   # down to the rim's level at the edge
        rise = (6.0 + 8.0 * sst(-50.0, 30.0, v)) * (1 - math.exp(-max(0.0, ad - V - 4.0) / 12.0)) * edge
        knolls = (2.5 * (1 - abs(nz2(u, v, 0.05, 1.0))) ** 2 + 0.8 * nz2(u, v, 0.12, 2.0) + 0.3 * nz2(u, v, 0.3, 3.0)) * sst(V + 4.0, V + 10.0, ad) * edge
        z += 2.2 * math.exp(-((ad - V - 2.0) / 2.2) ** 2) * edge + rise + knolls
    if s > S_END - 2.0:
        z -= 0.6 * (1.0 - sst(stream_w(s) - 0.3, stream_w(s) + 0.8, seg_d(u, v, STREAM)))
    for pu, pv, pr in POOLS:
        dp = math.hypot(u - pu, v - pv)
        if dp < pr + 1.5:
            z -= 0.3 * (1 - sst(pr, pr + 1.5, dp))
    return z


def height(u, v):
    return smax(ground(u, v), mountains(u, v)[0] + sphinx(u, v), 5.0)


POOLS = [(*gl_point(s, d * hw(s)), r) for s, d, r in ((60.0, 0.15, 1.8), (70.0, -0.15, 2.2), (98.0, 0.12, 2.4), (118.0, -0.05, 1.8), (82.0, 0.55, 1.5))]
STREAM = [gl_point(s, 3.2 * math.sin((s - S_END) * 0.17) * sst(S_END, S_END + 6.0, s) + 1.0 * nz3(s * 0.08, 0.0, 36.0)) for s in range(int(S_END) - 1, 180, 2)]
PORTAL = gl_point(S_END - 1.5, 0.0)            # the ice cave in the snout the stream runs from


def world_h(x, y):
    return height(*uv(x / S, y / S)) * S


def pick(z, nz, x, y):
    u, v = uv(x / S, y / S)
    g = ground(u, v)
    mz, gully, snowy = mountains(u, v)
    if sphinx(u, v) > 1.0 or mz > g + 0.05:                          # the mountains: dark rock, snow in sheets on shelves, crests and couloirs
        if north_face(u, v) > 0.15:
            return 5 if icefields(u, v) else 16
        if snowy > 0.5 + 0.25 * nz2(u, v, 0.12, 58.0):
            return 5
        e = 1.5
        grad = math.hypot(mountains(u + e, v)[0] - mountains(u - e, v)[0], mountains(u, v + e)[0] - mountains(u, v - e)[0]) / (2 * e)
        return 5 if grad < 0.75 + 0.011 * mz + 0.22 * nz2(u, v, 0.09, 58.0) else 7
    for pu, pv, pr in POOLS:
        if math.hypot(u - pu, v - pv) + 0.3 * nz2(u, v, 0.8, 8.0) < pr:
            return 4
    s, d = gl(u, v)
    V, ad = hw(s), abs(d)
    i = V * tongue(s)
    if ad < i + 0.6 * nz2(u, v, 0.3, 9.0) * tongue(s):
        if s < 50.0 + 3.0 * nz2(u, v, 0.1, 10.0):                       # the firn under the saddle, and its trodden track
            return 6 if seg_d(u, v, TRACK) < 0.9 + 0.2 * nz2(u, v, 0.5, 11.0) else 5
        if math.hypot(u - PORTAL[0], v - PORTAL[1]) < 2.4 and z / S < base(s) + 2.0:
            return 14                                                   # the ice cave
        if crevassed(s, d) > 0.35:
            return 3
        k = min(abs(d - medial(s, j) * i) for j in (0, 1)) - 0.75 * nz2(u, v, 0.15, 12.0)
        if k < 0.9 * sst(20.0, 40.0, s):
            return 2                                                    # the medial moraines' rubble
        if k < 2.6 * sst(20.0, 40.0, s) or ad > i - 1.5 or s > S_END - 10.0:
            return 1                                                    # dirty ice by them, at the margins and on the snout
        return 0
    if s > S_END - 4.0 and seg_d(u, v, STREAM) < stream_w(s) + 0.1:
        return 17                                                       # the meltwater stream
    if ad < V:
        return 9 if s > S_END + 8.0 and nz2(u, v, 0.12, 19.0) > 0.22 else 18   # the outwash's gravel, grass taking hold on it lower down
    if ad < V + 1.5 + 1.5 * nz2(u, v, 0.12, 18.0):
        return 10
    if z / S > 22.0 + 4.0 * nz2(u, v, 0.05, 15.0):                      # high up: snow where gentle, rock where steep
        return 5 if nz > 0.7 + 0.05 * nz2(u, v, 0.2, 16.0) else 7
    for wu, wv, wr in WOODS:
        if math.hypot(u - wu, v - wv) < wr + 2.0 * nz2(u, v, 0.2, 13.0):
            return 15
    if nz < 0.8 + 0.04 * nz2(u, v, 0.3, 17.0):                         # knolls of rock, scree below them
        return 7 if nz2(u, v, 0.15, 14.0) > -0.2 else 8
    return 9


def side(z, x, y):
    """The meltwater stream where it leaves the base, cut flat and matte; soil over rock under the slopes."""
    u, v = uv(x / S, y / S)
    zm = z / S
    s, d = gl(u, v)
    top = world_h(x, y) / S
    if s > S_END and seg_d(u, v, STREAM) < stream_w(s) + 0.4 and zm > top - 0.9:
        return 11
    if zm > top - (1.0 + 0.3 * nz2(u, v, 0.05, 6.0)) and mountains(u, v)[0] < 1.0:
        return 13
    return 12


land = ground_tile(world_h, [M['gIce'], M['gDirty'], M['gMoraine'], M['gCrev'], M['gPool'], M['gSnow'], M['gTrack'], M['gRock'], M['gScree'],
                             M['gGrass'], M['gLatMor'], M['gMeltCut'], M['gRockCut'], M['gSoilCut'], M['gPortal'], M['gForest'],
                             M['gRockDark'], M['gMelt'], M['gOutwash']],
                   pick, rings=340, segs=1000, side=side, side_rows=12)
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


# ------------------------------------------------------------------ the Sphinx Observatory: white blocks on the spire, the steel terrace round them, the silver dome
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


# ------------------------------------------------------------------ the medial moraines' rubble, boulders on the lateral moraines
STONES = bmesh.new()
placed = 0
for _ in range(6000):
    if placed == 500:
        break
    s, j = rng.uniform(26.0, S_END - 8.0), rng.randrange(2)
    d = (medial(s, j) + rng.gauss(0.0, 0.025)) * hw(s) * tongue(s)
    u, v = gl_point(s, d)
    if PL.r(*xy(u, v)) > PL.reach - 1.5 or crevassed(s, d) > 0.2:
        continue
    r = rng.uniform(0.2, 0.55)
    stone(STONES, u, v, height(u, v) - 0.1 * r, r, rng.uniform(0.45, 0.7))
    placed += 1
placed = 0
for _ in range(3000):
    if placed == 200:
        break
    s = rng.uniform(5.0, 175.0)
    u, v = gl_point(s, rng.choice((-1, 1)) * (hw(s) + rng.uniform(0.5, 4.5)) if s < S_END else rng.uniform(-0.9, 0.9) * hw(s))   # by the moraines; strewn over the outwash
    r = rng.uniform(0.3, 1.1)
    if PL.r(*xy(u, v)) > PL.reach - r - 1.0 or mountains(u, v)[0] > ground(u, v):
        continue
    stone(STONES, u, v, height(u, v) - 0.15 * r, r, rng.uniform(0.5, 0.7))
    placed += 1
finish('gStones', STONES, M['gStone'], smooth_sides=False)


# ------------------------------------------------------------------ the woods: spruce and larch, narrow ragged crowns of soft drooping masses, the woods' edges uneven
TREES = {'gSpruce': [], 'gLarch': [], 'gPine': []}


def conifer(u, v, h, key):
    """A spruce or a larch: soft drooping masses up a slim trunk, narrow and ragged, leaning a little; the
    larch lighter, sparser and rounder."""
    z = height(u, v)
    lu, lv = rng.gauss(0.0, 0.04) * h, rng.gauss(0.0, 0.04) * h
    limb('gBark', [P(u, v, z - 0.3), P(u + 0.6 * lu, v + 0.6 * lv, z + 0.6 * h)], 0.22, 0.12, 6)
    n = rng.randint(11, 14) if key == 'gSpruce' else rng.randint(7, 9)
    for k in range(n):
        t = 0.2 + 0.77 * k / (n - 1)
        r = ((0.19 - 0.12 * t) if key == 'gSpruce' else (0.16 - 0.06 * t)) * h * rng.uniform(0.85, 1.15)
        jit = (0.05 if key == 'gSpruce' else 0.09) * h * (1.0 - 0.5 * t)
        TREES[key].append((P(u + lu * t + rng.gauss(0.0, jit), v + lv * t + rng.gauss(0.0, jit), z + t * h), r * S, rng.uniform(0.85, 1.0)))


for wu, wv, wr in WOODS:
    pts = []
    for _ in range(2000):
        if len(pts) == int(wr * 3.2):
            break
        a, dd = rng.uniform(0.0, 2 * math.pi), 1.3 * wr * math.sqrt(rng.random())
        u, v = wu + dd * math.cos(a), wv + dd * math.sin(a)
        if dd > wr * (1.0 + 0.35 * nz2(wu + 5.0 * math.cos(a), wv + 5.0 * math.sin(a), 0.3, 21.0)) and rng.random() > 0.08:
            continue                                                    # the wood's ragged edge, a few trees standing out beyond it
        s, d = gl(u, v)
        if PL.r(*xy(u, v)) < PL.reach - 4.0 and abs(d) > hw(s) + 4.0 and all(math.hypot(u - pu, v - pv) > 2.2 for pu, pv in pts):
            pts.append((u, v))
            conifer(u, v, rng.uniform(7.0, 16.0), 'gLarch' if rng.random() < 0.3 else 'gSpruce')
drifts = 0
for _ in range(4000):                                                   # dwarf pine in drifts over the meadows, open meadow, rock and scree between
    if drifts == 16:
        break
    cu, cv = rng.uniform(-70.0, 70.0), rng.uniform(-70.0, 30.0)
    s, d = gl(cu, cv)
    if (PL.r(*xy(cu, cv)) > PL.reach - 8.0 or abs(d) < hw(s) + 8.0 or mountains(cu, cv)[0] > ground(cu, cv) - 1.0
            or height(cu, cv) > 20.0 or any(math.hypot(cu - wu, cv - wv) < wr + 5.0 for wu, wv, wr in WOODS)):
        continue
    drifts += 1
    ang, ln, wd = rng.uniform(0.0, math.pi), rng.uniform(5.0, 10.0), rng.uniform(1.8, 3.2)
    for _ in range(int(ln * wd * 3.5)):
        a_, b_ = rng.uniform(-1.0, 1.0), rng.uniform(-1.0, 1.0)
        if a_ * a_ + b_ * b_ > 0.8 + 0.3 * nz2(cu + 3.0 * a_, cv + 3.0 * b_, 0.5, 22.0):
            continue
        u, v, r = cu + a_ * ln * math.cos(ang) - b_ * wd * math.sin(ang), cv + a_ * ln * math.sin(ang) + b_ * wd * math.cos(ang), rng.uniform(0.9, 1.6)
        if PL.r(*xy(u, v)) < PL.reach - 2.0:
            TREES['gPine'].append((P(u, v, height(u, v) + 0.15 * r), r * S, 0.5))
for key, blobs in TREES.items():
    blob_cloud(key + 'Crowns', M[key], blobs, subdivisions=2)


# ------------------------------------------------------------------ people: on the Sphinx's terrace, walking the firn's track, and roped parties on the glacier
for u, v in ((-11.2, 48.5), (-13.0, 46.3), (-11.5, 42.2), (-10.5, 37.5), (-9.6, 33.0)):
    spots.append((*xy(u, v), height(u, v)))
for s0, d0, n in ((58.0, -0.05, 4), (100.0, 0.1, 3)):
    team = []
    for k in range(n):
        u, v = gl_point(s0 + 3.2 * k, (d0 + 0.02 * (k % 2)) * hw(s0))
        team.append((u, v, height(u, v)))
        spots.append((*xy(u, v), height(u, v)))
    for (u0, v0, z0), (u1, v1, z1) in zip(team, team[1:]):             # the rope between them
        limb('gRope', [P(u0, v0, z0 + 1.3), P(0.5 * (u0 + u1), 0.5 * (v0 + v1), 0.5 * (z0 + z1) + 0.4), P(u1, v1, z1 + 1.3)], 0.05, 0.05, 4)
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1912)
K.build({'white': M['sphWhite'], 'glass': M['sphGlass'], 'deck': M['sphDeck']})
for key, bm in LIMBS.items():
    finish(key + 'Limbs', bm, M[key], smooth_sides=True)
render('jungfrau')
