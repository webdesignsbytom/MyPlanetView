# Viñales Valley (Pinar del Río, Cuba) in the high-quality look (hq.py), laid out in metres and seen
# from the south: the flat red-soil valley floor ringed by its mogotes. The mogotes are karst towers
# built as real rock: sheer limestone walls with vertical solution fluting and deep joint clefts,
# undercut notches at their feet, ledges with overhanging lips, caves with hanging stalactites, and
# rounded tops; dense tropical forest clinging to every ledge, hanging down the walls and covering
# the tops in grouped crowns, with royal palms standing out of it. On the floor: tobacco fields in
# raised ridged rows of broad-leaf tobacco plants (mature, young, and a field being ploughed by a
# yoke of oxen with a wooden plough); a farmer's bohío with layered palm-thatch roof, wooden board
# walls, a porch with rocking chairs, a real door and windows with bars and shutters; two big
# tobacco drying barns (casas de tabaco) with steep thatch roofs and open doors showing the leaves
# hanging inside on their poles, a drying rack outside; dirt tracks with a grass strip; hedgerows of
# grouped crowns; royal palms with ringed trunks, green crownshafts and plumed fronds; farm folk.
# The ground is one piece with the base (ground_tile); the mogotes and their wooded feet stay inside the rim.
# Run: blender -b --factory-startup -P vinales.py -- vinales-1024.png 1024 vinales.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import Kit
from mathutils import noise as mnoise, Quaternion
from mathutils.kdtree import KDTree

setup(base=False)
S = 0.0125                     # tile units to the metre
PL = Plan(S)
REACH = PL.reach               # the base's radius in metres
TAU = 2 * math.pi
CAM = (-0.530, -0.848)         # towards the camera, in plan
TH_CAM = math.atan2(CAM[1], CAM[0])
rng = random.Random(1982)


def P(x, y, z=0.0):
    return (x * S, y * S, G + z * S)


def nz(x, y, z=0.0):
    return mnoise.noise(Vector((x, y, z)))


def ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def wrap(a):
    return (a + math.pi) % TAU - math.pi


# ------------------------------------------------------------------ geometry collected by material, built at the end
ACC = {}


def add(key, verts, faces):
    V, F = ACC.setdefault(key, ([], []))
    b = len(V)
    V.extend(verts)
    F.extend([tuple(b + i for i in f) for f in faces])


BOX_F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def hexa(key, pts):
    """Eight points in metres, the bottom four then the top four."""
    add(key, [P(*p) for p in pts], BOX_F)


def _ico(sub):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    V = [tuple(v.co) for v in bm.verts]
    F = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    return V, F


ICO = {1: _ico(1), 2: _ico(2)}


def ellipsoid(key, c, e1, e2, e3, a, b, h, sub=1):
    """An ellipsoid about c (metres), its half-axes a, b, h along the unit vectors e1, e2, e3."""
    V, F = ICO[sub]
    add(key, [P(c[0] + e1[0] * x * a + e2[0] * y * b + e3[0] * z * h, c[1] + e1[1] * x * a + e2[1] * y * b + e3[1] * z * h,
                c[2] + e1[2] * x * a + e2[2] * y * b + e3[2] * z * h) for x, y, z in V], F)


def sweep(key, pts, radii, sides=8, cap=True):
    """A tube through points in metres, its radius per point."""
    n = len(pts)
    V, F = [], []
    for i, p in enumerate(pts):
        a, b = Vector(pts[max(i - 1, 0)]), Vector(pts[min(i + 1, n - 1)])
        t = (b - a).normalized()
        ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        u = t.cross(ref).normalized()
        v = t.cross(u)
        r = radii[i] if isinstance(radii, (list, tuple)) else radii
        for k in range(sides):
            ang = TAU * k / sides
            q = Vector(p) + (u * math.cos(ang) + v * math.sin(ang)) * r
            V.append(P(q.x, q.y, q.z))
    for i in range(n - 1):
        for k in range(sides):
            j = (k + 1) % sides
            F.append((i * sides + k, i * sides + j, (i + 1) * sides + j, (i + 1) * sides + k))
    if cap:
        F.append(tuple(range(sides))[::-1])
        F.append(tuple(range((n - 1) * sides, n * sides)))
    add(key, V, F)


def beam(key, a, b, w, h=None):
    """A square timber w x h metres from point a to point b (metres)."""
    h = h or w
    A, B = Vector(a), Vector(b)
    t = (B - A).normalized()
    ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
    u = t.cross(ref).normalized() * (w / 2)
    v = t.cross(u).normalized() * (h / 2)
    pts = [A - u - v, A + u - v, A + u + v, A - u + v, B - u - v, B + u - v, B + u + v, B - u + v]
    add(key, [P(p.x, p.y, p.z) for p in pts], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])


class Frame:
    """A building's own plan: u across, v along, turned by rot about (cx, cy)."""

    def __init__(self, cx, cy, rot, z0=0.0):
        self.cx, self.cy, self.c, self.s, self.z0 = cx, cy, math.cos(rot), math.sin(rot), z0

    def w(self, u, v, z=0.0):
        return (self.cx + self.c * u - self.s * v, self.cy + self.s * u + self.c * v, self.z0 + z)

    def dirw(self, du, dv):
        return (self.c * du - self.s * dv, self.s * du + self.c * dv)

    def box(self, key, u0, v0, u1, v1, z0, z1):
        pts = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        hexa(key, [self.w(u, v, z0) for u, v in pts] + [self.w(u, v, z1) for u, v in pts])

    def obox(self, key, o, du, dv, a0, a1, b0, b1, z0, z1):
        """A box from a0 to a1 along du and b0 to b1 along dv (local unit vectors) from local point o."""
        loc = [(o[0] + du[0] * a + dv[0] * b, o[1] + du[1] * a + dv[1] * b) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
        hexa(key, [self.w(u, v, z0) for u, v in loc] + [self.w(u, v, z1) for u, v in loc])

    def xprism(self, key, o, du, dv, prof, l0, l1):
        """An outline of (a, z) points across dv, run along du from l0 to l1."""
        n = len(prof)
        V = [P(*self.w(o[0] + du[0] * l + dv[0] * a, o[1] + du[1] * l + dv[1] * a, z)) for l in (l0, l1) for a, z in prof]
        F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        add(key, V, F)


# ------------------------------------------------------------------ materials
def streaked(name, cols, scale, stretch, rough=0.9, bump=0.3, bump_scale=300.0, axis='Z', positions=None):
    """Noise stretched along an axis (wood grain, rain streaks on rock) through a ramp of colours."""
    mat = material(name, cols[0], rough)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    mp = n.new('ShaderNodeMapping')
    sc = [scale, scale, scale]
    sc['XYZ'.index(axis)] = scale / stretch
    mp.inputs['Scale'].default_value = sc
    l.new(coord.outputs['Object'], mp.inputs['Vector'])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0
    tex.inputs['Detail'].default_value = 6.0
    l.new(mp.outputs['Vector'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    pos = positions or [0.3 + 0.4 * i / (len(cols) - 1) for i in range(len(cols))]
    els[0].position, els[0].color = pos[0], lin(cols[0])
    els[1].position, els[1].color = pos[-1], lin(cols[-1])
    for p, c in zip(pos[1:-1], cols[1:-1]):
        e = els.new(p)
        e.color = lin(c)
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    if bump:
        btex = n.new('ShaderNodeTexNoise')
        btex.inputs['Scale'].default_value = bump_scale
        btex.inputs['Detail'].default_value = 8.0
        l.new(coord.outputs['Object'], btex.inputs['Vector'])
        bn = n.new('ShaderNodeBump')
        bn.inputs['Strength'].default_value = bump
        bn.inputs['Distance'].default_value = 0.002
        l.new(btex.outputs['Fac'], bn.inputs['Height'])
        l.new(bn.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def limestone(name):
    """Grey karst limestone: rain streaks running down it, warm stains, a rough bump, its hollows darkened."""
    mat = streaked(name, ['#55574f', '#7c7c72', '#9b998d', '#b3b0a2'], 14.0, 7.0, rough=0.92, bump=0.0,
                   positions=[0.3, 0.45, 0.6, 0.74])
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    src = bsdf.inputs['Base Color'].links[0].from_socket
    bm_ = n.new('ShaderNodeMapping')
    bm_.inputs['Scale'].default_value = (420.0, 420.0, 70.0)
    l.new(coord.outputs['Object'], bm_.inputs['Vector'])
    bt = n.new('ShaderNodeTexNoise')
    bt.inputs['Scale'].default_value = 1.0
    bt.inputs['Detail'].default_value = 8.0
    l.new(bm_.outputs['Vector'], bt.inputs['Vector'])
    bn = n.new('ShaderNodeBump')
    bn.inputs['Strength'].default_value = 0.55
    bn.inputs['Distance'].default_value = 0.003
    l.new(bt.outputs['Fac'], bn.inputs['Height'])
    l.new(bn.outputs['Normal'], bsdf.inputs['Normal'])
    stain = n.new('ShaderNodeTexNoise')
    stain.inputs['Scale'].default_value = 5.0
    stain.inputs['Detail'].default_value = 4.0
    l.new(coord.outputs['Object'], stain.inputs['Vector'])
    sr = n.new('ShaderNodeValToRGB')
    sr.color_ramp.elements[0].position, sr.color_ramp.elements[0].color = 0.56, (0, 0, 0, 1)
    sr.color_ramp.elements[1].position, sr.color_ramp.elements[1].color = 0.72, (0.55, 0.55, 0.55, 1)
    l.new(stain.outputs['Fac'], sr.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MIX'
    l.new(sr.outputs['Color'], mix.inputs['Factor'])
    l.new(src, mix.inputs[6])
    mix.inputs[7].default_value = lin('#9a8466')
    l.new(mix.outputs[2], bsdf.inputs['Base Color'])
    return cavity(mat, 0.05, 0.42)


def leafy(name, col, vary):
    return material(name, col, 0.85, vary=vary, vary_scale=40.0, bump=0.35, bump_scale=120.0)


MAT = {
    'rock': limestone('vnLimestone'),
    'caveRock': material('vnCaveRock', '#77726a', 0.95, vary='#66615a', vary_scale=30, bump=0.4, bump_scale=200),
    'drip': material('vnDrip', '#76726a', 0.9, vary='#67635b', vary_scale=40, bump=0.3, bump_scale=160),
    'shelf': material('vnShelf', '#536d37', 0.92, vary='#465f2e', vary_scale=40, bump=0.4, bump_scale=200),
    'capFloor': material('vnCapFloor', '#3c5b2b', 0.92, vary='#334f26', vary_scale=40, bump=0.4, bump_scale=200),
    'pasture': material('vnPasture', '#77a143', 0.9, vary='#8bb04f', vary_scale=9, bump=0.2, bump_scale=320),
    'soilRidge': material('vnSoilRidge', '#a4502c', 0.93, vary='#b7633a', vary_scale=30, bump=0.35, bump_scale=420),
    'soilFresh': material('vnSoilFresh', '#8e3f25', 0.95, vary='#a24c2d', vary_scale=30, bump=0.45, bump_scale=420),
    'soilBase': material('vnSoilBase', '#9a4a2a', 0.94, vary='#ab5834', vary_scale=24, bump=0.3, bump_scale=380),
    'yard': material('vnYard', '#9a7450', 0.94, vary='#a8825c', vary_scale=20, bump=0.25, bump_scale=360),
    'track': material('vnTrack', '#a3805a', 0.93, vary='#b08d66', vary_scale=22, bump=0.3, bump_scale=360),
    'verge': material('vnVerge', '#6f9a3e', 0.9, vary='#81a84a', vary_scale=30, bump=0.3, bump_scale=360),
    'tob1': material('vnTobacco1', '#4f9330', 0.62, vary='#5c9f36', vary_scale=60),
    'tob2': material('vnTobacco2', '#60a239', 0.62, vary='#6dab41', vary_scale=60),
    'tobLow': material('vnTobaccoLow', '#7fa444', 0.66, vary='#8cab4a', vary_scale=60),
    'tobStalk': material('vnTobaccoStalk', '#7c9a40', 0.7),
    'palmTrunk': streaked('vnPalmTrunk', ['#7f7b71', '#969287', '#a7a397'], 120.0, 1.0, rough=0.8, bump=0.2, bump_scale=600.0),
    'crownshaft': material('vnCrownshaft', '#72a043', 0.45, vary='#80ab4c', vary_scale=40),
    'frond': material('vnFrond', '#4d8a33', 0.7, vary='#5c983b', vary_scale=60),
    'frondOld': material('vnFrondOld', '#8b9a44', 0.75, vary='#9aa24b', vary_scale=60),
    'rachis': material('vnRachis', '#8aa252', 0.7),
    'thatch1': thatch('vnThatch1', '#b39a68', '#7b6542', scale=300.0, streak=10.0),
    'thatch2': thatch('vnThatch2', '#a2895b', '#6c583a', scale=300.0, streak=10.0),
    'thatch3': thatch('vnThatch3', '#bfa776', '#8a7350', scale=300.0, streak=10.0),
    'deck': material('vnThatchDeck', '#5c4931', 0.95, vary='#4d3c28', vary_scale=40, bump=0.4, bump_scale=300),
    'board': streaked('vnBoard', ['#6d5940', '#8b7354', '#a08866'], 260.0, 14.0, rough=0.85, bump=0.25, bump_scale=700.0),
    'board2': streaked('vnBoard2', ['#62503b', '#7d684d', '#93805f'], 260.0, 14.0, rough=0.85, bump=0.25, bump_scale=700.0),
    'bboard': streaked('vnBarnBoard', ['#5f5243', '#7d6d59', '#93846e'], 260.0, 14.0, rough=0.88, bump=0.25, bump_scale=700.0),
    'bboard2': streaked('vnBarnBoard2', ['#54483a', '#6e604e', '#857661'], 260.0, 14.0, rough=0.88, bump=0.25, bump_scale=700.0),
    'inside': material('vnInside', '#3a3027', 0.95),
    'paint': material('vnPaint', '#6f9e9c', 0.6, vary='#7aa8a5', vary_scale=60, bump=0.1, bump_scale=500),
    'trimW': material('vnTrim', '#e6dfcc', 0.6, vary='#d9d1bc', vary_scale=60),
    'post': streaked('vnPost', ['#4f3a27', '#6b4f34', '#7d5f40'], 200.0, 10.0, rough=0.85, bump=0.2, bump_scale=600.0),
    'stoneBase': material('vnStoneBase', '#b8b1a1', 0.85, vary='#a69e8c', vary_scale=40, bump=0.3, bump_scale=400),
    'floor': material('vnFloor', '#7a5e41', 0.85, vary='#6a5038', vary_scale=60, bump=0.2, bump_scale=500),
    'dry1': material('vnLeafDry1', '#b88843', 0.8, vary='#a87638', vary_scale=60),
    'dry2': material('vnLeafDry2', '#8c5c2f', 0.8, vary='#7c4f28', vary_scale=60),
    'dry3': material('vnLeafDry3', '#a59645', 0.8, vary='#958a3e', vary_scale=60),
    'iron': M['iron'],
    'horn': material('vnHorn', '#e3d8bf', 0.5),
    'trunk': M['trunk'],
}
CANOPY = {
    'mog1': leafy('vnCanopy1', '#3b6a2c', '#33602a'),
    'mog2': leafy('vnCanopy2', '#457532', '#3d6a2c'),
    'mog3': leafy('vnCanopy3', '#2f5a26', '#2a5223'),
    'mog4': leafy('vnCanopy4', '#527f36', '#4a7531'),
    'wall1': leafy('vnWallShrub1', '#557f38', '#4b7432'),
    'wall2': leafy('vnWallShrub2', '#6a8e41', '#5f853b'),
    'vine': leafy('vnVine', '#3f6e30', '#38652b'),
    'hedge1': leafy('vnHedge1', '#4b7d33', '#43732e'),
    'hedge2': leafy('vnHedge2', '#5c8c3b', '#537f36'),
    'hedge3': leafy('vnHedge3', '#3d6b2d', '#365f28'),
}
CROWNS = {}


def crown(tone, x, y, z, r, squat=0.8):
    CROWNS.setdefault(tone, []).append((P(x, y, z), r * S, squat))


def tree_group(tone, x, y, zg, r, rr, trunk=False, lift=1.15):
    """A tree's crown as a group of overlapping blobs, never one round floret."""
    cz = zg + r * rr.uniform(0.95, 1.25) * lift
    crown(tone, x, y, cz, r * rr.uniform(0.85, 1.0), rr.uniform(0.66, 0.82))
    for _ in range(rr.randint(2, 4)):
        a, o = rr.uniform(0.0, TAU), rr.uniform(0.45, 0.72) * r
        crown(tone, x + o * math.cos(a), y + o * math.sin(a), cz - rr.uniform(0.05, 0.4) * r, r * rr.uniform(0.45, 0.66), rr.uniform(0.65, 0.85))
    if trunk:
        sweep('trunk', [(x, y, zg - 0.3), (x + rr.uniform(-0.2, 0.2), y + rr.uniform(-0.2, 0.2), cz - 0.4 * r)], [0.16 * r, 0.1 * r], sides=6)


# ------------------------------------------------------------------ royal palms: ringed grey trunks, green crownshafts, plumed fronds
def royal_palm(x, y, z0, h, seed, lean=None):
    r = random.Random(seed)
    la = r.uniform(0, TAU) if lean is None else lean
    lm = r.uniform(0.2, 0.9) * h / 16.0
    ht = h - 3.0
    rows, rads = [], []
    k, zz = 0, 0.0
    while zz <= ht:
        t = zz / ht
        base = 0.34 + 0.07 * math.sin(math.pi * min(1.0, t / 0.75)) - 0.04 * t
        flare = 0.22 * max(0.0, 1.0 - zz / 1.4) ** 2
        ring = 0.05 if k % 3 == 0 else 0.0
        rows.append((x + math.cos(la) * lm * t * t, y + math.sin(la) * lm * t * t, z0 + zz))
        rads.append(base + flare + ring)
        k += 1
        zz += 0.26
    sweep('palmTrunk', rows, rads, sides=8)
    tx, ty, tz = rows[-1]
    dx, dy = math.cos(la) * lm * 2.0 / ht, math.sin(la) * lm * 2.0 / ht      # the axis keeps its lean up the crownshaft
    cs = []
    crs = [0.33, 0.40, 0.42, 0.41, 0.36, 0.26, 0.14]
    for i, cr in enumerate(crs):
        f = i / (len(crs) - 1)
        cs.append((tx + dx * 2.8 * f, ty + dy * 2.8 * f, tz + 2.8 * f))
    sweep('crownshaft', cs, crs, sides=10)
    T = (tx + dx * 2.5, ty + dy * 2.5, tz + 2.55)
    nf = r.randint(13, 16)
    for i in range(nf):
        f = i / (nf - 1)
        az = i * 2.39996 + r.uniform(-0.2, 0.2)
        el = math.radians(64 - 84 * f + r.uniform(-7, 7))
        L = r.uniform(4.8, 5.8) * (0.75 if f < 0.12 else 1.0)
        droop = r.uniform(0.07, 0.11)
        ch, sh = math.cos(az), math.sin(az)
        ce, se = math.cos(el), math.sin(el)
        side = Vector((-sh, ch, 0.0))

        def at(s):
            return Vector((T[0] + ch * ce * s, T[1] + sh * ce * s, T[2] + se * s - droop * s * s))

        def tan(s):
            return Vector((ch * ce, sh * ce, se - 2 * droop * s)).normalized()
        sweep('rachis', [tuple(at(L * q / 6)) for q in range(7)], [0.07 * (1 - q / 7) + 0.02 for q in range(7)], sides=4, cap=False)
        key = 'frondOld' if f > 0.9 else 'frond'
        V, F = [], []
        s, j = 0.45, 0
        while s < L - 0.15:
            b = at(s)
            t = tan(s)
            up = t.cross(side).normalized()
            if up.z < 0:
                up = -up
            lp = 1.25 * (1.0 - 0.62 * (s / L) ** 1.6)
            for sg in (-1, 1):
                beta = math.radians(38 if (j + (sg > 0)) % 2 == 0 else -18)
                d = (side * sg * math.cos(beta) + up * math.sin(beta) + t * 0.55).normalized()
                tip = b + d * lp - Vector((0, 0, 0.22 * lp))
                mid = b + d * (lp * 0.45) - Vector((0, 0, 0.06 * lp))
                w = t * 0.085
                n0 = len(V)
                V += [P(*b), P(*(mid + w)), P(*tip), P(*(mid - w))]
                F.append((n0, n0 + 1, n0 + 2, n0 + 3))
            s += 0.3
            j += 1
        add(key, V, F)


# ------------------------------------------------------------------ the mogotes: karst towers
class Mogote:
    def __init__(self, name, cx, cy, rx, ry, H, seed, zs=0.72, taper=0.08, tiers=(), caves=(), clefts=5, skirt=6.0, bulge=2.0, segs=384):
        self.name, self.cx, self.cy, self.rx, self.ry, self.H, self.seed = name, cx, cy, rx, ry, H, seed
        r = random.Random(seed)
        self.zs = zs * H
        self.taper = taper
        self.lobes = [(k, amp * r.uniform(0.7, 1.2), r.uniform(0, TAU)) for k, amp in ((2, 0.06), (3, 0.06), (5, 0.045), (8, 0.025), (13, 0.015))]
        self.tiers = [(z, D, r.uniform(0, TAU), r.uniform(0, TAU)) for z, D in tiers]
        self.notch = [r.uniform(0, TAU) for _ in range(2)]
        self.joints = [(r.uniform(0, TAU), r.uniform(1.4, 2.8), r.uniform(2.2, 4.8)) for _ in range(clefts)]
        self.caves = caves
        self.skirt_h = skirt
        self.bulge = (bulge, r.uniform(0, TAU), r.uniform(0, TAU))
        self.ph = [r.uniform(0, TAU) for _ in range(6)]
        self.no = r.uniform(0, 200)
        self.segs = segs
        self.rmax = max(rx, ry) * 1.3

    def r0(self, a):
        c, s = math.cos(a), math.sin(a)
        base = 1.0 / math.sqrt((c / self.rx) ** 2 + (s / self.ry) ** 2)
        return base * (1.0 + sum(amp * math.sin(k * a + ph) for k, amp, ph in self.lobes))

    def shelf(self, k, a):
        zk, D, p1, p2 = self.tiers[k]
        g = 0.5 + 0.5 * (0.5 * math.sin(3 * a + p1) + 0.3 * math.sin(7 * a + p2) + 0.5 * nz(math.cos(a) * 2.5, math.sin(a) * 2.5, p1))
        return D * ss(0.45, 0.8, g)

    def cave_at(self, a, z, R0):
        cut, inside = 0.0, 0.0
        for ac, zc, hw, hh, d in self.caves:
            da = wrap(a - ac) * R0
            if abs(da) > hw:
                continue
            dz = z - zc
            hz = hh if dz > 0 else hh * 0.3
            e = ((da / hw) ** 2 + (dz / hz) ** 2) * (1.0 + 0.3 * nz(da / 2.5 + ac * 7, dz / 2.5, zc))
            if e < 1.0:
                k = ss(1.0, 0.5, e)
                cut = max(cut, d * k * (0.75 + 0.25 * (1 - e)))
                inside = max(inside, k)
        return cut, inside

    def flutes(self, a, z, R0):
        px, py = R0 * math.cos(a), R0 * math.sin(a)
        n1 = nz(px / 7.0 + self.no, py / 7.0, z / 40.0)
        n2 = nz(px / 2.8, py / 2.8 + self.no, z / 18.0)
        n3 = nz(px / 1.1 + self.no, py / 1.1, z / 7.0)
        n4 = nz(px / 3.5, py / 3.5, z / 3.5 + self.no)
        return 6.0 * (abs(n1) - 0.3) + 2.2 * (abs(n2) - 0.3) + 0.8 * (abs(n3) - 0.3) + 0.9 * n4, abs(n1)

    def radius(self, a, z, detail=True):
        """The wall's distance from the tower's centre at bearing a and height z (metres)."""
        R0 = self.r0(a)
        zc = min(z, self.zs)
        r = R0 * (1.0 - self.taper * max(zc, 0.0) / self.zs)
        r += 1.4 * math.sin(2 * a + z / 17.0 + self.ph[0]) + 0.8 * math.sin(5 * a - z / 11.0 + self.ph[1])
        B, b1, b2 = self.bulge
        r += B * ss(0.2 * self.zs, 0.6 * self.zs, z) * max(0.0, math.sin(3 * a + b1) + 0.4 * math.sin(5 * a + b2))
        for k, (zk, D, p1, p2) in enumerate(self.tiers):
            sb = self.shelf(k, a)
            if sb > 0.0:
                r -= sb * ss(zk - 0.35, zk + 0.45, z)
                r += 0.35 * sb * ss(zk - 4.5, zk - 1.0, z) * (1.0 - ss(zk - 1.0, zk - 0.2, z))
        nd = 3.2 * max(0.0, math.sin(2 * a + self.notch[0]) * 0.7 + 0.5 * math.sin(5 * a + self.notch[1]))
        r -= nd * ss(-0.5, 1.8, z) * (1.0 - ss(2.0, 4.6, z))
        for aj, w, d in self.joints:
            da = wrap(a - aj) * R0
            if abs(da) < w:
                r -= d * (1 - (da / w) ** 2) ** 1.5 * (1.0 - ss(self.zs - 6.0, self.zs + 1.0, z))
        if detail:
            f, _ = self.flutes(a, z, R0)
            r += f * (1.0 - ss(self.zs - 4.0, self.zs + 0.5, z))
            r -= self.cave_at(a, z, R0)[0]
        return max(r, 3.0)

    def hs(self, a):
        """The wooded talus at the foot: low where the tower faces the camera, its walls seen to their foot."""
        front = ss(1.3, 0.6, abs(wrap(a - TH_CAM)))
        h = self.skirt_h * (0.7 + 0.3 * math.sin(3 * a + self.ph[2]))
        return h * (1 - front) + 0.8 * front

    def skirt(self, x, y):
        dx, dy = x - self.cx, y - self.cy
        d = math.hypot(dx, dy)
        if d > self.rmax + 24.0:
            return 0.0
        a = math.atan2(dy, dx)
        hs = self.hs(a)
        W = 2.0 * hs + 3.0
        e = d - self.r0(a) * (1.0 - 0.02) + 1.5
        if e <= 0:
            return hs
        t = e / W
        if t >= 1.0:
            return 0.0
        return hs * (1 - t) ** 2 * (1.0 + 0.15 * nz(x / 6.0, y / 6.0, self.seed))

    def build(self):
        N, H, zs = self.segs, self.H, self.zs
        zl = [-3.0 + 0.45 * i for i in range(int((zs + 3.0) / 0.45) + 1)]
        for zk, *_ in self.tiers:
            zl += [zk + d for d in (-3.0, -2.2, -1.5, -0.95, -0.7, -0.5, -0.3, -0.1, 0.1, 0.3, 0.5, 0.8)]
        for ac, zc, hw, hh, d in self.caves:
            zl += [zc - 0.3 * hh + 0.25 * i for i in range(int(1.3 * hh / 0.25))]
        zl = sorted(z for z in zl if -3.0 <= z < zs - 0.2)
        rowz = []
        for z in zl:
            if not rowz or z - rowz[-1] > 0.09:
                rowz.append(z)
        rowz.append(zs)
        V, cav = [], []
        rtop = []
        for z in rowz:
            for k in range(N):
                a = TAU * k / N
                R0 = self.r0(a)
                r = self.radius(a, z)
                V.append(P(self.cx + r * math.cos(a), self.cy + r * math.sin(a), z))
                cav.append(self.cave_at(a, z, R0)[1])
                if z == zs:
                    rtop.append(r)
        nw = len(rowz)
        ex = 2.5
        nc = max(14, int((H - zs + sum(rtop) / N) * 1.25 / 0.65))
        for j in range(1, nc):
            ph = 0.5 * math.pi * j / nc
            cz, sz = math.cos(ph) ** (2 / ex), math.sin(ph) ** (2 / ex)
            z = zs + (H - zs) * sz
            for k in range(N):
                a = TAU * k / N
                rr = rtop[k] * cz
                lump = 1.3 * nz(self.cx / 9 + math.cos(a) * rr / 9, self.cy / 9 + math.sin(a) * rr / 9, z / 9 + self.no) * math.sin(2 * ph)
                rr += lump * cz
                V.append(P(self.cx + rr * math.cos(a), self.cy + rr * math.sin(a), z + lump * sz))
                cav.append(0.0)
        V.append(P(self.cx, self.cy, H + 0.5))
        cav.append(0.0)
        rows = nw + nc - 1
        F, kind = [], []
        for i in range(rows - 1):
            for k in range(N):
                j = (k + 1) % N
                F.append((i * N + k, i * N + j, (i + 1) * N + j, (i + 1) * N + k))
                kind.append(i >= nw - 1)
        apex = len(V) - 1
        for k in range(N):
            F.append(((rows - 1) * N + k, (rows - 1) * N + (k + 1) % N, apex))
            kind.append(True)
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(V, [], F)
        me.update()
        for m in (MAT['rock'], MAT['shelf'], MAT['capFloor'], MAT['caveRock']):
            me.materials.append(m)
        idx = []
        for p, cap in zip(me.polygons, kind):
            zc = (p.center.z - G) / S
            cv = sum(cav[v] for v in p.vertices) / len(p.vertices)
            if cap:
                idx.append(2)
            elif cv > 0.4:
                idx.append(3)
            elif p.normal.z > 0.6 and zc > 5.0:
                idx.append(1)
            else:
                idx.append(0)
        me.polygons.foreach_set('material_index', idx)
        me.polygons.foreach_set('use_smooth', [True] * len(F))
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        self.rtop = rtop
        self.nc = nc
        return ob

    # -------------------------------------------------- what grows on it
    def cap_point(self, a, ph):
        k = int(round(a / TAU * self.segs)) % self.segs
        ex = 2.5
        cz, sz = math.cos(ph) ** (2 / ex), math.sin(ph) ** (2 / ex)
        rr = self.rtop[k] * cz
        z = self.zs + (self.H - self.zs) * sz
        nrm = Vector((math.cos(a) * cz, math.sin(a) * cz, sz * 1.2)).normalized()
        return Vector((self.cx + rr * math.cos(a), self.cy + rr * math.sin(a), z)), nrm

    def dress(self, rr):
        tones = ('mog1', 'mog2', 'mog3', 'mog4')
        grid = {}

        def free(p, r, k=0.58):
            gx, gy = int(p.x // 6), int(p.y // 6)
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    for q, rq in grid.get((gx + i, gy + j), ()):
                        if (p - q).length < k * (r + rq):
                            return False
            return True

        def take(p, r):
            grid.setdefault((int(p.x // 6), int(p.y // 6)), []).append((p, r))

        def tone_at(p):
            v = nz(p.x / 14.0, p.y / 14.0, p.z / 20.0 + self.no) + rr.uniform(-0.05, 0.05)
            return tones[0 if v > 0.15 else (2 if v < -0.2 else (1 if v > -0.02 else 3))]

        def drape(a, z_top, length, width):
            """A curtain of creepers hanging down the wall from a ledge."""
            # a loose mass of small leafy blobs, thick at the ledge and thinning, ragged, towards its foot
            tn = 'vine' if rr.random() < 0.7 else 'wall1'
            tn2 = 'wall2' if tn == 'vine' else 'vine'
            R0 = max(self.r0(a), 5.0)
            for _ in range(int(width * length / 1.3) + 3):
                f = rr.random() ** 1.3
                zz = z_top - f * length
                if zz < 1.5:
                    continue
                aa = a + rr.uniform(-0.5, 0.5) * width * (1.0 - 0.55 * f) / R0
                rv = (1.2 - 0.45 * f) * rr.uniform(0.7, 1.1)
                rw = self.radius(aa, zz)
                crown(tn if rr.random() < 0.8 else tn2, self.cx + (rw + 0.3 * rv) * math.cos(aa),
                      self.cy + (rw + 0.3 * rv) * math.sin(aa), zz, rv, 1.1)

        def clump(a, z, r0_, n_):
            rw = self.radius(a, z)
            tn = 'wall1' if rr.random() < 0.55 else ('wall2' if rr.random() < 0.5 else 'vine')
            for _ in range(n_):
                da, dz = rr.uniform(-0.6, 0.6) * r0_, rr.uniform(-0.7, 0.5) * r0_
                aa = a + da / max(rw, 5.0)
                rv = r0_ * rr.uniform(0.62, 0.92)
                rr_ = self.radius(aa, z + dz)
                crown(tn, self.cx + (rr_ + 0.25 * rv) * math.cos(aa), self.cy + (rr_ + 0.25 * rv) * math.sin(aa), z + dz, rv, 0.9)

        # the rounded top, wholly wooded: a close canopy of crowns hugging the dome
        for _ in range(int(self.rx * self.ry * 4.0)):
            a = rr.uniform(0, TAU)
            ph = math.asin(rr.uniform(0.0, 0.995))
            p, nrm = self.cap_point(a, ph)
            r = 2.3 + 2.1 * rr.random() ** 1.5
            c = p + nrm * (0.22 * r) + Vector((0, 0, 0.08 * r))
            if math.hypot(c.x, c.y) + 1.3 * r > REACH - 1.0 or not free(c, r, 0.54):
                continue
            take(c, r)
            tn = tone_at(c)
            crown(tn, c.x, c.y, c.z, r * rr.uniform(0.85, 1.0), rr.uniform(0.55, 0.68))
            t1 = nrm.cross(Vector((0, 0, 1)))
            t1 = t1.normalized() if t1.length > 1e-3 else Vector((1, 0, 0))
            t2 = nrm.cross(t1)
            for _ in range(rr.randint(2, 4)):
                aa, o = rr.uniform(0, TAU), rr.uniform(0.5, 0.75) * r
                q = c + (t1 * math.cos(aa) + t2 * math.sin(aa)) * o - nrm * rr.uniform(0.15, 0.4) * r
                crown(tn, q.x, q.y, q.z, r * rr.uniform(0.45, 0.66), 0.62)
        # crowns spilling over the shoulder, pressed against the top of the walls
        for _ in range(int(self.segs * 1.3)):
            a = rr.uniform(0, TAU)
            if math.cos(a - TH_CAM) < -0.45:
                continue
            z = self.zs - rr.uniform(-0.5, 4.5)
            rw = self.radius(a, z)
            r = rr.uniform(1.3, 2.3)
            c = Vector((self.cx + (rw + 0.35 * r) * math.cos(a), self.cy + (rw + 0.35 * r) * math.sin(a), z))
            if math.hypot(c.x, c.y) + 1.3 * r > REACH - 1.0 or not free(c, r, 0.55):
                continue
            take(c, r)
            tn = tone_at(c)
            crown(tn, c.x, c.y, c.z, r, 0.8)
            crown(tn, c.x + rr.uniform(-0.5, 0.5) * r, c.y + rr.uniform(-0.5, 0.5) * r, c.z - 0.45 * r, 0.6 * r, 0.9)
            if rr.random() < 0.12:
                drape(a, z - 0.8 * r, rr.uniform(4.0, 11.0), rr.uniform(1.3, 3.5))
        # the ledges: thick with bushes, curtains of creepers hanging from their lips
        for k, (zk, D, p1, p2) in enumerate(self.tiers):
            for _ in range(int(self.segs * 1.6)):
                a = rr.uniform(0, TAU)
                if math.cos(a - TH_CAM) < -0.5:
                    continue
                sb = self.shelf(k, a)
                if sb < 0.7:
                    continue
                r_lip = self.radius(a, zk - 1.0)
                r_back = self.radius(a, zk + 0.9)
                if r_lip - r_back < 0.5:
                    continue
                rc = 0.5 * (r_lip + r_back) + rr.uniform(-0.3, 0.4)
                r = min(2.1, 0.7 + 0.4 * (r_lip - r_back)) * rr.uniform(0.8, 1.1)
                c = Vector((self.cx + rc * math.cos(a), self.cy + rc * math.sin(a), zk + 0.6 * r))
                if not free(c, r, 0.5):
                    continue
                take(c, r)
                tn = tone_at(c)
                crown(tn, c.x, c.y, c.z, r, 0.78)
                for _ in range(2):
                    aa = rr.uniform(0, TAU)
                    crown(tn, c.x + 0.55 * r * math.cos(aa), c.y + 0.55 * r * math.sin(aa), c.z - 0.3 * r, 0.6 * r, 0.8)
                if rr.random() < 0.16:
                    drape(a, zk - 1.4, rr.uniform(4.0, 13.0), rr.uniform(2.0, 5.0))
        # bushes rooted in the joints' clefts, and a few in the flutes
        for aj, w, d in self.joints:
            if math.cos(aj - TH_CAM) < -0.4:
                continue
            z = rr.uniform(3.0, 7.0)
            while z < self.zs - 3.0:
                if rr.random() < 0.55:
                    clump(aj + rr.uniform(-0.3, 0.3) * w / max(self.r0(aj), 5.0), z, rr.uniform(1.5, 2.3), rr.randint(4, 7))
                z += rr.uniform(5.0, 10.0)
        for _ in range(int(self.segs * 0.35)):
            a = rr.uniform(0, TAU)
            if math.cos(a - TH_CAM) < -0.35:
                continue
            z = rr.uniform(5.0, self.zs - 3.0)
            R0 = self.r0(a)
            _, g = self.flutes(a, z, R0)
            if g > 0.06:
                continue
            if self.cave_at(a, z, R0)[1] > 0.0 or self.cave_at(a, z - 4.0, R0)[1] > 0.0:
                continue
            c = Vector((self.cx + R0 * math.cos(a), self.cy + R0 * math.sin(a), z))
            if not free(c, 2.0, 0.8):
                continue
            take(c, 2.0)
            clump(a, z, rr.uniform(1.4, 2.0), rr.randint(4, 6))
        # royal palms standing out of the top's forest
        npalm = max(3, int(self.rx * self.ry / 150))
        for i in range(npalm):
            for _ in range(40):
                a = TH_CAM + rr.uniform(-1.7, 1.7)
                ph = rr.uniform(0.12, 1.25)
                p, nrm = self.cap_point(a, ph)
                if math.hypot(p.x, p.y) < REACH - 9.0:
                    royal_palm(p.x, p.y, p.z - 0.6, rr.uniform(14.0, 19.0), rr.randint(0, 99999))
                    break

    def stalactites(self, rr):
        for ac, zc, hw, hh, d in self.caves:
            R0 = self.r0(ac)
            for _ in range(int(hw * 1.0)):
                da = rr.uniform(-0.8, 0.8) * hw
                a = ac + da / R0
                zr = zc + hh * math.sqrt(max(0.0, 1 - (da / hw) ** 2)) * rr.uniform(0.7, 0.92)
                rw = self.radius(a, zr) + rr.uniform(0.3, 1.6)
                ln = rr.uniform(0.9, 2.4)
                w0 = rr.uniform(0.3, 0.5)
                bx, by = self.cx + rw * math.cos(a), self.cy + rw * math.sin(a)
                # a tapering drip: a broad root and a thin tip below it
                ellipsoid('rockDrip', (bx, by, zr - 0.25 * ln), (1, 0, 0), (0, 1, 0), (0, 0, 1), w0, w0 * 0.9, 0.36 * ln)
                ellipsoid('rockDrip', (bx, by, zr - 0.62 * ln), (1, 0, 0), (0, 1, 0), (0, 0, 1), w0 * 0.45, w0 * 0.42, 0.38 * ln)


# the towers: their place, size, ledges (height, set-back) and caves (bearing, height, half-width, half-height, depth)
MOGS = [
    Mogote('vnMogoteWest', -52.0, 43.0, 31.0, 26.0, 74.0, 12, zs=0.74, tiers=((17.0, 3.4), (33.0, 3.0), (47.0, 2.6)),
           caves=((-1.95, 5.0, 6.5, 7.0, 8.5), (-2.45, 30.0, 4.6, 2.8, 5.5), (-1.45, 3.5, 3.5, 3.5, 5.5)), clefts=6, skirt=7.0, segs=448),
    Mogote('vnMogoteNorth', 30.0, 64.0, 34.0, 24.0, 64.0, 23, zs=0.72, tiers=((14.0, 3.0), (28.0, 3.2), (41.0, 2.4)),
           caves=((-1.65, 4.5, 5.5, 5.5, 7.5), (-2.1, 22.0, 4.2, 2.6, 5.0)), clefts=6, skirt=7.0, segs=448),
    Mogote('vnMogoteEast', 74.0, 14.0, 19.0, 21.0, 50.0, 7, zs=0.7, tiers=((12.0, 2.6), (25.0, 2.8)),
           caves=((-2.3, 4.0, 4.5, 4.8, 6.0),), clefts=4, skirt=6.0, segs=320),
]


# ------------------------------------------------------------------ the plan of the valley floor
def chaikin(pts, it=3, closed=True):
    for _ in range(it):
        out = []
        n = len(pts)
        rngi = range(n) if closed else range(n - 1)
        if not closed:
            out.append(pts[0])
        for i in rngi:
            a, b = pts[i], pts[(i + 1) % n]
            out.append((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]))
            out.append((0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))
        if not closed:
            out.append(pts[-1])
        pts = out
    return pts


def resample(pts, ds):
    out = [pts[0]]
    acc_ = 0.0
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        s = ds - acc_
        while s <= L:
            t = s / L
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            s += ds
        acc_ = L - (s - ds)
    if math.hypot(out[-1][0] - pts[-1][0], out[-1][1] - pts[-1][1]) > ds * 0.3:
        out.append(pts[-1])
    return out


def offset_poly(pts, d):
    n = len(pts)
    out = []
    for i in range(n):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        t = (c[0] - a[0], c[1] - a[1])
        L = math.hypot(*t) or 1.0
        nx, ny = t[1] / L, -t[0] / L
        out.append((b[0] + nx * d, b[1] + ny * d))
    return out


def area(pts):
    return 0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))


def inside(pts, x, y):
    c = False
    n = len(pts)
    for i in range(n):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy or 1e-9
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def poly_dist(pts, x, y):
    d = min(seg_dist(x, y, *pts[i], *pts[(i + 1) % len(pts)]) for i in range(len(pts)))
    return -d if inside(pts, x, y) else d


BLOCKS = []        # (polygon, margin) kept clear of trees
TRACK_PTS = []     # the tracks' centre points, kept clear


def blocked(x, y, r):
    for poly, m, bb in BLOCKS:
        if bb[0] - r - m < x < bb[1] + r + m and bb[2] - r - m < y < bb[3] + r + m and poly_dist(poly, x, y) < r + m:
            return True
    if TRACK_KD is not None:
        _, _, d = TRACK_KD.find((x, y, 0.0))
        if d < r + 3.4:
            return True
    for cx_, cy_, hw_ in CAVE_VIEWS:                 # nothing stands between a cave's mouth and the camera
        dx, dy = x - cx_, y - cy_
        along = dx * CAM[0] + dy * CAM[1]
        if -4.0 < along < 36.0 and abs(-dx * CAM[1] + dy * CAM[0]) < hw_ + 2.5 + r:
            return True
    return False


CAVE_VIEWS = [(-30.0, -27.0, 7.0), (26.0, -37.0, 3.5), (15.0, 8.0, 3.5)]    # the bohío's front, the barns' doors
for _m in MOGS:
    for _ac, _zc, _hw, _hh, _d in _m.caves:
        if _zc < 12.0:
            _R0 = _m.r0(_ac)
            CAVE_VIEWS.append((_m.cx + _R0 * math.cos(_ac), _m.cy + _R0 * math.sin(_ac), _hw))


def block(poly, m=1.0):
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    BLOCKS.append((poly, m, (min(xs), max(xs), min(ys), max(ys))))


TRACK_KD = None


def gz(x, y):
    h = 0.0
    for m in MOGS:
        h = max(h, m.skirt(x, y))
    return h * ss(117.0, 107.0, math.hypot(x, y))


# ------------------------------------------------------------------ the ground: one piece with the base
def g_height(x, y):
    return gz(x / S, y / S) * S


# one grass over the whole floor, the towers' talus too: a second paint picked face by face drew a stepped edge
ground_tile(g_height, [MAT['pasture']], lambda z, nzv, x, y: 0)

for m in MOGS:
    m.build()
    m.stalactites(random.Random(m.seed + 5))


# ------------------------------------------------------------------ the tobacco fields: ridged rows of broad-leaf plants
def tobacco(x, y, z, Hp, nleaf, rr, young=False):
    ph = rr.uniform(0, TAU)
    beam('tobStalk', (x, y, z - 0.05), (x, y, z + Hp), 0.07)
    Lmax = (0.66 if young else 1.02) * rr.uniform(0.9, 1.1)
    key = 'tob1' if rr.random() < 0.55 else 'tob2'
    for k in range(nleaf):
        f = k / max(1, nleaf - 1)
        zl = z + Hp * (0.1 + 0.72 * f)
        L = Lmax * (1.0 - 0.45 * f) * rr.uniform(0.9, 1.1)
        az = ph + k * 2.39996
        el = math.radians(32 + 38 * f + rr.uniform(-6, 6))
        droop = 0.75 - 0.45 * f
        ch, sh = math.cos(az), math.sin(az)
        ce, se = math.cos(el), math.sin(el)
        sx, sy = -sh, ch

        def mid(t):
            return (x + ch * ce * L * t, y + sh * ce * L * t, zl + se * L * t - droop * L * t * t)
        V = [P(*mid(0.0))]
        for t, hw in ((0.32, 0.27), (0.64, 0.24)):
            m = mid(t)
            w = hw * L
            V += [P(m[0] + sx * w, m[1] + sy * w, m[2] - 0.25 * w), P(*m), P(m[0] - sx * w, m[1] - sy * w, m[2] - 0.25 * w)]
        V.append(P(*mid(1.0)))
        add('tobLow' if (k < 2 and not young) else key, V, [(0, 1, 2), (0, 2, 3), (1, 4, 5, 2), (2, 5, 6, 3), (4, 7, 5), (5, 7, 6)])


def span(loc, v):
    us = []
    n = len(loc)
    for i in range(n):
        (u1, v1), (u2, v2) = loc[i], loc[(i + 1) % n]
        if (v1 > v) != (v2 > v):
            us.append(u1 + (v - v1) * (u2 - u1) / (v2 - v1))
    if len(us) < 2:
        return None
    return min(us), max(us)


def clamp_circle(poly, R, ds=1.0):
    """A polygon cut to the disc of radius R: where it runs outside, the circle's arc from where it
    leaves to where it comes back stands in for it (no folds where a side meets the rim)."""
    pts = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        k = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / ds))
        pts += [(a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k) for j in range(k)]
    ins = [math.hypot(x, y) <= R for x, y in pts]
    if all(ins):
        return pts
    s0 = ins.index(True)
    pts, ins = pts[s0:] + pts[:s0], ins[s0:] + ins[:s0]

    def cross(p, q):                                  # where the segment p-q meets the circle
        lo, hi = 0.0, 1.0
        for _ in range(30):
            m = 0.5 * (lo + hi)
            x, y = p[0] + (q[0] - p[0]) * m, p[1] + (q[1] - p[1]) * m
            if (math.hypot(x, y) <= R) == (math.hypot(*p) <= R):
                lo = m
            else:
                hi = m
        return (p[0] + (q[0] - p[0]) * lo, p[1] + (q[1] - p[1]) * lo)
    out, a_exit = [], None
    m = len(pts)
    for i in range(m):
        p, q = pts[i], pts[(i + 1) % m]
        if ins[i]:
            out.append(p)
            if not ins[(i + 1) % m]:
                e = cross(p, q)
                out.append(e)
                a_exit = math.atan2(e[1], e[0])
        elif ins[(i + 1) % m]:
            e = cross(q, p)
            a_in = math.atan2(e[1], e[0])
            da = (a_in - a_exit + math.pi) % TAU - math.pi
            k = max(1, int(abs(da) * R / ds))
            out += [(R * math.cos(a_exit + da * j / k), R * math.sin(a_exit + da * j / k)) for j in range(1, k)]
            out.append(e)
    clean = []
    for x, y in out:
        if not clean or math.hypot(x - clean[-1][0], y - clean[-1][1]) > 0.3:
            clean.append((x, y))
    return clean


def field(corners, ang, kind, seed, pitch=None):
    """A field: its headland of bare red soil, then raised ridges along `ang`, cut to its outline."""
    rr = random.Random(seed)
    pitch = pitch or (2.05 if kind == 'mature' else 1.65)
    out = chaikin(clamp_circle(corners, 112.5), 2)
    if area(out) < 0:
        out = out[::-1]
    head = offset_poly(out, 1.8)
    # the headland: a thin solid of red soil (its top a hair over the ground)
    n = len(head)
    V = [P(x, y, -0.25) for x, y in head] + [P(x, y, 0.05) for x, y in head]
    F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    add('soilBase', V, F)
    block(head, 0.6)
    cu, su = math.cos(ang), math.sin(ang)
    cx = sum(p[0] for p in out) / len(out)
    cy = sum(p[1] for p in out) / len(out)
    loc = [((x - cx) * cu + (y - cy) * su, -(x - cx) * su + (y - cy) * cu) for x, y in out]
    vmin, vmax = min(p[1] for p in loc), max(p[1] for p in loc)
    nrows = int((vmax - vmin - 0.3) / pitch)
    v0 = 0.5 * (vmin + vmax) - nrows * pitch / 2
    hR = 0.68 if kind != 'ploughed' else 0.72
    prof = [(-0.5, 0.0), (-0.42, 0.1), (-0.32, 0.48), (-0.18, 0.87), (0.0, 1.0), (0.18, 0.87), (0.32, 0.48), (0.42, 0.1), (0.5, 0.0)]
    key = 'soilFresh' if kind == 'ploughed' else 'soilRidge'

    def W(u, v, z):
        return (cx + u * cu - v * su, cy + u * su + v * cu, z)
    for ri in range(nrows):
        vc = v0 + (ri + 0.5) * pitch
        cols = []
        for vf, zf in prof:
            sp = span(loc, vc + vf * pitch)
            if sp is None:
                break
            cols.append((vc + vf * pitch, sp[0] + 0.15, sp[1] - 0.15, zf))
        if len(cols) < len(prof) or min(c[2] - c[1] for c in cols) < 2.0:
            continue
        K_ = max(2, int(max(c[2] - c[1] for c in cols) / 0.9))
        V = []
        for i in range(K_ + 1):
            t = i / K_
            for v, u0, u1, zf in cols:
                u = u0 + t * (u1 - u0)
                taper = ss(u0, u0 + 0.9, u) * ss(u1, u1 - 0.9, u)
                V.append(P(*W(u, v, 0.08 + hR * zf * taper * (1.0 + 0.06 * math.sin(u * 2.3 + ri)))))
        m = len(prof)
        F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(K_) for j in range(m - 1)]
        add(key, V, F)
        if kind == 'ploughed':
            continue
        u0, u1 = cols[4][1] + 0.6, cols[4][2] - 0.6
        step = 1.05 if kind == 'mature' else 0.9
        u = u0 + rr.uniform(0, 0.4)
        while u < u1:
            x, y, _ = W(u + rr.uniform(-0.1, 0.1), vc + rr.uniform(-0.06, 0.06), 0)
            if kind == 'mature':
                tobacco(x, y, 0.08 + hR, rr.uniform(1.8, 2.3), rr.choice((8, 9, 9, 10)), rr)
            else:
                tobacco(x, y, 0.08 + hR, rr.uniform(0.75, 1.05), rr.choice((5, 6)), rr, young=True)
            u += step * rr.uniform(0.92, 1.08)
    return out


FIELDS = [
    ([(-15.5, -55), (-46, -55), (-46, -125), (-4.5, -125), (-4.5, -105), (-8.5, -85), (-14.8, -60)], math.radians(-78), 'mature', 1),
    ([(-50, -55), (-130, -55), (-130, -125), (-50, -125)], math.radians(0), 'young', 7),
    ([(-7, -44), (2, -41), (14, -47.5), (24, -50), (38, -52), (38, -125), (6.5, -125), (6, -105), (1, -85), (-5, -60)], math.radians(-82), 'mature', 2),
    ([(43, -54), (130, -54), (130, -125), (43, -125)], math.radians(8), 'mature', 8),
    ([(-50, -47), (-130, -47), (-130, -24), (-80, -21), (-50, -19)], math.radians(2), 'ploughed', 3),
    ([(47, -46), (130, -46), (130, -14), (66, -14), (48, -18)], math.radians(-82), 'young', 4),
    ([(-13, -8), (-106, -9), (-106, 4), (-74, 5), (-15, 8)], math.radians(4), 'mature', 5),
    ([(2, 17), (42, 17), (40, 30), (4, 31)], math.radians(-88), 'young', 6),
    ([(1, -27), (13, -33), (14.5, -12), (1, -10)], math.radians(0), 'young', 9),
]
for corners, ang, kind, seed in FIELDS:
    field(corners, ang, kind, seed)


# ------------------------------------------------------------------ the dirt tracks: smooth edges, two ruts and a grass strip
def track(pts, width=3.6, z=0.1, fade=(False, True), median=True):
    c = resample(chaikin(pts, 4, closed=False), 0.6)
    n = len(c)
    hw = width / 2
    prof = [(-hw - 0.7, -0.08), (-hw, z - 0.01), (-hw + 0.5, z), (-0.95, z - 0.04), (-0.5, z), (0.5, z), (0.95, z - 0.04), (hw - 0.5, z), (hw, z - 0.01), (hw + 0.7, -0.08)]
    V = []
    Lt = sum(math.hypot(c[i + 1][0] - c[i][0], c[i + 1][1] - c[i][1]) for i in range(n - 1))
    s = 0.0
    MV = []
    for i, (x, y) in enumerate(c):
        a, b = c[max(i - 1, 0)], c[min(i + 1, n - 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        L = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / L, tx / L
        if i:
            s += math.hypot(x - c[i - 1][0], y - c[i - 1][1])
        f = 1.0
        if fade[0]:
            f = min(f, ss(0.0, 4.0, s))
        if fade[1]:
            f = min(f, ss(Lt, Lt - 4.0, s))
        for v, zz in prof:
            V.append(P(x + nx * v, y + ny * v, zz * f + (-0.08) * (1 - f) if zz > 0 else zz))
        for v, zz in ((-0.42, z - 0.04), (-0.25, z + 0.09), (0.0, z + 0.12), (0.25, z + 0.09), (0.42, z - 0.04)):
            MV.append(P(x + nx * v, y + ny * v, (zz * f - 0.08 * (1 - f)) if f > 0.05 else -0.1))
        TRACK_PTS.append((x, y))
    m = len(prof)
    F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)]
    add('track', V, F)
    if median:
        F = [(i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j) for i in range(n - 1) for j in range(4)]
        add('verge', MV, F)
    return c


T1 = track([(1, -106), (-3, -85), (-10, -62), (-13, -42), (-10, -22), (-4, -5), (-6, 14), (-12, 32), (-16, 50), (-14, 62)], z=0.12, fade=(True, True))
T2 = track([(-9, -30), (2, -36), (14, -42), (22, -44), (26, -42)], width=3.2, z=0.09, fade=(True, True))
T3 = track([(-5, 2), (5, 5), (12, 7), (16, 8)], width=3.0, z=0.09, fade=(True, True))
TRACK_KD = KDTree(len(TRACK_PTS))
for i, (x, y) in enumerate(TRACK_PTS):
    TRACK_KD.insert((x, y, 0.0), i)
TRACK_KD.balance()


# ------------------------------------------------------------------ boarded walls with real openings
def cut_range(rg, zb, zt):
    a, b = rg
    out = []
    if zb > a:
        out.append((a, min(b, zb)))
    if zt < b:
        out.append((max(a, zt), b))
    return [r for r in out if r[1] - r[0] > 0.02]


def wall(F, A, B, n, ztop, openings=(), t=0.14, keys=('board', 'board2'), pitch=0.3, z0=0.0, rr=None, trim='trimW'):
    """A wall of vertical boards on a dark backing, from local A to B, its outer face towards n.
    openings: (s0, s1, zb, zt, kind) cut right through it, framed in trim (kind 'door', 'window', 'open')."""
    rr = rr or random.Random(7)
    L = math.hypot(B[0] - A[0], B[1] - A[1])
    d = ((B[0] - A[0]) / L, (B[1] - A[1]) / L)
    edges = [0.0, L] + [o[0] for o in openings] + [o[1] for o in openings]
    s = pitch
    while s < L - 0.05:
        if all(abs(s - e) > 0.1 for e in edges):
            edges.append(s)
        s += pitch
    cuts = sorted(set(round(e, 4) for e in edges))
    for sa, sb in zip(cuts, cuts[1:]):
        if sb - sa < 0.03:
            continue
        sm = 0.5 * (sa + sb)
        zt = ztop(sm)
        ranges = [(z0, zt)]
        for o in openings:
            if o[0] < sm < o[1]:
                ranges = [q for rg in ranges for q in cut_range(rg, o[2], o[3])]
        for za, zb in ranges:
            F.obox('inside', A, d, n, sa, sb, -t, 0.0, za, zb)
            g = 0.02
            F.obox(keys[0] if rr.random() < 0.6 else keys[1], A, d, n, sa + g, sb - g, -0.02, 0.045 + rr.uniform(-0.012, 0.012), za + 0.004, zb - 0.004)
    for s0, s1, zb, zo, kind in openings:
        jw = 0.14
        F.obox(trim, A, d, n, s0 - jw, s0 - 0.003, -0.03, 0.1, zb - (0.08 if kind == 'window' else 0.0), zo + 0.16)
        F.obox(trim, A, d, n, s1 + 0.003, s1 + jw, -0.03, 0.1, zb - (0.08 if kind == 'window' else 0.0), zo + 0.16)
        F.obox(trim, A, d, n, s0 - jw - 0.04, s1 + jw + 0.04, -0.03, 0.12, zo + 0.003, zo + 0.2)
        F.obox(trim, A, d, n, s0 + 0.003, s0 + 0.03, -t + 0.003, -0.003, zb + 0.003, zo - 0.003)
        F.obox(trim, A, d, n, s1 - 0.03, s1 - 0.003, -t + 0.003, -0.003, zb + 0.003, zo - 0.003)
        if kind == 'window':
            F.obox(trim, A, d, n, s0 - 0.22, s1 + 0.22, -t * 0.5, 0.17, zb - 0.1, zb - 0.002)
    return d


def door_leaf(F, hinge, base_dir, n_out, w, zb, zt, ang, key, rails='paint', planks=3):
    """A plank door leaf turned `ang` about its hinge (0 closed along base_dir, + towards n_out)."""
    c, s = math.cos(ang), math.sin(ang)
    du = (base_dir[0] * c + n_out[0] * s, base_dir[1] * c + n_out[1] * s)
    dn = (-du[1], du[0])
    th = 0.07
    for k in range(planks):
        F.obox(key, hinge, du, dn, w * k / planks + 0.008, w * (k + 1) / planks - 0.008, -th / 2, th / 2, zb, zt)
    for zz in (zb + 0.35, 0.5 * (zb + zt), zt - 0.45):
        F.obox(rails, hinge, du, dn, 0.06, w - 0.06, th / 2, th / 2 + 0.04, zz - 0.09, zz + 0.09)
        F.obox(rails, hinge, du, dn, 0.06, w - 0.06, -th / 2 - 0.04, -th / 2, zz - 0.09, zz + 0.09)


# ------------------------------------------------------------------ thatch in real layered bundles
def thatch_slope(e0, e1, r0, r1, rr, course=0.62, bw=0.3, thick=0.17, keys=('thatch1', 'thatch2', 'thatch3'), deck=True):
    """A thatched roof plane: its eave from e0 to e1 and its top edge from r0 to r1 (world metres), covered course
    by course from the eave up in overlapping bundles of palm thatch, each its own rounded sheaf."""
    E0, E1, R0, R1 = Vector(e0), Vector(e1), Vector(r0), Vector(r1)
    along = (E1 - E0)
    La = along.length
    ua = along / La
    up = ((R0 + R1) / 2 - (E0 + E1) / 2)
    Ls = up.length
    us = up / Ls
    nrm = ua.cross(us).normalized()
    if nrm.z < 0:
        nrm = -nrm
    if deck:
        pts = [E0 - ua * 0.15 - us * 0.1, E1 + ua * 0.15 - us * 0.1, R1 + ua * 0.15, R0 - ua * 0.15]
        V = [P(*(p - nrm * 0.28)) for p in pts] + [P(*(p + nrm * 0.02)) for p in pts]
        add('deck', V, BOX_F)
    nco = max(2, int(Ls / course) + 1)
    for ci in range(nco):
        s = min(Ls - 0.3, ci * course)
        off = (ci % 2) * 0.5 * bw
        a = -0.25 + off - rr.uniform(0, 0.2)
        while a < La + 0.25:
            w = bw * rr.uniform(0.85, 1.15)
            ln = course * 1.9 * rr.uniform(0.85, 1.12)
            sl = s + ln * 0.5 - (0.28 if ci == 0 else 0.0)
            c = E0 + ua * (a + w * 0.5) + us * sl + nrm * (thick * 0.55 + 0.03 * ci / nco)
            tilt = (us + nrm * 0.12).normalized()
            n2 = ua.cross(tilt).normalized()
            if n2.dot(nrm) < 0:
                n2 = -n2
            ellipsoid(keys[rr.randrange(len(keys))], c, ua, tilt, n2, w * 0.56, ln * 0.5, thick * rr.uniform(0.85, 1.15))
            a += w * 0.8
    return nrm


def ridge_cap(a, b, rr, r=0.34, sticks=True):
    A, B = Vector(a), Vector(b)
    n = max(2, int((B - A).length / 0.5))
    pts = [tuple(A + (B - A) * (i / n)) for i in range(n + 1)]
    sweep('thatch2', pts, [r * (1.0 + 0.12 * math.sin(i * 1.7)) for i in range(n + 1)], sides=10)
    if sticks:
        d = (B - A).normalized()
        side = d.cross(Vector((0, 0, 1))).normalized()
        k = 0.6
        L = (B - A).length
        while k < L - 0.4:
            m = A + d * k
            for sg in (-1, 1):
                beam('post', tuple(m + side * sg * 0.75 - Vector((0, 0, 0.55))), tuple(m - side * sg * 0.5 + Vector((0, 0, 0.75))), 0.09)
            k += 1.5


# ------------------------------------------------------------------ the farmer's bohío
def bohio(cx, cy, rot, rr):
    F = Frame(cx, cy, rot)
    hu, hv = 5.6, 4.0
    zf = 0.35
    zr, k = 9.6, 1.26
    # its low base of stone, the porch on it
    F.box('stoneBase', -hu - 0.35, -7.55, hu + 0.35, hv + 0.35, -0.3, zf - 0.04)
    for i in range(int(2 * (hu + 0.3) / 0.32)):
        u = -hu - 0.3 + 0.32 * i
        F.box('floor', u + 0.01, -7.5, u + 0.31, -hv, zf - 0.05, zf + rr.uniform(0.0, 0.012))
    F.box('stoneBase', -1.0, -8.25, 1.0, -7.55, -0.3, zf * 0.5)                 # the step up
    roof = lambda v: zr - k * abs(v) - 0.06

    def side_top(s):
        return roof(-hv + s)
    front = [(hu - 4.1 + 0.0, hu - 2.7, 1.45, 3.0, 'window'), (hu - 0.65, hu + 0.65, zf, 3.05, 'door'), (hu + 2.7, hu + 4.1, 1.45, 3.0, 'window')]
    wall(F, (-hu, -hv), (hu, -hv), (0, -1), lambda s: roof(-hv) - 0.02, front, z0=zf, rr=rr)
    wall(F, (hu, hv), (-hu, hv), (0, 1), lambda s: roof(hv) - 0.02, [(4.5, 6.0, 1.45, 3.0, 'window')], z0=zf, rr=rr)
    wall(F, (-hu, hv), (-hu, -hv), (-1, 0), lambda s: roof(hv - s), [(3.1, 4.7, 1.45, 3.0, 'window')], z0=zf, rr=rr)
    wall(F, (hu, -hv), (hu, hv), (1, 0), lambda s: roof(-hv + s), [(3.3, 4.7, 1.45, 3.0, 'window')], z0=zf, rr=rr)
    # the room inside: its floor and ceiling, seen dark through the openings
    F.box('floor', -hu + 0.1, -hv + 0.1, hu - 0.1, hv - 0.1, zf - 0.035, zf - 0.005)
    F.box('inside', -hu + 0.1, -hv + 0.1, hu - 0.1, hv - 0.1, 3.95, 4.05)
    # the door, open into the room; the windows' bars and their shutters folded back against the wall
    door_leaf(F, (-0.62, -hv + 0.07), (1, 0), (0, 1), 1.24, zf + 0.02, 3.02, math.radians(70), 'paint', rails='paint')
    for s0, s1, zb, zo, kind in front:
        if kind != 'window':
            continue
        u0, u1 = s0 - hu, s1 - hu
        for q in range(1, 6):
            u = u0 + (u1 - u0) * q / 6
            F.box('trimW', u - 0.035, -hv + 0.04, u + 0.035, -hv + 0.1, zb, zo)
        wsh = (u1 - u0) / 2
        for hinge, dirn in ((u0 - 0.15, -1), (u1 + 0.15, 1)):
            lo, hi = (hinge, hinge + wsh) if dirn > 0 else (hinge - wsh, hinge)
            for pk in range(2):
                F.box('paint', lo + pk * wsh / 2 + 0.01, -hv - 0.2, lo + (pk + 1) * wsh / 2 - 0.01, -hv - 0.13, zb + 0.02, zo - 0.02)
            for zz in (zb + 0.25, zo - 0.25):
                F.box('paint', lo + 0.04, -hv - 0.24, hi - 0.04, -hv - 0.2, zz - 0.07, zz + 0.07)
    for s0, s1, zb, zo, kind in [(3.1, 4.7, 1.45, 3.0, 'window')]:
        v0, v1 = hv - s1, hv - s0
        for q in range(1, 6):
            v = v0 + (v1 - v0) * q / 6
            F.box('trimW', -hu + 0.04, v - 0.035, -hu + 0.1, v + 0.035, zb, zo)
        for vv, sg in ((v0 - 0.15, -1), (v1 + 0.15, 1)):
            lo, hi = (vv, vv + 0.78) if sg > 0 else (vv - 0.78, vv)
            F.box('paint', -hu - 0.2, lo, -hu - 0.13, hi, zb + 0.02, zo - 0.02)
            for zz in (zb + 0.25, zo - 0.25):
                F.box('paint', -hu - 0.24, lo + 0.04, -hu - 0.2, hi - 0.04, zz - 0.07, zz + 0.07)
    # the porch: posts with brackets, a rail, two rocking chairs
    zp_front = 2.95
    kp = (roof(-hv) + 0.06 - zp_front) / (7.9 - hv)
    porch_roof = lambda v: roof(-hv) + 0.06 - kp * (-hv - v)
    for u in (-hu - 0.1, -1.9, 1.9, hu + 0.1):
        F.box('post', u - 0.12, -7.25, u + 0.12, -7.01, zf, porch_roof(-7.13) - 0.12)
    F.box('post', -hu - 0.3, -7.22, hu + 0.3, -7.04, porch_roof(-7.13) - 0.32, porch_roof(-7.13) - 0.1)
    for u0, u1 in ((-hu, -1.95), (1.95, hu)):
        F.box('post', u0, -7.19, u1, -7.07, zf + 0.85, zf + 0.95)
        F.box('post', u0, -7.19, u1, -7.07, zf + 0.25, zf + 0.33)
        nb = int((u1 - u0) / 0.32)
        for q in range(1, nb):
            u = u0 + (u1 - u0) * q / nb
            F.box('post', u - 0.03, -7.16, u + 0.03, -7.1, zf + 0.33, zf + 0.85)
    for u, turn in ((-3.3, 0.25), (3.4, -0.2)):
        cf = Frame(*F.w(u, -5.7)[:2], rot + turn, zf)
        for sg in (-1, 1):
            pts = [cf.w(sg * 0.3, -0.45 + 0.9 * q / 6, 0.06 + 0.12 * ((q - 3) / 3) ** 2) for q in range(7)]
            sweep('post', pts, 0.035, sides=5)
            cf.box('post', sg * 0.3 - 0.03, -0.15, sg * 0.3 + 0.03, -0.09, 0.1, 0.5)
            cf.box('post', sg * 0.3 - 0.03, 0.18, sg * 0.3 + 0.03, 0.24, 0.1, 1.15)
        cf.box('paint', -0.32, -0.2, 0.32, 0.22, 0.48, 0.55)
        cf.box('paint', -0.32, 0.2, 0.32, 0.26, 0.6, 1.12)
    # the roof: palm thatch in layered bundles, the porch's own slope, a ridge cap with crossed sticks
    ov = 1.0
    E = lambda u, v: F.w(u, v, roof(v) + 0.06)
    thatch_slope(F.w(-hu - ov, hv + ov, roof(hv + ov) + 0.06), F.w(hu + ov, hv + ov, roof(hv + ov) + 0.06), F.w(-hu - ov, 0, zr), F.w(hu + ov, 0, zr), rr)
    thatch_slope(F.w(hu + ov, -hv, roof(-hv) + 0.06), F.w(-hu - ov, -hv, roof(-hv) + 0.06), F.w(hu + ov, 0, zr), F.w(-hu - ov, 0, zr), rr)
    thatch_slope(F.w(hu + ov, -7.9, zp_front), F.w(-hu - ov, -7.9, zp_front), F.w(hu + ov, -hv + 0.2, porch_roof(-hv + 0.2)), F.w(-hu - ov, -hv + 0.2, porch_roof(-hv + 0.2)), rr)
    ridge_cap(F.w(-hu - ov - 0.2, 0, zr + 0.3), F.w(hu + ov + 0.2, 0, zr + 0.3), rr)
    # the gable ends' boards up under the roof (the side walls run to the roof line already)
    return F


# ------------------------------------------------------------------ the tobacco barns
def barn(cx, cy, rot, W, L, eave, ridge, rr, side_doors=True, door_angle=110.0):
    F = Frame(cx, cy, rot)
    hw, hl = W / 2, L / 2
    ov, go = 1.0, 0.9
    k = (ridge - eave) / (hw + ov)
    zr = lambda u: ridge - k * abs(u)
    # the gable ends: boards to the roof, a big doorway with its leaves open, a vent under the ridge
    front = [(hw - 2.05, hw + 2.05, 0.0, 4.7, 'door'), (hw - 0.75, hw + 0.75, ridge - 3.6, ridge - 2.1, 'open')]
    wall(F, (-hw, -hl), (hw, -hl), (0, -1), lambda s: zr(-hw + s) - 0.25, front, t=0.16, keys=('bboard', 'bboard2'), pitch=0.36, rr=rr, trim='post', z0=-0.05)
    back = [(hw - 2.05, hw + 2.05, 0.0, 4.7, 'door')]
    wall(F, (hw, hl), (-hw, hl), (0, 1), lambda s: zr(hw - s) - 0.25, back, t=0.16, keys=('bboard', 'bboard2'), pitch=0.36, rr=rr, trim='post', z0=-0.05)
    for sg in (-1, 1):
        A, B = ((-hw, hl), (-hw, -hl)) if sg < 0 else ((hw, -hl), (hw, hl))
        nside = Frame(0, 0, rot).dirw(sg, 0)
        ops = []
        if side_doors and nside[0] * CAM[0] + nside[1] * CAM[1] > 0:
            ops = [(L * 0.3 - 0.8, L * 0.3 + 0.8, 0.0, 2.3, 'door'), (L * 0.7 - 0.8, L * 0.7 + 0.8, 0.0, 2.3, 'door')]
        wall(F, A, B, (sg, 0), lambda s: zr(hw) - 0.25, ops, t=0.16, keys=('bboard', 'bboard2'), pitch=0.36, rr=rr, trim='post', z0=-0.05)
        for s0, s1, zb, zo, kind in ops:
            hinge = (A[0], A[1] + (B[1] - A[1]) / abs(B[1] - A[1]) * s0)
            bd = (0, (B[1] - A[1]) / abs(B[1] - A[1]))
            door_leaf(F, (hinge[0] + sg * 0.09, hinge[1]), bd, (sg, 0), s1 - s0, 0.05, 2.25, math.radians(105), 'bboard', rails='bboard2')
    # the big doors open outward
    for hu_, bd in ((-2.05, (1, 0)), (2.05, (-1, 0))):
        door_leaf(F, (hu_, -hl - 0.12), bd, (0, -1), 2.0, 0.06, 4.65, math.radians(door_angle + rr.uniform(-12, 8)), 'bboard', rails='bboard2', planks=6)
    for hu_, bd in ((-2.05, (1, 0)), (2.05, (-1, 0))):
        door_leaf(F, (hu_, hl + 0.12), bd, (0, 1), 2.0, 0.06, 4.65, 0.0, 'bboard', rails='bboard2', planks=6)
    # inside: an earth floor, the frame of posts and tie beams, and tiers of poles hung with tobacco leaves
    F.box('yard', -hw + 0.05, -hl + 0.05, hw - 0.05, hl - 0.05, -0.1, 0.035)
    nb = int(L / 4.0)
    for i in range(nb + 1):
        v = -hl + 0.5 + (L - 1.0) * i / nb
        F.box('post', -0.15, v - 0.15, 0.15, v + 0.15, 0.0, ridge - 0.3)
        for sg in (-1, 1):
            F.box('post', sg * (hw - 0.45) - 0.14, v - 0.14, sg * (hw - 0.45) + 0.14, v + 0.14, 0.0, zr(hw - 0.45) - 0.25)
        F.box('post', -hw + 0.3, v - 0.1, hw - 0.3, v + 0.1, eave + 0.55, eave + 0.75)
    F.box('post', -0.12, -hl + 0.3, 0.12, hl - 0.3, ridge - 0.55, ridge - 0.3)
    for sg in (-1, 1):
        F.box('post', sg * (hw - 0.45) - 0.1, -hl + 0.3, sg * (hw - 0.45) + 0.1, hl - 0.3, eave + 0.75, eave + 0.95)
    tiers = []
    z = 2.5
    while z < ridge - 1.6:
        tiers.append(z)
        z += 1.15
    v = -hl + 0.7
    while v < hl - 0.6:
        for zt in tiers:
            um = min(hw - 0.5, (ridge - zt - 0.7) / k)
            if um < 0.8:
                continue
            F.box('post', -um, v - 0.04, um, v + 0.04, zt - 0.04, zt + 0.04)
            u = -um + 0.12
            while u < um - 0.1:
                ln = rr.uniform(0.75, 1.05)
                wl = rr.uniform(0.12, 0.17)
                tw = rr.uniform(-0.35, 0.35)
                c, s_ = math.cos(tw), math.sin(tw)
                sway = rr.uniform(-0.08, 0.08)
                pts = [(-0.05, 0.0, 0.0), (0.05, 0.0, 0.0), (wl, 0.0, -0.35 * ln), (0.0, sway, -ln), (-wl, 0.0, -0.35 * ln)]
                V = [P(*F.w(u + c * a - s_ * b, v + s_ * a + c * b, zt - 0.02 + zz)) for a, b, zz in pts]
                add(rr.choice(('dry1', 'dry1', 'dry2', 'dry3')), V, [(0, 1, 2, 3, 4)])
                u += rr.uniform(0.17, 0.24)
        v += 0.95
    # the roof: thatch down almost to the ground, a ridge cap
    for sg in (-1, 1):
        e0 = F.w(sg * (hw + ov), -sg * (hl + go), eave)
        e1 = F.w(sg * (hw + ov), sg * (hl + go), eave)
        r0 = F.w(0, -sg * (hl + go), ridge)
        r1 = F.w(0, sg * (hl + go), ridge)
        thatch_slope(e0, e1, r0, r1, rr, course=0.7, bw=0.34, thick=0.2)
    ridge_cap(F.w(0, -hl - go - 0.3, ridge + 0.35), F.w(0, hl + go + 0.3, ridge + 0.35), rr, r=0.42)
    return F


def drying_rack(cx, cy, rot, L, rr):
    F = Frame(cx, cy, rot)
    for v in (-L / 2, L / 2):
        for sg in (-1, 1):
            beam('post', F.w(sg * 0.9, v, 0.0), F.w(0, v, 2.4), 0.12)
    F.box('post', -0.06, -L / 2 - 0.2, 0.06, L / 2 + 0.2, 2.15, 2.27)
    for v in [(-L / 2 + 0.5 + (L - 1.0) * q / 7) for q in range(8)]:
        F.box('post', -1.2, v - 0.035, 1.2, v + 0.035, 2.27, 2.34)
        u = -1.1
        while u < 1.1:
            ln = rr.uniform(0.8, 1.05)
            wl = rr.uniform(0.13, 0.18)
            tw = rr.uniform(-0.4, 0.4)
            c, s_ = math.cos(tw), math.sin(tw)
            pts = [(-0.05, 0.0, 0.0), (0.05, 0.0, 0.0), (wl, 0.0, -0.35 * ln), (0.0, 0.05, -ln), (-wl, 0.0, -0.35 * ln)]
            V = [P(*F.w(u + c * a - s_ * b, v + s_ * a + c * b, 2.28 + zz)) for a, b, zz in pts]
            add(rr.choice(('tob2', 'tobLow', 'dry3', 'dry1')), V, [(0, 1, 2, 3, 4)])
            u += rr.uniform(0.16, 0.22)


BOHIO = (-30.0, -24.0, 0.0)
BARN1 = (26.0, -23.0, 0.0, 13.0, 27.0, 2.6, 12.5)
BARN2 = (26.0, 8.0, -math.pi / 2, 11.0, 21.0, 2.5, 10.8)
bohio(*BOHIO, random.Random(5))
barn(*BARN1, random.Random(6))
barn(*BARN2, random.Random(7), door_angle=125.0)
drying_rack(38.5, -33.0, 0.25, 7.5, random.Random(8))

# the farmyard: packed earth, a rail fence with a gate, a path in from the track
YARD = chaikin([(-46, -46), (-16, -45), (-15, -13), (-45, -12)], 1)
n = len(YARD)
add('yard', [P(x, y, -0.2) for x, y in YARD] + [P(x, y, 0.04) for x, y in YARD], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
block(YARD, 0.5)
_loop = offset_poly(YARD, -0.8)
fence = resample(_loop + [_loop[0]], 2.4)
fr = random.Random(9)
for i, (x, y) in enumerate(fence):
    if -21 < x < -12 and -30 < y < -18:          # the gate gap towards the track
        continue
    if -34 < x < -26 and y < -40:                # open towards the porch
        continue
    beam('post', (x, y, -0.2), (x + fr.uniform(-0.05, 0.05), y, 1.45), 0.13)
    if i + 1 < len(fence):
        x2, y2 = fence[i + 1]
        if (-21 < x2 < -12 and -30 < y2 < -18) or (-34 < x2 < -26 and y2 < -40):
            continue
        for zz in (0.55, 1.15):
            beam('post', (x, y, zz), (x2, y2, zz + fr.uniform(-0.05, 0.05)), 0.08)

block([(x, y) for x, y in [(-37, -33), (-23, -33), (-23, -19), (-37, -19)]], 1.5)
for cx_, cy_, rot_, W_, L_, *_ in (BARN1, BARN2):
    c, s_ = math.cos(rot_), math.sin(rot_)
    hw_, hl_ = W_ / 2 + 1.2, L_ / 2 + 1.0
    block([(cx_ + c * u - s_ * v, cy_ + s_ * u + c * v) for u, v in ((-hw_, -hl_ - 4), (hw_, -hl_ - 4), (hw_, hl_), (-hw_, hl_))], 1.5)
block([(34, -38), (43, -38), (43, -28), (34, -28)], 0.8)


# ------------------------------------------------------------------ oxen yoked to a wooden plough, the ploughman behind
def ox(parts_, x, y, a, s=1.4):
    ca, sa = math.cos(a), math.sin(a)

    def Q(u, v, z):
        return Vector(P(x + ca * u - sa * v, y + sa * u + ca * v, z))
    q = Quaternion((0.0, 0.0, 1.0), a)
    parts_.append(('ELLIPSOID', Q(0.0, 0.0, 1.0 * s), 0.5 * s, (1.8, 0.95, 1.0), q))
    parts_.append(('BALL', Q(0.5 * s, 0.0, 1.42 * s), 0.26 * s, (1.0, 1.0, 1.0), q))
    parts_.append(('BALL', Q(0.82 * s, 0.0, 0.74 * s), 0.16 * s, (1.0, 1.0, 1.0), q))
    parts_.append(('ELLIPSOID', Q(0.98 * s, 0.0, 1.05 * s), 0.18 * s, (1.6, 0.9, 1.0), q))
    parts_.append(('ELLIPSOID', Q(1.25 * s, 0.0, 0.98 * s), 0.17 * s, (1.5, 0.85, 1.0), q))
    leg = q @ Quaternion((0.0, 1.0, 0.0), 0.5 * math.pi)
    for u, sw in ((-0.6, 0.12), (0.55, -0.1)):
        for v in (-0.2, 0.2):
            parts_.append(('CAPSULE', Q((u + sw * (1 if v > 0 else -1)) * s, v * s, 0.42 * s), 0.09 * s, (0.32 * s * S, 1.0, 1.0), leg))
    parts_.append(('CAPSULE', Q(-0.95 * s, 0.0, 0.75 * s), 0.05 * s, (0.3 * s * S, 1.0, 1.0), q @ Quaternion((0.0, 1.0, 0.0), 1.2)))
    hx, hy = x + ca * 1.18 * s, y + sa * 1.18 * s
    for sg in (-1, 1):
        px, py = -sa * sg, ca * sg
        pts = [(hx + px * 0.1 * s, hy + py * 0.1 * s, 1.12 * s), (hx + px * 0.28 * s - ca * 0.05, hy + py * 0.28 * s - sa * 0.05, 1.2 * s),
               (hx + px * 0.38 * s + ca * 0.02, hy + py * 0.38 * s + sa * 0.02, 1.4 * s)]
        sweep('horn', pts, [0.06 * s, 0.045 * s, 0.02 * s], sides=6)


HERD = {'vnOxWhite': ('#d8d0bf', []), 'vnOxBrown': ('#9a744f', [])}
OXA = math.radians(178)
OX0 = (-64.0, -33.6)
ca_, sa_ = math.cos(OXA), math.sin(OXA)
for name, off in (('vnOxWhite', -0.78), ('vnOxBrown', 0.78)):
    ox(HERD[name][1], OX0[0] - sa_ * off, OX0[1] + ca_ * off, OXA)
for name, (colour, parts_) in HERD.items():
    mb = bpy.data.metaballs.new(name)
    mb.resolution = mb.render_resolution = 0.0009
    for kind, co, r, size, q in parts_:
        el = mb.elements.new(type=kind)
        el.co, el.radius, el.rotation = co, 1.6 * r * S, q
        if kind == 'CAPSULE':
            el.size_x = size[0]
        else:
            el.size_x, el.size_y, el.size_z = size
    mb.materials.append(material(name, colour, 0.8, vary=colour, vary_scale=40))
    bpy.context.scene.collection.objects.link(bpy.data.objects.new(name, mb))


def W_(u, v, z):
    return (OX0[0] + ca_ * u - sa_ * v, OX0[1] + sa_ * u + ca_ * v, z)


s_ox = 1.4
beam('post', W_(1.05 * s_ox, -1.25, 1.4 * s_ox), W_(1.05 * s_ox, 1.25, 1.4 * s_ox), 0.18)          # the yoke on their necks
for sg in (-1, 1):
    for dv in (-0.32, 0.32):
        beam('post', W_(1.0 * s_ox, sg * 0.78 + dv, 1.4 * s_ox), W_(1.0 * s_ox, sg * 0.78 + dv, 1.0 * s_ox), 0.05)
beam('post', W_(1.05 * s_ox, 0.0, 1.38 * s_ox), W_(-2.9, 0.0, 0.75), 0.12)                              # the pole back to the plough
beam('post', W_(-2.9, 0.0, 0.75), W_(-3.6, 0.0, 0.1), 0.14)                                            # the plough's beam into the soil
beam('iron', W_(-3.55, 0.0, 0.12), W_(-3.1, 0.0, -0.08), 0.12, 0.3)                                    # its share
beam('post', W_(-3.6, 0.0, 0.1), W_(-4.6, 0.0, 1.25), 0.1)                                             # the handle
beam('post', W_(-4.55, -0.25, 1.2), W_(-4.55, 0.25, 1.2), 0.07)


# ------------------------------------------------------------------ hedgerows, palms, the woods at the towers' feet
HR = random.Random(31)
TREES = {}


def tree_free(x, y, r, k=0.6):
    gx, gy = int(x // 6), int(y // 6)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for ox_, oy_, orr in TREES.get((gx + i, gy + j), ()):
                if math.hypot(x - ox_, y - oy_) < k * (r + orr):
                    return False
    return True


def tree_take(x, y, r):
    TREES.setdefault((int(x // 6), int(y // 6)), []).append((x, y, r))


def in_mogote(x, y, pad=0.0):
    for m in MOGS:
        dx, dy = x - m.cx, y - m.cy
        if math.hypot(dx, dy) < m.r0(math.atan2(dy, dx)) * 0.92 + pad:
            return True
    return False


PALMS = []


def palm_at(x, y, h, seed, verge=False):
    if math.hypot(x, y) > REACH - 8.0 or in_mogote(x, y, 1.0):
        return False
    if verge:                                        # on a track's verge: clear of fields and buildings only
        if any(bb[0] - 1.5 < x < bb[1] + 1.5 and bb[2] - 1.5 < y < bb[3] + 1.5 and poly_dist(poly, x, y) < 0.9 for poly, m, bb in BLOCKS):
            return False
        if TRACK_KD.find((x, y, 0.0))[2] < 2.9:
            return False
        for cx_, cy_, hw_ in CAVE_VIEWS:
            dx, dy = x - cx_, y - cy_
            if -4.0 < dx * CAM[0] + dy * CAM[1] < 36.0 and abs(-dx * CAM[1] + dy * CAM[0]) < hw_ + 3.0:
                return False
    elif blocked(x, y, 0.8):
        return False
    if any(math.hypot(x - px, y - py) < 4.0 for px, py in PALMS):
        return False
    royal_palm(x, y, gz(x, y) - 0.2, h, seed)
    PALMS.append((x, y))
    tree_take(x, y, 1.2)
    return True


def hedgerow(pts, rmin=1.3, rmax=2.4, gap=0.22, palms=0.1, tones=('hedge1', 'hedge2', 'hedge3')):
    c = resample(chaikin(pts, 3, closed=False), 1.0)
    i = 0
    while i < len(c):
        x, y = c[i]
        x += HR.uniform(-0.8, 0.8)
        y += HR.uniform(-0.8, 0.8)
        r = HR.uniform(rmin, rmax)
        if HR.random() < gap:
            i += HR.randint(2, 5)
            continue
        if HR.random() < palms:
            palm_at(x, y, HR.uniform(14.0, 19.0), HR.randint(0, 99999))
        if math.hypot(x, y) + 1.35 * r < REACH - 1.5 and not blocked(x, y, 0.6 * r) and tree_free(x, y, r, 0.5):
            tree_group(HR.choice(tones), x, y, gz(x, y), r, HR, trunk=HR.random() < 0.3, lift=0.95)
            tree_take(x, y, r)
        i += max(1, int(r * 1.1))


hedgerow([(-15, -50.5), (-40, -51), (-70, -51), (-106, -51)], rmin=1.1, rmax=1.9, palms=0.14)
hedgerow([(44, -50), (70, -50), (104, -50)], rmin=1.1, rmax=1.9, palms=0.14)
hedgerow([(-48, -57), (-48, -80), (-48, -104)], rmin=0.9, rmax=1.4, gap=0.35, palms=0.2)
hedgerow([(40.5, -57), (40.5, -80), (40.5, -101)], rmin=0.9, rmax=1.4, gap=0.35, palms=0.2)
hedgerow([(-46, -14), (-58, -13.5), (-80, -14.5), (-106, -15)], rmin=1.0, rmax=1.6, palms=0.15)
hedgerow([(43, -22), (44, -8), (50, -2)], rmin=1.2, rmax=2.0, palms=0.2)
hedgerow([(-4, 13), (-2, 34)], rmin=1.1, rmax=1.8, palms=0.25)
# along the rim, just outside the fields' headlands: a low hedge of overlapping crowns, broken by a few gates
RIM_HEDGE = []
a, gate = math.radians(150.0), 0.0
while a < math.radians(384.0):
    r = HR.uniform(0.8, 1.15)
    rc = 117.9 - 1.25 * r - HR.uniform(0.0, 0.3)
    x, y = rc * math.cos(a), rc * math.sin(a)
    if HR.random() < 0.012:
        gate = a + HR.uniform(3.5, 6.0) / 116.0
    if a > gate and not blocked(x, y, 0.5 * r) and tree_free(x, y, r, 0.5):
        RIM_HEDGE.append((x, y, r))
        tn = 'hedge1' if nz(x / 9.0, y / 9.0, 3.3) > 0.1 else ('hedge3' if nz(x / 9.0, y / 9.0, 7.7) > 0.15 else 'hedge2')
        cz = gz(x, y) + 0.68 * r
        crown(tn, x, y, cz, r, HR.uniform(0.72, 0.85))
        if HR.random() < 0.45:
            crown(tn, x + HR.uniform(-0.3, 0.3), y + HR.uniform(-0.3, 0.3), cz + 0.45 * r, 0.62 * r, 0.8)
    a += HR.uniform(0.95, 1.25) / 116.0
for x, y, r in RIM_HEDGE:
    tree_take(x, y, r)

# royal palms: lining the track, round the farm and the barns, out in the pasture
for x, y in [(-42, -16), (-19, -15.5), (-45, -31)]:        # in the farmyard
    royal_palm(x, y, -0.2, rng.uniform(15.0, 20.0), rng.randint(0, 99999))
    PALMS.append((x, y))
for x, y in [(38, -20), (40, 13), (-70, 9), (-22, 14), (52, 30), (60, -6), (-33, 22), (-8, 40), (64, 38), (36, -12), (12, 40), (-84, 6)]:
    palm_at(x, y, rng.uniform(15.0, 21.0), rng.randint(0, 99999))
for i, (x, y) in enumerate(resample(chaikin([(1, -106), (-3, -85), (-10, -62), (-13, -42), (-10, -22), (-4, -5), (-6, 14), (-12, 32)], 4, closed=False), 13.0)):
    sg = 1 if i % 2 else -1
    palm_at(x + sg * 3.3, y + rng.uniform(-1, 1), rng.uniform(15.0, 20.0), rng.randint(0, 99999), verge=True)

# the woods at the towers' feet and between them, thick on their wooded talus, a few trees at their sheer fronts
WR = random.Random(77)
for m in MOGS:
    tries = int(m.rx * m.ry * 2.2)
    for _ in range(tries):
        a = WR.uniform(0, TAU)
        if math.cos(a - TH_CAM) < -0.55:
            continue
        hs = m.hs(a)
        Wd = 2.0 * hs + 3.0
        e = WR.uniform(-0.5, Wd + 4.0)
        rf = m.r0(a)
        x, y = m.cx + (rf + e) * math.cos(a), m.cy + (rf + e) * math.sin(a)
        if hs < 1.5:
            if e > 5.0 or WR.random() > (0.12 if m.H < 40 else 0.35):
                continue
            if any(abs(wrap(a - ac) * rf) < hw + 2.5 for ac, zc, hw, hh, d in m.caves):
                continue
        r = WR.uniform(2.0, 3.4) if hs >= 1.5 else WR.uniform(1.5, 2.6)
        if math.hypot(x, y) + 1.35 * r > REACH - 1.5 or blocked(x, y, 0.5 * r) or not tree_free(x, y, r, 0.6):
            continue
        tn = WR.choice(('mog1', 'mog2', 'mog3', 'hedge1'))
        tree_group(tn, x, y, gz(x, y) - 0.2, r, WR, trunk=False, lift=1.0)
        tree_take(x, y, r)
        if WR.random() < 0.05:
            palm_at(x + WR.uniform(-2, 2), y + WR.uniform(-2, 2), WR.uniform(16.0, 22.0), WR.randint(0, 99999))
# filling the ground between the towers, behind the fields
for _ in range(5000):
    x, y = WR.uniform(-112, 112), WR.uniform(5, 112)
    if math.hypot(x, y) > REACH - 5.0 or in_mogote(x, y, 1.5):
        continue
    if x * CAM[0] + y * CAM[1] < -100:
        continue
    near_front = False
    for m in MOGS:                                   # thin in front of the sheer walls the camera sees
        dx, dy = x - m.cx, y - m.cy
        a = math.atan2(dy, dx)
        if math.hypot(dx, dy) - m.r0(a) < 14.0 and math.cos(a - TH_CAM) > 0.3:
            near_front = True
    if near_front and WR.random() < 0.75:
        continue
    r = WR.uniform(1.8, 3.2)
    if math.hypot(x, y) + 1.35 * r > REACH - 1.5 or blocked(x, y, 0.5 * r) or not tree_free(x, y, r, 0.62):
        continue
    tree_group(WR.choice(('mog2', 'hedge1', 'hedge3', 'mog1')), x, y, gz(x, y) - 0.2, r, WR, trunk=WR.random() < 0.2, lift=1.0)
    tree_take(x, y, r)

for m in MOGS:
    m.dress(random.Random(m.seed * 3 + 1))


# ------------------------------------------------------------------ farm folk
SPOTS = [W_(-5.3, 0.0, 0.08), (-29.0, -29.8, 0.35), (-26.4, -28.9, 0.35), (24.5, -38.5, 0.04), (31.5, -40.0, 0.05),
         (30.0, -70.0, 0.1), (52.0, -78.0, 0.1), (-40.0, -78.0, 0.1), (-11.5, -50.0, 0.12), (12.0, 6.5, 0.09), (-20.0, -10.0, 0.0)]
K = Kit(PL)
K.people([(x, y, z) for x, y, z in SPOTS], PL.people_scale(1.5), seed=1959)


# ------------------------------------------------------------------ build everything collected
SMOOTH = {'rockDrip', 'palmTrunk', 'crownshaft', 'rachis', 'trunk', 'horn', 'thatch1', 'thatch2', 'thatch3', 'track', 'verge',
          'soilRidge', 'soilFresh', 'tob1', 'tob2', 'tobLow'}
KEYMAT = dict(MAT)
KEYMAT['rockDrip'] = MAT['drip']
for key, (V, Fc) in ACC.items():
    me = bpy.data.meshes.new('vn_' + key)
    me.from_pydata(V, [], Fc)
    me.update()
    me.materials.append(KEYMAT[key])
    me.polygons.foreach_set('use_smooth', [key in SMOOTH] * len(me.polygons))
    ob = bpy.data.objects.new('vn_' + key, me)
    bpy.context.scene.collection.objects.link(ob)
for tone, blobs in CROWNS.items():
    big = [b for b in blobs if b[1] > 1.25 * S]
    small = [b for b in blobs if b[1] <= 1.25 * S]
    if big:
        blob_cloud('vnCrowns_' + tone, CANOPY[tone], big, subdivisions=2)
    if small:
        blob_cloud('vnCrownsS_' + tone, CANOPY[tone], small, subdivisions=1)
_args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if len(_args) > 4 and _args[4]:                      # a check of one part of the picture at a larger size
    _x0, _x1, _y0, _y1 = map(float, _args[4].split(','))
    _r = bpy.context.scene.render
    _r.use_border, _r.use_crop_to_border = True, True
    _r.border_min_x, _r.border_max_x, _r.border_min_y, _r.border_max_y = _x0, _x1, _y0, _y1
print('palms', len(PALMS), 'crowns', sum(len(b) for b in CROWNS.values()), 'verts', sum(len(v[0]) for v in ACC.values()))
render('vinales')
