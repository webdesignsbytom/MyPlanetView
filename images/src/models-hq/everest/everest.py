# Mount Everest in the high-quality look (hq.py, parts.py), laid out in metres, as a museum model of the
# Khumbu side, the heights much foreshortened: at the back Everest's broad summit pyramid, its West Ridge
# and South-east Ridge as crests, its faces dark rock in buttresses, ribs and bands of cliff, snowfields
# lying on the shelves between the bands, snow in its couloirs and broad snow along its crests, the Yellow
# Band a broken pale band of rock across it, and a plume of wind-blown snow streaming off the summit;
# across the South Col Lhotse and its steep face scored with snow couloirs, and from it Nuptse's long
# serrated ridge of towers on the right; Everest's West Shoulder on the left; their spurs running down into
# the moraine and the glaciers' snow; between them the Western Cwm's snow rising into the peaks' feet, and
# from its lip the Khumbu Icefall pouring down in a curving tongue, ice cliffs and bands of crevasses
# across it, a jumble of seracs of every size and lean, white on top and blue in their faces, the climbers'
# route winding up it on its fixed rope to a ladder laid across a crevasse, with climbers on it; and at the front Everest Base
# Camp on the Khumbu Glacier's moraine, rubble heaped in hummocks and ridges with the ice showing in their
# steep faces, meltwater ponds in the hollows and boulders strewn over it, the expeditions' camps on
# levelled platforms edged with piled stones, clusters of yellow, orange and blue dome tents round each
# camp's mess tent, a stone-walled kitchen under a blue tarp, a stone puja altar with its pole and lines of
# prayer flags, blue, white, green and yellow, and the trail in with a yak train and its herder.
# The ground is one piece with the base (ground_tile): its side cut through the moraine and the glacier's
# ice, banded with dirt; every peak and ridge ends inside the base.
# Run: blender -b --factory-startup -P everest.py -- everest-1024.png 1024 everest.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise

setup(base=False)
PL = Plan(0.03)
S = PL.S
rng = random.Random(1953)                      # the year of the first ascent

EU, EV = 0.0, 22.0                             # Everest's summit
RIDGES = (                                     # the crests (u, v, height), how steeply their sides fall, how tall their towers, Yellow Band
    ([(0.0, 22.0, 40.0), (-6.0, 19.5, 34.0), (-12.0, 16.5, 28.0), (-17.0, 13.0, 25.0), (-23.0, 6.0, 19.0), (-27.0, -3.0, 14.0),
      (-27.0, -11.0, 8.0), (-23.0, -19.0, 0.0)], 1.5, 1.2, True),                                    # the West Ridge, the West Shoulder
    ([(0.0, 22.0, 40.0), (5.0, 20.0, 33.0), (10.0, 18.5, 27.0), (13.0, 18.0, 25.0), (17.0, 17.5, 29.0), (21.0, 17.0, 32.0)], 1.6, 1.0, True),   # the South-east Ridge, the South Col, Lhotse
    ([(0.0, 22.0, 40.0), (2.0, 31.0, 28.0), (4.0, 40.0, 6.0)], 1.3, 1.0, True),                    # the North-east Ridge, behind
    ([(21.0, 17.0, 32.0), (25.0, 11.0, 24.0), (29.0, 4.0, 20.0), (30.0, -2.0, 21.0), (27.0, -8.0, 17.0), (20.0, -14.0, 9.0),
      (14.0, -18.0, 0.0)], 1.6, 5.0, False),                                                         # Lhotse's west ridge, on into Nuptse
    ([(21.0, 17.0, 32.0), (30.0, 20.0, 16.0), (38.0, 22.0, 0.0)], 1.4, 2.0, False),
    ([(30.0, -2.0, 21.0), (39.0, -10.0, 7.0), (42.0, -16.0, 0.0)], 1.5, 3.0, False),               # Nuptse's spurs
    ([(29.0, 4.0, 20.0), (39.0, 4.0, 8.0), (44.0, 3.0, 0.0)], 1.5, 2.5, False),
    ([(27.0, -8.0, 17.0), (31.0, -19.0, 5.0), (30.0, -25.0, 0.0)], 1.5, 3.0, False),
    ([(-23.0, 6.0, 19.0), (-35.0, 4.0, 8.0), (-41.0, 0.0, 0.0)], 1.5, 2.5, False),                  # the West Shoulder's spurs
    ([(-27.0, -11.0, 8.0), (-36.0, -17.0, 0.0)], 1.5, 2.5, False),
    ([(-17.0, 13.0, 25.0), (-29.0, 21.0, 10.0), (-37.0, 25.0, 0.0)], 1.4, 2.5, False))
SEGS = []                                      # each crest's stretches: start, run, rise, length, how far along the crest it starts, ridge
for ri, (pts, *_) in enumerate(RIDGES):
    run = 0.0
    for (u0, v0, h0), (u1, v1, h1) in zip(pts, pts[1:]):
        L = math.hypot(u1 - u0, v1 - v0)
        SEGS.append((u0, v0, h0, u1 - u0, v1 - v0, h1 - h0, L, run, ri))
        run += L
ICEFALL = [(2.0, 3.0), (3.0, -4.0), (0.0, -10.0), (-5.0, -15.0), (-8.0, -21.0), (-7.0, -27.0)]   # the icefall's line, from the cwm down
CAMPS = ((-20.0, -30.0, 5.0, 'evTentY', (-4.5, 3.5), (3.0, -4.0)), (24.0, -33.0, 5.0, 'evTentB', (4.0, 3.5), (-2.0, -5.0)),   # middle, radius, main colour,
         (4.0, -41.0, 4.5, 'evTentO', (-4.5, 3.5), (4.5, 2.0)))                                                                     # its kitchen and its altar
PONDS = ((-9.0, -22.0, 2.2), (12.0, -45.0, 1.8), (-32.0, -22.0, 1.8))
TRAIL = [(-14.0, -45.5), (-10.0, -42.0), (-4.0, -37.0), (-3.0, -32.0), (-6.0, -28.0)]
ROUTE = [(-6.0, -28.0), (-7.5, -22.0), (-5.5, -16.0), (-1.5, -12.0), (1.5, -7.0), (3.0, -2.0), (2.5, 4.0)]
LADDER = (-3.5, -14.0)                         # where the ladder crosses its crevasse, laid along the ice's flow
LDIR = (-0.7071, -0.7071)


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


def rubble(name, base, light, dark, brown):
    """Moraine rubble: stones of a hand's breadth to a stride, grey, darker and browner in patches."""
    mat = material(name, base, 0.9, vary=light, vary_scale=300, bump=1.0, bump_scale=700)
    mix_in(mat, ranged(mat, noise(mat, 0.35, 1.0, 1.0), 0.55, 0.66, 0.5), dark)
    mix_in(mat, ranged(mat, noise(mat, 6.0), 0.52, 0.66, 0.6), brown)
    mix_in(mat, ranged(mat, noise(mat, 2.5), 0.56, 0.68, 0.45), dark)
    return mat


M['evRubble'] = rubble('evRubble', '#8b8781', '#97938c', '#6e6a65', '#8a7b6a')
M['evRubble2'] = rubble('evRubble2', '#7e7a75', '#8a8680', '#64605b', '#7d6f60')
M['evDirtyIce'] = material('evDirtyIce', '#8d9fa6', 0.45, vary='#7b8c93', vary_scale=30, bump=0.3, bump_scale=200, coat=0.1)
M['evPad'] = rubble('evPad', '#a39e95', '#ada89f', '#8c877f', '#9c9081')
M['evTrail'] = material('evTrail', '#b0aaa0', 0.95, vary='#a39d93', vary_scale=60, bump=0.6, bump_scale=900)
M['evPond'] = material('evPond', '#5c9aa3', 0.05, vary='#6aa7ae', vary_scale=10, coat=0.7)
M['evIce'] = material('evIce', '#d6e8f0', 0.45, vary='#c3dce8', vary_scale=12, bump=0.3, bump_scale=150, coat=0.1)
M['evSnow'] = material('evSnow', '#f1f4f6', 0.6, vary='#e6ecef', vary_scale=20, bump=0.2, bump_scale=200)
mix_in(M['evSnow'], ranged(M['evSnow'], noise(M['evSnow'], 4.0), 0.5, 0.7, 0.5), '#dbe4ea')   # the drifts' soft shadows
M['evCrev'] = material('evCrev', '#4f8db5', 0.2, vary='#5d99bf', vary_scale=10, coat=0.5)
M['evRock'] = cavity(material('evRock', '#564c45', 0.85, vary='#5f554d', vary_scale=10, bump=0.7, bump_scale=200), 0.03, 0.5)
mix_in(M['evRock'], ranged(M['evRock'], noise(M['evRock'], 8.0, 2.0), 0.45, 0.7, 0.6), '#463e39')
M['evRock2'] = cavity(material('evRock2', '#8d7b5f', 0.85, vary='#97856a', vary_scale=10, bump=0.7, bump_scale=200), 0.03, 0.5)
M['evIceCut'] = material('evIceCut', '#cfe0e6', 0.3, coat=0.3)
M['evIceBand'] = material('evIceBand', '#b4c9d1', 0.3, coat=0.3)
M['evDirtBand'] = material('evDirtBand', '#7f8180', 0.8)
M['evIceBlue'] = material('evIceBlue', '#b0d5e6', 0.6, vary='#c0deec', vary_scale=20, bump=0.3, bump_scale=120)
M['evStone'] = cavity(material('evStone', '#7d7973', 0.9, vary='#6c6863', vary_scale=40, bump=0.9, bump_scale=500), 0.03, 0.5)
M['evPlume'] = material('evPlume', '#f4f6f8', 0.9)
M['evPlume'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.55
M['evTentY'] = material('evTentY', '#eab92e', 0.5, coat=0.2)
M['evTentO'] = material('evTentO', '#e8822c', 0.5, coat=0.2)
M['evTentB'] = material('evTentB', '#2f6fb0', 0.5, coat=0.2)
M['evDark'] = material('evDark', '#3b3f44', 0.6)
M['evPole'] = material('evPole', '#8b7355', 0.8)
M['evFlagB'] = material('evFlagB', '#2f6fb8', 0.7)
M['evFlagW'] = material('evFlagW', '#f2f2ee', 0.7)
M['evFlagG'] = material('evFlagG', '#3f9a4f', 0.7)
M['evFlagY'] = material('evFlagY', '#f0c531', 0.7)
M['evAlu'] = material('evAlu', '#c8ccd2', 0.3, metallic=0.6)
M['evRope'] = material('evRope', '#3a6fb5', 0.6)
M['evYak'] = material('evYak', '#3e342d', 0.95, vary='#4a3f36', vary_scale=40, bump=0.8, bump_scale=900)
M['evYakBrown'] = material('evYakBrown', '#5c4838', 0.95, vary='#665142', vary_scale=40, bump=0.8, bump_scale=900)
M['evYakWhite'] = material('evYakWhite', '#dcd6ca', 0.9)
M['evHorn'] = material('evHorn', '#d6cdb8', 0.6)
M['evSaddle'] = material('evSaddle', '#7a5a3c', 0.8)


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


def seg_st(u, v, pts):
    """(how far along a polyline its nearest point is, how far off it): for the icefall's tongue."""
    best, run = (1e9, 0.0), 0.0
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        du, dv = u1 - u0, v1 - v0
        L = math.hypot(du, dv)
        t = max(0.0, min(1.0, ((u - u0) * du + (v - v0) * dv) / (L * L)))
        d = math.hypot(u - u0 - t * du, v - v0 - t * dv)
        if d < best[0]:
            best = (d, run + t * L)
        run += L
    return best[1], best[0]


# ------------------------------------------------------------------ the mountains: crests with faces of buttresses, ribs, couloirs and bands of cliff
def nz3(a, b, seed):
    return mnoise.noise(Vector((a, b, seed)))


def face(u, v, sg, t, d):
    """A crest's height at a point beside it: the crest, broken into towers and notches, rounded on top under
    its snow; the face falling from it in buttresses and ribs running down the fall line, cut by couloirs,
    stepped by bands of cliff with shelves between; and on Everest the Yellow Band standing out of it.
    Returns (height, how deep in a couloir, how much in the Yellow Band)."""
    u0, v0, h0, du, dv, dh, L, a0, ri = sg
    _, slope, towers, yb = RIDGES[ri]
    a = a0 + t * L
    crest = h0 + dh * t
    crest += towers * ((1 - abs(nz3(a * 0.22, ri, 50.0))) ** 2 - 0.45) * sst(2.0, 8.0, crest) * sst(3.0, 9.0, a)   # none on the summits
    w = 1.0 + 1.6 * sst(-0.3, 0.5, nz3(a * 0.15, ri, 51.0))            # the snow crest's width
    p = d if d > w else d * d / (2 * w) + w / 2
    rib = 0.22 * nz3(a * 0.18, d * 0.05, 52.0 + ri) + 0.1 * nz3(a * 0.55, d * 0.12, 53.0 + ri)
    gully = max(0.0, 1 - 4 * abs(nz3(a * 0.3, d * 0.03, 54.0 + ri))) ** 2 * sst(1.5, 6.0, d)
    z = crest - slope * p * (1 - rib) - 2.5 * gully
    if z <= 0.0:
        return z, 0.0, 0.0
    f = (z + 5.0 * nz2(u, v, 0.03, 55.0)) / 8.0
    f -= math.floor(f)
    z += 3.5 * (sst(0.5, 0.8, f) - f) * sst(3.0, 6.0, z) * sst(-0.1, 0.25, nz2(u, v, 0.04, 56.0))
    band = 0.0
    if yb:
        zw = z + 1.5 * nz2(u, v, 0.08, 57.0)
        band = (sst(25.5, 27.5, zw) - sst(30.5, 32.5, zw)) * sst(-0.35, -0.1, nz2(u, v, 0.1, 58.0))
        z += band
    return z + 0.2 * nz2(u, v, 0.35, 59.0) * sst(2.0, 5.0, z), gully, band


def mountains(u, v):
    """The mountains' height at a point, how deep it lies in a couloir and how much in the Yellow Band: the
    highest of the faces of the crests near it, so that two faces meet in a valley."""
    near = []
    for sg in SEGS:
        u0, v0, h0, du, dv, dh, L = sg[:7]
        t = max(0.0, min(1.0, ((u - u0) * du + (v - v0) * dv) / (L * L)))
        d = math.hypot(u - u0 - t * du, v - v0 - t * dv)
        zb = h0 + dh * t - RIDGES[sg[8]][1] * d
        if zb > -6.0:
            near.append((zb, sg, t, d))
    if not near:
        return 0.0, 0.0, 0.0
    top = max(n[0] for n in near)
    return max((face(u, v, sg, t, d) for zb, sg, t, d in near if zb > top - 5.0), key=lambda f: f[0])


# ------------------------------------------------------------------ the ground under them: the moraine at the front, the icefall's tongue, the Western Cwm
MOUNDS = []
while len(MOUNDS) < 34:                                                 # the moraine's heaps, each with one steep face where the ice shows
    mu, mv = rng.uniform(-46.0, 46.0), rng.uniform(-48.0, -20.0)
    if (math.hypot(mu, mv) < 46.0 and all(math.hypot(mu - c[0], mv - c[1]) > c[2] + 4.0 for c in CAMPS) and seg_d(mu, mv, TRAIL) > 4.0
            and all(math.hypot(mu - pu, mv - pv) > pr + 3.0 for pu, pv, pr in PONDS) and seg_d(mu, mv, ICEFALL) > 9.0):
        MOUNDS.append((mu, mv, rng.uniform(1.0, 2.4), rng.uniform(3.0, 5.5), rng.uniform(0.0, 2 * math.pi)))


def moraine(u, v):
    """The moraine: rubble over the ice in low ridges, and its heaps."""
    z = 1.8 + 0.5 * nz2(u, v, 0.08, 1.0) + 0.25 * nz2(u, v, 0.3, 2.0) + 1.4 * (1 - abs(nz2(u, v, 0.06, 3.0))) ** 4
    for mu, mv, h, w, a in MOUNDS:
        du, dv = u - mu, v - mv
        if abs(du) < 2 * w and abs(dv) < 2 * w:
            r = math.hypot(du, dv) * (1 + 0.1 * nz2(u, v, 0.2, mu))
            steep = du * math.cos(a) + dv * math.sin(a) > 0.0
            z += h * (math.exp(-(r / (0.5 * w)) ** 4) if steep else math.exp(-(r / w) ** 2))
    return z


def tongue(u, v):
    """(how far down the icefall, how far into it from its edge) for a point; the edge is broken."""
    s, d = seg_st(u, v, ICEFALL)
    return s, 6.0 + 3.0 * sst(0.0, 12.0, s) - 3.0 * sst(18.0, 30.0, s) + 2.0 * nz2(u, v, 0.15, 35.0) - d


def crevasse(u, v):
    """How deep a crevasse cuts the icefall (0 to 1): bands across it, broken, and the one the ladder crosses."""
    s, e = tongue(u, v)
    band = sst(0.88, 0.97, math.sin(s * 1.25 + 1.2 * nz2(u, v, 0.08, 5.0))) * sst(-0.25, 0.1, nz2(u, v, 0.12, 6.0))
    big = 1 - sst(0.8, 1.5, abs(LDIR[0] * (u - LADDER[0]) + LDIR[1] * (v - LADDER[1]) + 0.4 * nz2(u, v, 0.3, 9.0)))
    return max(band, big) * sst(0.0, 1.5, e) * sst(1.0, 4.0, s)


def lift(u, v):
    """The corridor of the icefall and the cwm rising from the moraine to the foot of the peaks."""
    return (8.0 * sst(-28.0, -4.0, v) + 4.0 * sst(-4.0, 14.0, v)) * (1 - sst(9.0, 18.0, seg_d(u, v, ICEFALL + [(2.0, 30.0)]))) * (1 - sst(30.0, 44.0, v))



def ground(u, v):
    z = moraine(u, v) * (1 - sst(-20.0, -10.0, v)) + 1.8 * sst(-20.0, -10.0, v) + lift(u, v)
    z += 5.0 * sst(-6.0, 24.0, v) * (1 - sst(PL.reach - 14.0, PL.reach - 3.0, math.hypot(u, v)))   # the glaciers' snow rising to the peaks behind
    s, e = tongue(u, v)
    if e > 0.0:                                                         # the icefall: ice cliffs across it in steps, crowned, cut by crevasses
        tier = (s + 1.5 * nz2(u, v, 0.1, 16.0)) / 4.5
        f = tier - math.floor(tier)
        k = sst(0.0, 2.0, e) * sst(0.0, 3.0, s) * (1 - sst(24.0, 29.0, s))
        z += k * (3.0 * (sst(0.62, 0.86, f) - f) + 1.5 * sst(0.0, 6.0, e)) - 1.6 * crevasse(u, v)
    for cu, cv, cr, *_ in CAMPS:                                        # the camps' levelled platforms
        dc = math.hypot(u - cu, v - cv)
        if dc < cr + 4.0:
            z += (2.4 - z) * (1 - sst(cr, cr + 4.0, dc))
    for pu, pv, pr in PONDS:                                            # the meltwater ponds, in their hollows
        dp = math.hypot(u - pu, v - pv) + 0.5 * nz2(u, v, 0.3, 8.0)
        if dp < pr + 3.0:
            z = 1.4 if dp < pr else max(1.5, 1.4 + (z - 1.4) * sst(pr, pr + 3.0, dp))
    return z


def smax(a, b, k):
    """The higher of a and b, the corner between them filled: the snow and the glaciers lying up against the mountains' feet."""
    h = max(k - abs(a - b), 0.0) / k
    return max(a, b) + h * h * k / 4


def height(u, v):
    return smax(ground(u, v), mountains(u, v)[0], 5.0)


def world_h(x, y):
    return height(*uv(x / S, y / S)) * S


def pick(z, nz, x, y):
    u, v = uv(x / S, y / S)
    g = ground(u, v)
    mz, gully, band = mountains(u, v)
    if mz > g + 0.05:                                                   # the mountains: dark rock; snow lying on shelves, crests and gentle slopes, and in the couloirs
        if nz > 0.64 + 0.06 * nz2(u, v, 0.07, 43.0) + 0.03 * nz2(u, v, 0.6, 44.0) or gully > 0.35:
            return 7
        return 13 if band > 0.5 else 9
    for pu, pv, pr in PONDS:
        if math.hypot(u - pu, v - pv) + 0.5 * nz2(u, v, 0.3, 8.0) < pr:
            return 5
    s, e = tongue(u, v)
    if e > 0.3 * nz2(u, v, 0.4, 22.0) and v > -30.0 and s > 4.0 + 2.0 * nz2(u, v, 0.2, 24.0):
        return 8 if crevasse(u, v) > 0.3 else 14 if nz < 0.55 else 6
    if v > -6.0 + 5.0 * nz2(u, v, 0.08, 23.0):
        return 7                                                        # the cwm's snow, and the glacier's snow round the mountains' feet
    if seg_d(u, v, TRAIL) < 1.0 + 0.3 * nz2(u, v, 0.5, 13.0):
        return 4
    for cu, cv, cr, *_ in CAMPS:
        if math.hypot(u - cu, v - cv) < cr + 1.0 * nz2(u, v, 0.3, 14.0):
            return 3
    if nz < 0.55:
        return 2                                                        # the glacier's ice, bared in the heaps' steep faces
    return 0 if nz2(u, v, 0.08, 15.0) > -0.1 else 1


def side(z, x, y):
    """The moraine or the snow over the glacier's ice, the ice banded with dirt."""
    u, v = uv(x / S, y / S)
    zm = z / S + 0.8 * nz2(u, v, 0.05, 6.0)
    if z > world_h(x, y) - 1.0 * S:
        return 0 if v < -10.0 else 7
    return 12 if zm % 3.2 < 0.25 else 10 if int(zm // 3.2) % 2 else 11


land = ground_tile(world_h, [M['evRubble'], M['evRubble2'], M['evDirtyIce'], M['evPad'], M['evTrail'], M['evPond'], M['evIce'], M['evSnow'],
                             M['evCrev'], M['evRock'], M['evIceCut'], M['evIceBand'], M['evDirtBand'], M['evRock2'], M['evIceBlue']],
                   pick, rings=360, segs=1100, side=side, side_rows=60)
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


class Frame:
    """A body's own frame: (back from its front, across to its left, up) in metres times k, to points in
    the model, its front at (u, v) on the plan, facing the plan angle `heading`, standing at z0."""

    def __init__(self, u, v, heading, z0, k=1.0):
        self.u, self.v, self.z0, self.k, self.heading = u, v, z0, k, heading
        self.fu, self.fv = math.cos(heading), math.sin(heading)

    def uv(self, s, a):
        k = self.k
        return self.u - self.fu * s * k - self.fv * a * k, self.v - self.fv * s * k + self.fu * a * k

    def p(self, s, a, z):
        return P(*self.uv(s, a), self.z0 + z * self.k)

    def loft(self, bm, secs, n=16, belly=0.9):
        """A body lofted round its spine: sections (along, half-width, half-height, height of the middle)."""
        rings = []
        for s, hw, hh, zc in secs:
            ring = []
            for j in range(n):
                c, sn = math.cos(2 * math.pi * j / n), math.sin(2 * math.pi * j / n)
                ring.append(bm.verts.new(self.p(s, hw * c, zc + hh * sn * (belly if sn < 0 else 1.0))))
            rings.append(ring)
        for a_, b_ in zip(rings, rings[1:]):
            for j in range(n):
                bm.faces.new((a_[j], a_[(j + 1) % n], b_[(j + 1) % n], b_[j]))
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])

    def limb(self, key, pts, r0, r1, sides=8):
        limb(key, [self.p(*q) for q in pts], r0 * self.k, r1 * self.k, sides)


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


def along(pts, step):
    """Points every `step` metres or so along a polyline."""
    out = []
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        n = max(1, round(math.hypot(u1 - u0, v1 - v0) / step))
        out += [(u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * i / n) for i in range(n)]
    return out + [pts[-1]]


# ------------------------------------------------------------------ the plume of snow blown off the summit
ZS = height(EU, EV)                                                     # the summit as drawn, under its snow
blob_cloud('evPlume', M['evPlume'], [(P(EU + 0.6 * k, EV + 0.15 * k, ZS - 0.3 - 0.05 * k), (0.45 + 0.8 * math.sin(math.pi * (k + 1) / 21)) * S, 0.5) for k in range(19)],
           subdivisions=3)   # thin at the summit, billowing, thinning away


# ------------------------------------------------------------------ the icefall's seracs: blocks of ice of every size and lean, white on top, blue in their faces
SERAC = bmesh.new()


def serac(u, v, w, d, h, a, tilt):
    """A serac: a block of ice w x d across and about h high, its corners and top broken, turned by a on
    the plan and leaning by `tilt`, sunk into the slope."""
    z = height(u, v)
    pts = []
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        pts.append((x * w / 2 * rng.uniform(0.8, 1.1), y * d / 2 * rng.uniform(0.8, 1.1), -2.0))
    for k in range(7):                                                  # its broken upper part: faces at odd angles, a top in points
        a_ = 2 * math.pi * k / 7 + rng.uniform(-0.3, 0.3)
        f_ = rng.uniform(0.35, 1.0)
        pts.append((math.cos(a_) * w / 2 * f_, math.sin(a_) * d / 2 * f_, h * rng.uniform(0.45, 1.0) * (1.25 - 0.4 * f_)))
    ca, sa, ct, st = math.cos(a), math.sin(a), math.cos(tilt), math.sin(tilt)
    vs = []
    for x, y, zz in pts:
        y2, z2 = y * ct - zz * st, y * st + zz * ct
        vs.append(SERAC.verts.new(P(u + x * ca - y2 * sa, v + x * sa + y2 * ca, z + z2)))
    res = bmesh.ops.convex_hull(SERAC, input=vs)
    bmesh.ops.delete(SERAC, geom=list({g for g in res['geom_interior'] + res['geom_unused'] if isinstance(g, bmesh.types.BMVert)}), context='VERTS')


blocks = []
for _ in range(6000):
    if len(blocks) == 100:
        break
    u, v = rng.uniform(-18.0, 12.0), rng.uniform(-32.0, 6.0)
    s, e = tongue(u, v)
    size = rng.random()
    w = (rng.uniform(2.0, 3.5) if size < 0.45 else rng.uniform(3.5, 5.5) if size < 0.8 else rng.uniform(5.5, 8.0)) * (0.6 + 0.4 * sst(2.0, 9.0, s) * (1 - sst(17.0, 28.0, s)))
    if e < 0.4 * w or s < 2.0 or seg_d(u, v, ROUTE) < 1.4 + 0.4 * w or math.hypot(u - LADDER[0], v - LADDER[1]) < 4.0 or crevasse(u, v) > 0.2:
        continue
    if any(math.hypot(u - bu, v - bv) < 0.45 * (w + bw) for bu, bv, bw in blocks):
        continue
    blocks.append((u, v, w))
    serac(u, v, w, w * rng.uniform(0.6, 0.95), w * rng.uniform(0.6, 1.2), rng.uniform(0.0, math.pi), rng.uniform(-0.6, 0.6))
bmesh.ops.recalc_face_normals(SERAC, faces=SERAC.faces)
for f in SERAC.faces:
    f.material_index = 0 if f.normal.z > 0.4 else 1
multi('evSeracs', SERAC, [M['evSnow'], M['evIceBlue']], smooth=False)

# the route: its fixed rope on stakes, and the ladder across the crevasse, roped either side
stakes = along(ROUTE, 2.5)
limb('evRope', [P(u, v, height(u, v) + 1.0) for u, v in stakes], 0.06, 0.06, 5)
for u, v in stakes:
    limb('evAlu', [P(u, v, height(u, v) - 0.3), P(u, v, height(u, v) + 1.05)], 0.05, 0.05, 5)
LU, LV = LADDER


def lad(t, a):
    """A point on the ladder's plan: t metres along it from its middle, a across."""
    return LU + LDIR[0] * t - LDIR[1] * a, LV + LDIR[1] * t + LDIR[0] * a


z0, z1 = height(*lad(-2.2, 0.0)), height(*lad(2.2, 0.0))
for a in (-0.25, 0.25):                                                 # its rails, resting on the lips
    limb('evAlu', [P(*lad(-2.2, a), z0 + 0.08), P(*lad(2.2, a), z1 + 0.08)], 0.05, 0.05, 6)
    limb('evRope', [P(*lad(-2.2, 2.2 * a), z0 + 1.0), P(*lad(0.0, 2.2 * a), 0.5 * (z0 + z1) + 0.6), P(*lad(2.2, 2.2 * a), z1 + 1.0)], 0.05, 0.05, 5)
for k in range(15):                                                     # its rungs
    t = -2.2 + 4.4 * (k + 0.5) / 15
    zr = z0 + (t + 2.2) / 4.4 * (z1 - z0) + 0.08
    limb('evAlu', [P(*lad(t, -0.25), zr), P(*lad(t, 0.25), zr)], 0.03, 0.03, 4)
LADDER_Z = 0.5 * (z0 + z1) + 0.12


# ------------------------------------------------------------------ the camps: platforms edged with stones, dome tents, mess tents, kitchens, altars and prayer flags
STONES = bmesh.new()
TENTS = {'evTentY': [], 'evTentO': [], 'evTentB': []}
FLAGS = {k: bmesh.new() for k in ('evFlagB', 'evFlagW', 'evFlagG', 'evFlagY')}
spots = []


def flag_line(top, end, sag):
    """A line of prayer flags strung from `top` to `end` (points in metres: u, v, z), sagging between."""
    n = max(4, int(math.dist(top[:2], end[:2]) / 0.75))
    pts = [Vector((top[0] + (end[0] - top[0]) * i / n, top[1] + (end[1] - top[1]) * i / n,
                   top[2] + (end[2] - top[2]) * i / n - sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    limb('evPole', [P(*p) for p in pts], 0.025, 0.025, 4)
    for i, (p, q) in enumerate(zip(pts[1:-2], pts[2:-1])):
        r = p + (q - p) * 0.8
        bm = FLAGS[('evFlagB', 'evFlagW', 'evFlagG', 'evFlagY')[i % 4]]
        vs = [bm.verts.new(P(*c)) for c in (p, r, r - Vector((0, 0, 0.55)), p - Vector((0, 0, 0.55)))]
        bm.faces.new(vs)


for ci, (cu, cv, cr, main, (kdu, kdv), (adu, adv)) in enumerate(CAMPS):
    zc = height(cu, cv)
    x, y = xy(cu, cv)
    xs, ys = (1.5, 2.6) if ci % 2 else (2.6, 1.5)                      # the mess tent, its ridge along its length
    K.box('mess' + main, x - xs, y - ys, x + xs, y + ys, zc - 0.3, zc + 1.8)
    if ci % 2:
        K.prism_y('mess' + main, y - ys, y + ys, [(x - xs - 0.1, zc + 1.75), (x + xs + 0.1, zc + 1.75), (x, zc + 2.7)])
        K.opening('evDark', x - xs, y, zc, 0.9, 1.6, -1.0, 0.0, 'rect', 0.1)
    else:
        K.prism_x('mess' + main, x - xs, x + xs, [(y - ys - 0.1, zc + 1.75), (y + ys + 0.1, zc + 1.75), (y, zc + 2.7)])
        K.opening('evDark', x, y - ys, zc, 0.9, 1.6, 0.0, -1.0, 'rect', 0.1)
    ku, kv = cu + kdu, cv + kdv                                          # the kitchen: stone walls on three sides under a blue tarp
    for (u0, v0), (u1, v1) in (((ku - 2.0, kv - 1.7), (ku - 2.0, kv + 1.7)), ((ku - 2.0, kv + 1.7), (ku + 2.0, kv + 1.7)), ((ku + 2.0, kv + 1.7), (ku + 2.0, kv - 1.7))):
        for u, v in along([(u0, v0), (u1, v1)], 0.6):
            for row in range(3):
                stone(STONES, u + rng.uniform(-0.1, 0.1), v + rng.uniform(-0.1, 0.1), height(u, v) + 0.2 + 0.42 * row, rng.uniform(0.28, 0.36), 0.7)
    K.turned_box('tarpB', *xy(ku, kv), 4.6, 3.9, height(ku, kv) + 1.55, height(ku, kv) + 1.62, -math.pi / 4)
    au, av = cu + adu, cv + adv                                          # the puja altar, its pole and its flags
    az = height(au, av)
    K.turned_box('altar', *xy(au, av), 1.5, 1.5, az - 0.3, az + 1.0, 0.3)
    K.turned_box('altar', *xy(au, av), 1.0, 1.0, az + 1.0, az + 1.6, 0.3)
    limb('evPole', [P(au, av, az + 1.5), P(au, av, az + 6.2)], 0.07, 0.05, 6)
    for k in range(4):
        a = 2 * math.pi * k / 4 + ci + 0.4
        eu, ev = au + 7.0 * math.cos(a), av + 7.0 * math.sin(a)
        if PL.r(*xy(eu, ev)) > PL.reach - 3.0:
            eu, ev = au + 4.0 * math.cos(a), av + 4.0 * math.sin(a)
        if PL.r(*xy(eu, ev)) > PL.reach - 3.0:
            continue
        flag_line((au, av, az + 5.9), (eu, ev, height(eu, ev) + 0.4), 0.7)
        stone(STONES, eu, ev, height(eu, ev) + 0.1, 0.4, 0.8)
    tents = [(cu, cv, 3.2), (ku, kv, 3.0), (au, av, 1.8)]
    for _ in range(200):                                                 # the dome tents round the camp
        if len(tents) == 10:
            break
        a, d = rng.uniform(0.0, 2 * math.pi), rng.uniform(2.8, cr - 0.3)
        tu, tv = cu + d * math.cos(a), cv + d * math.sin(a)
        if all(math.hypot(tu - pu, tv - pv) > pr + 1.5 for pu, pv, pr in tents) and seg_d(tu, tv, TRAIL) > 2.5:
            tents.append((tu, tv, 1.3))
            col = main if rng.random() < 0.65 else rng.choice(tuple(TENTS))
            tz, ta = height(tu, tv), rng.uniform(0.0, 2 * math.pi)
            TENTS[col].append((P(tu, tv, tz), 1.35 * S, 0.85))
            TENTS[col].append((P(tu + 1.15 * math.cos(ta), tv + 1.15 * math.sin(ta), tz), 0.65 * S, 0.8))   # its porch
    for a in [i * 0.15 for i in range(-21, -2)]:                         # the platform's edge of piled stones on its downhill side
        eu, ev = cu + (cr + 0.8) * math.cos(a), cv + (cr + 0.8) * math.sin(a)
        if seg_d(eu, ev, TRAIL) > 2.0 and PL.r(*xy(eu, ev)) < PL.reach - 1.5:
            stone(STONES, eu, ev, height(eu, ev) + 0.1, rng.uniform(0.32, 0.5), 0.7)
    spots += [(*xy(cu + 2.6 * math.cos(ci + 1.0), cv - 2.6), height(cu + 2.6 * math.cos(ci + 1.0), cv - 2.6)), (*xy(au + 1.3, av - 1.0), az)]
for key, blobs in TENTS.items():
    blob_cloud(key + 'Domes', M[key], blobs, subdivisions=3)
for key, bm in FLAGS.items():
    finish(key + 'Flags', bm, M[key], smooth_sides=False)

placed = 0
for _ in range(4000):                                                   # boulders strewn over the moraine
    if placed == 220:
        break
    u, v = rng.uniform(-49.0, 49.0), rng.uniform(-49.0, -12.0)
    r = rng.uniform(0.2, 0.7) if rng.random() < 0.85 else rng.uniform(0.9, 1.8)
    if PL.r(*xy(u, v)) > PL.reach - r - 1.0 or tongue(u, v)[1] > -1.0 or seg_d(u, v, TRAIL) < 1.8 + r or mountains(u, v)[0] > ground(u, v):
        continue
    if any(math.hypot(u - cu, v - cv) < cr + 1.5 + r for cu, cv, cr, *_ in CAMPS) or any(math.hypot(u - pu, v - pv) < pr + 1.0 + r for pu, pv, pr in PONDS):
        continue
    stone(STONES, u, v, height(u, v) - 0.2 * r, r, rng.uniform(0.45, 0.7))
    placed += 1
finish('evStones', STONES, M['evStone'], smooth_sides=False)


# ------------------------------------------------------------------ the yak train on the trail, and a yak resting by a camp
AS = 1.5                                                                # drawn larger than life, as the people are, so they read beside them
YAK = ((0.45, 0.24, 0.3, 1.08), (0.7, 0.34, 0.45, 1.12), (1.2, 0.37, 0.4, 1.04), (1.8, 0.33, 0.36, 1.0), (2.1, 0.22, 0.26, 1.0), (2.25, 0.07, 0.09, 1.0))
HEAD = ((-0.15, 0.08, 0.1, 0.82), (-0.05, 0.14, 0.15, 0.88), (0.15, 0.17, 0.2, 0.97), (0.45, 0.2, 0.25, 1.05))
YAK_BM = {}


def yak(u, v, hd, coat, load):
    F = Frame(u, v, hd, height(u, v), AS)
    F.loft(YAK_BM.setdefault(coat, bmesh.new()), YAK, 14, 1.3)          # its body, the long hair hanging in a skirt
    F.loft(YAK_BM.setdefault('evYakWhite' if coat == 'evYakBrown' else coat, bmesh.new()), HEAD, 12, 0.9)
    for s in (0.65, 1.8):
        for a in (-0.17, 0.17):
            F.limb('evYak', [(s, a, 0.62), (s, a, 0.0)], 0.08, 0.07, 6)
    for a in (-1, 1):
        F.limb('evHorn', [(0.2, 0.13 * a, 1.13), (0.24, 0.33 * a, 1.2), (0.12, 0.4 * a, 1.38)], 0.06, 0.025, 6)
    F.limb(coat, [(2.2, 0.0, 1.0), (2.33, 0.0, 0.55)], 0.06, 0.1, 6)    # its tail
    if load:                                                            # a wooden saddle, a duffel slung either side
        F.limb('evSaddle', [(0.95, 0.0, 1.5), (1.55, 0.0, 1.5)], 0.12, 0.12, 6)
        F.limb('evFlagB', [(0.9, -0.48, 1.25), (1.6, -0.48, 1.25)], 0.22, 0.22, 10)
        F.limb('evFlagY', [(0.9, 0.48, 1.25), (1.6, 0.48, 1.25)], 0.22, 0.22, 10)


for (u, v), coat in zip(((-6.2, -38.4), (-9.0, -40.8), (-11.8, -43.0)), ('evYak', 'evYakBrown', 'evYak')):
    yak(u, v, math.atan2(5.0, 6.0), coat, True)                         # coming up the trail
yak(-12.0, -34.0, 2.6, 'evYakBrown', False)
for key, bm in YAK_BM.items():
    finish(key + 'Yaks', bm, M[key], smooth_all=True)


# ------------------------------------------------------------------ people: in the camps, the herder, climbers on the route and on the ladder, and in the cwm
spots.append((*xy(-3.7, -35.5), height(-3.7, -35.5)))
for u, v in ((-6.75, -25.0), (-6.5, -19.0), (0.0, -9.5), (2.25, -4.5), (2.75, 1.0), (2.5, 4.0)):
    spots.append((*xy(u, v), height(u, v)))
spots.append((*xy(LU, LV), LADDER_Z))
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1953)
K.build({'messevTentY': M['evTentY'], 'messevTentB': M['evTentB'], 'messevTentO': M['evTentO'], 'evDark': M['evDark'], 'tarpB': M['evTentB'],
         'altar': M['evStone']})
for key, bm in LIMBS.items():
    finish(key + 'Limbs', bm, M[key], smooth_sides=True)
render('everest')
