# Managaha in the high-quality look (hq.py, parts.py), laid out in metres, the island drawn far smaller than it
# is: the little island in Saipan's lagoon, its ring of white beach, the wet sand at the water's edge and the
# turquoise lagoon all round, pale over the sand near the shore and deepening to blue at the rim, with darker
# patches of sea grass and coral. On the island, the Japanese defences of the Second World War, rusting where
# they stand: a naval gun behind its sloping shield and a coastal gun on its pedestal, each on its round
# concrete emplacement and looking out to sea, and a concrete pillbox with its firing slits, half buried in the
# sand. Coconut palms, ironwood trees and beach shrubs; sandy paths through the grass under the trees; the
# wooden pier where the ferry from Saipan lies alongside; motorboats at anchor; beach umbrellas and loungers;
# visitors on the sand and in the water.
# The ground is one piece with the base (ground_tile): the lagoon runs out over the edge.
# Run: blender -b --factory-startup -P managaha.py -- managaha-1024.png 1024 managaha.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.035)
S = PL.S
rng = random.Random(6799)

A, B = 33.0, 25.5                 # the island's half-length and half-width, to the water's edge
BEACH = 7.0                       # the beach's width
DECK = 1.15                       # the pier's deck over the water

M['mgSandDry'] = material('mgSandDry', '#f1ead8', 0.9, vary='#e6dcc4', vary_scale=14, bump=0.3, bump_scale=400)
M['mgSandWet'] = material('mgSandWet', '#d3c7aa', 0.6, vary='#c8bc9f', vary_scale=10, bump=0.2, bump_scale=400)
M['mgPath'] = material('mgPath', '#cfc39f', 0.92, vary='#c3b692', vary_scale=20, bump=0.3, bump_scale=400)
M['mgGrass'] = material('mgGrass', '#9fb062', 0.95, vary='#8ea257', vary_scale=12, bump=0.4, bump_scale=500)
M['mgLitter'] = material('mgLitter', '#b3ac7a', 0.95, vary='#a39b6b', vary_scale=16, bump=0.4, bump_scale=500)
M['mgSide1'] = material('mgSide1', '#cbbf9f', 0.95, vary='#bfb393', vary_scale=20, bump=0.4, bump_scale=300)
M['mgSide2'] = material('mgSide2', '#b3a684', 0.95, vary='#a89b79', vary_scale=20, bump=0.4, bump_scale=300)
M['mgWaterCut'] = material('mgWaterCut', '#13739b', 0.3, vary='#1a7fa6', vary_scale=8, coat=0.2)
M['mgConcrete'] = cavity(material('mgConcrete', '#a29e94', 0.9, vary='#8b877d', vary_scale=9, bump=0.5, bump_scale=160), 0.04, 0.45)
M['mgRust'] = material('mgRust', '#7a5236', 0.75, vary='#5e4230', vary_scale=18, bump=0.6, bump_scale=220, metallic=0.3)
M['mgRustDark'] = material('mgRustDark', '#4c3a2e', 0.7, vary='#5e4634', vary_scale=22, bump=0.5, bump_scale=220, metallic=0.4)
M['mgShade'] = material('mgShade', '#1f1c19', 0.9)
M['mgWood'] = material('mgWood', '#8a7058', 0.85, vary='#7a624c', vary_scale=30, bump=0.3, bump_scale=200)
M['mgPile'] = material('mgPile', '#5e5043', 0.85, vary='#52463b', vary_scale=20)
M['mgHull'] = material('mgHull', '#eef0ee', 0.35, vary='#e4e6e4', vary_scale=10)
M['mgHullBlue'] = material('mgHullBlue', '#2c5f8f', 0.4)
M['mgDeck'] = material('mgDeck', '#b9b2a4', 0.7)
M['mgGlass'] = material('mgGlass', '#2a3a44', 0.15, coat=0.6)
M['mgPalmTrunk'] = material('mgPalmTrunk', '#8c7b66', 0.85, vary='#7a6a57', vary_scale=60, bump=0.6, bump_scale=200)
M['mgFrond'] = material('mgFrond', '#4f8d3c', 0.75, vary='#5e9a44', vary_scale=20, bump=0.3, bump_scale=200)
M['mgNut'] = material('mgNut', '#6d6a2e', 0.7)
M['mgIronwood'] = material('mgIronwood', '#5b7250', 0.9, vary='#4d6345', vary_scale=40, bump=0.8, bump_scale=400)
M['mgBark'] = material('mgBark', '#5d4c3f', 0.9, vary='#4f4036', vary_scale=40, bump=0.5, bump_scale=200)
M['mgShrub'] = material('mgShrub', '#5f9440', 0.8, vary='#6ea24a', vary_scale=30, bump=0.5, bump_scale=300)
M['mgCanvas'] = material('mgCanvas', '#f4f1e8', 0.8)
M['mgBlue'] = material('mgBlue', '#2f73b3', 0.7)
M['mgYellow'] = material('mgYellow', '#e6bf3c', 0.7)
M['mgTeal'] = material('mgTeal', '#2f9c94', 0.7)


def lagoon(name):
    """The lagoon: glossy, rippled water whose colour follows the mesh's 'depth' (0 at the shore, 1 out
    at the rim), pale over the sand and deepening to blue, with darker patches of grass and coral."""
    mat = material(name, '#45c4cb', 0.2, bump=0.06, bump_scale=60, coat=0.2)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    att = n.new('ShaderNodeAttribute')
    att.attribute_name = 'depth'
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    stops = ((0.0, '#b5ece0'), (0.05, '#74d6cf'), (0.22, '#33bccb'), (0.5, '#1596bd'), (1.0, '#0c6f9f'))
    els[0].position, els[0].color = stops[0][0], lin(stops[0][1])
    els[1].position, els[1].color = stops[-1][0], lin(stops[-1][1])
    for pos, col in stops[1:-1]:
        els.new(pos).color = lin(col)
    l.new(att.outputs['Fac'], ramp.inputs['Fac'])
    coord = n.new('ShaderNodeTexCoord')
    noise = n.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 9.0
    noise.inputs['Detail'].default_value = 4.0
    l.new(coord.outputs['Object'], noise.inputs['Vector'])
    patch = n.new('ShaderNodeValToRGB')
    patch.color_ramp.elements[0].position, patch.color_ramp.elements[0].color = 0.55, (0, 0, 0, 1)
    patch.color_ramp.elements[1].position, patch.color_ramp.elements[1].color = 0.66, (0.45, 0.45, 0.45, 1)
    l.new(noise.outputs['Fac'], patch.inputs['Fac'])
    band = n.new('ShaderNodeMapRange')                                   # patches only between the shallows and the deep
    band.inputs['From Min'].default_value = 0.12
    band.inputs['From Max'].default_value = 0.3
    l.new(att.outputs['Fac'], band.inputs['Value'])
    mask = n.new('ShaderNodeMath')
    mask.operation = 'MULTIPLY'
    l.new(patch.outputs['Color'], mask.inputs[0])
    l.new(band.outputs['Result'], mask.inputs[1])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs['B'].default_value = lin('#2f7f7c')
    l.new(mask.outputs['Value'], mix.inputs['Factor'])
    l.new(ramp.outputs['Color'], mix.inputs['A'])
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    return mat


M['mgLagoon'] = lagoon('mgLagoon')


# ------------------------------------------------------------------ the island's shape
def wob(t):
    return 0.04 * math.sin(2 * t + 1.0) + 0.03 * math.sin(3 * t + 0.4) + 0.015 * math.sin(5 * t + 2.0)


def shore(t):
    k = 1.0 / (1 + wob(t))
    return A * k * math.cos(t), B * k * math.sin(t)


def normal(t):
    (x0, y0), (x1, y1) = shore(t - 0.01), shore(t + 0.01)
    n = math.hypot(x1 - x0, y1 - y0)
    return (y1 - y0) / n, -(x1 - x0) / n


def spot(deg, d):
    """The point d metres out from the water's edge (inland when d < 0), at this angle round the island."""
    t = math.radians(deg)
    (x, y), (nx, ny) = shore(t), normal(t)
    return x + nx * d, y + ny * d


def sdist(x, y):
    """About how far a point lies out from the water's edge (negative on the island)."""
    t = math.atan2(y / B, x / A)
    e = math.hypot(x / A, y / B) * (1 + wob(t))
    return (e - 1) * math.hypot(A * math.cos(t), B * math.sin(t)) / (1 + wob(t))


GUN_A = (-135.0, -6.8)            # (angle round the island, how far in) of the shielded naval gun
GUN_B = (-48.0, -6.8)             # the pedestal gun
BUNKER = (172.0, -8.5)            # the pillbox
PIER = -80.0                      # where the pier runs out
BX, BY = spot(*BUNKER)


def height(x, y):
    d = sdist(x, y)
    z = 1.4 * sst(0.5, -6.5, d) + 0.9 * sst(-8.0, -22.0, d) + 0.15 * math.sin(x / 5.1 + 1.0) * math.sin(y / 4.3) * sst(-8.0, -12.0, d)
    return z + 0.9 * math.exp(-((x - BX) ** 2 + (y - BY) ** 2) / 16.0)


LAND = spot(PIER, -7.5)
PATHS = [(spot(PIER, -2.0), LAND), (LAND, (0.0, -4.0)), ((0.0, -4.0), spot(GUN_A[0], -10.0)), (spot(GUN_A[0], -10.0), spot(GUN_A[0], -9.0)),
         (LAND, spot(GUN_B[0], -10.0)), ((0.0, -4.0), spot(BUNKER[0], -12.0)), ((0.0, -4.0), spot(60.0, -10.0)), (spot(BUNKER[0], -12.0), spot(120.0, -10.0)),
         (spot(120.0, -10.0), spot(60.0, -10.0))]


def segment_d(x, y, a, b):
    """Distance from (x, y) to the segment a-b."""
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(x - ax - t * dx, y - ay - t * dy)


def pick(z, nz, x, y):
    mx, my = x / S, y / S
    d = sdist(mx, my)
    if d > 0.0:
        return 0
    if d > -1.6:
        return 1
    if d > -BEACH + 0.8 * math.sin(math.atan2(my, mx) * 11):
        return 2
    if any(segment_d(mx, my, a, b) < 0.85 for a, b in PATHS):
        return 3
    return 4 if math.sin(mx / 3.1 + 0.6) * math.sin(my / 2.7 - 0.3) + 0.3 * math.sin(mx / 1.3 - my / 1.7) > 0.1 else 5


def side(z, x, y):
    if z > -1.1 * S:
        return 8                                                           # the lagoon's own depth, cut at the rim
    return 6 if int(z / S / 0.7) % 2 == 0 else 7


land = ground_tile(lambda x, y: height(x / S, y / S) * S, [M['mgLagoon'], M['mgSandWet'], M['mgSandDry'], M['mgPath'], M['mgGrass'], M['mgLitter'],
                                                            M['mgSide1'], M['mgSide2'], M['mgWaterCut']], pick, rings=320, segs=960, side=side, side_rows=10)
depth = land.data.color_attributes.new('depth', 'FLOAT_COLOR', 'POINT')
for v, c in zip(land.data.vertices, depth.data):
    k = min(1.0, max(0.0, sdist(v.co.x / S, v.co.y / S) / 14.0))
    c.color = (k, k, k, 1.0)
K = Kit(PL)


# ------------------------------------------------------------------ helpers
def rod(name, mat, p0, p1, r0, r1, segs=20):
    """A round tapering piece from p0 to p1 (world points)."""
    d = p1 - p0
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    cylinder(name, mat, r0, d.length, (0, 0, 0), segs=segs, r2=r1, matrix=Matrix.Translation(p0) @ rot)


def lath(name, mat, prof, x, y, z, segs=24):
    """A turned piece from (radius, height) pairs in metres."""
    lathe(name, mat, [(r * S, h * S) for r, h in prof], PL.p(x, y, z), segs=segs, smooth=True)


class Frame:
    """A spot on the island and the way something there faces: local u ahead, v to its left."""

    def __init__(self, x, y, fx, fy, z):
        self.x, self.y, self.fx, self.fy, self.z = x, y, fx, fy, z
        self.a = math.atan2(fy, fx)

    def at(self, u, v):
        return self.x + u * self.fx - v * self.fy, self.y + u * self.fy + v * self.fx

    def p(self, u, v, w):
        return PL.p(*self.at(u, v), self.z + w)


def emplacement(name, deg, d, r, turn=0.0):
    """A round concrete emplacement; returns its frame on the pad's top, facing out to sea and then
    turned by `turn` degrees (the gun trained along the shore)."""
    x, y = spot(deg, d)
    z = height(x, y)
    cylinder(name + 'Pad', M['mgConcrete'], r * S, 0.75 * S, PL.p(x, y, z - 0.3), segs=48)
    annulus(name + 'Rim', M['mgConcrete'], (r + 0.05) * S, (r - 0.45) * S, PL.p(0, 0, z + 0.4).z, PL.p(0, 0, z + 0.75).z, segs=48, center=PL.xy(x, y))
    nx, ny = normal(math.radians(deg))
    c, s_ = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return Frame(x, y, nx * c - ny * s_, nx * s_ + ny * c, z + 0.45)


# ------------------------------------------------------------------ the shielded naval gun
F = emplacement('mgGunA', *GUN_A, 3.4, -80.0)
cylinder('mgGunAPedestal', M['mgRustDark'], 0.8 * S, 0.7 * S, F.p(0, 0, 0), segs=28)
K.turned_box('rust', *F.at(0.0, 0.0), 1.8, 1.9, F.z + 0.7, F.z + 1.15, F.a)
K.side_prism('rust', *F.at(0.0, 0.0), F.fx, F.fy, 2.7, [(-1.4, F.z + 1.1), (1.05, F.z + 1.1), (1.4, F.z + 1.95), (0.95, F.z + 2.85), (-1.4, F.z + 2.85)])
K.side_prism('rustDark', *F.at(0.0, 0.0), F.fx, F.fy, 2.8, [(-1.45, F.z + 2.82), (1.0, F.z + 2.82), (0.9, F.z + 2.95), (-1.45, F.z + 2.95)])
K.opening('shade', *F.at(1.24, 0.0), F.z + 1.65, 0.62, 0.9, F.fx, F.fy, 'rect', 0.5)
rise = math.tan(math.radians(9))
rod('mgGunABarrel', M['mgRustDark'], F.p(0.4, 0.0, 1.95), F.p(7.2, 0.0, 1.95 + 6.8 * rise), 0.19 * S, 0.12 * S)
rod('mgGunAMuzzle', M['mgRustDark'], F.p(6.9, 0.0, 1.95 + 6.5 * rise), F.p(7.3, 0.0, 1.95 + 6.9 * rise), 0.155 * S, 0.155 * S)
rod('mgGunARing', M['mgRust'], F.p(1.4, 0.0, 1.95 + 1.0 * rise), F.p(2.1, 0.0, 1.95 + 1.7 * rise), 0.24 * S, 0.21 * S)

# ------------------------------------------------------------------ the coastal gun on its pedestal
F = emplacement('mgGunB', *GUN_B, 3.0)
cylinder('mgGunBPedestal', M['mgRustDark'], 0.95 * S, 1.3 * S, F.p(0, 0, 0), segs=28, r2=0.62 * S)
cylinder('mgGunBRing', M['mgRust'], 1.1 * S, 0.18 * S, F.p(0, 0, 0), segs=28)
for s in (-1, 1):
    K.side_prism('rust', *F.at(0.0, s * 0.55), F.fx, F.fy, 0.22, [(-0.9, F.z + 1.2), (0.9, F.z + 1.2), (0.6, F.z + 2.2), (-0.5, F.z + 2.2)])
rise = math.tan(math.radians(6))
z0 = 2.05
rod('mgGunBBarrel', M['mgRustDark'], F.p(-1.7, 0.0, z0 - 1.7 * rise), F.p(6.4, 0.0, z0 + 6.4 * rise), 0.25 * S, 0.14 * S)
rod('mgGunBBreech', M['mgRust'], F.p(-1.9, 0.0, z0 - 1.9 * rise), F.p(-0.9, 0.0, z0 - 0.9 * rise), 0.33 * S, 0.33 * S)
rod('mgGunBCradle', M['mgRust'], F.p(-0.8, 0.0, z0 - 0.8 * rise), F.p(1.4, 0.0, z0 + 1.4 * rise), 0.36 * S, 0.33 * S)
for s in (-1, 1):
    rod(f'mgGunBRecoil{s}', M['mgRust'], F.p(-0.6, s * 0.2, z0 - 0.38), F.p(1.6, s * 0.2, z0 - 0.38 + 2.2 * rise), 0.1 * S, 0.1 * S, 12)
K.turned_box('rust', *F.at(-1.6, -0.9), 1.0, 0.6, F.z + 0.1, F.z + 0.85, F.a)

# ------------------------------------------------------------------ the pillbox, half buried in the sand
F = Frame(BX, BY, *normal(math.radians(BUNKER[0])), height(BX, BY) - 1.0)
plan = [(2.3, -2.6), (2.3, 2.6), (1.4, 3.4), (-2.2, 3.4), (-2.2, -3.4), (1.4, -3.4)]
K.solid('concrete', [F.at(u, v) for u, v in plan], F.z - 0.5, F.z + 2.6)
roof = [(2.65, -2.8), (2.65, 2.8), (1.55, 3.75), (-2.5, 3.75), (-2.5, -3.75), (1.55, -3.75)]
K.solid('concrete', [F.at(u, v) for u, v in roof], F.z + 2.6, F.z + 3.15)
for v in (-1.4, 1.4):
    K.opening('shade', *F.at(2.3, v), F.z + 1.7, 1.3, 0.38, F.fx, F.fy, 'rect', 0.5)
for s in (-1, 1):                                                       # a slit in each slanted corner
    cx, cy = F.at(1.85, s * 3.0)
    nx, ny = (F.fx * 0.707 - F.fy * s * 0.707, F.fy * 0.707 + F.fx * s * 0.707)
    K.opening('shade', cx, cy, F.z + 1.7, 0.8, 0.36, nx, ny, 'rect', 0.5)
K.turned_box('concrete', *F.at(-2.9, 1.6), 1.0, 2.2, F.z - 0.3, F.z + 2.0, F.a)

# ------------------------------------------------------------------ the pier and the boats
t = math.radians(PIER)
PX, PY = shore(t)
PNX, PNY = normal(t)
PA = math.atan2(PNY, PNX)
P0, P1 = -3.0, 11.0                                                     # the pier from 3 m up the beach to 11 m out


def pier_at(u, v):
    return PX + u * PNX - v * PNY, PY + u * PNY + v * PNX


K.turned_box('deck', *pier_at((P0 + P1) / 2, 0.0), P1 - P0, 2.4, DECK - 0.25, DECK, PA)
K.turned_box('deck', *pier_at(P1 + 1.5, 0.0), 3.0, 8.0, DECK - 0.25, DECK, PA)
for u in [P0 + 2.5 * i for i in range(1, 6)] + [P1 + 0.3, P1 + 2.7]:
    for v in ((-1.05, 1.05) if u < P1 else (-3.7, -1.2, 1.2, 3.7)):
        x, y = pier_at(u, v)
        cylinder(f'mgPile{u:.0f}{v}', M['mgPile'], 0.14 * S, (DECK + 0.3) * S, PL.p(x, y, min(height(x, y), 0.0) - 0.3), segs=10)
for v in (-3.6, 3.6):
    x, y = pier_at(P1 + 2.6, v)
    cylinder(f'mgBollard{v}', M['mgPile'], 0.14 * S, 0.45 * S, PL.p(x, y, DECK), segs=10)


def hull(name, x, y, a, L, Bm, D, z0=-0.45):
    """A boat's white hull, L long and Bm wide, its sheer D above its keel, the bow toward a."""
    ca, sa = math.cos(a), math.sin(a)
    bm = bmesh.new()
    secs = []
    for i in range(13):
        s = i / 12
        u = (s - 0.5) * L
        half = max(0.03, Bm / 2 * (1 - max(0.0, s - 0.5) / 0.5) ** 1.4 * (0.9 + 0.1 * min(1.0, s * 4)))
        sheer = z0 + D + 0.3 * max(0.0, s - 0.6) / 0.4
        keel = z0 + 0.45 * max(0.0, s - 0.7) / 0.3
        prof = [(-half, sheer), (-half * 0.95, keel + (sheer - keel) * 0.5), (-half * 0.5, keel + 0.06), (0.0, keel), (half * 0.5, keel + 0.06),
                (half * 0.95, keel + (sheer - keel) * 0.5), (half, sheer)]
        secs.append([bm.verts.new(PL.p(x + ca * u - sa * v, y + sa * u + ca * v, w)) for v, w in prof])
    for s0, s1 in zip(secs, secs[1:]):
        for j in range(len(s0) - 1):
            bm.faces.new((s0[j], s1[j], s1[j + 1], s0[j + 1]))
        bm.faces.new((s0[-1], s1[-1], s1[0], s0[0]))
    bm.faces.new(list(reversed(secs[0])))
    finish(name, bm, M['mgHull'], smooth_sides=True)
    return Frame(x, y, ca, sa, z0 + D)


# the ferry from Saipan, alongside the pier's head
F = hull('mgFerry', *pier_at(P1 - 2.5, -4.6), PA, 11.0, 3.8, 1.7)
K.turned_box('hullBlue', *F.at(-2.6, 0.0), 5.6, 3.86, F.z - 0.62, F.z - 0.42, F.a)                    # along the hull's full-beam half only
K.turned_box('hullWhite', *F.at(-1.8, 0.0), 5.0, 2.9, F.z - 0.05, F.z + 1.9, F.a)
K.turned_box('hullWhite', *F.at(-1.9, 0.0), 6.0, 3.4, F.z + 1.9, F.z + 2.1, F.a)
for v in (-1.45, 1.45):
    nx, ny = (-F.fy, F.fx) if v > 0 else (F.fy, -F.fx)
    for u in (-3.2, -2.0, -0.8):
        K.opening('glass', *F.at(u, v), F.z + 0.75, 0.95, 0.75, nx, ny, 'rect', 0.12)
K.opening('glass', *F.at(0.7, 0.0), F.z + 0.85, 2.3, 0.7, F.fx, F.fy, 'rect', 0.12)

# motorboats at anchor
for k, (deg, d, a) in enumerate(((-158.0, 4.5, 40.0), (18.0, 4.5, 130.0), (112.0, 5.5, -20.0))):
    x, y = spot(deg, d)
    F = hull(f'mgBoat{k}', x, y, math.radians(a), 6.2, 2.2, 1.05, -0.35)
    K.turned_box('deckGrey', *F.at(-1.4, 0.0), 3.0, 1.8, F.z - 0.25, F.z - 0.1, F.a)
    K.turned_box('hullWhite', *F.at(0.3, 0.0), 1.0, 1.1, F.z - 0.1, F.z + 0.55, F.a)
    K.opening('glass', *F.at(0.82, 0.0), F.z + 0.42, 0.95, 0.3, F.fx, F.fy, 'rect', 0.1)

# ------------------------------------------------------------------ beach umbrellas and loungers
for k, (deg, d) in enumerate(((-58.0, -3.6), (-63.5, -4.8), (-69.0, -3.6), (-90.0, -4.2), (-96.0, -3.4), (-101.0, -4.6))):
    x, y = spot(deg, d)
    z = height(x, y)
    cylinder(f'mgPole{k}', M['mgCanvas'], 0.04 * S, 2.4 * S, PL.p(x, y, z - 0.2), segs=8)
    lath(f'mgUmbrella{k}', M[('mgBlue', 'mgYellow', 'mgTeal', 'mgCanvas')[k % 4]], ((0.0, 0.32), (1.4, 0.0), (1.36, 0.07), (0.0, 0.5)), x, y, z + 1.95, 24)
    nx, ny = normal(math.radians(deg))
    for s in (-1, 1):
        lx, ly = x - ny * s * 0.9 + nx * 0.6, y + nx * s * 0.9 + ny * 0.6
        K.turned_box('canvas', lx, ly, 1.9, 0.62, height(lx, ly) - 0.1, height(lx, ly) + 0.32, math.atan2(ny, nx))


# ------------------------------------------------------------------ trees and shrubs
CROWNS = {'mgIronwood': [], 'mgShrub': [], 'mgNut': []}
KEEP_CLEAR = [spot(*GUN_A), spot(*GUN_B), (BX, BY), LAND]


def clear(x, y, gap):
    return all(math.hypot(x - cx, y - cy) > gap for cx, cy in KEEP_CLEAR) and all(segment_d(x, y, a, b) > 1.8 for a, b in PATHS)


def palm(name, x, y, h, seed):
    """A coconut palm: its curving ringed trunk leaning out, a crown of drooping fronds, its nuts."""
    pr = random.Random(seed)
    z = height(x, y)
    d = sdist(x, y)
    t = math.atan2(y / B, x / A)
    nx, ny = normal(t)
    lean = pr.uniform(0.8, 2.2) * (1.0 if d > -12 else 0.4)
    pts = [(x + nx * lean * f * f, y + ny * lean * f * f, z - 0.3 + (h + 0.3) * f) for f in (0.0, 0.3, 0.6, 0.85, 1.0)]
    tube(name + 'Trunk', M['mgPalmTrunk'], [PL.p(*p) for p in pts], 0.2 * S)
    tx, ty, tz = pts[-1]
    bm = bmesh.new()
    for j in range(11):
        a = 2 * math.pi * j / 11 + pr.uniform(-0.15, 0.15)
        ca, sa = math.cos(a), math.sin(a)
        L = pr.uniform(3.2, 4.0)
        up = pr.uniform(0.4, 1.0)
        rows = []
        for i in range(6):
            f = i / 5
            r = L * f
            w = 0.75 * math.sin(math.pi * min(0.95, f * 0.9 + 0.08))
            zc = tz + up * r * 0.9 - 2.1 * f * f * (L / 3.6)
            sx, sy = tx + ca * r, ty + sa * r
            rows.append([bm.verts.new(PL.p(sx - sa * w * k_, sy + ca * w * k_, zc + (0.18 - 0.18 * abs(k_)) * w)) for k_ in (-1, 0, 1)])
        for r0, r1 in zip(rows, rows[1:]):
            bm.faces.new((r0[0], r1[0], r1[1], r0[1]))
            bm.faces.new((r0[1], r1[1], r1[2], r0[2]))
    finish(name + 'Fronds', bm, M['mgFrond'], smooth_sides=True)
    for j in range(4):
        a = 2 * math.pi * j / 4 + 0.4
        CROWNS['mgNut'].append((PL.p(tx + 0.28 * math.cos(a), ty + 0.28 * math.sin(a), tz - 0.35), 0.17 * S, 1.0))


def ironwood(name, x, y, h, r, seed):
    """An ironwood (casuarina): a tall trunk and its wispy grey-green foliage in drooping layers."""
    ir = random.Random(seed)
    z = height(x, y)
    lx, ly = ir.uniform(-0.6, 0.6), ir.uniform(-0.6, 0.6)
    tube(name + 'Trunk', M['mgBark'], [PL.p(x, y, z - 0.3), PL.p(x + lx * 0.4, y + ly * 0.4, z + h * 0.4), PL.p(x + lx, y + ly, z + h * 0.92)], 0.17 * S)
    for j in range(30):
        f = ir.uniform(0.0, 1.0) ** 0.8
        rr = r * (1.0 - 0.55 * f) * math.sqrt(ir.uniform(0.1, 1.0))
        a = ir.uniform(0, 2 * math.pi)
        CROWNS['mgIronwood'].append((PL.p(x + lx * (0.4 + 0.6 * f) + rr * math.cos(a), y + ly * (0.4 + 0.6 * f) + rr * math.sin(a), z + h * (0.4 + 0.58 * f)),
                                    ir.uniform(0.6, 1.0) * S, 0.85))


trees = []
tries = 0
while len(trees) < 9 and tries < 4000:
    tries += 1
    x, y = rng.uniform(-A, A), rng.uniform(-B, B)
    if sdist(x, y) < -10.0 and y > -3.0 and clear(x, y, 6.0) and all(math.hypot(x - a, y - b) > 6.5 for a, b in trees):
        trees.append((x, y))
for k, (x, y) in enumerate(trees):
    ironwood(f'mgIron{k}', x, y, rng.uniform(9.0, 11.0), rng.uniform(2.2, 2.8), 200 + k)

palms = []
for deg in range(-180, 180, 9):
    d = rng.uniform(-9.5, -6.3)
    x, y = spot(deg + rng.uniform(-3.0, 3.0), d)
    if clear(x, y, 5.5) and all(math.hypot(x - a, y - b) > 4.0 for a, b in palms) and not (-120 < deg < -60 and rng.random() < 0.6):
        palms.append((x, y))
for k, (x, y) in enumerate(palms):
    palm(f'mgPalm{k}', x, y, rng.uniform(7.0, 10.0), 300 + k)

for deg in range(-180, 180, 6):
    x, y = spot(deg + rng.uniform(-2.0, 2.0), rng.uniform(-7.8, -6.6))
    if clear(x, y, 4.5):
        r = rng.uniform(0.7, 1.2)
        CROWNS['mgShrub'].append((PL.p(x, y, height(x, y) + r * 0.3), r * S, 0.7))
for mat, blobs in CROWNS.items():
    blob_cloud(mat + 'Blobs', M[mat], blobs, subdivisions=2)

# ------------------------------------------------------------------ visitors
spots = [spot(-62.0, -2.5), spot(-66.0, -1.0), spot(-92.0, -2.0), spot(-110.0, -3.0), spot(-125.0, -2.0), spot(-140.0, -9.5), spot(-131.0, -10.0),
         spot(-45.0, -10.5), spot(-52.0, -2.0), spot(170.0, -12.0), spot(-160.0, -3.0), spot(-20.0, -2.5), spot(40.0, -3.0), (0.0, -4.0), (-6.0, 2.0),
         pier_at(4.0, 0.4), pier_at(P1 + 1.0, 2.0)]
wading = [spot(-70.0, 3.0), spot(-86.0, 4.5), spot(-104.0, 2.5), spot(-30.0, 3.5)]
K.people([(x, y, height(x, y)) for x, y in spots] + [(x, y, -0.7) for x, y in wading], PL.people_scale(), seed=6799)
K.build({'rust': M['mgRust'], 'rustDark': M['mgRustDark'], 'shade': M['mgShade'], 'concrete': M['mgConcrete'], 'deck': M['mgWood'], 'hullBlue': M['mgHullBlue'],
         'hullWhite': M['mgHull'], 'deckGrey': M['mgDeck'], 'glass': M['mgGlass'], 'canvas': M['mgCanvas']})
render('managaha')
