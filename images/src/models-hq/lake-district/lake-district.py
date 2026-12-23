# The Lake District in the high-quality look (hq.py, parts.py), laid out in metres, as a museum model cut
# from a lake shore like Derwentwater's: the lake across the middle, clear, the pebbles showing through it
# in the shallows and darkening to deep water, cut flat at both sides; a wooden jetty on its piles from the
# pebble shore, rowing boats moored along it and one drawn up on the shore, and a lake steamer with a real
# hull, its saloon, funnel and upper deck with passengers, steaming along the lake; on the near shore green
# fields walled with grey dry-stone walls, Herdwick sheep, grey with white faces, grazing them, a lane down
# to the jetty, and a whitewashed cottage with a slate roof, its chimneys and porch, among oaks; on the far
# shore a fringe of oaks and the intake wall, and above it the low fell slopes, cut museum-style, bracken
# and grass with outcrops of rock, a gill tumbling down them to the lake and a path climbing them, with
# walkers and a few sheep.
# The ground is one piece with the base (ground_tile): its side cut through beds of slate under the soil,
# the lake running out over the edge at both sides.
# Run: blender -b --factory-startup -P lake-district.py -- lake-district-1024.png 1024 lake-district.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise

setup(base=False)
PL = Plan(0.0215)
S = PL.S
rng = random.Random(1951)                      # the year the Lake District became a national park

WATER = 1.2                                    # the lake's surface over the base
COTTAGE = (-14.25, -45.65, -2.75, -39.15)      # the cottage's walls on the base (x0, y0, x1, y1), its ridge along x
COTTAGE_UV = (24.0, -36.0)                     # its middle on the plan
JETTY = (-8.0, -17.5, 18.5)                    # where the jetty leaves the shore, and how far it runs out
LANE = [(12.0, -66.0), (16.0, -52.0), (17.0, -44.0), (8.0, -28.0), (-2.0, -21.0), (-6.0, -18.5)]
GILL = [(-19.0, 62.0), (-16.5, 56.0), (-17.5, 50.0), (-14.5, 44.0), (-16.5, 38.0), (-13.0, 31.0), (-14.0, 24.0), (-12.0, 17.0)]
FELL_PATH = [(20.0, 19.0), (14.0, 30.0), (24.0, 38.0), (16.0, 46.0), (25.0, 55.0)]
WAKE = (34.0, 2.0)                             # the steamer's stern, its wake spreading behind it
HUMPS = ((-38.0, 50.0, 18.0, 12.0), (4.0, 60.0, 22.0, 16.0), (38.0, 48.0, 16.0, 10.0))   # the fells' rounded shoulders: where, how broad, how high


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
    mix_in(mat, ranged(mat, noise(mat, 0.35, 1.0, 6.0), 0.5, 0.62, 0.4), lush)
    return mat


def pebbles(name, base, light, dark, coat=0.0):
    """Rounded pebbles, grey and buff, each its own shade."""
    mat = material(name, base, 0.8 if coat == 0.0 else 0.15, vary=light, vary_scale=500, bump=0.9, bump_scale=1400, coat=coat)
    mix_in(mat, ranged(mat, noise(mat, 0.12, 1.0, 1.0), 0.55, 0.65, 0.6), dark)
    return mat


M['ldField'] = grass('ldField', '#5f9139', '#6c9c42', '#8ea651', '#4b7a2e')
M['ldFell'] = grass('ldFell', '#728a45', '#7f9450', '#94965c', '#5e7638')
M['ldBracken'] = grass('ldBracken', '#8a7141', '#977d4a', '#a08a58', '#7a6338')
M['ldRock'] = cavity(material('ldRock', '#6a6d70', 0.85, vary='#7a7c7d', vary_scale=12, bump=0.8, bump_scale=400), 0.03, 0.5)
M['ldScree'] = pebbles('ldScree', '#7d7d79', '#8b8a84', '#5f605e')
M['ldPebbles'] = pebbles('ldPebbles', '#a49d8f', '#b3ab9b', '#7d776c')
M['ldShallow'] = pebbles('ldShallow', '#7d9284', '#8a9d8d', '#5c7266', coat=0.6)
M['ldLake'] = material('ldLake', '#3f7783', 0.05, vary='#4a8590', vary_scale=8, bump=0.1, bump_scale=60, coat=0.6)
M['ldDeep'] = material('ldDeep', '#2c5a6c', 0.05, vary='#336477', vary_scale=8, bump=0.1, bump_scale=60, coat=0.6)
M['ldLane'] = material('ldLane', '#a2998a', 0.95, vary='#958c7d', vary_scale=40, bump=0.6, bump_scale=900)
M['ldWakeWater'] = material('ldWakeWater', '#a8c6c8', 0.2, vary='#c4dadb', vary_scale=30, coat=0.5)
M['ldFoam'] = material('ldFoam', '#eef2f1', 0.5, vary='#dfe6e5', vary_scale=40)
M['ldSoil'] = material('ldSoil', '#4a3a2c', 0.95, vary='#3f3226', vary_scale=30, bump=0.8, bump_scale=400)
M['ldSlate1'] = cavity(material('ldSlate1', '#5c6166', 0.9, vary='#555a5f', vary_scale=8, bump=0.8, bump_scale=250), 0.02, 0.5)
M['ldSlate2'] = cavity(material('ldSlate2', '#6d6b65', 0.9, vary='#64625d', vary_scale=8, bump=0.8, bump_scale=250), 0.02, 0.5)
M['ldSlate3'] = cavity(material('ldSlate3', '#4f575a', 0.9, vary='#495053', vary_scale=8, bump=0.8, bump_scale=250), 0.02, 0.5)
M['ldLakeCut'] = material('ldLakeCut', '#2a5260', 0.3, coat=0.3)
M['ldWall'] = cavity(material('ldWall', '#7b7e80', 0.9, vary='#686c6f', vary_scale=60, bump=1.0, bump_scale=700), 0.02, 0.5)
M['ldWhite'] = material('ldWhite', '#ecebe4', 0.8, vary='#e2e0d8', vary_scale=20, bump=0.2, bump_scale=300)
M['ldSlateRoof'] = material('ldSlateRoof', '#4d545a', 0.7, vary='#575e64', vary_scale=30, bump=0.4, bump_scale=400)
M['ldTrim'] = material('ldTrim', '#34373a', 0.6)
M['ldDoor'] = material('ldDoor', '#2f5a3f', 0.5)
M['ldGlass'] = material('ldGlass', '#3a4a55', 0.08, coat=0.8)
M['ldOak'] = material('ldOak', '#4c7631', 0.85, vary='#58823a', vary_scale=40, bump=0.6, bump_scale=300)
M['ldOakDark'] = material('ldOakDark', '#3f6429', 0.85, vary='#4a7031', vary_scale=40, bump=0.6, bump_scale=300)
M['ldBark'] = material('ldBark', '#4a3d31', 0.9)
M['ldWool'] = material('ldWool', '#79746d', 0.95, vary='#86817a', vary_scale=60, bump=0.8, bump_scale=900)
M['ldFace'] = material('ldFace', '#e8e6df', 0.8)
M['ldDeck'] = material('ldDeck', '#8a7556', 0.85, vary='#7d6a4d', vary_scale=30, bump=0.2, bump_scale=300)
M['ldPile'] = material('ldPile', '#5b4936', 0.85)
M['ldHullGreen'] = material('ldHullGreen', '#2f4a3c', 0.4, coat=0.4)
M['ldVarnish'] = material('ldVarnish', '#7a5232', 0.35, coat=0.5)
M['ldBoatGreen'] = material('ldBoatGreen', '#3d6b4f', 0.4, coat=0.4)
M['ldBoatBlue'] = material('ldBoatBlue', '#3e6488', 0.4, coat=0.4)
M['ldInside'] = material('ldInside', '#a58a62', 0.7)
M['ldCream'] = material('ldCream', '#efe8d6', 0.5, coat=0.2)
M['ldFunnel'] = material('ldFunnel', '#d8c27e', 0.5, coat=0.2)
M['ldBlack'] = material('ldBlack', '#2e2e2e', 0.5)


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


# ------------------------------------------------------------------ the ground: the near shore and its fields, the lake, the far shore and the fells
def near_v(u):
    """Where the near shore's waterline runs, `u` metres across."""
    return -16.0 + 4.5 * math.sin(0.045 * u + 0.5) + 1.5 * mnoise.noise(Vector((u * 0.05, 0.0, 3.0)))


def far_v(u):
    """Where the far shore's waterline runs."""
    return 16.0 + 4.0 * math.sin(0.05 * u + 2.0) + 1.5 * mnoise.noise(Vector((u * 0.05, 0.0, 4.0)))


def fell(u, v, d):
    """The fells rising from the far shore, `d` metres back from it: a broad climb, rounded shoulders,
    the gill's groove down them."""
    z = 6.0 * sst(4.0, 36.0, d) + sum(h * math.exp(-((u - hu) ** 2 + (v - hv) ** 2) / (r * r)) for hu, hv, r, h in HUMPS) * sst(4.0, 20.0, d)
    z += 1.2 * nz2(u, v, 0.05, 5.0) * sst(4.0, 12.0, d)
    return z - 1.6 * (1 - sst(0.8, 3.5, seg_d(u, v, GILL))) * sst(2.0, 6.0, d)


def height(u, v):
    vn, vf = near_v(u), far_v(u)
    n = 0.4 * nz2(u, v, 0.05, 1.0) + 0.15 * nz2(u, v, 0.25, 2.0)
    if v < vn:                                                          # the pebble shore, then the fields rising gently to the front
        d = vn - v
        z = WATER + 0.9 * sst(0.0, 5.0, d) + 2.0 * sst(5.0, 40.0, d) + n * sst(3.0, 8.0, d)
        cu, cv = COTTAGE_UV
        dc = math.hypot(u - cu, v - cv)
        if dc < 16.0:                                                   # levelled for the cottage
            z += (WATER + 2.4 - z) * (1 - sst(9.0, 16.0, dc))
        return z
    if v > vf:                                                          # the far shore, then the fells
        d = v - vf
        return WATER + 0.8 * sst(0.0, 4.0, d) + fell(u, v, d) + n * sst(3.0, 8.0, d)
    return WATER


COTTAGE_Z = height(*COTTAGE_UV)


def world_h(x, y):
    return height(*uv(x / S, y / S)) * S


def pick(z, nz, x, y):
    u, v = uv(x / S, y / S)
    vn, vf = near_v(u), far_v(u)
    if vn <= v <= vf:                                                   # the lake: clear over the pebbles in the shallows, darkening out
        du, off = u - WAKE[0], abs(v - WAKE[1])
        if 0.0 < du < 22.0 and (abs(off - 1.6 - 0.36 * du) < 0.3 + 0.02 * du or off < 0.9 + 0.05 * du and du < 12.0) and nz2(u, v, 0.4, 15.0) > -0.25:
            return 16                                                   # the steamer's wake: its two arms and the churned water behind it
        d = min(v - vn, vf - v) + 1.5 * nz2(u, v, 0.15, 6.0)
        return 15 if d < 2.5 else 10 if d < 8.0 else 11
    d = vn - v if v < vn else v - vf
    if d < 3.0 + 1.5 * nz2(u, v, 0.2, 7.0):
        return 5                                                        # the pebble shores
    if v < vn:
        if seg_d(u, v, LANE) < 1.4 + 0.3 * nz2(u, v, 0.5, 8.0):
            return 12
        return 0
    if seg_d(u, v, GILL) < 0.6 + 0.2 * nz2(u, v, 0.5, 12.0) and d > 3.0:
        return 13 if nz < 0.72 and nz2(u, v, 0.4, 13.0) > 0.1 else 10   # the gill, white where it tumbles over a step
    if seg_d(u, v, FELL_PATH) < 0.45 + 0.15 * nz2(u, v, 0.5, 14.0):
        return 12
    if nz < 0.7:
        return 3
    if d > 14.0 and nz2(u, v, 0.09, 9.0) + 0.35 * nz2(u, v, 0.35, 10.0) > 0.12:
        return 2                                                        # bracken
    if nz < 0.8 and nz2(u, v, 0.15, 11.0) > 0.35:
        return 4                                                        # scree below the crags
    return 1 if d > 9.0 else 0


def side(z, x, y):
    """Soil under the turf; below it beds of slate of three shades; the lake's cut where it leaves."""
    u, v = uv(x / S, y / S)
    top = world_h(x, y)
    if near_v(u) <= v <= far_v(u) and z > top - 1.6 * S:
        return 14
    if z > top - 1.3 * S:
        return 6
    zm = z / S + 1.5 * nz2(u, v, 0.05, 6.0)
    return (7, 8, 9, 8, 7, 9, 8, 7, 9)[sum(1 for b in (-1.0, 1.5, 3.0, 6.5, 9.0, 13.5, 17.0, 22.0) if zm > b)]


land = ground_tile(world_h, [M['ldField'], M['ldFell'], M['ldBracken'], M['ldRock'], M['ldScree'], M['ldPebbles'], M['ldSoil'], M['ldSlate1'],
                             M['ldSlate2'], M['ldSlate3'], M['ldLake'], M['ldDeep'], M['ldLane'], M['ldFoam'], M['ldLakeCut'],
                             M['ldShallow'], M['ldWakeWater']], pick, rings=360, segs=1100, side=side, side_rows=60)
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
        self.u, self.v, self.z0, self.k, self.heading = u, v, z0, k, heading
        self.fu, self.fv = math.cos(heading), math.sin(heading)

    def uv(self, s, a):
        k = self.k
        return self.u - self.fu * s * k - self.fv * a * k, self.v - self.fv * s * k + self.fu * a * k

    def p(self, s, a, z):
        return P(*self.uv(s, a), self.z0 + z * self.k)

    def box(self, role, s0, s1, a0, a1, z0, z1):
        """A box square to the frame, from s0 to s1 along, a0 to a1 across, z0 to z1 up."""
        K.turned_box(role, *xy(*self.uv((s0 + s1) / 2, (a0 + a1) / 2)), (s1 - s0) * self.k, (a1 - a0) * self.k,
                     self.z0 + z0 * self.k, self.z0 + z1 * self.k, self.heading - math.pi / 4)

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
        pipe(LIMBS.setdefault(key, bmesh.new()), [self.p(*q) for q in pts], r0 * self.k, r1 * self.k, sides)

    def dot(self, key, q, r, squat=1.0):
        DOTS.setdefault(key, []).append((self.p(*q), r * self.k * S, squat))


def hull(name, F, L, B, D, paint, open_=True, top='ldInside'):
    """A boat's hull in the frame F, its bow at the frame's front: a transom stern, a full middle and a
    sharp bow sheering up; open, with its gunwales and the boards inside, or decked over."""
    rings = []
    for i in range(15):
        t = i / 14                                                      # 0 at the stern, 1 at the bow
        b = max(0.03, 0.5 * B * (0.8 + 0.2 * sst(0.0, 0.4, t)) * math.sqrt(max(0.0, 1.0 - (max(0.0, t - 0.5) / 0.5) ** 2)))
        sh = D * (1.0 + 0.35 * t ** 3)
        kz = -0.4 * D * (1.0 - 0.6 * t)
        ring = [(-b, sh), (-0.96 * b, 0.45 * sh), (-0.6 * b, 0.25 * kz), (0.0, kz), (0.6 * b, 0.25 * kz), (0.96 * b, 0.45 * sh), (b, sh)]
        if open_:
            ring += [(0.85 * b, sh), (0.55 * b, 0.35 * sh), (-0.55 * b, 0.35 * sh), (-0.85 * b, sh)]
        rings.append([F.p(L * (1 - t), a, z) for a, z in ring])
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for a_, b_ in zip(vs, vs[1:]):
        for j in range(n):
            f = bm.faces.new((a_[j], a_[(j + 1) % n], b_[(j + 1) % n], b_[j]))
            f.material_index = 0 if j < 6 else 1
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])
    multi(name, bm, [M[paint], M[top]], smooth=True)


# ------------------------------------------------------------------ the dry-stone walls
ICO = bmesh.new()
bmesh.ops.create_icosphere(ICO, subdivisions=1, radius=1.0)
ICO.verts.index_update()
ICO_V = [v.co.copy() for v in ICO.verts]
ICO_F = [[v.index for v in f.verts] for f in ICO.faces]
ICO.free()


def stone(bm, u, v, z, r, sr, sz):
    """An angular stone about `r` metres across and `sz` of that high, its middle at height z."""
    a = sr.uniform(0.0, math.pi)
    ca, sa = math.cos(a), math.sin(a)
    sx, sy = sr.uniform(0.8, 1.2), sr.uniform(0.6, 1.0)
    vs = []
    for c in ICO_V:
        x_, y_ = (c.x * sx + sr.uniform(-0.2, 0.2)) * r, (c.y * sy + sr.uniform(-0.2, 0.2)) * r
        vs.append(bm.verts.new(P(u + x_ * ca - y_ * sa, v + x_ * sa + y_ * ca, z + (c.z * sz + sr.uniform(-0.15, 0.15)) * r)))
    for f in ICO_F:
        bm.faces.new([vs[i] for i in f])


def along(pts, step):
    """Points every `step` metres or so along a polyline."""
    out = []
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        n = max(1, round(math.hypot(u1 - u0, v1 - v0) / step))
        out += [(u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * i / n) for i in range(n)]
    return out + [pts[-1]]


WALL, CAPS = bmesh.new(), bmesh.new()


def wall(pts):
    """A dry-stone wall along a polyline over the ground: battered, wider at its foot, a row of upright
    capstones along its top."""
    run = along(pts, 0.6)
    rows = []
    for i, (u, v) in enumerate(run):
        (u0, v0), (u1, v1) = run[max(i - 1, 0)], run[min(i + 1, len(run) - 1)]
        L = math.hypot(u1 - u0, v1 - v0)
        nu, nv = -(v1 - v0) / L, (u1 - u0) / L
        z = height(u, v)
        rows.append([WALL.verts.new(P(u + o * nu, v + o * nv, z + h)) for o, h in ((-0.4, -0.3), (-0.24, 1.15), (0.24, 1.15), (0.4, -0.3))])
        stone(CAPS, u, v, z + 1.3, rng.uniform(0.26, 0.34), rng, rng.uniform(0.5, 0.8))
    for a_, b_ in zip(rows, rows[1:]):
        for j in range(3):
            WALL.faces.new((a_[j], a_[j + 1], b_[j + 1], b_[j]))
    WALL.faces.new(rows[0])
    WALL.faces.new(list(reversed(rows[-1])))


WALLS = [[(-56.0, -25.0), (-36.0, -27.0), (-12.0, -27.0)], [(-36.0, -27.0), (-38.0, -52.0)], [(-12.0, -27.0), (-10.0, -42.0), (4.0, -50.0), (6.0, -66.0)],
         [(20.0, -46.0), (46.0, -40.0)], [(u, far_v(u) + 10.0 + 2.0 * math.sin(u * 0.1)) for u in range(-46, 43, 6)],
         [(-24.0, far_v(-24.0) + 10.0), (-28.0, 40.0), (-26.0, 54.0)]]
for w in WALLS:
    wall(w)
finish('ldWalls', WALL, M['ldWall'], smooth_sides=False)
finish('ldCapstones', CAPS, M['ldWall'], smooth_sides=False)


# ------------------------------------------------------------------ the cottage: whitewashed, slate-roofed, its chimneys and porch
def cottage(x0, y0, x1, y1, h, zb):
    """A two-storey cottage standing on the ground at zb: whitewashed walls on a dark plinth, its windows
    and door in dark surrounds on the front, a slate roof gabled along x, a chimney on each gable, and a
    slate-roofed porch over its door."""
    K.box('white', x0, y0, x1, y1, zb - 0.6, zb + h)
    K.band('trim', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], zb - 0.6, zb + 0.5, 0.08)
    n = max(1, int((x1 - x0) / 2.8))
    door_x = x0 + (x1 - x0) * (n // 2 + 0.5) / n
    for f in range(2):
        for k in range(n):
            px = x0 + (x1 - x0) * (k + 0.5) / n
            if f == 0 and k == n // 2:                                  # the door, in the porch
                continue
            K.window(px, y0, zb + 0.9 + 2.5 * f, 0.9, 1.2, 0.0, -1.0, frame='trim', glass='glass', depth=0.2)
    for f in range(2):                                                  # a window on each floor of the gable end
        K.window(x0, (y0 + y1) / 2, zb + 0.9 + 2.5 * f, 0.8, 1.1, -1.0, 0.0, frame='trim', glass='glass', depth=0.2)
    rise = (y1 - y0) * 0.42
    K.prism_x('roof', x0 - 0.35, x1 + 0.35, [(y0 - 0.45, zb + h - 0.05), (y1 + 0.45, zb + h - 0.05), ((y0 + y1) / 2, zb + h + rise)])
    for cx in (x0 + 0.55, x1 - 0.55):
        K.chimney(cx, (y0 + y1) / 2, zb + h + rise - 0.6, 1.6, w=0.9, role='white', cap='roof')
    K.box('white', door_x - 1.2, y0 - 1.7, door_x + 1.2, y0, zb - 0.6, zb + 2.5)
    K.opening('door', door_x, y0 - 1.7, zb, 1.0, 2.1, 0.0, -1.0, 'rect', 0.25)
    K.prism_y('roof', y0 - 1.95, y0, [(door_x - 1.45, zb + 2.45), (door_x + 1.45, zb + 2.45), (door_x, zb + 3.3)])


cottage(*COTTAGE, 5.6, COTTAGE_Z)


# ------------------------------------------------------------------ the jetty, its rowing boats, and the lake steamer
JU, JV, JL = JETTY
DECK_Z = WATER + 0.9
K.turned_box('deck', *xy(JU, JV + JL / 2), JL, 2.4, DECK_Z - 0.2, DECK_Z, math.pi / 4)
for k in range(int(JL / 2.5) + 1):                                     # its piles
    for o in (-1.05, 1.05):
        pv = JV + 0.5 + 2.5 * k
        K.turned_box('pile', *xy(JU + o, pv), 0.28, 0.28, height(JU + o, pv) - 0.8, DECK_Z + 0.5 * (k % 3 == 0), math.pi / 4)
BOATS = [(JU - 2.3, JV + 8.0, math.pi / 2, 'ldVarnish'), (JU - 2.3, JV + 12.5, -math.pi / 2, 'ldBoatGreen'), (JU - 2.3, JV + 16.8, math.pi / 2, 'ldBoatBlue'),
         (JU + 2.4, JV + 14.0, math.pi / 2 + 0.15, 'ldVarnish'), (-30.0, 2.0, 0.6, 'ldBoatGreen')]
for k, (bu, bv, hd, paint) in enumerate(BOATS):                         # moored along the jetty, and one out on the lake
    F = Frame(bu + math.cos(hd) * 2.1, bv + math.sin(hd) * 2.1, hd, WATER - 0.05)
    hull(f'ldRowingBoat{k}', F, 4.2, 1.4, 0.55, paint)
    for s in (1.4, 2.5):
        F.box('deck', s - 0.12, s + 0.12, -0.6, 0.6, 0.4, 0.48)          # its thwarts
    F.limb('ldPile', [(1.0, -0.5, 0.62), (3.6, -0.3, 0.6)], 0.04, 0.04, 5)   # its oars, shipped
    F.limb('ldPile', [(1.0, 0.5, 0.62), (3.6, 0.3, 0.6)], 0.04, 0.04, 5)
BU, BH = -20.0, 1.9                                                     # one drawn up on the shore
BV = near_v(BU) - 2.0
F = Frame(BU + math.cos(BH) * 2.1, BV + math.sin(BH) * 2.1, BH, height(BU, BV) + 0.15)
hull('ldBeachedBoat', F, 4.2, 1.4, 0.55, 'ldBoatBlue')

STEAMER = Frame(10.0, WAKE[1], math.pi, WATER - 0.05)                     # its bow, heading off down the lake to the left
hull('ldSteamerHull', STEAMER, 24.0, 5.2, 1.6, 'ldHullGreen', open_=False, top='ldDeck')
SH = [STEAMER.p(24.0 * (1 - i / 14), side_ * (0.5 * 5.2 * (0.8 + 0.2 * sst(0.0, 0.4, i / 14))
                                               * math.sqrt(max(0.0, 1.0 - (max(0.0, i / 14 - 0.5) / 0.5) ** 2)) + 0.05),
                1.6 * (1.0 + 0.35 * (i / 14) ** 3) - 0.25) for side_ in (-1, 1) for i in range(15)]
pipe(LIMBS.setdefault('ldCream', bmesh.new()), SH[:15], 0.12, 0.12, 6)     # the pale band along each side under the gunwale
pipe(LIMBS['ldCream'], SH[15:], 0.12, 0.12, 6)
STEAMER.box('cream', 6.0, 19.0, -2.0, 2.0, 1.4, 3.6)                     # the saloon, its windows all round, its roof the upper deck
STEAMER.box('glass', 6.4, 18.6, -2.05, 2.05, 2.3, 3.1)
for s in range(7, 19, 1):
    STEAMER.box('cream', s - 0.12, s + 0.12, -2.1, 2.1, 2.3, 3.1)
STEAMER.box('deck', 5.6, 19.4, -2.3, 2.3, 3.6, 3.75)
STEAMER.box('cream', 6.6, 8.6, -1.3, 1.3, 3.75, 5.5)                    # the wheelhouse
STEAMER.box('glass', 6.5, 8.7, -1.35, 1.35, 4.5, 5.1)
STEAMER.box('ldBlack', 6.4, 8.8, -1.45, 1.45, 5.5, 5.65)
rail = [(5.8, -2.2), (19.2, -2.2), (19.2, 2.2), (5.8, 2.2)]
for (s0, a0), (s1, a1) in zip(rail, rail[1:] + rail[:1]):               # the upper deck's rail
    STEAMER.limb('ldCream', [(s0, a0, 4.65), (s1, a1, 4.65)], 0.06, 0.06, 5)
    for t in (0.0, 0.25, 0.5, 0.75):
        STEAMER.limb('ldCream', [(s0 + (s1 - s0) * t, a0 + (a1 - a0) * t, 3.75), (s0 + (s1 - s0) * t, a0 + (a1 - a0) * t, 4.65)], 0.05, 0.05, 4)
STEAMER.limb('ldFunnel', [(11.0, 0.0, 3.7), (11.3, 0.0, 6.4)], 0.6, 0.55, 16)   # its funnel, raked a little, black at the top
STEAMER.limb('ldBlack', [(11.3, 0.0, 6.35), (11.36, 0.0, 6.95)], 0.57, 0.57, 16)
STEAMER.limb('ldCream', [(1.6, 0.0, 1.8), (1.8, 0.0, 7.5)], 0.08, 0.05, 6)   # its mast
FOAM = []
for side_ in (-1, 1):                                                   # the bow wave breaking
    for s in (0.6, 1.4, 2.3):
        FOAM.append((STEAMER.p(s, side_ * (0.6 + 0.5 * s), 0.07), rng.uniform(0.3, 0.45) * S, 0.3))
blob_cloud('ldBowWave', M['ldFoam'], FOAM, subdivisions=2)


# ------------------------------------------------------------------ the Herdwick sheep
AS = 1.5                                                                # drawn larger than life, as the people are, so they read beside them
WOOL = ((0.25, 0.12, 0.12, 0.62), (0.4, 0.28, 0.27, 0.64), (0.75, 0.33, 0.3, 0.63), (1.05, 0.29, 0.27, 0.62), (1.2, 0.1, 0.1, 0.6))
FACE = ((0.0, 0.05, 0.06, 0.74), (0.08, 0.09, 0.1, 0.78), (0.22, 0.11, 0.12, 0.82), (0.32, 0.07, 0.08, 0.8))
SHEEP_BM = {'ldWool': bmesh.new(), 'ldFace': bmesh.new()}


def free(u, v, m):
    """Whether a spot on land is clear of the lake, the shores, the lane, the cottage, the walls and the edge."""
    if PL.r(*xy(u, v)) > PL.reach - m or near_v(u) - 4.0 < v < far_v(u) + 4.0:
        return False
    return (seg_d(u, v, LANE) > 2.5 and math.hypot(u - COTTAGE_UV[0], v - COTTAGE_UV[1]) > 12.0 and seg_d(u, v, GILL) > 3.0
            and seg_d(u, v, FELL_PATH) > 2.0 and min(seg_d(u, v, w) for w in WALLS) > 1.5)


def sheep(u, v, hd, grazing):
    F = Frame(u, v, hd, height(u, v), AS)
    F.loft(SHEEP_BM['ldWool'], WOOL, 12, 0.85)
    dz = -0.18 * grazing                                                # its head down to the grass, or up
    F.loft(SHEEP_BM['ldFace'], [(s - 0.05, hw, hh, z + dz) for s, hw, hh, z in FACE], 12, 0.9)
    for s in (0.45, 1.0):
        for a in (-0.14, 0.14):
            F.limb('ldFace', [(s, a, 0.45), (s, a, 0.0)], 0.05, 0.045, 6)
    for a in (-0.12, 0.12):
        F.dot('ldFace', (0.22, a, 0.86 + dz), 0.05, 0.6)


placed = 0
while placed < 18:                                                     # in the fields, and a few on the fell above the intake wall
    u, v = rng.uniform(-60.0, 60.0), rng.uniform(-66.0, 60.0)
    if placed >= 13 and not v > far_v(u) + 15.0:
        continue
    if placed < 13 and not v < near_v(u):
        continue
    if free(u, v, 3.0) and height(u, v) < 14.0:
        sheep(u, v, rng.uniform(0.0, 2 * math.pi), rng.random() < 0.6)
        placed += 1
for key, bm in SHEEP_BM.items():
    finish(key + 'Sheep', bm, M[key], smooth_all=True)


# ------------------------------------------------------------------ oaks round the cottage, along the fields and the far shore; rocks on the fells
CROWN, CROWN_DARK, ROCKS = [], [], bmesh.new()


def oak(u, v, h, r):
    """An oak: a stout trunk branching into a broad round crown."""
    z = height(u, v)
    pipe(LIMBS.setdefault('ldBark', bmesh.new()), [P(u, v, z - 0.3), P(u + 0.3, v - 0.2, z + 0.45 * h)], 0.5 * r / 4.0, 0.35 * r / 4.0, 8)
    for k in range(rng.randint(7, 10)):
        a, d = rng.uniform(0.0, 2 * math.pi), rng.uniform(0.0, 0.6 * r)
        (CROWN if k % 3 else CROWN_DARK).append((P(u + d * math.cos(a), v + d * math.sin(a), z + h * rng.uniform(0.55, 0.8)),
                                                 rng.uniform(0.45, 0.65) * r * S, 0.85))


for u, v, h, r in ((40.0, -44.0, 12.0, 5.0), (12.0, -52.0, 11.0, 4.5), (34.0, -24.0, 10.0, 4.2), (-40.0, -44.0, 12.0, 5.0), (-22.0, -40.0, 10.0, 4.5),
                   (-50.0, -32.0, 11.0, 4.5)):
    oak(u, v, h, r)
placed = 0
while placed < 12:                                                     # the fringe of trees along the far shore
    u = rng.uniform(-55.0, 55.0)
    v = far_v(u) + rng.uniform(4.0, 9.0)
    if PL.r(*xy(u, v)) < PL.reach - 6.0 and seg_d(u, v, GILL) > 4.0 and seg_d(u, v, FELL_PATH) > 4.0:
        oak(u, v, rng.uniform(7.0, 10.0), rng.uniform(3.2, 4.2))
        placed += 1
placed = 0
while placed < 12:                                                     # lone hawthorns and rowans up the fellside, leaning from the wind
    u, v = rng.uniform(-55.0, 55.0), rng.uniform(28.0, 62.0)
    if PL.r(*xy(u, v)) < PL.reach - 5.0 and v > far_v(u) + 12.0 and seg_d(u, v, GILL) > 3.0 and seg_d(u, v, FELL_PATH) > 3.0:
        z, h = height(u, v), rng.uniform(3.5, 5.5)
        pipe(LIMBS.setdefault('ldBark', bmesh.new()), [P(u, v, z - 0.2), P(u + 0.5, v + 0.3, z + 0.55 * h)], 0.22, 0.14, 6)
        for k in range(rng.randint(3, 5)):
            a, d = rng.uniform(0.0, 2 * math.pi), rng.uniform(0.0, 0.8)
            CROWN_DARK.append((P(u + 0.9 + d * math.cos(a), v + 0.5 + d * math.sin(a), z + h * rng.uniform(0.7, 0.85)), rng.uniform(0.9, 1.4) * S, 0.75))
        placed += 1
blob_cloud('ldOakCrowns', M['ldOak'], CROWN, subdivisions=2)
blob_cloud('ldOakCrownsDark', M['ldOakDark'], CROWN_DARK, subdivisions=2)
placed = 0
while placed < 24:                                                     # outcrops of rock on the fells, and stones in the gill
    u, v = rng.uniform(-60.0, 60.0), rng.uniform(15.0, 66.0)
    if PL.r(*xy(u, v)) < PL.reach - 4.0 and v > far_v(u) + 16.0 and seg_d(u, v, FELL_PATH) > 3.0 and seg_d(u, v, GILL) > 2.0:
        for j in range(rng.randint(2, 4)):
            su, sv = u + rng.uniform(-2.0, 2.0), v + rng.uniform(-2.0, 2.0)
            stone(ROCKS, su, sv, height(su, sv), rng.uniform(0.9, 1.9), rng, rng.uniform(0.35, 0.55))
        placed += 1
for u, v in along(GILL, 3.0)[:-1]:
    for side_ in (-1, 1):
        stone(ROCKS, u + side_ * 1.3, v, height(u + side_ * 1.3, v), rng.uniform(0.4, 0.8), rng, rng.uniform(0.4, 0.6))
finish('ldRocks', ROCKS, M['ldRock'], smooth_sides=False)


# ------------------------------------------------------------------ people: on the jetty, the steamer's upper deck, the lane and the fell path
spots = [(*xy(JU + 0.4, JV + 15.5), DECK_Z), (*xy(JU - 0.5, JV + 13.0), DECK_Z), (*xy(JU + 0.3, JV + 5.0), DECK_Z)]
spots += [(*xy(*STEAMER.uv(s, a)), WATER - 0.05 + 3.75) for s, a in ((10.0, -1.5), (13.0, -1.6), (14.5, 1.2), (16.5, -1.4), (18.0, 0.4))]
for u, v in ((14.5, -57.0), (5.0, -26.0), (17.5, 32.8), (19.0, 34.0), (20.0, 50.0)):
    spots.append((*xy(u, v), height(u, v)))
spots.append((*xy(30.0, -41.0), height(30.0, -41.0)))
K.people(spots, PL.people_scale(), seed=1951)
K.build({'white': M['ldWhite'], 'trim': M['ldTrim'], 'roof': M['ldSlateRoof'], 'door': M['ldDoor'], 'glass': M['ldGlass'], 'deck': M['ldDeck'],
         'pile': M['ldPile'], 'cream': M['ldCream'], 'ldBlack': M['ldBlack']})
for key, bm in LIMBS.items():
    finish(key + 'Limbs', bm, M[key], smooth_sides=True)
for key, blobs in DOTS.items():
    blob_cloud(key + 'Dots', M[key], blobs, subdivisions=2)
render('lake-district')
