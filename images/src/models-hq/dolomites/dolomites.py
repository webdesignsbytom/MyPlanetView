# Tre Cime di Lavaredo in the high-quality look (hq.py, parts.py), laid out in metres but the towers drawn at
# about a ninth of their height, as a museum model: the pale yellow-grey dolomite towers seen from the north,
# standing close with narrow gaps between them, each an angular block with sharp arêtes and flat sheer faces,
# cut by deep chimneys and shallower flutes and banded by ledges: the slim Cima Piccolissima and Cima Piccola on
# the left, the Piccola's summit a jagged point with a pinnacle beside it; the Cima Grande in the middle, the
# tallest, its crown broad, craggy and sloping a little; and the Cima Ovest on the right, its summit stepping
# down to the west; the rock in thin beds, streaked dark where the water runs, ochre where it has fallen
# away, and deep in shadow in the chimneys; the scree banked up against their
# feet in ribbed cones, with fallen blocks on it; the alpine meadow in front, tufted and patchy, with outcrops
# of rock, boulders, mats of dwarf pine and a few spruces; the gravel trail winding across it with hikers on it, and its spur up to the gap
# between the towers; the Rifugio Locatelli, its stone ground floor, its timber upper floor and balcony and
# its grey shingled roof, its terrace with tables and walkers, and the little chapel beside it; and the small
# lake below the hut.
# The ground is one piece with the base (ground_tile): its side cut through beds of rock under the soil.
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
    """Dolomite: pale yellow-grey in thin beds, each its own shade, darker in broad patches, ochre where the
    rock has lately fallen away, streaked dark down the faces where the water runs, and dark in its hollows."""
    mat = material(name, base, 0.85, vary=light, vary_scale=14, bump=0.6, bump_scale=500)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], sep.inputs[0])
    bed = n.new('ShaderNodeMath')
    bed.operation = 'MULTIPLY_ADD'
    l.new(sep.outputs['Z'], bed.inputs[0])
    bed.inputs[1].default_value = 1.0 / (2.5 * S)
    l.new(ranged(mat, noise(mat, 12.0, 0.3), 0.3, 0.7, 0.8), bed.inputs[2])
    fl = n.new('ShaderNodeMath')
    fl.operation = 'FLOOR'
    l.new(bed.outputs[0], fl.inputs[0])
    wn = n.new('ShaderNodeTexWhiteNoise')
    wn.noise_dimensions = '1D'
    l.new(fl.outputs[0], wn.inputs['W'])
    mix_in(mat, ranged(mat, wn.outputs['Value'], 0.3, 1.0, 0.3), '#958e7e')
    mix_in(mat, ranged(mat, noise(mat, 14.0, 1.5), 0.42, 0.58, 0.4), '#8b867b')
    mix_in(mat, ranged(mat, noise(mat, 16.0, 1.5, 1.0), 0.6, 0.7, 0.55), '#c4a06a')
    streak = n.new('ShaderNodeMath')
    streak.operation = 'MULTIPLY'
    l.new(ranged(mat, noise(mat, 4.0, 30.0), 0.57, 0.66, 0.85), streak.inputs[0])
    l.new(ranged(mat, noise(mat, 12.0, 2.0), 0.35, 0.5, 1.0), streak.inputs[1])
    mix_in(mat, streak.outputs[0], '#4b4741')
    return cavity(mat, 0.06, 0.25)                                       # deep shadow in the chimneys


M['dlRock'] = dolomite('dlRock', '#b1ab99', '#bdb7a5')
M['dlRockLow'] = dolomite('dlRockLow', '#aaa496', '#b4ae9f')
M['dlMeadow'] = material('dlMeadow', '#6e8545', 0.95, vary='#7a8f4e', vary_scale=14, bump=0.9, bump_scale=900)
mix_in(M['dlMeadow'], ranged(M['dlMeadow'], noise(M['dlMeadow'], 9.0), 0.55, 0.68, 0.55), '#a4a56f')        # paler, drier patches
mix_in(M['dlMeadow'], ranged(M['dlMeadow'], noise(M['dlMeadow'], 5.0), 0.58, 0.7, 0.45), '#4f6835')         # lusher hollows
mix_in(M['dlMeadow'], ranged(M['dlMeadow'], noise(M['dlMeadow'], 0.35, 1.0, 6.0), 0.5, 0.62, 0.5), '#5a7139')   # the short grass's tufts
M['dlScree'] = cavity(material('dlScree', '#a09b90', 0.95, vary='#b3aea2', vary_scale=5, bump=1.0, bump_scale=900), 0.02, 0.6)
mix_in(M['dlScree'], ranged(M['dlScree'], noise(M['dlScree'], 0.6), 0.55, 0.65, 0.5), '#8a857b')
M['dlScree2'] = cavity(material('dlScree2', '#8f8a80', 0.95, vary='#9c978c', vary_scale=5, bump=1.0, bump_scale=900), 0.02, 0.6)
M['dlTrail'] = material('dlTrail', '#d8cfba', 0.95, vary='#cbc2ac', vary_scale=8, bump=0.4, bump_scale=600)
M['dlCut'] = cavity(material('dlCut', '#979184', 0.9, vary='#8a8477', vary_scale=8, bump=0.8, bump_scale=250), 0.02, 0.5)
M['dlCut2'] = cavity(material('dlCut2', '#827c70', 0.9, vary='#767064', vary_scale=8, bump=0.8, bump_scale=250), 0.02, 0.5)
M['dlCut3'] = cavity(material('dlCut3', '#a8a294', 0.9, vary='#9b9588', vary_scale=8, bump=0.8, bump_scale=250), 0.02, 0.5)
M['dlSoil'] = material('dlSoil', '#5b4632', 0.95, vary='#4d3b2a', vary_scale=30, bump=0.8, bump_scale=400)
M['dlLake'] = material('dlLake', '#3f8aa0', 0.05, vary='#367c92', vary_scale=10, coat=0.5)
M['dlBoulder'] = cavity(material('dlBoulder', '#b0aa9d', 0.85, vary='#9d978a', vary_scale=30, bump=0.8, bump_scale=300), 0.02, 0.5)
M['dlPine'] = material('dlPine', '#2f4a2c', 0.85, vary='#375432', vary_scale=40, bump=0.6, bump_scale=300)
M['dlSpruce'] = material('dlSpruce', '#2b4530', 0.85, vary='#33513a', vary_scale=40, bump=0.6, bump_scale=300)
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


TOWERS = (('Piccolissima', -50.0, 8.0, 5.0, 4.5, 38.0, 'point', 14, 0.0),   # name, middle, half its width and depth, height, crest,
          ('Piccola', -37.0, 12.0, 8.5, 7.0, 52.0, 'point', 11, 0.04),        # seed, how far its crest slopes across
          ('Grande', -8.0, 20.0, 16.0, 11.0, 70.0, 'flat', 12, 0.03),
          ('Ovest', 27.0, 17.0, 14.0, 10.0, 63.0, 'west', 13, -0.06))
HUT = (40.0, -42.0)
LAKE = (12.0, -58.0, 7.0)
TRAIL = [(-92.0, -38.0), (-66.0, -42.0), (-44.0, -34.0), (-24.0, -30.0), (-4.0, -26.0), (16.0, -32.0), (31.0, -38.0), (HUT[0] - 4.0, HUT[1] + 2.0)]
SPUR = [(-24.0, -30.0), (-25.0, -16.0), (-26.0, -4.0), (-26.0, 6.0)]   # the path up to the gap between the towers


def tower_d(u, v):
    """How far outside the nearest tower's foot a point is, the distance stretched out in front so the
    scree fans out forwards."""
    return min((math.hypot((u - cu) / hx, (v - cv) / hv * (0.65 if v < cv else 1.0)) - 1.0) * min(hx, hv)
               for _, cu, cv, hx, hv, _, _, _, _ in TOWERS)


def seg_d(u, v, pts):
    """How far a point is from a polyline."""
    best = 1e9
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        du, dv = u1 - u0, v1 - v0
        t = max(0.0, min(1.0, ((u - u0) * du + (v - v0) * dv) / (du * du + dv * dv)))
        best = min(best, math.hypot(u - u0 - t * du, v - v0 - t * dv))
    return best


def scree(u, v):
    """The scree banked up against the towers' feet in cones, each ribbed down its fall lines: its height
    and how far up a rib the point is."""
    z, ribbed = 0.0, 0.0
    for _, cu, cv, hx, hv, _, _, _, _ in TOWERS:
        du, dv = (u - cu) / hx, (v - cv) / hv
        d = (math.hypot(du, dv * (0.65 if dv < 0.0 else 1.0)) - 1.0) * min(hx, hv)
        if d < 32.0:
            q = math.hypot(du, dv) + 1e-6
            rib = mnoise.noise(Vector((3.0 * du / q, 3.0 * dv / q, 0.03 * d + cu)))
            zt = (8.0 + 2.5 * rib) * (1 - sst(-2.0, 32.0, d)) ** 1.8
            if zt > z:
                z, ribbed = zt, rib
    return z, ribbed


def height(u, v):
    z = 3.0 + 6.0 * sst(-70.0, 20.0, v) + 1.5 * nz2(u, v, 0.03, 1.0) + 0.5 * nz2(u, v, 0.1, 2.0) + scree(u, v)[0]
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
    zs, rib = scree(u, v)
    if zs > 3.0 + 2.5 * nz2(u, v, 0.06, 4.0):                            # the scree, streaked down its ribs, the meadow
        return 7 if rib > 0.15 else 1                                     # reaching up between its fans
    return 2 if nz2(u, v, 0.12, 5.0) > 0.42 else 0


def side(z, x, y):
    """Soil under the turf; below it beds of rock of three shades, dipping a little and wavy."""
    if z > world_h(x, y) - 1.5 * S:
        return 5
    u, v = uv(x / S, y / S)
    return (4, 8, 9, 8, 4, 9)[int((z / S + 0.04 * u) / 1.3 + 1.5 * nz2(u, v, 0.04, 6.0) + 20.0) % 6]


land = ground_tile(world_h, [M['dlMeadow'], M['dlScree'], M['dlRockLow'], M['dlTrail'], M['dlCut'], M['dlSoil'], M['dlLake'], M['dlScree2'], M['dlCut2'], M['dlCut3']],
                   pick, rings=360, segs=1100, side=side, side_rows=40)
K = Kit(PL)


# ------------------------------------------------------------------ the three towers
def tower(name, cu, cv, hx, hv, H, crest, seed, lean, base=None):
    """A tower of dolomite: an angular block in plan, wider than deep, with sharp arêtes at its corners and
    flat sheer faces between, cut from foot to crest by deep chimneys and by shallower flutes that run part
    of the way, stepping back at ledges that run part of the way round, the bands between them jutting out
    or set back a little; its crest broad and craggy ('flat'); or such a body with a jagged pointed summit
    on it and a pinnacle beside ('point'); or one stepping down to the west, on the right ('west'); or, for
    the points and pinnacles, tapering to a tip ('spire'). The crest slopes by `lean` across the tower;
    `base` is the height of its foot, if not on the ground."""
    z0 = base if base is not None else min(height(cu + hx * math.cos(a), cv + hv * math.sin(a)) for a in (k * math.pi / 6 for k in range(12))) - 1.5
    if crest == 'point':
        tower(name, cu, cv, hx, hv, 0.72 * H, 'flat', seed, lean, z0)
        tower(name + 'Top', cu + 0.12 * hx, cv + 0.1 * hv, 0.6 * hx, 0.6 * hv, 0.36 * H, 'spire', seed + 50, 0.0, z0 + 0.6 * H)
        tower(name + 'Spire', cu - 0.55 * hx, cv - 0.25 * hv, 0.3 * hx, 0.3 * hv, 0.32 * H, 'spire', seed + 60, 0.0, z0 + 0.56 * H)
        return
    if crest == 'west':
        tower(name, cu - 0.2 * hx, cv, 0.8 * hx, hv, H, 'flat', seed, lean, z0)
        tower(name + 'Step', cu + 0.55 * hx, cv + 0.05 * hv, 0.42 * hx, 0.9 * hv, 0.84 * H, 'flat', seed + 70, -0.05, z0)
        tower(name + 'Step2', cu + 0.85 * hx, cv + 0.1 * hv, 0.25 * hx, 0.75 * hv, 0.66 * H, 'flat', seed + 80, -0.05, z0)
        return
    sr = random.Random(seed)
    N = 180
    k_ = min(1.0, min(hx, hv) / 12.0)                                    # flutes and ledges shallower on a narrow block
    flutes = [(sr.uniform(0.0, 2 * math.pi), sr.uniform(0.05, 0.09), k_ * sr.uniform(3.0, 5.0), sr.uniform(-0.1, 0.1), sr.uniform(0.75, 1.1))
              for _ in range(5)]
    for _ in range(28):
        b = sr.uniform(-0.1, 0.6)
        flutes.append((sr.uniform(0.0, 2 * math.pi), sr.uniform(0.04, 0.08), k_ * sr.uniform(0.5, 1.4), b, b + sr.uniform(0.25, 0.7)))
    tc = 0.93 if crest == 'flat' else 0.45
    corners = [(r * math.cos(a), r * math.sin(a)) for a, r in                # the plan: a broad north face, chamfered corners
               ((math.radians(d + sr.uniform(-6.0, 6.0)), sr.uniform(0.96, 1.06)) for d in (20, 75, 105, 160, 195, 228, 312, 345))]

    def reach_of(ca, sa):
        """How far the plan reaches along the direction (ca, sa)."""
        best = 9.0
        for (x0, y0), (x1, y1) in zip(corners, corners[1:] + corners[:1]):
            ex, ey = x1 - x0, y1 - y0
            den = ca * ey - sa * ex
            if abs(den) > 1e-9 and -1e-6 <= (x0 * sa - y0 * ca) / den <= 1.0 + 1e-6 and (x0 * ey - y0 * ex) / den > 0.0:
                best = min(best, (x0 * ey - y0 * ex) / den)
        return best

    R = [reach_of(math.cos(2 * math.pi * k / N), math.sin(2 * math.pi * k / N)) for k in range(N)]
    ledges = [(0.1 + 0.125 * j + sr.uniform(-0.04, 0.04), k_ * sr.uniform(0.5, 1.3), sr.uniform(0.0, 100.0)) for j in range(7)]
    if crest == 'flat':                                                  # and the crown's broken edge
        ledges += [(tc + 0.015 * j + sr.uniform(0.0, 0.01), k_ * sr.uniform(1.0, 2.0), sr.uniform(0.0, 100.0)) for j in range(3)]
    teeth = 3.5 if crest == 'flat' else 2.0

    def ring_at(t):
        """The tower's outline `t` of the way up."""
        sh = 1.0 + 0.04 * (1 - sst(0.0, 0.12, t)) - 0.06 * t
        if t > tc:
            q = (t - tc) / (1 - tc)
            sh *= 1 - 0.15 * q ** 1.3 if crest == 'flat' else 1 - 0.8 * q ** 0.9
        band = sum(1 for L, _, _ in ledges if t > L + 0.35 / H)
        pts = []
        for k in range(N):
            a = 2 * math.pi * k / N
            ca, sa = math.cos(a), math.sin(a)
            s_ = sh * R[k] * (1 + 0.02 * mnoise.noise(Vector((ca * 1.3, sa * 1.3, seed))))
            m = max(dp * max(0.0, 1 - abs((a - fa + math.pi) % (2 * math.pi) - math.pi) / hw) ** 1.5 * sst(b, b + 0.06, t) * (1 - sst(e - 0.06, e, t))
                    for fa, hw, dp, b, e in flutes)
            m += sum(st * sst(L, L + 0.7 / H, t) * sst(0.0, 0.35, mnoise.noise(Vector((ca * 1.5, sa * 1.5, ls)))) for L, st, ls in ledges)
            m += 0.35 * mnoise.noise(Vector((ca * 2.0, sa * 2.0, seed + 3.1 * band))) + 0.2 * mnoise.noise(Vector((ca * 7.0, sa * 7.0, seed + 0.3 * t * H)))
            m += 0.2 * mnoise.noise(Vector((ca * 9.0, sa * 9.0, seed + 0.08 * t * H)))          # ribs and pillars, wandering as they rise
            u, v = cu + max(0.3 * hx * s_, hx * s_ - m) * ca, cv + max(0.3 * hv * s_, hv * s_ - m) * sa
            z = t * H + teeth * sst(tc, 1.0, t) * max(0.0, mnoise.noise(Vector((ca * 6.0, sa * 6.0, seed + 9.0))))
            pts.append(P(u, v, z0 + z + lean * z * (u - cu) / hx))
        return pts

    ts = {k * 1.3 / H for k in range(int(tc * H / 1.3) + 1)} | {tc + k * 0.6 / H for k in range(int((0.97 - tc) * H / 0.6) + 1)}
    for L, _, _ in ledges:
        ts |= {L, L + 0.7 / H}
    bm = bmesh.new()
    rings = [[bm.verts.new(p) for p in ring_at(t)] for t in sorted(t for t in ts if t <= 0.97)]
    c = sum((v_.co for v_ in rings[-1]), Vector()) / N
    top = [sum((rings[-1][(k + j) % N].co for j in range(-9, 10)), Vector()) / 19 for k in range(N)]   # its notches smoothed away
    lift = 0.03 * H + 0.4 * teeth                                        # how far the tip stands above the top ring
    if crest == 'flat':                                                  # a broad summit strewn with crags, sloping with the crest
        for f_, rise in ((0.8, 0.8), (0.6, 1.3), (0.4, 1.6), (0.2, 1.8)):
            ring = []
            for p_ in top:
                co = c + (p_ - c) * f_
                ring.append(bm.verts.new(co + Vector((0.0, 0.0, S * (rise + teeth * max(0.0, mnoise.noise(co / S * 0.15 + Vector((0.0, 0.0, seed)))))))))
            rings.append(ring)
        lift = 1.8
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(N):
            j = (k + 1) % N
            bm.faces.new((a_[k], a_[j], b_[j], b_[k]))
    bm.faces.new(list(reversed(rings[0])))
    apex = bm.verts.new(c + Vector((0.0, 0.0, lift * S)))
    for k in range(N):
        bm.faces.new((rings[-1][k], rings[-1][(k + 1) % N], apex))
    finish(f'dlTower{name}', bm, M['dlRock'], smooth_sides=False)


for spec in TOWERS:
    tower(*spec)


# ------------------------------------------------------------------ boulders, dwarf pines and spruces
ICO = bmesh.new()
bmesh.ops.create_icosphere(ICO, subdivisions=1, radius=1.0)
ICO.verts.index_update()
ICO_V = [v.co.copy() for v in ICO.verts]
ICO_F = [[v.index for v in f.verts] for f in ICO.faces]
ICO.free()


def boulder(bm, u, v, r, sr, sz):
    """An angular block of rock about `r` metres across and `sz` of that high, half sunk in the ground."""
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


def spruce(bm, trunks, u, v, h, sr):
    """A spruce: a short trunk and tiers of drooping, ragged boughs narrowing to the tip."""
    z = height(u, v)
    ring0 = [trunks.verts.new(P(u + 0.35 * math.cos(j * math.pi / 3), v + 0.35 * math.sin(j * math.pi / 3), z - 0.3)) for j in range(6)]
    ring1 = [trunks.verts.new(P(u + 0.25 * math.cos(j * math.pi / 3), v + 0.25 * math.sin(j * math.pi / 3), z + 2.0)) for j in range(6)]
    for j in range(6):
        trunks.faces.new((ring0[j], ring0[(j + 1) % 6], ring1[(j + 1) % 6], ring1[j]))
    for i in range(7):
        f = i / 7
        zb = z + 1.2 + f * (h - 2.5)
        r = 2.6 * (1 - f) + 0.5
        ring = []
        for j in range(16):
            a = j * math.pi / 8 + sr.uniform(-0.1, 0.1)
            rr = r * (1.0 - 0.28 * (j % 2))                          # bough tips drooping, the notches between them tucked in
            ring.append(bm.verts.new(P(u + rr * math.cos(a), v + rr * math.sin(a), zb - 0.35 * (1 - j % 2))))
        tip = bm.verts.new(P(u, v, zb + 2.6 * h / 11.0))
        for j in range(16):
            bm.faces.new((ring[j], ring[(j + 1) % 16], tip))
        bm.faces.new(list(reversed(ring)))


RB = bmesh.new()
br = random.Random(3001)
for k in range(170):                                                   # fallen blocks on the scree, boulders in the meadow
    u, v = br.uniform(-90.0, 90.0), br.uniform(-90.0, 60.0)
    d = tower_d(u, v)
    if PL.r(*xy(u, v)) > PL.reach - 4.0 or d < 0.5 or min(seg_d(u, v, TRAIL), seg_d(u, v, SPUR)) < 2.0:
        continue
    if math.hypot(u - HUT[0], v - HUT[1]) < 16.0 or math.hypot(u - LAKE[0], v - LAKE[1]) < LAKE[2] + 1.5:
        continue
    boulder(RB, u, v, br.uniform(0.8, 2.6) if d < 20.0 else br.uniform(0.5, 1.4), br, br.uniform(0.45, 0.75))
placed = 0
while placed < 24:                                                     # outcrops of bedrock breaking through the meadow
    u, v = br.uniform(-90.0, 90.0), br.uniform(-90.0, 0.0)
    if PL.r(*xy(u, v)) > PL.reach - 7.0 or scree(u, v)[0] > 2.0 or min(seg_d(u, v, TRAIL), seg_d(u, v, SPUR)) < 5.0:
        continue
    if math.hypot(u - HUT[0], v - HUT[1]) < 18.0 or math.hypot(u - LAKE[0], v - LAKE[1]) < LAKE[2] + 4.0:
        continue
    for j in range(br.randint(3, 5)):
        boulder(RB, u + br.uniform(-2.5, 2.5), v + br.uniform(-2.0, 2.0), br.uniform(1.0, 2.2), br, br.uniform(0.28, 0.4))
    placed += 1
finish('dlBoulders', RB, M['dlBoulder'], smooth_sides=False)
PINES = []
placed = 0
while placed < 50:                                                     # mats of dwarf pine on the meadow
    u, v = rng.uniform(-90.0, 90.0), rng.uniform(-90.0, 0.0)
    if PL.r(*xy(u, v)) > PL.reach - 5.0 or scree(u, v)[0] > 3.0 or min(seg_d(u, v, TRAIL), seg_d(u, v, SPUR)) < 3.0:
        continue
    if math.hypot(u - HUT[0], v - HUT[1]) < 16.0 or math.hypot(u - LAKE[0], v - LAKE[1]) < LAKE[2] + 2.0:
        continue
    for j in range(rng.randint(5, 9)):
        pu, pv = u + rng.uniform(-3.0, 3.0), v + rng.uniform(-2.5, 2.5)
        r = rng.uniform(0.9, 1.6)
        PINES.append((P(pu, pv, height(pu, pv) + 0.3 * r), r * S, 0.55))
    placed += 1
blob_cloud('dlPines', M['dlPine'], PINES, subdivisions=2)
SP, TRUNKS = bmesh.new(), bmesh.new()
for u, v, h in ((-72.0, -40.0, 12.0), (-66.0, -50.0, 10.0), (-56.0, -62.0, 11.0), (-34.0, -74.0, 9.5), (56.0, -60.0, 11.0), (64.0, -48.0, 12.5),
                (72.0, -30.0, 10.0)):
    spruce(SP, TRUNKS, u, v, h, rng)
finish('dlSpruceTrunks', TRUNKS, M['dlBark'], smooth_sides=True)
finish('dlSpruces', SP, M['dlSpruce'], smooth_sides=False)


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
for u, v in ((-70.0, -41.0), (-52.0, -37.0), (-40.0, -33.0), (-18.0, -29.0), (-12.0, -27.5), (4.0, -27.0), (22.0, -34.0), (-25.0, -17.0), (-26.0, -5.0)):
    spots.append((*xy(u, v), height(u, v)))
spots += [(x, y, gz + 0.25) for x, y in TERRACE[::2]]
K.people(spots, PL.people_scale(), seed=2999)
K.build({'stone': M['dlStone'], 'wood': M['dlWood'], 'roof': M['dlRoof'], 'trim': M['dlTrim'], 'glass': M['dlGlass'], 'table': M['dlTable'],
         'white': M['dlWhite']})
render('dolomites')
