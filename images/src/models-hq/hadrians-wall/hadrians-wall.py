# Hadrian's Wall at Crag Lough (Northumberland) in the high-quality look (hq.py, parts.py, scenery.py), laid out
# in metres and seen from the north, the side the Whin Sill breaks off in cliffs. The crag runs across the tile
# in a shallow bow, rising inside the rim and coming down to the turf before it: Highshield Crags on the left
# (east) over Crag Lough, Sycamore Gap (no tree: it was felled in 2023), a short crag, Castle Nick with
# Milecastle 39, and Peel Crags on the right with the footings of Turret 39a. The cliffs are columnar dolerite:
# rows of five- to seven-sided columns with chamfered arrises, cross-joints cut in as grooves, broken tops
# stepping down to ledges with turf and heath on them, fissures where a column has fallen, and a talus of
# angular blocks and fallen column lengths at the foot running into the lough. On the crest the Wall rides
# every rise and dip: coursed facing stones on both faces with an offset footing course, laid over a mortared
# rubble core that shows on top where the turf capping has gone, the ends stepped down as a ruin. Milecastle
# 39 stands against its south face in a levelled platform in the nick: its walls the same masonry, rounded at
# the south corners, the north gate through the Wall and the south gate each between piers of big dressed
# through-blocks with a threshold and stop block, the footings of its two buildings inside and the road between
# the gates. The Hadrian's Wall Path runs along the south side with stone steps down into the nicks, with
# walkers; drystone field walls (stones in courses, upright copes) cross the pasture in front and the slope
# behind; sheep graze; reeds stand round the lough, which lies level in its basin; a stand of Scots pines at
# its east end and a few hawthorns. The ground is one piece with its base (ground_tile).
# Run: blender -b --factory-startup -P hadrians-wall.py -- hadrians-wall-1024.png 1024 hadrians-wall.blend [samples]
import os
import sys
import math
import random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import sst, cavity
import hq
from parts import Kit
from scenery import Land, grass_drifts, _sedge, _prism
from mathutils import noise as mnoise
from mathutils.kdtree import KDTree

setup(base=False)
S = 0.038                                                    # tile units to the metre: the base is 79 m across
PL = Plan(S)
K = Kit(PL)
rng = random.Random(3939)
CA, SA = math.cos(math.radians(32.0)), math.sin(math.radians(32.0))


# ------------------------------------------------------------------ the plan: u across the view (east on the left), v away from the camera (south)
def xy(u, v):
    return CA * u + SA * v, -SA * u + CA * v


def uv(x, y):
    return CA * x - SA * y, SA * x + CA * y


def T(u, v, z):
    p = PL.p(*xy(u, v), z)
    return (p.x, p.y, p.z)


def n2(u, v, f, seed):
    return mnoise.noise(Vector((u * f, v * f, seed)))


def smin(a, b, k):
    h = max(0.0, min(1.0, 0.5 + 0.5 * (b - a) / k))
    return b + (a - b) * h - k * h * (1.0 - h)


def running(vals, m, fn):
    return [fn(vals[max(0, k - m):k + m + 1]) for k in range(len(vals))]


def resample(pts, ds):
    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    n = max(2, int(cum[-1] / ds) + 1)
    out, j = [], 0
    for k in range(n):
        s = cum[-1] * k / (n - 1)
        while j < len(pts) - 2 and cum[j + 1] < s:
            j += 1
        seg = cum[j + 1] - cum[j]
        t = (s - cum[j]) / seg if seg > 1e-9 else 0.0
        out.append((pts[j][0] + (pts[j + 1][0] - pts[j][0]) * t, pts[j][1] + (pts[j + 1][1] - pts[j][1]) * t))
    return out, cum[-1] / (n - 1)


class Line:
    """A line of (u, v) points resampled every ds metres, its left normals, looked up by distance along it."""

    def __init__(self, pts, ds=0.2):
        P_, self.ds = resample(pts, ds)
        self.f = []
        for k in range(len(P_)):
            a, b = P_[max(k - 1, 0)], P_[min(k + 1, len(P_) - 1)]
            tu, tv = b[0] - a[0], b[1] - a[1]
            L = math.hypot(tu, tv) or 1.0
            self.f.append((P_[k][0], P_[k][1], -tv / L, tu / L))
        self.L = self.ds * (len(P_) - 1)

    def at(self, s):
        s = min(max(s, 0.0), self.L)
        i = min(int(s / self.ds), len(self.f) - 2)
        t = s / self.ds - i
        a, b = self.f[i], self.f[i + 1]
        return tuple(a[j] + (b[j] - a[j]) * t for j in range(4))


def kd(pts):
    tree = KDTree(len(pts))
    for k, (u, v) in enumerate(pts):
        tree.insert((u, v, 0.0), k)
    tree.balance()
    return tree


def emit(name, V, F, mats, idx=None, bevel=0.0, smooth=False):
    """One object from vertex and face lists (tile units), its normals made consistent, one material per
    face from `idx`, a chamfer on every edge if `bevel` (metres)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    if idx is not None:
        me.polygons.foreach_set('material_index', idx)
    me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons))
    ob = bpy.data.objects.new(name, me)
    hq.COL.objects.link(ob)
    if bevel:
        mod = ob.modifiers.new('bevel', 'BEVEL')
        mod.width = bevel * S
        mod.segments = 1
        mod.limit_method = 'ANGLE'
    return ob


def hull_templates(n, seed, roundness=0.8):
    """Angular stones: hulls of points on a cube's faces, pulled in at random (cut corners, uneven faces)."""
    rr = random.Random(seed)
    out = []
    for _ in range(n):
        bm = bmesh.new()
        for _k in range(18):
            p = [rr.uniform(-1.0, 1.0) for _a in range(3)]
            m = max(abs(c) for c in p) or 1.0
            f = rr.uniform(roundness, 1.0)
            bm.verts.new([c / m * f for c in p])
        hull = bmesh.ops.convex_hull(bm, input=list(bm.verts))
        bmesh.ops.delete(bm, geom=list({v for v in hull['geom_interior'] + hull['geom_unused'] if isinstance(v, bmesh.types.BMVert)}), context='VERTS')
        bm.verts.index_update()
        out.append(([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces]))
        bm.free()
    return out


HULLS = hull_templates(28, 77)


def put_stone(V, F, u, v, z, lx, ly, lz, yaw, rr, tilt=0.0):
    """An angular stone lx x ly x lz metres (half sizes) about (u, v, z), turned by yaw in the plan."""
    tv, tf = HULLS[rr.randrange(len(HULLS))]
    c, s_ = math.cos(yaw), math.sin(yaw)
    ct, st = math.cos(tilt), math.sin(tilt)
    base = len(V)
    for p in tv:
        x, y, zz = p.x * lx, p.y * ly, p.z * lz
        x, zz = x * ct - zz * st, x * st + zz * ct
        V.append(T(u + c * x - s_ * y, v + s_ * x + c * y, z + zz))
    F += [[base + i for i in f] for f in tf]


# ------------------------------------------------------------------ materials
def fac(mat, size, stretch=1.0, detail=3.0, seed=0.0):
    """Noise over the model, its features about `size` metres across and `stretch` times as tall."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (size * S), 1.0 / (size * S), 1.0 / (size * stretch * S))
    mp.inputs['Location'].default_value = (seed, 2.0 * seed, 0.5 * seed)
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs['Vector'])
    t = n.new('ShaderNodeTexNoise')
    t.inputs['Detail'].default_value = detail
    l.new(mp.outputs['Vector'], t.inputs['Vector'])
    return t.outputs['Fac']


def tint(mat, src, lo, hi, amount, colour):
    """Mixes `colour` in where src runs from lo to hi, up to `amount`."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(src, r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
    r.inputs['To Max'].default_value = amount
    base_ = n['Principled BSDF'].inputs['Base Color']
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(r.outputs['Result'], m.inputs['Factor'])
    if base_.links:
        l.new(base_.links[0].from_socket, m.inputs[6])
    else:
        m.inputs[6].default_value = base_.default_value
    m.inputs[7].default_value = lin(colour)
    l.new(m.outputs[2], base_)


def grassy(name, base, light, dry, lush):
    mat = material(name, base, 0.93, vary=light, vary_scale=9, bump=0.45, bump_scale=900)
    tint(mat, fac(mat, 7.0, 1.0, 3.0, 1.0), 0.55, 0.68, 0.5, dry)
    tint(mat, fac(mat, 3.2, 1.0, 3.0, 2.0), 0.57, 0.7, 0.45, lush)
    tint(mat, fac(mat, 0.35, 1.0, 4.0, 3.0), 0.55, 0.66, 0.35, lush)
    return mat


def dolerite(name, base, light):
    """Whin Sill dolerite: dark blue-grey, weathered brown in patches, crusted with pale lichen, streaked dark
    down the columns where the water runs, darker in its joints."""
    mat = material(name, base, 0.82, vary=light, vary_scale=14, bump=0.6, bump_scale=1100)
    tint(mat, fac(mat, 5.0, 1.0, 3.0, 4.0), 0.54, 0.66, 0.45, '#76664f')
    tint(mat, fac(mat, 1.1, 1.0, 4.0, 5.0), 0.58, 0.66, 0.6, '#a3a58f')
    tint(mat, fac(mat, 0.6, 9.0, 2.0, 6.0), 0.6, 0.7, 0.5, '#3d3b38')
    return cavity(mat, 0.02, 0.45)


def sandstone(name, base, light, ao=0.55):
    mat = material(name, base, 0.86, vary=light, vary_scale=60, bump=0.55, bump_scale=1600)
    tint(mat, fac(mat, 0.5, 1.0, 3.0, 7.0), 0.58, 0.7, 0.35, '#7d7563')
    return cavity(mat, 0.006, ao)


M['hwGrass'] = grassy('hwGrass', '#7aa14b', '#85aa54', '#98ad5f', '#5f8a3c')
M['hwRough'] = grassy('hwRough', '#738f45', '#7f9a4c', '#9a9a5c', '#5d7d3b')
M['hwHeath'] = grassy('hwHeath', '#717748', '#7c8250', '#8c845a', '#59673a')
M['hwPath'] = material('hwPath', '#a58f6b', 0.95, vary='#927c5c', vary_scale=40, bump=0.7, bump_scale=1300)
tint(M['hwPath'], fac(M['hwPath'], 0.25, 1.0, 4.0, 8.0), 0.58, 0.7, 0.5, '#c2b090')
M['hwScree'] = cavity(material('hwScree', '#827e76', 0.95, vary='#716d66', vary_scale=40, bump=1.0, bump_scale=1300), 0.01, 0.5)
tint(M['hwScree'], fac(M['hwScree'], 0.4, 1.0, 3.0, 9.0), 0.57, 0.68, 0.6, '#a6a298')
M['hwCrag'] = dolerite('hwCrag', '#55534f', '#615e58')
M['hwBed'] = material('hwBed', '#5c654f', 0.9, vary='#4f5945', vary_scale=20)
M['hwCol0'] = dolerite('hwCol0', '#5b5a56', '#67645d')
M['hwCol1'] = dolerite('hwCol1', '#66625a', '#706b62')
M['hwCol2'] = dolerite('hwCol2', '#504f4d', '#5a5855')
M['hwBlock0'] = dolerite('hwBlock0', '#6b6862', '#77736b')
M['hwBlock1'] = dolerite('hwBlock1', '#55534f', '#5f5c56')
M['hwFace0'] = sandstone('hwFace0', '#b3a588', '#bdb093')
M['hwFace1'] = sandstone('hwFace1', '#a3967b', '#aea084')
M['hwFace2'] = sandstone('hwFace2', '#c0b394', '#c9bd9f')
M['hwDressed'] = sandstone('hwDressed', '#c4b89b', '#cdc2a6', 0.6)
M['hwStep'] = sandstone('hwStep', '#958e80', '#a09889', 0.5)
M['hwCore'] = material('hwCore', '#857c6b', 0.95, vary='#776f60', vary_scale=60, bump=0.8, bump_scale=1500)
M['hwRubble'] = sandstone('hwRubble', '#9e937c', '#aa9f88', 0.5)
M['hwDry0'] = cavity(material('hwDry0', '#8c887f', 0.9, vary='#7d7972', vary_scale=60, bump=0.6, bump_scale=1300), 0.006, 0.5)
M['hwDry1'] = cavity(material('hwDry1', '#a29c8f', 0.9, vary='#938d81', vary_scale=60, bump=0.6, bump_scale=1300), 0.006, 0.5)
M['hwHearting'] = material('hwHearting', '#5e5a53', 0.95)
M['hwFleece'] = material('hwFleece', '#ebe6d8', 0.95, vary='#ddd6c4', vary_scale=200, bump=0.8, bump_scale=900)
M['hwSheepFace'] = material('hwSheepFace', '#2b2724', 0.7)
M['hwReed0'] = material('hwReed0', '#a7a35f', 0.85, vary='#999553', vary_scale=60)
M['hwReed1'] = material('hwReed1', '#879350', 0.85, vary='#7a8848', vary_scale=60)
M['hwPine0'] = material('hwPine0', '#3d6a3c', 0.85, vary='#365e36', vary_scale=40, bump=0.4, bump_scale=160)
M['hwPine1'] = material('hwPine1', '#49773f', 0.85, vary='#416b39', vary_scale=40, bump=0.4, bump_scale=160)
M['hwPine2'] = material('hwPine2', '#355a37', 0.85, vary='#2f5132', vary_scale=40, bump=0.4, bump_scale=160)
M['hwThorn'] = material('hwThorn', '#5f7f3b', 0.85, vary='#567535', vary_scale=40, bump=0.4, bump_scale=160)
M['hwBark'] = material('hwBark', '#80593d', 0.85, vary='#6a4a33', vary_scale=60, bump=0.4, bump_scale=600)
M['hwTuft'] = material('hwTuft', '#6f8442', 0.9, vary='#7f8a4b', vary_scale=60, bump=0.5, bump_scale=300)


def lough_material():
    """Crag Lough: peaty blue-grey, paler over the shallows, its surface lightly rippled."""
    mat = bpy.data.materials.new('hwLough')
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    b = n['Principled BSDF']
    at = n.new('ShaderNodeAttribute')
    at.attribute_type = 'GEOMETRY'
    at.attribute_name = 'depth'
    mr = n.new('ShaderNodeMapRange')
    mr.clamp = True
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 0.0, 1.1
    l.new(at.outputs['Fac'], mr.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.0, lin('#7c9a96')
    el[1].position, el[1].color = 1.0, lin('#2b5571')
    mid = el.new(0.3)
    mid.color = lin('#4c7889')
    l.new(mr.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.12
    coord = n.new('ShaderNodeTexCoord')
    wv = n.new('ShaderNodeTexNoise')
    wv.inputs['Scale'].default_value = 160.0
    wv.inputs['Detail'].default_value = 3.0
    l.new(coord.outputs['Object'], wv.inputs['Vector'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.1
    bump.inputs['Distance'].default_value = 0.001
    l.new(wv.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], b.inputs['Normal'])
    return mat


M['hwLough'] = lough_material()


# ------------------------------------------------------------------ the ground, in metres above the base
LEVEL = 0.25                                                 # the lough's surface
ZF0 = 0.9                                                    # the pasture's level
WD = 5.4                                                     # the Wall's middle, metres behind the cliff's foot line
WW = 3.2                                                     # the Wall's width (drawn a little broad, so it reads)
GAPS = ((-7.5, 8.0, 6.0, 1.6),                               # Sycamore Gap: where, how deep, how wide, its shape
        (9.5, 6.5, 9.0, 3.0))                                # Castle Nick, Milecastle 39 in it


def VF(u):
    """The cliff's foot line: v of the front of the columns."""
    return -14.0 + 0.0125 * u * u + 1.2 * math.sin(u / 7.0 + 0.4)


def dVF(u):
    return 0.025 * u + (1.2 / 7.0) * math.cos(u / 7.0 + 0.4)


def nick(u):
    return sum(dep * math.exp(-abs((u - c) / w) ** p) for c, dep, w, p in GAPS)


def crest_raw(u):
    h = 16.0 + 0.9 * math.sin(u / 6.1 + 1.0) + 0.5 * math.sin(u / 2.6 + 0.3) + 0.25 * math.sin(u / 1.3 + 2.0)
    h += 2.6 * math.exp(-((u + 17.0) / 7.0) ** 2)            # Highshield Crags' top, over the lough
    return h - 0.003 * u * u


def soft(x, k=1.0):
    """max(0, x) with its corner rounded (0 below 0, x - k/2 above k)."""
    return 0.0 if x <= 0.0 else (x * x / (2 * k) if x < k else x - k / 2)


def crest(u):
    return crest_raw(u) - soft(nick(u))


def talus_len(u):
    return 6.0 + 1.3 * math.sin(u / 3.4 + 0.7) + 0.8 * math.sin(u / 1.9 + 2.1)


def talus_h(u):
    return 3.0 + 0.6 * math.sin(u / 4.3 + 1.2) + 0.3 * math.sin(u / 2.2)


def field(u, v):
    return ZF0 + 0.3 * n2(u, v, 0.045, 3.0) + 0.12 * n2(u, v, 0.14, 4.0)


def cliffness(u):
    """1 where the crag breaks off in a cliff, 0 where its face is a grass slope (in the nicks, and at both ends,
    where the cliff dies away into the slope as the crest comes down)."""
    ends = sst(14.5, 26.0, u) if u > 0.0 else sst(14.5, 28.0, -u)
    return sst(2.0, 5.5, crest(u) - ZF0 - talus_h(u)) * (1.0 - ends)


# Milecastle 39: its frame on the Wall's line in Castle Nick (a along the Wall, b south from its middle)
MU = 9.5
MO = (MU, VF(MU) + WD)
_t = (1.0, dVF(MU))
_l = math.hypot(*_t)
MT = (_t[0] / _l, _t[1] / _l)
MN = (-MT[1], MT[0])
MA, MB, MWW = 8.75, 16.6, 3.0                                # half its length, its depth from the Wall's middle, its walls' width


def mc(a, b):
    return MO[0] + a * MT[0] + b * MN[0], MO[1] + a * MT[1] + b * MN[1]


def mc_ab(u, v):
    du, dv = u - MO[0], v - MO[1]
    return du * MT[0] + dv * MT[1], du * MN[0] + dv * MN[1]


# Turret 39a: its frame on the Wall's line on Peel Crags
TU = 23.0
_t = (1.0, dVF(TU))
_l = math.hypot(*_t)
TT = (_t[0] / _l, _t[1] / _l)
TN = (-TT[1], TT[0])
TO = (TU, VF(TU) + WD)


def tr(a, b):
    return TO[0] + a * TT[0] + b * TN[0], TO[1] + a * TT[1] + b * TN[1]


def tr_ab(u, v):
    du, dv = u - TO[0], v - TO[1]
    return du * TT[0] + dv * TT[1], du * TN[0] + dv * TN[1]


def raw(u, v):
    d = v - VF(u)
    zf = field(u, v)
    if d >= 2.9:                                             # the crest and the gentle south side
        dd = d - 2.9
        fall = 0.05 * dd + 0.006 * dd * dd
        z = crest_raw(u) - fall - soft(nick(u) - fall + 0.045 * dd)   # the nicks' floors run on south, falling gently, till the slope meets them
        return max(z + 0.3 * n2(u, v, 0.08, 5.0) * sst(0.0, 6.0, dd), zf)
    hc = crest(u)
    c = cliffness(u)
    tl, th = talus_len(u), talus_h(u)
    if d < -0.4:                                             # the talus
        t = min(1.0, max(0.0, (d + 0.4 + tl) / tl))
        zc = zf + th * t ** 1.7
    elif d < 2.0:                                            # behind the columns
        zc = zf + th + (hc - 2.3 - zf - th) * sst(-0.4, 2.0, d)
    else:
        zc = hc - 2.3 + 2.3 * sst(2.0, 2.9, d)
    zs = zf + (hc - zf) * sst(2.9 - 13.0 - 7.0 * (1.0 - c), 2.9, d)   # in the nicks and at the crag's ends a grass slope
    return c * zc + (1.0 - c) * zs


MZ0 = raw(*mc(0.0, 3.0))                                     # the milecastle's platform: level along the Wall, falling gently south


def mc_terrace(u, v, z):
    a, b = mc_ab(u, v)
    w = (1.0 - sst(MA + 0.4, MA + 3.2, abs(a))) * (1.0 - sst(MB + 0.6, MB + 4.0, b)) * sst(-0.4, 1.6, b)
    if w <= 0.0:
        return z
    return z + (MZ0 - 0.06 * max(0.0, b - 3.0) - z) * w


LU, LA, LB = -12.5, 15.5, 6.2                                 # Crag Lough: its middle, half its length and breadth
LV = VF(LU) - 9.8


def lough_q(u, v):
    du, dv = (u - LU) / LA, (v - LV) / LB
    a = math.atan2(dv, du)
    return math.hypot(du, dv) / (1.0 + 0.06 * math.sin(3 * a + 0.5) + 0.04 * math.sin(5 * a + 1.9))


def height(u, v):
    """The ground's height in metres above the base's top."""
    z = mc_terrace(u, v, raw(u, v))
    zf = field(u, v)
    r = math.hypot(u, v)
    if z > zf:                                               # every rise brought down to the pasture inside the rim
        z = zf + (z - zf) * (1.0 - sst(25.0, 37.0, r))
    q = lough_q(u, v)
    if q < 1.8:                                              # the basin, its banks easing back into the slopes (no step where it ends)
        bed = LEVEL + 0.12 - 1.3 * (1.0 - q * q) if q < 1.0 else LEVEL + 0.12 + 2.2 * (q - 1.0) ** 1.3
        z += (smin(z, bed, 0.3) - z) * (1.0 - sst(1.25, 1.8, q))
    return z


def world_h(x, y):
    return height(*uv(x / S, y / S)) * S


_CLIFF = {}


def cliff_h(u):
    """How tall the cliff really stands here (after the crag is brought down toward the rim)."""
    key = round(u * 10.0)
    if key not in _CLIFF:
        uu = key / 10.0
        _CLIFF[key] = height(uu, VF(uu) + 2.9) - height(uu, VF(uu) - 0.5)
    return _CLIFF[key]


def craggy(u):
    return sst(1.5, 4.5, cliff_h(u)) * cliffness(u)


# ------------------------------------------------------------------ the lines: the Wall, the path, the field walls
WALL_U = (-27.0, 27.5)
WALL_PTS = [(u, VF(u) + WD) for u in (WALL_U[0] + 0.25 * k for k in range(int((WALL_U[1] - WALL_U[0]) / 0.25) + 1))]
WALL_KD = kd(WALL_PTS)


def path_line():
    """The Hadrian's Wall Path: along the Wall's south side, round the milecastle's south wall, on down the
    crag's ends."""
    pts = []
    for k in range(int(70 / 0.25) + 1):
        u = -35.0 + 0.25 * k
        v = VF(u) + 8.6
        a, b = mc_ab(u, v)
        if abs(a) < MA + 5.0:
            hold = 1.0 - sst(MA + 0.8, MA + 5.0, abs(a))
            b = b + (MB + 2.4 - b) * hold
            u, v = mc(a, b)
        a, b = tr_ab(u, v)
        if abs(a) < 6.5:                                     # and round the turret's footings
            hold = 1.0 - sst(3.6, 6.5, abs(a))
            b = b + (6.9 - b) * hold
            u, v = tr(a, b)
        if math.hypot(u, v) < 36.0:
            pts.append((u, v))
    return pts


PATH_PTS = path_line()
PATH_KD = kd(PATH_PTS)
ROAD_PTS = [mc(0.0, -1.6 + 0.25 * k) for k in range(int((MB + 2.4 + 1.6) / 0.25) + 1)]   # through the milecastle's gates
ROAD_KD = kd(ROAD_PTS)
TRACK_CTRL = [(-21.0, -31.0), (-12.0, -32.0), (-2.0, -30.5), (5.0, -27.5), (6.5, -24.5)]
TRACK_PTS = resample(TRACK_CTRL, 0.25)[0]
TRACK_KD = kd(TRACK_PTS)


def near(tree, u, v):
    return tree.find((u, v, 0.0))[2]


# ------------------------------------------------------------------ the ground tile
GI = {k: i for i, k in enumerate(('grass', 'rough', 'heath', 'path', 'scree', 'crag', 'bed'))}
GMATS = [M['hwGrass'], M['hwRough'], M['hwHeath'], M['hwPath'], M['hwScree'], M['hwCrag'], M['hwBed']]


def pick(z, nzv, x, y):
    if math.hypot(x, y) > 1.43:
        return GI['grass']
    u, v = uv(x / S, y / S)
    zm = z / S
    q = lough_q(u, v)
    if q < 1.05 and zm < LEVEL + 0.1:
        return GI['bed']
    if near(PATH_KD, u, v) < 0.8 + 0.12 * n2(u, v, 1.3, 11.0) or near(ROAD_KD, u, v) < 0.9 or near(TRACK_KD, u, v) < 0.75:
        return GI['path']
    d = v - VF(u)
    if -9.5 < d < 3.0:
        c = craggy(u)
        if -0.6 < d < 2.95 and c > 0.9 + 0.06 * n2(u, v, 0.6, 16.0) and nzv < 0.8:   # only where the columns stand tall
            return GI['crag']
        tl = talus_len(u) * (0.75 + 0.3 * c) * (0.15 + 0.85 * sst(0.35, 0.85, c))   # the scree narrowing as the cliff dies away
        if c > 0.35 and -0.4 - tl + 0.9 * n2(u, v, 0.45, 7.0) < d < 0.6:
            if d < -0.4 - 0.45 * tl and n2(u, v, 0.22, 14.0) + 0.5 * n2(u, v, 0.7, 15.0) > 0.18:
                return GI['rough']                           # the talus grassed over at its foot in places
            return GI['scree']
    else:
        c = 0.0
    if q < 1.22:
        return GI['rough']
    if 2.2 < d < 3.8 + 1.2 * n2(u, v, 0.35, 8.0) and craggy(u) > 0.3:
        return GI['heath']
    if nzv < 0.72:
        return GI['rough']
    if n2(u, v, 0.09, 12.0) + 0.4 * n2(u, v, 0.3, 13.0) > 0.22:
        return GI['rough']
    return GI['grass']


ground = ground_tile(world_h, GMATS, pick, rings=360, segs=1100)
land = Land(base=world_h)                                    # the heights for the tussocks (the tile is laid above)

# the lough fills its basin: never higher than the ground that holds it
leak = 0
for i in range(720):
    a = 2 * math.pi * i / 720
    for qq in (1.15, 1.3):
        u_, v_ = LU + qq * LA * math.cos(a), LV + qq * LB * math.sin(a)
        if height(u_, v_) < LEVEL + 0.05:
            leak += 1
print('lough rim points below its level:', leak)


def lough_water():
    """The lough's surface over its basin, its edge tucked under the banks, its depth kept for the colour."""
    step = 0.5
    us = [LU - 1.35 * LA + step * i for i in range(int(2.7 * LA / step) + 2)]
    vs = [LV - 1.35 * LB + step * j for j in range(int(2.7 * LB / step) + 2)]
    gz = [[height(u, v) for u in us] for v in vs]
    bm = bmesh.new()
    lay = {}

    def vert(i, j):
        if (i, j) not in lay:
            lay[(i, j)] = bm.verts.new(T(us[i], vs[j], LEVEL))
        return lay[(i, j)]
    for j in range(len(vs) - 1):
        for i in range(len(us) - 1):
            if min(gz[j][i], gz[j][i + 1], gz[j + 1][i], gz[j + 1][i + 1]) < LEVEL + 0.04 and lough_q(us[i] + 0.25, vs[j] + 0.25) < 1.3:
                bm.faces.new((vert(i, j), vert(i + 1, j), vert(i + 1, j + 1), vert(i, j + 1)))
    bm.verts.index_update()
    order = [(key, bv.index) for key, bv in lay.items()]
    me = bpy.data.meshes.new('hwLough')
    bm.to_mesh(me)
    bm.free()
    at = me.attributes.new('depth', 'FLOAT', 'POINT')
    for (i, j), idx in order:
        at.data[idx].value = max(0.0, LEVEL - gz[j][i])
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.materials.append(M['hwLough'])
    ob = bpy.data.objects.new('hwLough', me)
    hq.COL.objects.link(ob)


lough_water()


# ------------------------------------------------------------------ the dolerite columns of the crags
CV, CF, CI = [], [], []
TUFTS = []


def column(cu, cv, w, z0, z1, rr, tone):
    """A dolerite column: five to seven sides, chamfered arrises, cross-joints cut in as grooves where the
    column shifts a little, a broken top with its edge worn."""
    sides = rr.choice((4, 5, 5, 6, 6, 6))
    a0 = rr.uniform(0.0, 2 * math.pi)
    corners = []
    for k in range(sides):
        a = a0 + 2 * math.pi * k / sides + rr.uniform(-0.2, 0.2)
        rad = 0.5 * w * rr.uniform(0.84, 1.1)
        corners.append((rad * math.cos(a), rad * math.sin(a)))
    ring = []
    for k in range(sides):
        px, py = corners[k]
        ax, ay = corners[k - 1]
        bx, by = corners[(k + 1) % sides]
        ring.append((px + 0.08 * (ax - px), py + 0.08 * (ay - py)))
        ring.append((px + 0.08 * (bx - px), py + 0.08 * (by - py)))
    rings = [(z0, 1.0, 0.0, 0.0)]
    sx = sy = 0.0
    z = z0 + rr.uniform(0.5, 1.5)
    while z < z1 - 0.8:
        g = rr.uniform(0.07, 0.11)
        rings.append((z - g, 1.0, sx, sy))
        rings.append((z, rr.uniform(0.8, 0.88), sx, sy))
        sx, sy = sx + rr.uniform(-0.06, 0.06), sy + rr.uniform(-0.06, 0.06)
        rings.append((z + g, 1.0, sx, sy))
        z += rr.uniform(0.9, 2.0)
    rings.append((z1 - 0.14, 1.0, sx, sy))
    rings.append((z1, 0.82, sx, sy))
    nv = len(ring)
    base = len(CV)
    for zr, sc, ox, oy in rings:
        for px, py in ring:
            CV.append(T(cu + ox + px * sc, cv + oy + py * sc, zr))
    tilt = (rr.uniform(-0.12, 0.12), rr.uniform(-0.12, 0.12))
    top = len(CV)
    CV.append(T(cu + sx, cv + sy, z1 + 0.04 + tilt[0]))
    for i in range(len(rings) - 1):
        for k in range(nv):
            j = (k + 1) % nv
            CF.append((base + i * nv + k, base + i * nv + j, base + (i + 1) * nv + j, base + (i + 1) * nv + k))
            CI.append(tone)
    CF.append(tuple(base + k for k in reversed(range(nv))))
    CI.append(tone)
    last = base + (len(rings) - 1) * nv
    for k in range(nv):
        CF.append((last + k, last + (k + 1) % nv, top))
        CI.append(tone)


crr = random.Random(511)
COLS = []
# two rows packed so their faces meet: the front one standing proud or set back, its tops broken and stepping
# down to ledges; the back one up to the crest; now and then a column gone, leaving a fissure
for row, (dlo, dhi, drop_lo, drop_hi, skip) in enumerate(((0.0, 0.8, 0.2, 4.2, 0.07), (1.15, 1.75, 0.0, 1.1, 0.0))):
    u = -40.0
    while u < 40.0:
        w = crr.uniform(1.1, 1.9)
        uc = u + 0.5 * w
        u += w * crr.uniform(0.66, 0.8)
        cg = craggy(uc)
        if crr.random() < skip or cg < 0.12:
            continue
        dc = crr.uniform(dlo, dhi)
        vc = VF(uc) + dc
        top_ref = height(uc, VF(uc) + 2.9)
        foot = height(uc, VF(uc) - 0.5) - 0.9
        top = top_ref - (drop_lo + (drop_hi - drop_lo) * crr.random() ** 1.8)
        top = foot + 0.9 + (top - foot - 0.9) * sst(0.2, 1.0, cg) ** 2 * crr.uniform(0.6, 1.0) ** (1.0 - cg)   # stepping down at the crag's ends
        if top - foot < 1.7:
            continue
        COLS.append((uc, vc, w, foot, top, crr.random()))
        column(uc, vc, w, foot, top, crr, crr.choice((0, 0, 1, 2)))
        if row == 0 and top < top_ref - 1.2 and crr.random() < 0.3:   # turf and heath on the ledge a broken top makes
            for _k in range(crr.randint(2, 3)):
                a, o = crr.uniform(0, 2 * math.pi), crr.uniform(0.0, 0.25) * w
                TUFTS.append((T(uc + o * math.cos(a), vc + o * math.sin(a), top + 0.02), crr.uniform(0.15, 0.26) * w * S, 0.5))
emit('hwColumns', CV, CF, [M['hwCol0'], M['hwCol1'], M['hwCol2']], CI)
print('columns', len(COLS))

# fallen column lengths on the talus
FV, FF = [], []
for k in range(14):
    for _try in range(40):
        u = crr.uniform(-33.0, 30.0)
        if craggy(u) < 0.6:
            continue
        tl = talus_len(u)
        d = crr.uniform(-tl + 0.8, -1.2)
        v = VF(u) + d
        if lough_q(u, v) < 1.05 or math.hypot(u, v) > 34.0:
            continue
        L, r = crr.uniform(1.6, 3.0), crr.uniform(0.55, 0.8)
        yaw = crr.uniform(0, 2 * math.pi)
        z = height(u, v) + 0.25 * r
        n_ = 6
        base = len(FV)
        roll = crr.uniform(0, 1)
        for e in (-0.5, 0.5):
            for j in range(n_):
                a = 2 * math.pi * j / n_ + roll
                x, y, zz = e * L, r * math.cos(a) * crr.uniform(0.92, 1.05), r * math.sin(a)
                FV.append(T(u + math.cos(yaw) * x - math.sin(yaw) * y, v + math.sin(yaw) * x + math.cos(yaw) * y, z + zz))
        for j in range(n_):
            jj = (j + 1) % n_
            FF.append((base + j, base + jj, base + n_ + jj, base + n_ + j))
        FF.append(tuple(base + j for j in range(n_)))
        FF.append(tuple(base + n_ + j for j in reversed(range(n_))))
        break
emit('hwFallen', FV, FF, [M['hwCol1']], bevel=0.05)

# the talus: angular blocks, the big ones rolled to the bottom, some half drowned at the lough's edge
BV, BF, BI = [], [], []
brr = random.Random(77)
for _ in range(2600):
    u = brr.uniform(-36.0, 34.0)
    c = craggy(u)
    if brr.random() > c:
        continue
    tl = talus_len(u)
    d = brr.uniform(-tl - 1.0, -0.3) * (0.2 + 0.8 * sst(0.35, 0.85, c))   # the fan narrowing with the scree
    v = VF(u) + d
    if math.hypot(u, v) > 35.5 or near(PATH_KD, u, v) < 1.2 or near(TRACK_KD, u, v) < 1.5:
        continue
    q = lough_q(u, v)
    if q < 0.82:
        continue
    t = (d + 0.4 + tl) / tl
    r = (0.22 + 0.75 * brr.random() ** 2.4) * (1.0 + 0.7 * (1.0 - min(1.0, max(0.0, t))))
    z = height(u, v)
    put_stone(BV, BF, u, v, z + 0.15 * r, r, r * brr.uniform(0.7, 0.95), r * brr.uniform(0.5, 0.75), brr.uniform(0, math.pi), brr,
              brr.uniform(-0.3, 0.3))
    BI += [0 if brr.random() < 0.55 else 1] * (len(BF) - len(BI))
emit('hwTalus', BV, BF, [M['hwBlock0'], M['hwBlock1']], BI)


# ------------------------------------------------------------------ the masonry: the Wall, the milecastle, the turret
WV, WF, WI = [], [], []                                      # facing stones in three tones
DV, DF = [], []                                              # dressed blocks: gate piers, thresholds, steps
OV, OF = [], []                                              # the mortared core
RV, RF = [], []                                              # the rubble of the core on top
TV_, TF_ = [], []                                            # the turf capping


def masonry(pts, W, courses, seed, ch=0.4, ruin=(True, True), piers=(False, False), turf=0.5, low=0.3, tail=0.42):
    """A Roman wall along a line of (u, v) points: coursed facing stones on both faces (the bottom course an
    offset footing), each stone its own block with chamfered edges and a mortar joint round it, bonded in
    alternate courses, over a mortared core whose rubble shows on top where no turf caps it. A ruined end
    steps down course by course; a gate end is a pier of big dressed through-blocks, long and short."""
    rr = random.Random(seed)
    ln = Line(pts, 0.2)
    hw = W / 2
    raw_f = [min(height(u + nu * hw, v + nv * hw), height(u - nu * hw, v - nv * hw), height(u, v)) - 0.22 for u, v, nu, nv in ln.f]
    fl = running(running(raw_f, 4, min), 5, lambda a: sum(a) / len(a))

    def foot(s):
        x = min(max(s / ln.ds, 0.0), len(fl) - 1.0)
        i = min(int(x), len(fl) - 2)
        return fl[i] + (fl[i + 1] - fl[i]) * (x - i)
    lo_end = [0.0]
    hi_end = [0.0]
    for _k in range(courses):
        lo_end.append(lo_end[-1] + (rr.uniform(0.45, 0.85) if ruin[0] else 0.0))
        hi_end.append(hi_end[-1] + (rr.uniform(0.45, 0.85) if ruin[1] else 0.0))
    plen = [1.1 if k % 2 == 0 else 0.72 for k in range(courses)]

    def span(k):
        a = lo_end[k] + (plen[k] if piers[0] else 0.0)
        b = ln.L - hi_end[k] - (plen[k] if piers[1] else 0.0)
        return a, b

    def standing(s):
        """How many courses stand here (the top drops a course in stretches; the ends step down)."""
        c = courses - (1 if mnoise.noise(Vector((s * 0.11, seed * 1.7, 0.3))) < -low else 0)
        n = 0
        for k in range(c):
            a = lo_end[k]
            b = ln.L - hi_end[k]
            if a <= s <= b:
                n = k + 1
        return n

    def corner(s, side, off, z):
        u, v, nu, nv = ln.at(s)
        return T(u + side * nu * off, v + side * nv * off, foot(s) + z)

    def block(Vs, Fs, s0, s1, a0, a1, z0, z1):
        """A hexahedron from s0 to s1 along the line, a0 to a1 across it (+ is the left side), z0 to z1 over the foot."""
        b = len(Vs)
        for s in (s0, s1):
            for a in (a0, a1):
                for z in (z0, z1):
                    Vs.append(corner(s, 1.0, a, z))
        Fs += [(b, b + 2, b + 3, b + 1), (b + 4, b + 5, b + 7, b + 6), (b, b + 1, b + 5, b + 4),
               (b + 2, b + 6, b + 7, b + 3), (b + 1, b + 3, b + 7, b + 5), (b, b + 4, b + 6, b + 2)]

    g = 0.055
    for side in (1.0, -1.0):
        for k in range(courses):
            a, b = span(k)
            s = a
            first = True
            while s < b - 0.2:
                L = rr.uniform(0.7, 1.05) if k == 0 else rr.uniform(0.46, 0.84)
                if first and k % 2 == 1:
                    L *= 0.55                                # the bond: alternate courses start with a half stone
                first = False
                s1 = min(s + L, b)
                if b - s1 < 0.25:
                    s1 = b
                mid = 0.5 * (s + s1)
                if standing(mid) > k:
                    out = hw + (0.09 if k == 0 else rr.uniform(-0.005, 0.03))
                    z0 = k * ch + g / 2 + rr.uniform(-0.01, 0.01)
                    z1 = (k + 1) * ch - g / 2 + rr.uniform(-0.012, 0.012)
                    inn = hw - tail
                    if side > 0:
                        block(WV, WF, s + g / 2, s1 - g / 2, inn, out, z0, z1)
                    else:
                        block(WV, WF, s + g / 2, s1 - g / 2, -out, -inn, z0, z1)
                    WI.extend([rr.choice((0, 0, 1, 2))] * 6)
                s = s1
    # the gate piers: through-blocks the wall's full width, long and short
    for end, on in enumerate(piers):
        if not on:
            continue
        for k in range(courses):
            L = plen[k]
            s0, s1 = (0.0, L) if end == 0 else (ln.L - L, ln.L)
            block(DV, DF, s0 + 0.02, s1 - 0.02, -hw - 0.05, hw + 0.05, k * ch + 0.02, (k + 1) * ch - 0.02)
    # the core, standing to the courses' tops less a little, and on it rubble or the turf capping
    n = len(ln.f)
    tops = [standing(i * ln.ds) for i in range(n)]
    cut = hw - 0.08
    runs, cur = [], []
    for i in range(n):
        if tops[i] > 0:
            cur.append(i)
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    turf_on = [mnoise.noise(Vector((i * ln.ds * 0.09, seed * 3.1, 2.0))) > 0.5 - turf for i in range(n)]

    def on_pier(s):
        return (piers[0] and s < plen[0] + 0.15) or (piers[1] and s > ln.L - plen[0] - 0.15)
    for i in range(n):
        if on_pier(i * ln.ds):
            turf_on[i] = False
    for run in runs:
        b = len(OV)
        for i in run:
            s = i * ln.ds
            zt = tops[i] * ch - 0.1
            for a, z in ((-cut, -0.15), (cut, -0.15), (cut, zt), (-cut, zt)):
                OV.append(corner(s, 1.0, a, z))
        for j in range(len(run) - 1):
            p, q_ = b + 4 * j, b + 4 * (j + 1)
            for m in range(4):
                OF.append((p + m, p + (m + 1) % 4, q_ + (m + 1) % 4, q_ + m))
        OF.append((b, b + 1, b + 2, b + 3))
        e = b + 4 * (len(run) - 1)
        OF.append((e + 3, e + 2, e + 1, e))
    for i in range(0, n, 2):
        s = i * ln.ds
        if tops[i] == 0 or (turf_on[i] and tops[i] == courses) or on_pier(s):
            continue
        u, v, nu, nv = ln.at(s)
        for _k in range(3):
            a = rr.uniform(-hw + 0.45, hw - 0.45)
            r = rr.uniform(0.13, 0.24)
            put_stone(RV, RF, u + nu * a, v + nv * a, foot(s) + tops[i] * ch - 0.1 + 0.25 * r, r, r * rr.uniform(0.7, 1.0),
                      r * rr.uniform(0.45, 0.7), rr.uniform(0, math.pi), rr)
    seg = []
    for i in range(n + 1):
        if i < n and turf_on[i] and tops[i] == courses:
            seg.append(i)
            continue
        if len(seg) > 6:
            b = len(TV_)
            for j, i2 in enumerate(seg):
                s = i2 * ln.ds
                taper = min(1.0, j / 3.0, (len(seg) - 1 - j) / 3.0)
                zt = courses * ch - 0.1
                lump = 0.07 * mnoise.noise(Vector((s * 0.8, seed, 4.0)))
                hwt = hw - 0.14
                prof = ((-hwt, -0.06), (-hwt * 0.96, 0.08), (-hwt * 0.62, 0.2 + lump), (0.0, 0.25 + lump), (hwt * 0.62, 0.2 - lump), (hwt * 0.96, 0.08), (hwt, -0.06))
                for a, z in prof:
                    TV_.append(corner(s, 1.0, a, zt + z * (0.3 + 0.7 * taper)))
            m_ = 7
            for j in range(len(seg) - 1):
                p, q_ = b + m_ * j, b + m_ * (j + 1)
                for m in range(m_):
                    TF_.append((p + m, p + (m + 1) % m_, q_ + (m + 1) % m_, q_ + m))
            TF_.append(tuple(b + m for m in range(m_)))
            e = b + m_ * (len(seg) - 1)
            TF_.append(tuple(e + m for m in reversed(range(m_))))
        seg = []
    return ln, foot


def threshold(u0, v0, u1, v1, W, rr):
    """A gate's threshold: a slab across the passage, the stop block in its middle."""
    ln = Line([(u0, v0), (u1, v1)], 0.2)
    zs = [height(*ln.at(s)[:2]) for s in (0.0, ln.L * 0.5, ln.L)]
    z0 = min(zs) - 0.25
    z1 = max(zs) + 0.12
    b = len(DV)
    for s in (0.0, ln.L):
        u, v, nu, nv = ln.at(s)
        for a in (-W / 2, W / 2):
            for z in (z0, z1):
                DV.append(T(u + nu * a, v + nv * a, z))
    DF.extend([(b, b + 2, b + 3, b + 1), (b + 4, b + 5, b + 7, b + 6), (b, b + 1, b + 5, b + 4),
               (b + 2, b + 6, b + 7, b + 3), (b + 1, b + 3, b + 7, b + 5), (b, b + 4, b + 6, b + 2)])
    u, v, nu, nv = ln.at(ln.L * 0.5)
    put_stone(DV, DF, u, v, z1 + 0.08, 0.22, 0.4, 0.12, math.atan2(nv, nu), rr)


def u_for_a(a_target):
    """The u where the Wall's line crosses the milecastle frame's a."""
    lo, hi = MU - 15.0, MU + 15.0
    for _k in range(50):
        mid = 0.5 * (lo + hi)
        if mc_ab(mid, VF(mid) + WD)[0] < a_target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def wall_pts(u0, u1):
    n = max(2, int(abs(u1 - u0) / 0.25))
    return [(u, VF(u) + WD) for u in (u0 + (u1 - u0) * k / n for k in range(n + 1))]


GATE = 1.55                                                  # half the gate passages' width
ug0, ug1 = u_for_a(-GATE), u_for_a(GATE)
masonry(wall_pts(WALL_U[0], ug0), WW, 7, 11, ch=0.42, ruin=(True, False), piers=(False, True), turf=0.65)
masonry(wall_pts(ug1, WALL_U[1]), WW, 7, 12, ch=0.42, ruin=(False, True), piers=(True, False), turf=0.65)
threshold(*mc(-GATE, 0.0), *mc(GATE, 0.0), WW + 0.1, rng)

# Milecastle 39: its east and west walls from the Wall's core, the south corners rounded, the south gate
RC = 3.4
A_ = MA - MWW / 2
B_ = MB - MWW / 2


def b_wall(a):
    u = u_for_a(a)
    return mc_ab(u, VF(u) + WD)[1]


def arc(ca, cb, a0, a1, n=10):
    return [(ca + RC * math.cos(a0 + (a1 - a0) * k / n), cb + RC * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


east = [(-A_, b_wall(-A_) + 0.3), (-A_, B_ - RC)] + arc(-A_ + RC, B_ - RC, math.pi, 0.5 * math.pi)[1:] + [(-GATE, B_)]
west = [(GATE, B_)] + arc(A_ - RC, B_ - RC, 0.5 * math.pi, 0.0)[:-1] + [(A_, B_ - RC), (A_, b_wall(A_) + 0.3)]
masonry([mc(a, b) for a, b in east], MWW, 5, 21, ch=0.42, ruin=(False, False), piers=(False, True), turf=0.25, low=0.15)
masonry([mc(a, b) for a, b in west], MWW, 5, 22, ch=0.42, ruin=(False, False), piers=(True, False), turf=0.25, low=0.15)
threshold(*mc(-GATE, B_), *mc(GATE, B_), MWW + 0.1, rng)

# the footings of its two buildings, either side of the road between the gates (a doorway on the road)
for sgn, seed in ((-1.0, 31), (1.0, 33)):
    a_in, a_out = sgn * 2.4, sgn * (A_ - MWW / 2 - 0.9)
    b0, b1 = 2.3, 9.6
    sides = [[(a_in, b0 - 0.35), (a_out, b0 - 0.35)], [(a_out - sgn * 0.35, b0), (a_out - sgn * 0.35, b1)],
             [(a_out, b1 + 0.35), (a_in, b1 + 0.35)], [(a_in + sgn * 0.35, b1), (a_in + sgn * 0.35, 6.9)],
             [(a_in + sgn * 0.35, 5.1), (a_in + sgn * 0.35, b0)]]
    for k, side in enumerate(sides):
        masonry([mc(a, b) for a, b in side], 0.7, 2, seed * 10 + k, ch=0.34, ruin=(False, False), turf=0.0, low=0.4, tail=0.3)

# Turret 39a's footings, recessed into the Wall's south side on Peel Crags (its doorway in the south wall)
for k, side in enumerate(([(-2.6, 0.9), (-2.6, 4.6)], [(-3.0, 4.2), (0.4, 4.2)], [(1.6, 4.2), (3.0, 4.2)], [(2.6, 4.6), (2.6, 0.9)])):
    masonry([tr(a, b) for a, b in side], 0.95, 3, 60 + k, ch=0.36, ruin=(False, False), turf=0.0, low=0.5, tail=0.3)


# the path's stone steps where it climbs in and out of the nicks and down the crag's ends
srr = random.Random(91)
SPV, SPF = [], []
pl = Line(PATH_PTS, 0.2)
s = 0.0
while s < pl.L - 1.0:
    u, v, nu, nv = pl.at(s)
    u2, v2, _a, _b = pl.at(s + 0.6)
    z, z2 = height(u, v), height(u2, v2)
    if abs(z2 - z) / 0.6 > 0.22 and near(WALL_KD, u, v) > WW / 2 + 1.0:
        # a step: its tread flush with the ground at its uphill edge, so only its riser shows on the downhill side
        b = len(SPV)
        tu, tv = nv, -nu
        cu, cv = 0.5 * (u + u2), 0.5 * (v + v2)
        g = {(e, a): height(cu + tu * e + nu * a, cv + tv * e + nv * a) for e in (-0.2, 0.2) for a in (-0.7, 0.7)}
        z_lo = min(g.values()) - 0.3
        for e in (-0.2, 0.2):
            for a in (-0.7, 0.7):
                for zz in (z_lo, max(g[(-0.2, a)], g[(0.2, a)]) + 0.04):
                    SPV.append(T(cu + tu * e + nu * a, cv + tv * e + nv * a, zz))
        SPF.extend([(b, b + 2, b + 3, b + 1), (b + 4, b + 5, b + 7, b + 6), (b, b + 1, b + 5, b + 4),
                    (b + 2, b + 6, b + 7, b + 3), (b + 1, b + 3, b + 7, b + 5), (b, b + 4, b + 6, b + 2)])
        s += srr.uniform(0.7, 0.85)
    else:
        s += 0.3

emit('hwWallStones', WV, WF, [M['hwFace0'], M['hwFace1'], M['hwFace2']], WI, bevel=0.035)
emit('hwDressed', DV, DF, [M['hwDressed']], bevel=0.04)
emit('hwSteps', SPV, SPF, [M['hwStep']], bevel=0.04)
emit('hwCore', OV, OF, [M['hwCore']])
emit('hwRubble', RV, RF, [M['hwRubble']])
emit('hwTurfCap', TV_, TF_, [M['hwGrass']], smooth=True)


# ------------------------------------------------------------------ drystone field walls
SV, SF, SI = [], [], []
HV, HF = [], []
FIELD_WALLS = [                                              # points, and whether each end is tumbled
    ([(8.0, VF(8.0) - talus_len(8.0) - 0.4), (8.6, -26.0), (9.2, -28.6)], (True, False)),
    ([(7.5, -28.6), (16.0, -28.4), (25.0, -24.5), (31.0, -21.0)], (True, True)),
    ([(18.5, -28.2), (18.0, -31.5), (17.5, -35.5)], (False, True)),
    ([(-21.5, VF(-21.5) + 10.6), (-22.5, 12.0), (-23.5, 22.0)], (True, True)),
    ([(28.0, VF(28.0) + 10.6), (28.5, 12.0), (29.0, 18.0)], (True, True)),
    ([(-22.5, 12.0), (-8.0, 13.5), (-1.5, 13.0)], (False, True)),
]
STELL = (21.5, -19.5, 3.6)                                   # a round sheepfold in the pasture, its gap to the south-west
FIELD_WALLS.append(([(STELL[0] + STELL[2] * math.cos(a), STELL[1] + STELL[2] * math.sin(a))
                     for a in (math.radians(-100.0 + 300.0 * k / 40) for k in range(41))], (True, True)))
FW_KD = kd([p for w, _e in FIELD_WALLS for p in resample(w, 0.3)[0]])


def drystone(pts, seed, ends, h=1.3):
    """A Northumbrian drystone wall: two faces of rough stones in courses, battered in, on a hearting, a row of
    upright cope stones along the top; the ends tumbled down."""
    rr = random.Random(seed)
    ln = Line(pts, 0.2)
    raw_f = [height(u, v) for u, v, nu, nv in ln.f]
    fl = running(raw_f, 3, lambda a: sum(a) / len(a))

    def foot(s):
        x = min(max(s / ln.ds, 0.0), len(fl) - 1.0)
        i = min(int(x), len(fl) - 2)
        return fl[i] + (fl[i + 1] - fl[i]) * (x - i)

    def tall(s):
        return h * max(0.0, min(1.0, s / 1.4 if ends[0] else 1.0, (ln.L - s) / 1.4 if ends[1] else 1.0)) ** 0.6
    # the hearting
    b = len(HV)
    n = len(ln.f)
    for i in range(n):
        s = i * ln.ds
        u, v, nu, nv = ln.at(s)
        ht = max(0.05, tall(s) - 0.35)
        for a, z in ((-0.36, -0.2), (0.36, -0.2), (0.2, ht), (-0.2, ht)):
            HV.append(T(u + nu * a, v + nv * a, foot(s) + z))
    for j in range(n - 1):
        p, q_ = b + 4 * j, b + 4 * (j + 1)
        for m in range(4):
            HF.append((p + m, p + (m + 1) % 4, q_ + (m + 1) % 4, q_ + m))
    # the faces' stones, in three courses
    for side in (1.0, -1.0):
        for k in range(3):
            s = rr.uniform(0.0, 0.3)
            while s < ln.L:
                L = rr.uniform(0.3, 0.52)
                sm = s + L / 2
                zc = 0.17 + k * 0.32
                if zc + 0.12 < tall(sm) - 0.3 or (k == 0 and tall(sm) > 0.2):
                    u, v, nu, nv = ln.at(sm)
                    off = 0.36 - (0.16 * zc / max(h - 0.35, 0.5)) + 0.04
                    yaw = math.atan2(nv, nu) + math.pi / 2
                    put_stone(SV, SF, u + side * nu * off, v + side * nv * off, foot(sm) + zc, L * 0.5, 0.16, rr.uniform(0.12, 0.16), yaw, rr,
                              rr.uniform(-0.12, 0.12))
                    SI.extend([rr.randrange(2)] * (len(SF) - len(SI)))
                s += L * rr.uniform(0.92, 1.02)
    # the copes, set on edge across the top
    s = 0.3
    while s < ln.L - 0.3:
        ht = tall(s)
        if ht > h * 0.75:
            u, v, nu, nv = ln.at(s)
            yaw = math.atan2(nv, nu)
            put_stone(SV, SF, u, v, foot(s) + ht - 0.2, 0.27, rr.uniform(0.06, 0.09), rr.uniform(0.17, 0.22), yaw, rr, rr.uniform(-0.15, 0.15))
            SI.extend([rr.randrange(2)] * (len(SF) - len(SI)))
        s += rr.uniform(0.2, 0.27)
    # tumbled stones at the ends
    for e, on in zip((0.0, ln.L), ends):
        if not on:
            continue
        u, v, nu, nv = ln.at(e)
        for _k in range(5):
            uu, vv = u + rr.uniform(-1.0, 1.0), v + rr.uniform(-1.0, 1.0)
            put_stone(SV, SF, uu, vv, height(uu, vv) + 0.05, rr.uniform(0.15, 0.25), 0.15, 0.1, rr.uniform(0, math.pi), rr)
            SI.extend([rr.randrange(2)] * (len(SF) - len(SI)))


for k, (w, ends) in enumerate(FIELD_WALLS):
    drystone([p for p in resample(w, 0.5)[0] if math.hypot(*p) < 35.5], 200 + k, ends)
emit('hwDryStones', SV, SF, [M['hwDry0'], M['hwDry1']], SI)
emit('hwHearting', HV, HF, [M['hwHearting']])


# ------------------------------------------------------------------ reeds round the lough
RDV, RDF = [[], []], [[], []]
rrd = random.Random(41)
placed = 0
for _ in range(4000):
    a = rrd.uniform(-math.pi, math.pi)
    if 0.15 * math.pi < a < 0.88 * math.pi:                 # not along the talus at its back
        continue
    ends = sst(0.55, 0.85, abs(math.cos(a)))                 # reed beds at its two ends, only a fringe along the front
    if rrd.random() > 0.12 + 0.88 * ends * sst(-0.3, 0.2, mnoise.noise(Vector((math.cos(a) * 2.0, math.sin(a) * 2.0, 3.3)))):
        continue
    qq = rrd.uniform(0.84, 1.08)
    u, v = LU + qq * LA * math.cos(a), LV + qq * LB * math.sin(a)
    z = max(height(u, v), LEVEL)
    x, y = xy(u, v)
    k = 0 if rrd.random() < 0.6 else 1
    _sedge(RDV[k], RDF[k], x * S, y * S, z * S - 0.002, rrd.uniform(1.5, 2.3) * S, rrd)
    placed += 1
    if placed > 420:
        break
for k in range(2):
    emit(f'hwReeds{k}', RDV[k], RDF[k], [M[f'hwReed{k}']], smooth=True)


# ------------------------------------------------------------------ keeping things off the masonry, paths and water
def busy(u, v, pad):
    if near(WALL_KD, u, v) < WW / 2 + pad or near(PATH_KD, u, v) < 1.0 + pad or near(TRACK_KD, u, v) < 1.0 + pad:
        return True
    if near(FW_KD, u, v) < 0.6 + pad or near(ROAD_KD, u, v) < 1.0 + pad:
        return True
    a, b = mc_ab(u, v)
    if abs(a) < MA + pad and -1.4 - pad < b < MB + pad:
        return True
    ta, tb = tr_ab(u, v)
    if abs(ta) < 3.2 + pad and 0.0 < tb < 5.2 + pad:
        return True
    if lough_q(u, v) < 1.12:
        return True
    d = v - VF(u)
    if craggy(u) > 0.2 and -talus_len(u) - 1.2 - pad < d < 3.2:
        return True
    return False


# ------------------------------------------------------------------ Scots pines at the lough's east end, a few hawthorns
TRV, TRF = [], []
PINE = [[], [], []]
prr = random.Random(23)
stand = []
for _ in range(2000):
    u, v = prr.uniform(-35.0, -26.0), prr.uniform(-25.0, -10.0)
    if math.hypot(u, v) > 34.5 or lough_q(u, v) < 1.25 or busy(u, v, 0.5) or v > VF(u) - talus_len(u) - 1.5 or any(math.hypot(u - a, v - b) < 1.9 for a, b, _h in stand):
        continue
    stand.append((u, v, prr.uniform(7.5, 11.0)))
    if len(stand) >= 14:
        break
for u, v, h in stand:
    z = height(u, v)
    x, y = xy(u, v)
    lean = (prr.uniform(-0.4, 0.4), prr.uniform(-0.4, 0.4))
    _prism(TRV, TRF, x * S, y * S, (z - 0.2) * S, (z + 0.82 * h) * S, 0.2 * S, 0.11 * S)
    tone = prr.randrange(3)
    for _k in range(prr.randint(6, 9)):                     # the crown in flat clumps, a Scots pine's irregular top, meeting its neighbours'
        a, o = prr.uniform(0, 2 * math.pi), prr.uniform(0.2, 1.5)
        zz = z + h * prr.uniform(0.68, 0.97)
        PINE[(tone + (1 if prr.random() < 0.3 else 0)) % 3].append((T(u + lean[0] + o * math.cos(a), v + lean[1] + o * math.sin(a), zz),
                                                                     prr.uniform(0.8, 1.35) * S, prr.uniform(0.48, 0.62)))
THORN = []
for u, v, h in ((12.0, -24.2, 4.0), (24.5, -16.0, 3.6), (-26.0, 12.5, 4.2)):
    z = height(u, v)
    x, y = xy(u, v)
    _prism(TRV, TRF, x * S, y * S, (z - 0.2) * S, (z + 0.45 * h) * S, 0.14 * S, 0.09 * S)
    for _k in range(5):
        a, o = prr.uniform(0, 2 * math.pi), prr.uniform(0.2, 1.0)
        THORN.append((T(u + 0.5 + o * math.cos(a), v + o * math.sin(a), z + h * prr.uniform(0.6, 0.85)), prr.uniform(0.8, 1.2) * S, 0.7))
emit('hwTrunks', TRV, TRF, [M['hwBark']], smooth=True)
for k in range(3):
    if PINE[k]:
        blob_cloud(f'hwPines{k}', M[f'hwPine{k}'], PINE[k], subdivisions=2)
blob_cloud('hwThorns', M['hwThorn'], THORN, subdivisions=2)
if TUFTS:
    blob_cloud('hwLedgeTufts', M['hwTuft'], TUFTS, subdivisions=1)


# ------------------------------------------------------------------ tussocks and rushes
def pasture(x, y):
    u, v = uv(x / S, y / S)
    return 1.0 if not busy(u, v, 0.4) and math.hypot(u, v) < 35.0 else -1.0


def wet(x, y):
    u, v = uv(x / S, y / S)
    q = lough_q(u, v)
    return 1.0 if 1.12 < q < 1.7 and not busy(u, v, 0.3) and v < LV + 2.0 else -1.0


grass_drifts(land, area=pasture, size=0.026, cap=700, seed=31, colours=('#7f9145', '#93984f', '#6c8a3c'))
grass_drifts(land, area=wet, size=0.032, cap=160, seed=37, colours=('#56703c', '#617a41', '#4c6637'))


# ------------------------------------------------------------------ sheep
FLEECE, FACE = [], []
LV_, LF_ = [], []
shr = random.Random(5)
flock = []
for _ in range(3000):
    if len(flock) >= 20:
        break
    u, v = shr.uniform(-34.0, 34.0), shr.uniform(-35.0, 28.0)
    if math.hypot(u, v) > 33.5 or busy(u, v, 1.2) or any(math.hypot(u - a, v - b) < 3.0 for a, b in flock):
        continue
    d = v - VF(u)
    if d > 3.0 and (d < 10.0 or d > 26.0):
        continue
    if land.slope(*[c * S for c in xy(u, v)]) > 0.35:
        continue
    flock.append((u, v))
for u, v in flock:
    yaw = shr.uniform(0, 2 * math.pi)
    c, s_ = math.cos(yaw), math.sin(yaw)
    z = height(u, v)
    sc = 1.5
    graze = shr.random() < 0.6

    def at(x, y, zz):
        return T(u + (c * x - s_ * y) * sc, v + (s_ * x + c * y) * sc, z + zz * sc)
    for x, r in ((-0.36, 0.3), (-0.12, 0.33), (0.12, 0.33), (0.34, 0.29)):
        FLEECE.append((at(x, 0.0, 0.62), r * sc * S, 0.82))
    hz = 0.34 if graze else 0.78
    FACE.append((at(0.66, 0.0, hz), 0.14 * sc * S, 1.0))
    FACE.append((at(0.8, 0.0, hz - 0.05), 0.095 * sc * S, 0.95))
    for sy in (-1.0, 1.0):
        FACE.append((at(0.6, 0.13 * sy, hz + 0.08), 0.06 * sc * S, 0.6))
    for lx in (-0.3, 0.3):
        for ly in (-0.14, 0.14):
            p0 = at(lx, ly, -0.05)
            _prism(LV_, LF_, p0[0], p0[1], p0[2] - G, p0[2] - G + 0.48 * sc * S, 0.05 * sc * S, 0.04 * sc * S, sides=5)
blob_cloud('hwFleece', M['hwFleece'], FLEECE, subdivisions=2)
blob_cloud('hwSheepFaces', M['hwSheepFace'], FACE, subdivisions=1)
emit('hwSheepLegs', LV_, LF_, [M['hwSheepFace']], smooth=True)


# ------------------------------------------------------------------ walkers: on the Wall path, in Sycamore Gap, at the milecastle, by the lough
walk = []
for fr in (0.08, 0.11, 0.24, 0.33, 0.36, 0.47, 0.71, 0.86, 0.9):
    u, v, _a, _b = pl.at(fr * pl.L)
    walk.append((u, v))
walk += [mc(-1.0, 6.0), mc(0.6, 7.2)]
tl2 = Line(TRACK_PTS, 0.2)
for fr in (0.2, 0.24, 0.62):
    u, v, _a, _b = tl2.at(fr * tl2.L)
    walk.append((u, v))
K.people([(*xy(u, v), height(u, v) - 0.05) for u, v in walk], PL.people_scale(1.5), seed=17)

render('hadrians-wall')
