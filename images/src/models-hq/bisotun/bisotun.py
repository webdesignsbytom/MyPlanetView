# Bisotun, Kermanshah, Iran, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres; the cliff drawn
# lower and its carvings several times larger than life, so they read at map size. The great limestone cliff of Mount
# Bisotun rises across the back of the tile: beds of grey limestone, each a sheer face cut by vertical joints and set out
# or back from the next, dark undercuts at their feet, gullies cutting down to cones of scree, buttresses between, the
# beds stepping back above the brow to a ridge of peaks; boulders and scree at its foot, scrub on its ledges. In the cliff
# the smoothed panel of Darius the Great: the relief at its head (the king, his bow in one hand and the other raised, his
# foot on Gaumata, two attendants behind him, the nine rebels roped at the neck before him, the winged figure over them),
# the inscription's columns cut below and beside it with their lines standing out; further along the Farhad Tarash, the
# great smoothed face at the cliff's foot. The reclining Herakles carved on his rock ledge, the stele behind him. In front
# stands the Safavid caravanserai: a square of buff brick round its court, round towers at its corners and half towers in
# its sides, the tall entrance pishtaq with its deep pointed iwan, its tile frame and the turquoise band over the gate, the
# gate at the back of the iwan; deep niches along its front; inside, arcades of pointed arches on raised floors round the
# court, each bay with its cell's door and window behind, an iwan in its pishtaq in the middle of each side, the platform
# and its pool in the court; coursed brick domes over the cells and the corner halls. The spring pool at the cliff's foot
# in its stone kerb, willows round it, groves of poplars, a caravan of camels on the track to the gate, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P bisotun.py -- bisotun-1024.png 1024 bisotun.blend [samples]
import bisect, math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise
from mathutils.geometry import tessellate_polygon
from mathutils.kdtree import KDTree

setup(base=False)
BEFORE = set(bpy.data.objects)
S = 0.023
PL = Plan(S)
REACH = PL.reach
K = Kit(PL)
COLL = bpy.context.scene.collection
LEAN = 0.16                                         # the cliff leans back this much for each metre it rises


def nz(a, b=0.0, c=0.0):
    return mnoise.noise(Vector((a, b, c)))


def link(ob):
    COLL.objects.link(ob)
    return ob


# ------------------------------------------------------------------ material helpers: noise over the object in metres, ranges of it, tints
def tex(mat, size, stretch=1.0, detail=3.0, shift=0.0):
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (size * S), 1.0 / (size * S), 1.0 / (size * stretch * S))
    mp.inputs['Location'].default_value = (shift, 2.0 * shift, 0.5 * shift)
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], mp.inputs['Vector'])
    t = n.new('ShaderNodeTexNoise')
    t.inputs['Detail'].default_value = detail
    l.new(mp.outputs['Vector'], t.inputs['Vector'])
    return t.outputs['Fac']


def ranged(mat, src, lo, hi, amount):
    n, l = mat.node_tree.nodes, mat.node_tree.links
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(src, r.inputs['Value'])
    r.inputs['From Min'].default_value = lo
    r.inputs['From Max'].default_value = hi
    r.inputs['To Max'].default_value = amount
    return r.outputs['Result']


def times(mat, a, b):
    n, l = mat.node_tree.nodes, mat.node_tree.links
    m = n.new('ShaderNodeMath')
    m.operation = 'MULTIPLY'
    l.new(a, m.inputs[0])
    l.new(b, m.inputs[1])
    return m.outputs[0]


def tint(mat, fac, colour):
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base = n['Principled BSDF'].inputs['Base Color']
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(fac, m.inputs['Factor'])
    if base.links:
        l.new(base.links[0].from_socket, m.inputs[6])
    else:
        m.inputs[6].default_value = base.default_value
    m.inputs[7].default_value = lin(colour)
    l.new(m.outputs[2], base)
    return mat


def limestone(name, base, light):
    """Bisotun's grey limestone: paler in broad weathered sheets, streaked dark where the water runs down, rusty in places,
    dark in its hollows."""
    mat = material(name, base, 0.9, vary=light, vary_scale=1.0 / (15.0 * S), bump=0.45, bump_scale=1.0 / (1.1 * S))
    tint(mat, ranged(mat, tex(mat, 24.0, 1.4, 2.0, 1.0), 0.53, 0.66, 0.38), '#d3cec3')
    tint(mat, times(mat, ranged(mat, tex(mat, 1.6, 11.0, 2.0, 3.0), 0.55, 0.66, 0.7),
                    ranged(mat, tex(mat, 11.0, 2.0, 2.0, 4.0), 0.45, 0.58, 1.0)), '#6f6b63')
    tint(mat, ranged(mat, tex(mat, 7.0, 2.5, 2.0, 6.0), 0.6, 0.7, 0.3), '#a8916f')
    return cavity(mat, 0.014, 0.38)


def plain(name, base, light, rough=0.8, size=5.0, bump=0.12, grain=0.4, ao=0.45):
    return cavity(material(name, base, rough, vary=light, vary_scale=1.0 / (size * S), bump=bump, bump_scale=1.0 / (grain * S)), 0.01, ao)


ROCK = [limestone('biLimeA', '#a9a59b', '#b6b2a7'), limestone('biLimeB', '#b5b0a4', '#c1bcb0'), limestone('biLimeC', '#9a968c', '#a7a398')]
SMOOTH = plain('biSmoothed', '#c3bdb0', '#b8b2a5')
LEDGE = plain('biLedge', '#a7a38d', '#939272', rough=0.95, size=4.0, bump=0.5, grain=0.5)
INSCR = plain('biInscribed', '#aca699', '#a29c8f', size=3.0, grain=0.3)
FIELD = plain('biReliefField', '#aea89b', '#a59f92', size=3.0, grain=0.3, ao=0.5)
FARHAD = banded(plain('biFarhad', '#c8c2b4', '#bdb7a9', rough=0.75, size=8.0), 'Z', 0.314 / (0.9 * S), 0.12)
CARVED = cavity(material('biCarved', '#d4cec1', 0.72, vary='#cac4b7', vary_scale=1.0 / (2.0 * S)), 0.006, 0.38)
SCRUB = material('biScrub', '#7c7f4a', 0.9, vary='#6c7241', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.3 * S))
BOULDER = [cavity(material('biBoulderA', '#a5a196', 0.92, vary='#97938a', vary_scale=1.0 / (0.8 * S), bump=0.6, bump_scale=1.0 / (0.25 * S)), 0.01, 0.5),
           cavity(material('biBoulderB', '#b3aea2', 0.92, vary='#a39f94', vary_scale=1.0 / (0.8 * S), bump=0.6, bump_scale=1.0 / (0.25 * S)), 0.01, 0.5)]


# ------------------------------------------------------------------ the cliff's foot: a line across the back of the tile (x east, y north; the camera looks north)
FOOT_T = [(-1.22, 0.64), (-1.02, 0.46), (-0.66, 0.33), (-0.22, 0.27), (0.24, 0.27), (0.68, 0.34), (1.04, 0.47), (1.24, 0.64)]


def catmull(pts, per=24):
    P = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(per):
            t = k / per
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    out.append(pts[-1])
    return out


def resample(pts, ds):
    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.dist(a, b))
    L = cum[-1]
    n = int(L / ds)
    out, j = [], 0
    for k in range(n + 1):
        s = L * k / n
        while j < len(cum) - 2 and cum[j + 1] < s:
            j += 1
        t = (s - cum[j]) / ((cum[j + 1] - cum[j]) or 1.0)
        out.append((pts[j][0] + (pts[j + 1][0] - pts[j][0]) * t, pts[j][1] + (pts[j + 1][1] - pts[j][1]) * t))
    return out, L


LINE, LEN = resample(catmull([(x / S, y / S) for x, y in FOOT_T]), 0.25)
NL = len(LINE)
DS = LEN / (NL - 1)
TAN = []
for _i in range(NL):
    (_ax, _ay), (_bx, _by) = LINE[max(0, _i - 3)], LINE[min(NL - 1, _i + 3)]
    _l = math.hypot(_bx - _ax, _by - _ay)
    TAN.append(((_bx - _ax) / _l, (_by - _ay) / _l))


def foot(s):
    """The foot line's point and its tangent at arc length s (metres); the cliff's outward normal is (ty, -tx)."""
    f = min(NL - 1.0001, max(0.0, s / DS))
    i = int(f)
    t = f - i
    x = LINE[i][0] + (LINE[i + 1][0] - LINE[i][0]) * t
    y = LINE[i][1] + (LINE[i + 1][1] - LINE[i][1]) * t
    tx = TAN[i][0] + (TAN[i + 1][0] - TAN[i][0]) * t
    ty = TAN[i][1] + (TAN[i + 1][1] - TAN[i][1]) * t
    l = math.hypot(tx, ty)
    return x, y, tx / l, ty / l


def s_at_x(xt):
    """The arc length where the foot line reaches x (tile units)."""
    xm = xt / S
    for i in range(NL - 1):
        if LINE[i + 1][0] >= xm:
            return (i + (xm - LINE[i][0]) / (LINE[i + 1][0] - LINE[i][0])) * DS
    return LEN


KD = KDTree(NL)
for _i, (_x, _y) in enumerate(LINE):
    KD.insert((_x, _y, 0.0), _i)
KD.balance()


def line_coord(x, y):
    """A point's arc length along the foot line and its distance out in front of it, in metres."""
    _, i, _ = KD.find((x, y, 0.0))
    px, py, tx, ty = foot(i * DS)
    return i * DS + (x - px) * tx + (y - py) * ty, (x - px) * ty - (y - py) * tx


def taper(s):
    """1 along the cliff, falling to 0 where it sinks into the plain short of the rim."""
    return sst(1.21, 0.98, abs(foot(s)[0]) * S)


# ------------------------------------------------------------------ the beds, joints, gullies and buttresses of the face
H0 = 34.0                                           # the brow
BEDS = [0.0, 3.1, 6.4, 8.9, 12.6, 15.2, 18.8, 21.4, 25.1, 27.9, 31.0, H0]
NB = len(BEDS) - 1
_r = random.Random(5521)
A = [_r.gauss(0.0, 0.75) + (1.5 if _r.random() < 0.3 else 0.0) for _ in range(NB)]
J = [_r.uniform(0.45, 1.0) for _ in range(NB)]
SHADE = [_r.choice((0, 0, 1, 2)) for _ in range(NB)]
JOINTS = []
_p = _r.uniform(1.0, 5.0)
while _p < LEN - 3.0:
    _k0 = _r.randrange(NB)
    JOINTS.append((_p, _r.uniform(0.45, 0.85), _r.uniform(0.5, 1.3), _k0, min(NB, _k0 + _r.randint(2, 6))))
    _p += _r.uniform(3.5, 8.5)
JPOS = [j[0] for j in JOINTS]
JIT = [[_r.gauss(0.0, 0.4) for _ in range(len(JOINTS) + 1)] for _ in range(NB)]
GULLIES = [(s_at_x(-1.06), 3.5, 3.2, 3.0, 2.5), (s_at_x(-0.69), 3.0, 3.0, 9.0, 1.5), (s_at_x(0.05), 4.0, 4.2, 2.5, 3.0),
           (s_at_x(0.64), 3.2, 3.0, 16.5, 0.0), (s_at_x(1.06), 3.6, 3.4, 3.0, 2.5)]       # (s, half width, depth, foot, cone)
BUTTS = [(s_at_x(-0.86), 4.5, 2.4), (s_at_x(0.27), 4.0, 2.0), (s_at_x(0.99), 4.0, 2.0)]
PEAKS = [(s_at_x(-1.0), 7.0, 12.0), (s_at_x(-0.62), 13.0, 16.0), (s_at_x(-0.24), 19.0, 20.0), (s_at_x(0.16), 11.0, 13.0),
         (s_at_x(0.52), 16.0, 16.0), (s_at_x(0.9), 10.0, 13.0)]

SD = s_at_x(-0.30)                                  # the Darius panel's middle
SF0, SF1 = s_at_x(0.40), s_at_x(0.93)               # the Farhad Tarash
SH = s_at_x(-0.885)                                 # Herakles
SP = s_at_x(-0.56)                                  # the spring pool


class Panel:
    """A smoothed or cut face in the cliff over arc lengths s0..s1 and heights z0..z1: a plane leaning back as the cliff
    does, set behind all the rock round it (or `depth` behind its parent's)."""

    def __init__(self, s0, s1, z0, z1, kind, parent=None, depth=0.0):
        self.s0, self.s1, self.z0, self.z1, self.kind, self.parent, self.depth = s0, s1, z0, z1, kind, parent, depth

    def settle(self, margin=0.4):
        if self.parent:
            q = self.parent
            self.tx, self.ty, self.nx, self.ny, self.zc = q.tx, q.ty, q.nx, q.ny, q.zc
            self.cx, self.cy = q.cx - q.nx * self.depth, q.cy - q.ny * self.depth
            return
        sc = (self.s0 + self.s1) / 2
        px, py, self.tx, self.ty = foot(sc)
        self.nx, self.ny = self.ty, -self.tx
        self.zc = (self.z0 + self.z1) / 2
        best = 1e9
        for s, z in self.border():
            qx, qy, tx, ty = foot(s)
            dot = ty * self.nx - tx * self.ny
            best = min(best, (qx - px) * self.nx + (qy - py) * self.ny + rock(s, z) * dot + LEAN * (z - self.zc))
        o = best - margin
        self.cx, self.cy = px + self.nx * o, py + self.ny * o

    def border(self):
        for k in range(41):
            s = self.s0 - 0.6 + (self.s1 - self.s0 + 1.2) * k / 40
            for z in (self.z0 - 0.4, self.z1 + 0.4):
                if z > -0.5:
                    yield s, z
        for k in range(25):
            z = self.z0 + (self.z1 - self.z0) * k / 24
            if z > -0.5:
                yield self.s0 - 0.4, z
                yield self.s1 + 0.4, z

    def at(self, u, z, d=0.0):
        """A point (x, y metres) on the panel's face, u along it from its middle, at height z, d out from it."""
        e = d - LEAN * (z - self.zc)
        return self.cx + self.tx * u + self.nx * e, self.cy + self.ty * u + self.ny * e

    def t(self, s, z):
        """How far out along the cliff's normal at s the panel's face lies at height z."""
        px, py, tx, ty = foot(s)
        cx, cy = self.at(0.0, z)
        return ((cx - px) * self.nx + (cy - py) * self.ny) / (ty * self.nx - tx * self.ny)

    def u(self, s):
        """Where the cliff's column at s meets the panel, along it."""
        px, py, tx, ty = foot(s)
        t = self.t(s, self.zc)
        return (px + ty * t - self.cx) * self.tx + (py - tx * t - self.cy) * self.ty

    def inside(self, s, z):
        return self.s0 < s < self.s1 and self.z0 < z < self.z1


DP = Panel(SD - 11.0, SD + 11.0, 8.0, 31.0, 'smooth')
FT = Panel(SF0, SF1, -1.5, 13.5, 'farhad')
ST = Panel(SH - 2.0, SH + 2.0, 3.3, 6.7, 'smooth')
RF = Panel(SD - 4.6, SD + 9.6, 20.6, 30.0, 'field', DP, 0.7)
OPC = [Panel(SD - 4.6 + 2.9 * k, SD - 2.3 + 2.9 * k, 9.4, 19.8, 'inscr', DP, 0.28) for k in range(5)]
ELC = [Panel(SD - 10.2, SD - 7.75, 11.0, 29.6, 'inscr', DP, 0.28), Panel(SD - 7.35, SD - 4.95, 11.0, 29.6, 'inscr', DP, 0.28)]
TOPS = [DP, FT, ST]
SUBS = [RF] + OPC + ELC
PANELS = TOPS + SUBS


def calm(s, z):
    """The rock round the carved panels is quieter (it was dressed back to cut them)."""
    c = 1.0
    for p in TOPS:
        ds = max(p.s0 - s, 0.0, s - p.s1)
        dz = max(p.z0 - z, 0.0, z - p.z1)
        c = min(c, 0.3 + 0.7 * sst(0.0, 5.0, math.hypot(ds, dz)))
    return c


def bed(z):
    return min(NB - 1, max(0, bisect.bisect_right(BEDS, z) - 1))


def rock(s, z):
    """How far out from the foot line the rock face stands at s and height z (metres)."""
    k = bed(z)
    c = calm(s, z)
    o = (-LEAN * z + c * (A[k] + JIT[k][bisect.bisect_right(JPOS, s)] + 1.1 * nz(s / 24.0, k * 3.1, 1.7) + 0.45 * nz(s / 7.0, k * 1.3, 4.2))
         + 0.22 * nz(s / 2.4, z / 2.4, 7.7))
    if k > 0 and z - BEDS[k] < 0.3:
        o -= J[k] * (0.5 + 0.5 * c)                 # the undercut at the bed's foot
    for cj, w, dep, k0, k1 in JOINTS:
        a = abs(s - cj)
        if a < w and k0 <= k < k1:
            o -= c * dep * (1.0 - a / w)
    for cg, w, D, fz, _ in GULLIES:
        a = abs(s - cg)
        if a < w:
            o -= D * (1.0 - sst(0.35, 1.0, a / w)) * sst(fz, fz + 5.0, z)
    for cb, w, B in BUTTS:
        a = abs(s - cb)
        if a < w:
            o += B * (1.0 - sst(0.5, 1.0, a / w))
    return o


def gully_cut(s):
    cut = 0.0
    for cg, w, D, fz, _ in GULLIES:
        a = abs(s - cg)
        if a < w:
            cut += D * (1.0 - sst(0.35, 1.0, a / w))
    return cut


def peak(s):
    """The ridge's height above the brow."""
    h = max(hh * max(0.0, 1.0 - abs(s - c) / w) for c, hh, w in PEAKS)
    return max(3.0, 4.0 + h + 2.0 * nz(s / 8.0, 2.2, 0.4) + 0.8 * nz(s / 2.6, 5.5, 1.1))


def panel_at(s, z):
    for p in SUBS:
        if p.inside(s, z):
            return p
    for p in TOPS:
        if p.inside(s, z):
            return p
    return None


for _p in TOPS:
    _p.settle(0.6 if _p is FT else 0.4)
for _p in SUBS:
    _p.settle()


# ------------------------------------------------------------------ the cliff as one mesh: columns along the foot line, rows up the face, over the ridge and down its back
def face_rows():
    rows = [-2.2]
    for k in range(NB):
        zb, zt = BEDS[k], BEDS[k + 1]
        lo = zb
        if k > 0:
            rows += [zb + 0.06, zb + 0.55]
            lo = zb + 0.55
        hi = zt - 0.06
        m = max(0, int((hi - lo) / 1.7))
        rows += [lo + (hi - lo) * j / (m + 1) for j in range(1, m + 1)]
        rows.append(hi)
    rows.append(H0)
    must = []
    for p in PANELS:
        for z in (p.z0, p.z1):
            if z > -1.4:
                must += [z - 0.1, z + 0.1]
    rows = [r for r in rows if all(abs(r - m) > 0.16 for m in must)] + must
    return sorted(set(round(r, 4) for r in rows))


def columns():
    must = []
    for p in PANELS:
        must += [p.s0 - 0.1, p.s0 + 0.1, p.s1 - 0.1, p.s1 + 0.1]
    reg = [k * 0.4 for k in range(int(LEN / 0.4) + 1)] + [LEN]
    return sorted(set([round(s, 4) for s in reg if all(abs(s - m) > 0.14 for m in must)] + [round(m, 4) for m in must]))


FROWS = face_rows()
NT = 7                                              # the terraces stepping back above the brow
UP = []
for _i in range(NT):
    UP.append(((_i + 0.82) / NT, (_i + 0.12) / NT))  # up a riser, a little back
    UP.append(((_i + 1.0) / NT, (_i + 1.0) / NT))    # back along a tread
NBK = 6
PRI = {'rock': 0, 'back': 0, 'smooth': 1, 'farhad': 1, 'inscr': 2, 'field': 2}
MAT_OF = {'smooth': 3, 'farhad': 7, 'inscr': 5, 'field': 6}
LIM = 1.44 / S


def back_room(px, py, nx, ny):
    t = 0.0
    while t < 70.0 and math.hypot(px - nx * (t + 0.5), py - ny * (t + 0.5)) * S < 1.39:
        t += 0.5
    return t


def build_cliff():
    cols = columns()
    verts, kinds, zrel = [], [], []
    for s in cols:
        px, py, tx, ty = foot(s)
        nx, ny = ty, -tx
        T = taper(s)
        sc = 0.3 + 0.7 * T
        col = []
        for z in FROWS:
            p = panel_at(s, z)
            if p:
                col.append((p.t(s, z), z, p.kind))
            else:
                col.append((rock(s, z), z, 'rock'))
        hr = peak(s)
        room = back_room(px, py, nx, ny) / max(sc, 0.3)
        db = min(4.0 + 0.9 * hr + 24.0, room)
        dp = min(4.0 + 0.9 * hr, max(2.0, db - 5.0))
        ob = col[-1][0]
        cut = gully_cut(s)
        for i, (fz, fd) in enumerate(UP):
            ti = i // 2
            z = H0 + hr * min(1.0, fz + 0.03 * nz(s / 6.0, ti * 1.7, 3.3))
            d = ob - dp * fd + 0.6 * nz(s / 5.0, ti * 0.9, 9.1) - cut * (1.0 - 0.5 * fz)
            col.append((d, z, 'rock'))
        dpk, zpk = col[-1][0], col[-1][1]
        for j in range(1, NBK + 1):
            t = j / NBK
            col.append((dpk + (-db - dpk) * t + 1.2 * nz(s / 7.0, j, 2.0), zpk - (zpk + 2.2) * t ** 1.3, 'back'))
        for d, z, kind in col:
            dd = d * sc
            zz = z * T + (T - 1.0) * 2.2
            x, y = px + nx * dd, py + ny * dd
            r = math.hypot(x, y)
            if r > LIM:
                x, y = x * LIM / r, y * LIM / r
            verts.append(PL.p(x, y, zz))
            kinds.append(kind)
            zrel.append(z)
    nr = len(FROWS) + len(UP) + NBK
    faces, mats, scrub = [], [], []
    for i in range(len(cols) - 1):
        for j in range(nr - 1):
            a, b, c, d = i * nr + j, (i + 1) * nr + j, (i + 1) * nr + j + 1, i * nr + j + 1
            faces.append((a, b, c, d))
            ks = [kinds[a], kinds[b], kinds[c], kinds[d]]
            best = max(ks, key=lambda k: PRI[k])
            if PRI[best]:
                mats.append(MAT_OF[best])
                continue
            n = (verts[c] - verts[a]).cross(verts[d] - verts[b])
            if n.length > 0 and n.normalized().z > 0.55:
                mats.append(4)
                if j < len(FROWS) + len(UP) and ((i * 7 + j * 13) % 9 == 0):
                    scrub.append((verts[a] + verts[c]) / 2)
            elif j < len(FROWS):
                mats.append(SHADE[bed(zrel[a])])
            elif j < len(FROWS) + len(UP):
                mats.append((j // 2) % 3)
            else:
                mats.append(0)
    me = bpy.data.meshes.new('bisotunCliff')
    me.from_pydata([tuple(v) for v in verts], [], faces)
    for m in ROCK + [SMOOTH, LEDGE, INSCR, FIELD, FARHAD]:
        me.materials.append(m)
    me.polygons.foreach_set('material_index', mats)
    me.polygons.foreach_set('use_smooth', [True] * len(faces))
    ob = link(bpy.data.objects.new('bisotunCliff', me))
    mod = ob.modifiers.new('split', 'EDGE_SPLIT')
    mod.split_angle = math.radians(38.0)
    rr = random.Random(77)
    blobs = []
    for v in scrub:
        r = rr.uniform(0.35, 0.8) * S
        blobs.append(((v.x, v.y, v.z + 0.6 * r), r, rr.uniform(0.55, 0.75)))
        blobs.append(((v.x + rr.uniform(-1, 1) * r, v.y + rr.uniform(-1, 1) * r, v.z + 0.4 * r), r * 0.6, 0.6))
    blob_cloud('biCliffScrub', SCRUB, blobs, subdivisions=1)


build_cliff()


# ------------------------------------------------------------------ carved panels: shapes on a panel's leaning face, figures sculpted as one smooth form each
def panel_relief(role, p, d0, d1, profile):
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(*p.at(u, z, d1), z)) for u, z in profile], [bm.verts.new(PL.p(*p.at(u, z, d0), z)) for u, z in profile])


def meta(name, mat, elems, mtx, res=0.07):
    """A sculpted form from metaball elements, sizes in metres in its own frame: ('ball', centre, radius), ('ell', centre,
    radius, (sx, sy, sz)) or ('cap', end, end, radius); radii are the visible ones. mtx places it."""
    mb = bpy.data.metaballs.new(name)
    mb.resolution = 2.0 * res * S
    mb.render_resolution = res * S
    mb.threshold = 0.6
    for el in elems:
        if el[0] == 'cap':
            a, b = Vector(el[1]), Vector(el[2])
            e = mb.elements.new(type='CAPSULE')
            e.co = (a + b) / 2 * S
            e.size_x = max(1e-5, (b - a).length / 2 * S)
            e.rotation = Vector((1.0, 0.0, 0.0)).rotation_difference(b - a)
            r = el[3]
        else:
            e = mb.elements.new(type='ELLIPSOID' if el[0] == 'ell' else 'BALL')
            e.co = Vector(el[1]) * S
            r = el[2]
            if el[0] == 'ell':
                e.size_x, e.size_y, e.size_z = el[3]
        e.radius = r / 0.575 * S
        e.stiffness = 2.0
    ob = link(bpy.data.objects.new(name, mb))
    mb.materials.append(mat)
    ob.matrix_world = mtx
    return ob


def basis(ex, ey, ez, origin, scale=(1.0, 1.0, 1.0)):
    m = Matrix(((ex[0], ey[0], ez[0], 0.0), (ex[1], ey[1], ez[1], 0.0), (ex[2], ey[2], ez[2], 0.0), (0.0, 0.0, 0.0, 1.0)))
    return Matrix.Translation(origin) @ m @ Matrix.Diagonal((*scale, 1.0))


def on_panel(p, u, z, d, flat=0.62):
    """The frame of a figure in relief on panel p: x along the panel, y out of it, z up its leaning face; flattened."""
    en = Vector((p.nx, p.ny, LEAN)).normalized()
    ez = Vector((-LEAN * p.nx, -LEAN * p.ny, 1.0)).normalized()
    return basis((p.tx, p.ty, 0.0), en, ez, PL.p(*p.at(u, z, d), z), (1.0, flat, 1.0))


def robed(H, f, crown=False, raised=False, hat=True):
    """A Persian of the court in profile, facing f (+1 or -1 along the panel): the long robe, the square beard, the bun of
    hair, a crown or a cap, one arm forward and the other raised or holding."""
    def A(a):
        return a * f * H
    E = [('ell', (A(0.02), 0.0, 0.2 * H), 0.11 * H, (1.05, 0.8, 1.85)),
         ('ell', (A(0.0), 0.0, 0.45 * H), 0.085 * H, (1.0, 0.85, 1.7)),
         ('ell', (A(0.01), 0.0, 0.64 * H), 0.095 * H, (1.1, 0.9, 1.25)),
         ('ball', (A(0.0), 0.0, 0.75 * H), 0.07 * H),
         ('cap', (A(0.0), 0.0, 0.78 * H), (A(0.02), 0.0, 0.84 * H), 0.035 * H),
         ('ell', (A(0.025), 0.0, 0.885 * H), 0.06 * H, (1.15, 0.95, 1.0)),
         ('ell', (A(0.06), 0.0, 0.82 * H), 0.034 * H, (0.9, 0.8, 1.7)),
         ('ball', (A(-0.035), 0.0, 0.85 * H), 0.04 * H),
         ('ell', (A(0.07), 0.0, 0.03 * H), 0.034 * H, (2.0, 1.0, 0.8)),
         ('cap', (A(0.03), 0.0, 0.74 * H), (A(0.08), 0.0, 0.55 * H), 0.028 * H),
         ('ball', (A(0.09), 0.0, 0.53 * H), 0.03 * H)]
    if crown:
        E.append(('cap', (A(0.02), 0.0, 0.93 * H), (A(0.02), 0.0, 1.0 * H), 0.055 * H))
    elif hat:
        E.append(('ell', (A(0.02), 0.0, 0.94 * H), 0.05 * H, (1.2, 1.0, 0.75)))
    if raised:
        E += [('cap', (A(0.03), 0.0, 0.74 * H), (A(0.13), 0.0, 0.66 * H), 0.03 * H), ('cap', (A(0.13), 0.0, 0.66 * H), (A(0.2), 0.0, 0.77 * H), 0.026 * H),
              ('ball', (A(0.21), 0.0, 0.79 * H), 0.03 * H)]
    return E


def bound(H, f, hat):
    """A rebel in profile facing f: the short tunic, his legs, his hands tied behind his back; bare-headed, capped, or in
    Skunkha's tall pointed hat."""
    def A(a):
        return a * f * H
    E = [('ell', (A(0.0), 0.0, 0.48 * H), 0.09 * H, (1.0, 0.85, 1.55)),
         ('cap', (A(0.02), 0.0, 0.32 * H), (A(0.05), 0.0, 0.03 * H), 0.03 * H),
         ('cap', (A(-0.02), 0.0, 0.32 * H), (A(-0.04), 0.0, 0.03 * H), 0.03 * H),
         ('ell', (A(0.01), 0.0, 0.66 * H), 0.085 * H, (1.05, 0.9, 1.2)),
         ('ball', (A(0.0), 0.0, 0.75 * H), 0.065 * H),
         ('cap', (A(0.0), 0.0, 0.78 * H), (A(0.02), 0.0, 0.84 * H), 0.034 * H),
         ('ell', (A(0.025), 0.0, 0.885 * H), 0.058 * H, (1.15, 0.95, 1.0)),
         ('ell', (A(0.06), 0.0, 0.83 * H), 0.032 * H, (0.9, 0.8, 1.5)),
         ('cap', (A(-0.02), 0.0, 0.74 * H), (A(-0.08), 0.0, 0.56 * H), 0.028 * H),
         ('ball', (A(-0.075), 0.0, 0.53 * H), 0.03 * H),
         ('ell', (A(0.06), 0.0, 0.02 * H), 0.03 * H, (1.8, 1.0, 0.7)),
         ('ell', (A(-0.03), 0.0, 0.02 * H), 0.03 * H, (1.8, 1.0, 0.7))]
    if hat == 'cap':
        E.append(('ell', (A(0.02), 0.0, 0.94 * H), 0.05 * H, (1.2, 1.0, 0.8)))
    elif hat == 'tall':
        E.append(('cap', (A(0.02), 0.0, 0.93 * H), (A(-0.02), 0.0, 1.14 * H), 0.034 * H))
    else:
        E.append(('ball', (A(-0.03), 0.0, 0.87 * H), 0.04 * H))
    return E


# the relief at the panel's head: attendants, Darius, Gaumata under his foot, the nine rebels, the winged figure
ZG = RF.z0 + 0.4                                    # the figures' ground line
FD = 0.12                                           # how far out from the relief's field their middles stand
for k, (u, crown, raised) in enumerate(((-3.85, False, False), (-2.75, False, False), (-1.35, True, True))):
    H = 6.6 if crown else 5.2
    els = robed(H, 1.0, crown=crown, raised=raised)
    if crown:
        els.append(('ell', (0.14 * H, 0.0, 0.08 * H), 0.034 * H, (2.0, 1.0, 0.8)))     # his foot on Gaumata
    meta(f'reliefFigure{k}', CARVED, els, on_panel(RF, u, ZG, FD))
meta('reliefGaumata', CARVED, [('ell', (0.0, 0.0, 0.38), 0.4, (1.7, 0.9, 0.7)), ('cap', (-0.6, 0.0, 0.32), (-1.25, 0.0, 0.42), 0.19),
                                ('cap', (-1.25, 0.0, 0.42), (-1.55, 0.0, 0.18), 0.15), ('ball', (1.05, 0.0, 0.48), 0.26),
                                ('cap', (0.55, 0.0, 0.55), (0.75, 0.0, 1.3), 0.12), ('cap', (0.4, 0.0, 0.55), (0.95, 0.0, 1.15), 0.11)],
     on_panel(RF, 0.25, ZG, FD))
for k in range(9):
    hat = 'tall' if k == 8 else ('cap' if k % 3 == 1 else 'bare')
    meta(f'reliefRebel{k}', CARVED, bound(4.4, -1.0, hat), on_panel(RF, 1.95 + 0.86 * k, ZG, FD))
tube('reliefRope', CARVED, [PL.p(*RF.at(1.95 + 0.86 * k, ZG + 0.8 * 4.4, 0.32), ZG + 0.8 * 4.4) for k in range(9)], 0.07 * S)
tube('reliefBow', CARVED, [PL.p(*RF.at(u, ZG + z, 0.3), ZG + z) for u, z in ((-0.85, 1.6), (-0.62, 3.0), (-0.85, 4.3))], 0.08 * S)
tube('reliefSpear', CARVED, [PL.p(*RF.at(-3.45, ZG + z, 0.3), ZG + z) for z in (0.0, 5.9)], 0.06 * S)
FU, FZ = 4.4, 28.0                                  # the winged figure
for sg in (-1.0, 1.0):
    for k, (tier, d1) in enumerate(((((0.4, 0.05), (2.6, 0.55), (2.7, 0.85), (0.4, 0.45)), 0.42),
                                    (((0.4, -0.3), (2.0, 0.1), (2.15, 0.4), (0.4, 0.15)), 0.34),
                                    (((0.4, -0.6), (1.5, -0.3), (1.65, -0.05), (0.4, -0.15)), 0.26))):
        pts = [(FU + sg * a, FZ + b) for a, b in tier]
        panel_relief('carved', RF, -0.05, d1, pts if sg > 0 else list(reversed(pts)))
for k in range(3):
    w = 0.7 + 0.25 * k
    panel_relief('carved', RF, -0.05, 0.3 - 0.05 * k, [(FU - w / 2, FZ - 0.45 - 0.32 * k), (FU + w / 2, FZ - 0.45 - 0.32 * k),
                                                        (FU + w / 2 + 0.1, FZ - 0.72 - 0.32 * k), (FU - w / 2 - 0.1, FZ - 0.72 - 0.32 * k)])
ring_pts = [(FU + 0.48 * math.cos(2 * math.pi * k / 20), FZ + 0.48 * math.sin(2 * math.pi * k / 20)) for k in range(20)]
panel_relief('carved', RF, -0.05, 0.4, ring_pts)
meta('reliefWinged', CARVED, [('ell', (0.0, 0.0, 0.45), 0.3, (0.9, 0.8, 1.3)), ('ball', (-0.05, 0.0, 1.05), 0.2),
                              ('ell', (-0.15, 0.0, 0.95), 0.1, (0.9, 0.8, 1.6)), ('cap', (-0.1, 0.0, 0.7), (-0.5, 0.0, 1.0), 0.08),
                              ('ell', (0.0, 0.0, 1.27), 0.17, (1.1, 1.0, 0.7))], on_panel(RF, FU, FZ, 0.25))


def lines(p, gap=0.5):
    """The lines of the text standing out in a cut column."""
    u0, u1 = p.u(p.s0) + 0.18, p.u(p.s1) - 0.18
    z = p.z0 + 0.35
    while z < p.z1 - 0.3:
        panel_relief('carved', p, -0.05, 0.1, [(u0, z), (u1, z), (u1, z + 0.15), (u0, z + 0.15)])
        z += gap


for _p in OPC + ELC:
    lines(_p)
# the stele behind Herakles: its frame, an olive tree, the lines of the Greek text
su0, su1 = ST.u(ST.s0) + 0.25, ST.u(ST.s1) - 0.25
for a, b, c, d in ((su0, ST.z0 + 0.25, su1, ST.z0 + 0.45), (su0, ST.z1 - 0.45, su1, ST.z1 - 0.25), (su0, ST.z0 + 0.25, su0 + 0.2, ST.z1 - 0.25),
                   (su1 - 0.2, ST.z0 + 0.25, su1, ST.z1 - 0.25)):
    panel_relief('carved', ST, -0.05, 0.16, [(a, b), (c, b), (c, d), (a, d)])
panel_relief('carved', ST, -0.05, 0.14, [(-1.0, ST.z0 + 0.45), (-0.85, ST.z0 + 0.45), (-0.88, ST.z0 + 2.0), (-0.98, ST.z0 + 2.0)])
for k, (a, b, r) in enumerate(((-0.93, 2.35, 0.45), (-1.3, 2.05, 0.32), (-0.55, 2.1, 0.32))):
    meta(f'steleTree{k}', CARVED, [('ball', (0.0, 0.0, 0.0), r)], on_panel(ST, a, ST.z0 + b, 0.0, 0.5), res=0.05)
for k in range(5):
    z = ST.z0 + 0.8 + 0.42 * k
    panel_relief('carved', ST, -0.05, 0.08, [(-0.25, z), (1.45, z), (1.45, z + 0.13), (-0.25, z + 0.13)])


# ------------------------------------------------------------------ Herakles on his ledge
hx, hy, htx, hty = foot(SH)
hnx, hny = hty, -htx
HO = rock(SH, 1.0) + 3.8                            # the ledge's front edge, out from the foot line


def hp_(u, d):
    """A point by the ledge: u along the cliff, d out from the ledge's front edge (metres)."""
    return hx + htx * u + hnx * (HO + d), hy + hty * u + hny * (HO + d)


LEDGE_TOP = 2.4
ledge_out = [(-4.4, -7.0), (4.2, -7.0), (4.6, -2.0), (3.9, -0.2), (1.6, 0.35), (-1.2, 0.2), (-3.6, -0.3), (-4.8, -2.2)]
bm = bmesh.new()
rings = []
for z, inset, wob in ((-1.5, 0.0, 0.0), (0.8, -0.1, 0.22), (LEDGE_TOP - 0.25, 0.08, 0.12), (LEDGE_TOP, 0.28, 0.0)):
    ring = []
    for k, (u, d) in enumerate(ledge_out):
        cu, cd = sum(p[0] for p in ledge_out) / len(ledge_out), sum(p[1] for p in ledge_out) / len(ledge_out)
        l = math.hypot(u - cu, d - cd)
        f = (l - inset + wob * nz(k * 1.3, z, 4.4)) / l
        ring.append(bm.verts.new(PL.p(*hp_(cu + (u - cu) * f, cd + (d - cd) * f), z)))
    rings.append(ring)
for a, b in zip(rings, rings[1:]):
    for k in range(len(ledge_out)):
        j = (k + 1) % len(ledge_out)
        bm.faces.new((a[k], a[j], b[j], b[k]))
bm.faces.new(rings[-1])
bm.faces.new(list(reversed(rings[0])))
herakles_rock = finish('heraklesLedge', bm, ROCK[1], smooth_all=True)
herakles_rock.modifiers.new('split', 'EDGE_SPLIT').split_angle = math.radians(35.0)
# Herakles lying on his lion skin, drawn three times life size: propped on his left elbow, the cup in that hand, his right
# hand on his raised knee, the lion's head under his elbow
HERAKLES = [('ell', (0.6, 0.0, 0.42), 0.42, (1.25, 1.0, 0.85)), ('cap', (0.3, 0.0, 0.5), (-1.0, 0.05, 0.95), 0.4),
            ('ball', (-0.8, 0.14, 0.95), 0.36), ('ball', (-1.55, 0.05, 1.45), 0.26), ('ball', (-1.48, 0.2, 1.28), 0.14),
            ('cap', (-1.25, 0.05, 1.12), (-1.5, 0.05, 1.35), 0.16),
            ('cap', (-1.25, -0.3, 1.05), (-1.15, -0.45, 0.14), 0.15), ('cap', (-1.15, -0.45, 0.14), (-0.6, 0.2, 0.75), 0.12),
            ('ell', (-0.5, 0.3, 0.88), 0.14, (1.2, 1.2, 0.6)),
            ('cap', (-1.0, 0.38, 1.0), (-0.3, 0.5, 0.75), 0.15), ('cap', (-0.3, 0.5, 0.75), (0.6, 0.45, 0.78), 0.12),
            ('cap', (0.7, 0.25, 0.45), (1.5, 0.3, 1.05), 0.22), ('cap', (1.5, 0.3, 1.05), (2.2, 0.25, 0.2), 0.15),
            ('ell', (2.4, 0.25, 0.12), 0.11, (2.0, 1.0, 0.8)),
            ('cap', (0.7, -0.2, 0.35), (1.7, -0.25, 0.32), 0.21), ('cap', (1.7, -0.25, 0.32), (2.6, -0.3, 0.2), 0.14),
            ('ell', (2.8, -0.3, 0.12), 0.11, (2.0, 1.0, 0.8)),
            ('ell', (0.3, 0.0, 0.08), 0.6, (3.2, 1.3, 0.22)), ('ball', (-1.95, -0.25, 0.22), 0.27)]
meta('herakles', CARVED, HERAKLES, basis((htx, hty, 0.0), (hnx, hny, 0.0), (0.0, 0.0, 1.0), PL.p(*hp_(0.0, -2.0), LEDGE_TOP - 0.05)), res=0.05)
