# Tre Cime di Lavaredo in the high-quality look (hq.py, parts.py), laid out in metres but the towers drawn at
# about a ninth of their height, as a museum model: the three pale-grey dolomite towers seen from the north,
# the Cima Piccola on the left, the Cima Grande in the middle and the Cima Ovest on the right, each rising in
# bands of rock that step back at ledges or jut out over them, their faces cut by deep chimneys and shallower
# flutes, streaked dark where the water runs and yellowish in patches, their crests broad or toothed; the
# scree fanning out pale from their feet; the alpine meadow in front, with rocks, dwarf pines and a few
# larches; the gravel trail winding across it with hikers on it to the Rifugio Locatelli, its stone ground
# floor, its timber upper floor and balcony and its grey shingled roof, its terrace with tables and walkers,
# and the little chapel beside it; and the small lake below the hut.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P dolomites.py -- dolomites-1024.png 1024 dolomites.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import wood_material
from mathutils import noise as mnoise

setup(base=False)
PL = Plan(0.016)
S = PL.S
rng = random.Random(2999)


def mix_in(mat, fac, colour):
    """Mixes `colour` (a hex colour or a colour socket) into the material's colour by the socket `fac`."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base_ = n['Principled BSDF'].inputs['Base Color']
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(fac, m.inputs['Factor'])
    l.new(base_.links[0].from_socket, m.inputs[6])
    if isinstance(colour, str):
        m.inputs[7].default_value = lin(colour)
    else:
        l.new(colour, m.inputs[7])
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


def dolomite(name, base, light):
    """Dolomite: pale grey in beds a few metres thick, each its own shade, streaked dark where the water
    runs down and yellowish in patches."""
    mat = cavity(material(name, base, 0.85, vary=light, vary_scale=14, bump=0.6, bump_scale=500), 0.03, 0.45)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], sep.inputs[0])
    bed = n.new('ShaderNodeMath')
    bed.operation = 'MULTIPLY_ADD'
    l.new(sep.outputs['Z'], bed.inputs[0])
    bed.inputs[1].default_value = 1.0 / (5.0 * S)
    l.new(ranged(mat, noise(mat, 12.0, 0.3), 0.3, 0.7, 0.8), bed.inputs[2])
    fl = n.new('ShaderNodeMath')
    fl.operation = 'FLOOR'
    l.new(bed.outputs[0], fl.inputs[0])
    wn = n.new('ShaderNodeTexWhiteNoise')
    wn.noise_dimensions = '1D'
    l.new(fl.outputs[0], wn.inputs['W'])
    mix_in(mat, ranged(mat, wn.outputs['Value'], 0.3, 1.0, 0.35), '#9d968a')
    mix_in(mat, ranged(mat, noise(mat, 3.5, 3.0), 0.57, 0.68, 0.6), '#57534c')
    mix_in(mat, ranged(mat, noise(mat, 7.0, 1.0), 0.6, 0.7, 0.35), '#cdbb8e')
    return mat


M['dlRock'] = dolomite('dlRock', '#aca699', '#b7b1a4')
M['dlRockLow'] = dolomite('dlRockLow', '#aaa496', '#b4ae9f')
M['dlMeadow'] = material('dlMeadow', '#7f9a4a', 0.95, vary='#8ca552', vary_scale=14, bump=0.5, bump_scale=400)
M['dlScree'] = cavity(material('dlScree', '#b9b4a8', 0.95, vary='#a39e92', vary_scale=4, bump=1.0, bump_scale=900), 0.02, 0.6)
M['dlTrail'] = material('dlTrail', '#d8cfba', 0.95, vary='#cbc2ac', vary_scale=8, bump=0.4, bump_scale=600)
M['dlSide1'] = material('dlSide1', '#a8a08e', 0.95, vary='#9c9482', vary_scale=20, bump=0.4, bump_scale=300)
M['dlSide2'] = material('dlSide2', '#928a78', 0.95, vary='#877f6e', vary_scale=20, bump=0.4, bump_scale=300)
M['dlLake'] = material('dlLake', '#3f8aa0', 0.05, vary='#367c92', vary_scale=10, coat=0.5)
M['dlBoulder'] = cavity(material('dlBoulder', '#b0aa9d', 0.85, vary='#9d978a', vary_scale=30, bump=0.8, bump_scale=300), 0.02, 0.5)
M['dlPine'] = material('dlPine', '#2f4a2c', 0.85, vary='#375432', vary_scale=40, bump=0.6, bump_scale=300)
M['dlLarch'] = material('dlLarch', '#56723a', 0.85, vary='#628040', vary_scale=40, bump=0.6, bump_scale=300)
M['dlBark'] = material('dlBark', '#5e4b3a', 0.9)
M['dlStone'] = rubble('dlStone', '#a39a8a', '#6d665c', 0.6, 0.35, S)
M['dlWood'] = wood_material('dlWood', '#8a6440', '#5e4229')
M['dlRoof'] = material('dlRoof', '#6a6660', 0.8, vary='#5c5853', vary_scale=30, bump=0.5, bump_scale=300)
M['dlTrim'] = material('dlTrim', '#4a3626', 0.7)
M['dlGlass'] = material('dlGlass', '#2c3a44', 0.15, coat=0.4)
M['dlWhite'] = material('dlWhite', '#efece4', 0.8)
M['dlTable'] = material('dlTable', '#7a5a3a', 0.8)


# ------------------------------------------------------------------ the plan: u across, v away from the camera
def xy(u, v):
    return 0.7071 * (u + v), 0.7071 * (v - u)


def uv(x, y):
    return 0.7071 * (x - y), 0.7071 * (x + y)


def P(u, v, z):
    return PL.p(*xy(u, v), z)


def nz2(u, v, f, seed):
    return mnoise.noise(Vector((u * f, v * f, seed)))


TOWERS = (('Piccola', -54.0, 16.0, 12.0, 10.0, 46.0, 'point', 11, 0.04),  # name, middle, half its width and depth, height, crest, seed,
          ('Grande', -12.0, 26.0, 21.0, 16.0, 58.0, 'flat', 12, -0.05),   # how far its crest slopes across
          ('Ovest', 34.0, 22.0, 19.0, 15.0, 53.0, 'flat', 13, 0.07))
HUT = (40.0, -42.0)
LAKE = (12.0, -58.0, 7.0)
TRAIL = [(-92.0, -38.0), (-66.0, -42.0), (-44.0, -34.0), (-24.0, -30.0), (-4.0, -26.0), (16.0, -32.0), (31.0, -38.0), (HUT[0] - 4.0, HUT[1] + 2.0)]
SPUR = [(-24.0, -30.0), (-22.0, -14.0), (-26.0, 0.0), (-25.0, 10.0)]   # the path up to the col between the towers


def tower_d(u, v):
    """How far outside the nearest tower's foot a point is, the distance stretched out in front so the
    scree fans out forwards."""
    return min((math.hypot((u - cu) / hx, (v - cv) / hv * (0.55 if v < cv else 1.0)) - 1.0) * min(hx, hv)
               for _, cu, cv, hx, hv, _, _, _, _ in TOWERS)


def seg_d(u, v, pts):
    """How far a point is from a polyline."""
    best = 1e9
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        du, dv = u1 - u0, v1 - v0
        t = max(0.0, min(1.0, ((u - u0) * du + (v - v0) * dv) / (du * du + dv * dv)))
        best = min(best, math.hypot(u - u0 - t * du, v - v0 - t * dv))
    return best


def height(u, v):
    z = 3.0 + 8.0 * sst(-70.0, 20.0, v) + 1.5 * nz2(u, v, 0.03, 1.0) + 0.5 * nz2(u, v, 0.1, 2.0)
    z += 6.0 * (1 - sst(0.0, 32.0, tower_d(u, v))) ** 1.5 + 0.6 * nz2(u, v, 0.2, 3.0) * (1 - sst(10.0, 25.0, tower_d(u, v)))
    z += 1.2 * (1 - sst(1.0, 6.0, math.hypot(u - HUT[0], v - HUT[1]))) * (1.5 - z / 10.0)          # the hut's levelled ground
    return z - 1.6 * (1 - sst(0.6 * LAKE[2], LAKE[2] + 1.5, math.hypot(u - LAKE[0], v - LAKE[1])))


def world_h(x, y):
    return height(*uv(x / S, y / S)) * S


def pick(z, nz, x, y):
    u, v = uv(x / S, y / S)
    if math.hypot(u - LAKE[0], v - LAKE[1]) < LAKE[2] * 0.85:
        return 6
    if min(seg_d(u, v, TRAIL), seg_d(u, v, SPUR)) < 0.9:
        return 3
    if nz < 0.78:
        return 2
    if tower_d(u, v) < 14.0 + 12.0 * sst(0.0, 0.6, nz2(u, v, 0.05, 4.0) + 0.3):              # fans of scree, meadow reaching up between them
        return 1
    return 2 if nz2(u, v, 0.12, 5.0) > 0.42 else 0


def side(z, x, y):
    return 4 if int(z / S / 0.8) % 2 == 0 else 5


land = ground_tile(world_h, [M['dlMeadow'], M['dlScree'], M['dlRockLow'], M['dlTrail'], M['dlSide1'], M['dlSide2'], M['dlLake']],
                   pick, rings=360, segs=1100, side=side, side_rows=12)
K = Kit(PL)


# ------------------------------------------------------------------ the three towers
def tower(name, cu, cv, hx, hv, H, crest, seed, lean):
    """A tower of dolomite: its plan a squarish block, its faces sheer and cut by deep chimneys and
    shallower flutes, rising in bands, each stepping back here and jutting out there at its ledges,
    narrowing a little as it rises to a broad crest ('flat') or a cluster of teeth ('point'), the crest
    sloping by `lean` across the tower."""
    sr = random.Random(seed)
    N = 72
    cuts = [(sr.uniform(0.0, 2 * math.pi), sr.uniform(0.05, 0.1), sr.uniform(1.5, 3.0)) for _ in range(6)]
    cuts += [(sr.uniform(0.0, 2 * math.pi), sr.uniform(0.03, 0.06), sr.uniform(0.4, 0.9)) for _ in range(16)]

    def outline(scale, band):
        pts = []
        for k in range(N):
            a = 2 * math.pi * k / N
            ca, sa = math.cos(a), math.sin(a)
            r = (abs(ca) ** 5 + abs(sa) ** 5) ** (-1 / 5)
            lump = (1 + 0.07 * mnoise.noise(Vector((ca * 1.3, sa * 1.3, seed))) + 0.035 * mnoise.noise(Vector((ca * 2.2, sa * 2.2, seed + 1.7 * band)))
                    + 0.015 * mnoise.noise(Vector((ca * 6.0, sa * 6.0, seed + 0.5))))
            cut = max(dp * (1 - sst(0.0, hw, abs((a - ga + math.pi) % (2 * math.pi) - math.pi))) for ga, hw, dp in cuts)
            pts.append((cu + (hx * r * lump * scale - cut) * ca, cv + (hv * r * lump * scale - cut) * sa))
        return pts

    z0 = min(height(cu + hx * math.cos(a), cv + hv * math.sin(a)) for a in (k * math.pi / 6 for k in range(12))) - 1.5
    bm = bmesh.new()
    rings = []
    zc, scale, band = 0.0, 1.0, 0
    while zc < 0.9 * H:
        top = min(0.9 * H, zc + sr.uniform(4.0, 9.0))
        rings.append([bm.verts.new(P(u, v, z0 + zc + lean * zc * (u - cu) / hx)) for u, v in outline(scale, band)])
        rings.append([bm.verts.new(P(u, v, z0 + top + lean * top * (u - cu) / hx)) for u, v in outline(scale * 0.995, band)])
        zc, band = top, band + 1
        scale *= sr.uniform(0.975, 0.995)
    teeth = 3.5 if crest == 'point' else 1.2
    for f, s_ in (((0.94, 0.9), (0.97, 0.7)) if crest == 'flat' else ((0.93, 0.75), (0.97, 0.45))):
        ring = []
        for u, v in outline(scale * s_, band):
            z = f * H + lean * f * H * (u - cu) / hx + teeth * max(0.0, mnoise.noise(Vector((u * 0.35, v * 0.35, seed + 9.0))))
            ring.append(bm.verts.new(P(u, v, z0 + z)))
        rings.append(ring)
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(N):
            j = (k + 1) % N
            bm.faces.new((a_[k], a_[j], b_[j], b_[k]))
    bm.faces.new(list(reversed(rings[0])))
    au = cu + sr.uniform(-0.15, 0.15) * hx
    apex = bm.verts.new(P(au, cv, z0 + H + lean * H * (au - cu) / hx))
    for k in range(N):
        bm.faces.new((rings[-1][k], rings[-1][(k + 1) % N], apex))
    finish(f'dlTower{name}', bm, M['dlRock'], smooth_sides=False)


for spec in TOWERS:
    tower(*spec)


# ------------------------------------------------------------------ boulders, dwarf pines and larches
ROCKS, PINES, LARCH = [], [], []
for k in range(140):                                                   # boulders on the scree and in the meadow
    u, v = rng.uniform(-90.0, 90.0), rng.uniform(-90.0, 50.0)
    if PL.r(*xy(u, v)) > PL.reach - 2.0 or tower_d(u, v) < 1.5 or min(seg_d(u, v, TRAIL), seg_d(u, v, SPUR)) < 2.0:
        continue
    if math.hypot(u - HUT[0], v - HUT[1]) < 14.0 or math.hypot(u - LAKE[0], v - LAKE[1]) < LAKE[2] + 1.0:
        continue
    r = rng.uniform(0.6, 2.0) if tower_d(u, v) < 25.0 else rng.uniform(0.5, 1.4)
    ROCKS.append((P(u, v, height(u, v) + 0.2 * r), r * S, 0.6))
blob_cloud('dlBoulders', M['dlBoulder'], ROCKS, subdivisions=2)
placed = 0
while placed < 60:                                                     # dwarf pines in clumps on the meadow
    u, v = rng.uniform(-90.0, 90.0), rng.uniform(-90.0, 10.0)
    if PL.r(*xy(u, v)) > PL.reach - 4.5 or tower_d(u, v) < 24.0 or min(seg_d(u, v, TRAIL), seg_d(u, v, SPUR)) < 2.5:
        continue
    if math.hypot(u - HUT[0], v - HUT[1]) < 16.0 or math.hypot(u - LAKE[0], v - LAKE[1]) < LAKE[2] + 2.0:
        continue
    for j in range(rng.randint(3, 6)):
        pu, pv = u + rng.uniform(-2.5, 2.5), v + rng.uniform(-2.0, 2.0)
        r = rng.uniform(0.8, 1.5)
        PINES.append((P(pu, pv, height(pu, pv) + 0.4 * r), r * S, 0.6))
    placed += 1
blob_cloud('dlPines', M['dlPine'], PINES, subdivisions=2)
TRUNKS = bmesh.new()
for u, v in ((-78.0, -52.0), (-74.0, -58.0), (-60.0, -66.0), (58.0, -62.0), (64.0, -54.0), (-34.0, -72.0), (70.0, -30.0)):
    if PL.r(*xy(u, v)) > PL.reach - 4.0:
        continue
    z = height(u, v)
    h = rng.uniform(9.0, 12.0)
    ring0 = [TRUNKS.verts.new(P(u + 0.3 * math.cos(j * math.pi / 3), v + 0.3 * math.sin(j * math.pi / 3), z - 0.3)) for j in range(6)]
    ring1 = [TRUNKS.verts.new(P(u + 0.12 * math.cos(j * math.pi / 3), v + 0.12 * math.sin(j * math.pi / 3), z + h)) for j in range(6)]
    for j in range(6):
        TRUNKS.faces.new((ring0[j], ring0[(j + 1) % 6], ring1[(j + 1) % 6], ring1[j]))
    for j, (f, r) in enumerate(((0.3, 2.3), (0.5, 1.9), (0.68, 1.5), (0.84, 1.1), (0.96, 0.7))):     # a larch: its crown narrowing upwards
        LARCH.append((P(u + rng.uniform(-0.3, 0.3), v + rng.uniform(-0.3, 0.3), z + f * h + 0.8), r * S, 0.8))
finish('dlLarchTrunks', TRUNKS, M['dlBark'], smooth_sides=True)
blob_cloud('dlLarches', M['dlLarch'], LARCH, subdivisions=2)


# ------------------------------------------------------------------ the small lake below the hut
level = min(height(LAKE[0] + LAKE[2] * math.cos(t), LAKE[1] + LAKE[2] * math.sin(t)) for t in (j * math.pi / 8 for j in range(16))) - 0.15
cylinder('dlLakeWater', M['dlLake'], LAKE[2] * S, 0.05 * S, P(LAKE[0], LAKE[1], level), segs=48)


# ------------------------------------------------------------------ the Rifugio Locatelli and its chapel
hx, hy = xy(*HUT)
gz = height(*HUT)
X0, X1, Y0, Y1 = hx - 11.0, hx + 11.0, hy - 5.5, hy + 5.5
K.box('stone', X0, Y0, X1, Y1, gz - 1.0, gz + 3.4)                     # the stone ground floor
K.box('wood', X0 - 0.2, Y0 - 0.2, X1 + 0.2, Y1 + 0.2, gz + 3.4, gz + 6.8)  # the timber floor above
K.prism_x('wood', X0 - 0.2, X1 + 0.2, [(Y0 - 0.2, gz + 6.8), (Y1 + 0.2, gz + 6.8), (hy, gz + 10.0)])
K.prism_x('roof', X0 - 1.0, X1 + 1.0, [(Y0 - 1.1, gz + 6.55), (hy, gz + 10.2), (Y1 + 1.1, gz + 6.55), (Y1 + 1.1, gz + 6.9), (hy, gz + 10.55), (Y0 - 1.1, gz + 6.9)])
K.box('stone', hx + 5.0, hy + 0.5, hx + 6.2, hy + 1.7, gz + 6.0, gz + 11.6)       # the chimney
for wx in (-8.5, -5.0, -1.5, 2.0, 5.5, 8.5):                            # windows down the long side, on both floors
    K.window(hx + wx, Y0, gz + 1.2, 0.9, 1.1, 0.0, -1.0, frame='trim', glass='glass', bars=True)
    K.window(hx + wx, Y0 - 0.2, gz + 4.4, 0.9, 1.2, 0.0, -1.0, frame='trim', glass='glass', bars=True)
for wy in (-2.5, 2.5):                                                 # and on the end
    K.window(X0, hy + wy, gz + 1.2, 0.9, 1.1, -1.0, 0.0, frame='trim', glass='glass', bars=True)
    K.window(X0 - 0.2, hy + wy, gz + 4.4, 0.9, 1.2, -1.0, 0.0, frame='trim', glass='glass', bars=True)
K.window(X0 - 0.2, hy, gz + 7.6, 0.8, 0.9, -1.0, 0.0, frame='trim', glass='glass', bars=True)
K.box('wood', X0 + 1.0, Y0 - 1.6, X1 - 1.0, Y0 - 0.2, gz + 3.3, gz + 3.5)  # the balcony along the long side, its rail
K.box('trim', X0 + 1.0, Y0 - 1.65, X1 - 1.0, Y0 - 1.5, gz + 3.5, gz + 4.5)
K.box('trim', X0 + 1.0, Y0 - 1.65, X1 - 1.0, Y0 - 1.5, gz + 4.4, gz + 4.55)
K.box('stone', X0 - 2.0, Y0 - 7.0, X1 + 1.0, Y0 - 0.1, gz - 1.0, gz + 0.25)   # the terrace, its tables and benches
TERRACE = []
for tx in (-7.0, -2.5, 2.0, 6.5):
    for ty in (-5.2, -2.6):
        cx, cy = hx + tx, Y0 + ty
        K.box('table', cx - 0.9, cy - 0.4, cx + 0.9, cy + 0.4, gz + 1.0, gz + 1.1)
        K.box('table', cx - 0.15, cy - 0.15, cx + 0.15, cy + 0.15, gz + 0.25, gz + 1.0)
        for by in (-0.75, 0.75):
            K.box('table', cx - 0.9, cy + by - 0.15, cx + 0.9, cy + by + 0.15, gz + 0.6, gz + 0.7)
        TERRACE.append((cx + rng.uniform(-0.6, 0.6), cy + rng.choice((-0.9, 0.9))))
cx_, cy_ = xy(HUT[0] + 15.0, HUT[1] - 6.0)                             # the little chapel
cz = height(HUT[0] + 15.0, HUT[1] - 6.0)
K.box('white', cx_ - 2.0, cy_ - 2.5, cx_ + 2.0, cy_ + 2.5, cz - 1.0, cz + 3.2)
K.prism_y('roof', cy_ - 2.9, cy_ + 2.9, [(cx_ - 2.5, cz + 3.0), (cx_ + 2.5, cz + 3.0), (cx_, cz + 5.4)])
K.box('white', cx_ - 0.5, cy_ - 2.6, cx_ + 0.5, cy_ - 1.6, cz + 4.4, cz + 6.0)
K.prism_y('roof', cy_ - 2.7, cy_ - 1.5, [(cx_ - 0.7, cz + 6.0), (cx_ + 0.7, cz + 6.0), (cx_, cz + 7.0)])
K.opening('trim', cx_ - 2.0, cy_, cz, 1.0, 2.0, -1.0, 0.0, 'round', 0.3)


# ------------------------------------------------------------------ the hikers on the trail, the walkers at the hut
spots = []
for u, v in ((-70.0, -41.0), (-52.0, -37.0), (-40.0, -33.0), (-18.0, -29.0), (-12.0, -27.5), (4.0, -27.0), (22.0, -34.0), (-23.0, -18.0), (-25.0, -4.0)):
    spots.append((*xy(u, v), height(u, v)))
spots += [(x, y, gz + 0.25) for x, y in TERRACE[::2]]
K.people(spots, PL.people_scale(), seed=2999)
K.build({'stone': M['dlStone'], 'wood': M['dlWood'], 'roof': M['dlRoof'], 'trim': M['dlTrim'], 'glass': M['dlGlass'], 'table': M['dlTable'],
         'white': M['dlWhite']})
render('dolomites')
