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
    tint(mat, ranged(mat, tex(mat, 24.0, 1.4, 2.0, 1.0), 0.53, 0.66, 0.3), '#b4aea2')
    tint(mat, times(mat, ranged(mat, tex(mat, 1.6, 11.0, 2.0, 3.0), 0.55, 0.66, 0.75),
                    ranged(mat, tex(mat, 11.0, 2.0, 2.0, 4.0), 0.45, 0.58, 1.0)), '#57534c')
    tint(mat, ranged(mat, tex(mat, 7.0, 2.5, 2.0, 6.0), 0.6, 0.7, 0.35), '#9a8164')
    return cavity(mat, 0.014, 0.38)


def dressed(name, base, light, size=5.0):
    """Rock dressed smooth for carving: the cliff's own limestone a shade lighter and quieter, the water still streaking it."""
    mat = material(name, base, 0.85, vary=light, vary_scale=1.0 / (size * S), bump=0.18, bump_scale=1.0 / (0.6 * S))
    tint(mat, times(mat, ranged(mat, tex(mat, 1.6, 11.0, 2.0, 3.0), 0.56, 0.66, 0.4),
                    ranged(mat, tex(mat, 11.0, 2.0, 2.0, 4.0), 0.45, 0.58, 1.0)), '#6a665e')
    tint(mat, ranged(mat, tex(mat, 7.0, 2.5, 2.0, 6.0), 0.6, 0.7, 0.2), '#9a8164')
    return cavity(mat, 0.01, 0.45)


def plain(name, base, light, rough=0.8, size=5.0, bump=0.12, grain=0.4, ao=0.45):
    return cavity(material(name, base, rough, vary=light, vary_scale=1.0 / (size * S), bump=bump, bump_scale=1.0 / (grain * S)), 0.01, ao)


ROCK = [limestone('biLimeA', '#8f8a80', '#9b968b'), limestone('biLimeB', '#9a958a', '#a5a094'), limestone('biLimeC', '#837e75', '#8f8a81')]
SMOOTH = dressed('biSmoothed', '#a19b8f', '#9a9488')
LEDGE = plain('biLedge', '#938f78', '#838465', rough=0.95, size=4.0, bump=0.5, grain=0.5)
INSCR = dressed('biInscribed', '#9a9488', '#948e82', size=3.0)
FIELD = dressed('biReliefField', '#9c968a', '#958f83', size=3.0)
FARHAD = banded(dressed('biFarhad', '#a39d91', '#9b9589', size=8.0), 'Z', 0.314 / (0.9 * S), 0.2)
TOOLMARK = dressed('biToolMarks', '#999387', '#928c80', size=8.0)
CARVED = cavity(material('biCarved', '#bfb9ac', 0.72, vary='#b7b1a4', vary_scale=1.0 / (2.0 * S)), 0.006, 0.38)
SCRUB = material('biScrub', '#7c7f4a', 0.9, vary='#6c7241', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.3 * S))
BOULDER = [cavity(material('biBoulderA', '#928d83', 0.92, vary='#868178', vary_scale=1.0 / (0.8 * S), bump=0.6, bump_scale=1.0 / (0.25 * S)), 0.01, 0.5),
           cavity(material('biBoulderB', '#a09b90', 0.92, vary='#938e84', vary_scale=1.0 / (0.8 * S), bump=0.6, bump_scale=1.0 / (0.25 * S)), 0.01, 0.5)]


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
A = [_r.gauss(0.0, 0.6) + (1.2 if _r.random() < 0.3 else 0.0) for _ in range(NB)]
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
PEAKS = [(s_at_x(-1.0), 6.0, 9.0), (s_at_x(-0.62), 10.0, 11.0), (s_at_x(-0.24), 14.0, 13.0), (s_at_x(0.16), 8.0, 9.0),
         (s_at_x(0.52), 12.0, 11.0), (s_at_x(0.9), 7.0, 9.0)]

SD = s_at_x(-0.30)                                  # the Darius panel's middle
SF0, SF1 = s_at_x(0.40), s_at_x(0.93)               # the Farhad Tarash
SH = s_at_x(-0.885)                                 # Herakles
SP = s_at_x(-0.6)                                   # the spring pool


class Panel:
    """A smoothed or cut face in the cliff over arc lengths s0..s1 and heights z0..z1: a plane leaning back as the cliff
    does, set behind all the rock round it (or `depth` behind its parent's)."""

    def __init__(self, s0, s1, z0, z1, kind, parent=None, depth=0.0, rag=0.0):
        self.s0, self.s1, self.z0, self.z1, self.kind, self.parent, self.depth, self.rag = s0, s1, z0, z1, kind, parent, depth, rag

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
        """Within the cut; a ragged cut's edge wanders where the dressed face meets the rough rock."""
        e = self.rag
        return (self.s0 + e * nz(z / 1.3, 1.1, self.s0) < s < self.s1 + e * nz(z / 1.3, 2.3, self.s1)
                and self.z0 + e * nz(s / 1.2, 3.1, self.z0) < z < self.z1 + e * nz(s / 1.2, 4.7, self.z1))


DP = Panel(SD - 11.0, SD + 11.0, 8.0, 31.0, 'smooth', rag=0.8)
FT = Panel(SF0, SF1, -1.5, 13.5, 'farhad', rag=0.9)
ST = Panel(SH - 2.0, SH + 2.0, 4.9, 8.3, 'smooth')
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
    o = (-LEAN * z + c * (A[k] + JIT[k][bisect.bisect_right(JPOS, s)] + 1.6 * nz(s / 14.0, k * 3.1, 1.7) + 0.55 * nz(s / 5.0, k * 1.3, 4.2))
         + 0.22 * nz(s / 2.4, z / 2.4, 7.7))
    if k > 0 and z - BEDS[k] < 0.3:
        o -= J[k] * (0.5 + 0.5 * c) * (0.3 + 0.7 * sst(-0.3, 0.3, nz(s / 9.0, k * 2.3, 6.1)))   # the undercut at the bed's foot, deep in places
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
    h = max(hh * math.exp(-((s - c) / w) ** 2) for c, hh, w in PEAKS)
    return max(2.5, 3.5 + h + 2.6 * nz(s / 9.0, 2.2, 0.4) + 1.4 * nz(s / 3.5, 5.5, 1.1) + 0.6 * nz(s / 1.4, 1.5, 2.1))


def panel_at(s, z):
    for p in SUBS:
        if p.inside(s, z):
            return p
    for p in TOPS:
        if p.inside(s, z):
            return p
    return None


for _p in TOPS:
    _p.settle(1.0 if _p is FT else (0.8 if _p is DP else 0.4))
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
    fine = []                                       # close rows round the dressed faces, so their ragged edges are fine
    for p in (DP, FT):
        z = max(-1.4, p.z0 - 1.6)
        while z < p.z1 + 1.6:
            fine.append(z)
            z += 0.4
    rows += [f for f in fine if all(abs(f - r) > 0.18 for r in rows)]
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
NT = 6                                              # the terraces stepping back above the brow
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
            z = H0 + hr * min(1.0, fz + 0.06 * nz(s / 6.0, ti * 1.7, 3.3))
            d = ob - dp * fd + 1.3 * nz(s / 5.0, ti * 0.9, 9.1) + 0.5 * nz(s / 1.7, ti * 2.3, 4.4) - cut * (1.0 - 0.5 * fz)
            col.append((d, z, 'rock'))
        dpk, zpk = col[-1][0], col[-1][1]
        for j in range(1, NBK + 1):
            t = j / NBK
            col.append((dpk + (-db - dpk) * t + 1.2 * nz(s / 7.0, j, 2.0), zpk - (zpk + 2.2) * t ** 1.3, 'back'))
        # towards its ends the cliff comes down in steps, each broken off along a bed, its top drawn back as a ledge
        top = H0 + hr + 2.5 - (H0 + hr + 4.7) * (1.0 - T) ** 0.8 + 2.5 * (1.0 - T) * nz(s / 4.0, 3.3, 0.7)
        if top < H0:
            top = BEDS[bed(max(0.0, top))] if top > 1.5 else top
        for d, z, kind in col:
            over = z - (top - 2.0)
            if over > 0.0:
                z = top - 2.0 + 2.0 * (1.0 - math.exp(-over / 2.0))
                d -= 0.45 * over
            dd = d * sc
            zz = z
            x, y = px + nx * dd, py + ny * dd
            r = math.hypot(x, y)
            if r > LIM:
                x, y = x * LIM / r, y * LIM / r
            verts.append(PL.p(x, y, zz))
            kinds.append(kind)
            zrel.append(z)
    nr = len(FROWS) + len(UP) + NBK
    faces, mats, scrub = [], [], []
    rs = random.Random(415)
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
            up = j >= len(FROWS)
            if n.length > 0 and n.normalized().z > 0.55 and (not up or nz(cols[i] / 9.0, j * 0.37, 8.8) > 0.05):
                mats.append(4)
                if j < len(FROWS) + len(UP) and nz(cols[i] / 6.0, j * 0.7, 2.6) > 0.2 and rs.random() < 0.45:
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
# the Farhad Tarash: faint horizontal courses where the dressing stopped and started again
_rt = random.Random(118)
_z = 0.9
while _z < FT.z1 - 0.9:
    _a, _b = FT.u(FT.s0) + 1.3 + _rt.uniform(0.0, 2.0), FT.u(FT.s1) - 1.3 - _rt.uniform(0.0, 2.0)
    panel_relief('toolmark', FT, -0.05, 0.05, [(_a, _z), (_b, _z), (_b, _z + 0.14), (_a, _z + 0.14)])
    _z += _rt.uniform(0.85, 1.35)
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


LEDGE_TOP = 3.9
ledge_out = [(-4.4, -7.0), (4.2, -7.0), (4.6, -2.0), (3.9, -0.2), (1.6, 0.35), (-1.2, 0.2), (-3.6, -0.3), (-4.8, -2.2)]
bm = bmesh.new()
rings = []
for z, inset, wob in ((-1.5, 0.0, 0.0), (1.2, -0.1, 0.22), (2.6, 0.05, 0.3), (LEDGE_TOP - 0.25, 0.08, 0.12), (LEDGE_TOP, 0.28, 0.0)):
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
meta('herakles', CARVED, HERAKLES, basis((htx, hty, 0.0), (hnx, hny, 0.0), (0.0, 0.0, 1.0), PL.p(*hp_(0.0, -2.2), LEDGE_TOP - 0.05), (1.3, 1.3, 1.3)), res=0.05)


# ------------------------------------------------------------------ the caravanserai's plan, in metres
CXm, CY = 8.0, -27.0
X0, X1, Y0, Y1 = -18.0, 34.0, -48.0, -6.0
HX = (X1 - X0) / 2                                  # the front's half width
RD, PORT, CELL = 8.5, 2.6, 0.4                      # a range's depth, its porticoes' depth, the cells' front wall
IX0, IX1, IY0, IY1 = X0 + RD, X1 - RD, Y0 + RD, Y1 - RD
WH, FL = 7.9, 0.85                                  # the ranges' tops, the porticoes' raised floors
PW, IW, IH, PH = 9.0, 5.0, 6.55, 10.4               # a court iwan: its pishtaq's width, the opening, the pishtaq's height
PWE, IWE, IHE, PHE, PRJ = 14.0, 6.4, 10.4, 14.2, 2.2  # the entrance pishtaq, standing PRJ out from the front
FS = (CXm, Y0, 0.0, -1.0)                           # the front (u east, d out to the south)
FW = (X0, CY, -1.0, 0.0)                            # the west side (u south)
CN, CS, CW, CE = (CXm, IY1, 0.0, -1.0), (CXm, IY0, 0.0, 1.0), (IX0, CY, 1.0, 0.0), (IX1, CY, -1.0, 0.0)   # the court's sides


def in_serai(x, y, m):
    return X0 - 3.6 - m < x < X1 + 3.6 + m and Y0 - PRJ - 1.0 - m < y < Y1 + 3.6 + m


# ------------------------------------------------------------------ the ground: the plain, scree at the cliff's foot, the spring pool, the track to the gate
def quiet(s):
    q = 1.0
    for c, w, v in ((0.5 * (SF0 + SF1), 0.5 * (SF1 - SF0) + 2.0, 0.15), (SP, 13.0, 0.3), (SH, 7.0, 0.25)):
        q = min(q, v + (1.0 - v) * sst(w, w + 4.0, abs(s - c)))
    return q


def scree_top(s):
    h = 2.0 + 0.9 * nz(s / 9.0, 0.3, 5.1)
    for cg, w, D, fz, cone in GULLIES:
        h += cone * max(0.0, 1.0 - abs(s - cg) / (2.4 * w)) ** 1.5
    return max(0.0, h * quiet(s) * taper(s) ** 0.4)


HS = [scree_top(k * 0.5) for k in range(int(LEN / 0.5) + 2)]


def scree_hs(s):
    f = min(len(HS) - 1.001, max(0.0, s / 0.5))
    i = int(f)
    return HS[i] + (HS[i + 1] - HS[i]) * (f - i)


def scree_len(hs):
    return 3.0 + 2.4 * hs


def scree_h(s, d):
    hs = scree_hs(s)
    if hs <= 0.0:
        return 0.0
    if d <= 0.0:
        return hs * sst(-22.0, -10.0, d)
    t = d / scree_len(hs)
    return hs * (1.0 - t) ** 1.7 if t < 1.0 else 0.0


PCX, PCY, PA, PB, PANG = -0.6 / S, 0.05 / S, 8.6, 3.3, math.radians(-8.0)


def pool_q(x, y):
    dx, dy = x - PCX, y - PCY
    u = dx * math.cos(PANG) + dy * math.sin(PANG)
    v = -dx * math.sin(PANG) + dy * math.cos(PANG)
    return (abs(u / PA) ** 4 + abs(v / PB) ** 4) ** 0.25


def pool_pt(a, ea, eb):
    c, s_ = math.cos(a), math.sin(a)
    u = ea * math.copysign(abs(c) ** 0.5, c)
    v = eb * math.copysign(abs(s_) ** 0.5, s_)
    return PCX + u * math.cos(PANG) - v * math.sin(PANG), PCY + u * math.sin(PANG) + v * math.cos(PANG)


TRACK = [(CXm, Y0 - PRJ - 0.4), (4.0, -54.0), (-4.0, -56.4), (-18.0, -56.6), (-30.0, -50.5), (-40.0, -41.0)]


def track(x, y):
    """The track's half width nearest (x, y) metres, narrowing to nothing over its last 8 m, and how far off its line."""
    best, total, along = 1e9, 0.0, 0.0
    for (ax, ay), (bx, by) in zip(TRACK, TRACK[1:]):
        dx, dy = bx - ax, by - ay
        seg = math.hypot(dx, dy)
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (seg * seg)))
        d = math.hypot(x - ax - t * dx, y - ay - t * dy)
        if d < best:
            best, along = d, total + t * seg
        total += seg
    return 2.2 * sst(0.0, 8.0, total - along) + 0.25 * nz(x / 3.0, y / 3.0, 2.0), best


class Scree:
    order = 1

    def __init__(self, land_):
        self.i = land_.mat(cavity(material('biScree', '#aaa59a', 0.95, vary='#9b968a', vary_scale=1.0 / (3.0 * S), bump=0.7,
                                           bump_scale=1.0 / (0.35 * S)), 0.01, 0.5))

    def shape(self, x, y, z):
        s, d = line_coord(x / S, y / S)
        return z + scree_h(s, d) * S

    def pick(self, z, nzv, x, y):
        s, d = line_coord(x / S, y / S)
        hs = scree_hs(s)
        if hs > 0.05 and d < scree_len(hs) * (0.9 + 0.12 * nz(x * 60.0, y * 60.0, 3.3)):
            return self.i
        return None

    def clear(self, x, y, r):
        s, d = line_coord(x / S, y / S)
        return d > scree_len(scree_hs(s)) + 1.5 + r / S

    def dress(self):
        """The boulders are laid once the tile is."""


class Pool:
    order = 2

    def __init__(self, land_):
        self.meadow = land_.mat(material('biMeadow', '#8c9f55', 0.9, vary='#7f9550', vary_scale=1.0 / (6.0 * S), bump=0.2, bump_scale=1.0 / (0.4 * S)))
        self.bed = land_.mat(material('biPoolBed', '#6e6a55', 0.9))

    def shape(self, x, y, z):
        return z - S * sst(1.08, 0.97, pool_q(x / S, y / S))

    def pick(self, z, nzv, x, y):
        q = pool_q(x / S, y / S)
        if q < 1.05:
            return self.bed
        if q < 1.75 + 0.25 * nz(x * 30.0, y * 30.0, 8.0):
            return self.meadow
        return None

    def clear(self, x, y, r):
        return pool_q(x / S, y / S) > 1.3 + r / S / PB

    def dress(self):
        """The water and its kerb are laid once the tile is."""


class Track:
    order = 3

    def __init__(self, land_):
        self.i = land_.mat(material('biTrack', '#c6b58e', 0.95, vary='#baa982', vary_scale=1.0 / (4.0 * S), bump=0.25, bump_scale=1.0 / (0.3 * S)))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        half, d = track(x / S, y / S)
        return self.i if d < half else None

    def clear(self, x, y, r):
        half, d = track(x / S, y / S)
        return d > half + 0.8 + r / S

    def dress(self):
        """Nothing to lay: the track is its colour."""


land = Land(base=lambda x, y: 0.0011 * nz(x * 2.2, y * 2.2, 1.3), grass=('#aea56f', '#a29a64'), earth='#a39c86')
SCREE = land.add(Scree(land))
land.add(Pool(land))
TRK = land.add(Track(land))
land.build()


def gz(x, y):
    return land.z(x * S, y * S) / S


def near_herakles(x, y, m=0.0):
    hx_, hy_ = hp_(0.0, -2.5)
    return math.hypot(x - hx_, y - hy_) < 7.5 + m


# boulders fallen on the scree, the bigger ones further out
_rr = random.Random(313)
_bl = [[], []]
for _ in range(6000):
    if len(_bl[0]) + len(_bl[1]) > 430:
        break
    s = _rr.uniform(0.0, LEN)
    hs = scree_hs(s)
    if hs < 0.5:
        continue
    L = scree_len(hs)
    d = L * 1.02 * _rr.random() ** 0.8
    r = 0.22 + 0.95 * _rr.random() ** 2.4 * (0.6 + 0.6 * d / L)
    if d < rock(s, 0.5) + r + 0.3:
        continue
    px, py, tx, ty = foot(s)
    x, y = px + ty * d, py - tx * d
    if pool_q(x, y) < 1.4 or in_serai(x, y, 1.0) or near_herakles(x, y) or math.hypot(x, y) * S > 1.38:
        continue
    _bl[_rr.random() < 0.5].append((PL.p(x, y, gz(x, y) + 0.25 * r), r * S, _rr.uniform(0.55, 0.8)))
for _k in range(2):
    blob_cloud(f'biBoulders{_k}', BOULDER[_k], _bl[_k], subdivisions=1)

# the spring pool: level, matte water in its kerb of stone blocks
WATER = material('biSpring', '#4d6f69', 0.62, vary='#466660', vary_scale=1.0 / (5.0 * S))
slab('biSpringWater', WATER, [(x * S, y * S) for x, y in (pool_pt(2 * math.pi * k / 64, PA + 0.25, PB + 0.25) for k in range(64))],
     G - 0.9 * S, G - 0.12 * S, ground=False)
for _k in range(44):
    a0, a1 = 2 * math.pi * (_k + 0.04) / 44, 2 * math.pi * (_k + 0.96) / 44
    K.solid('kerb', [pool_pt(a0, PA, PB), pool_pt(a1, PA, PB), pool_pt(a1, PA + 0.85, PB + 0.85), pool_pt(a0, PA + 0.85, PB + 0.85)], -0.35, 0.28)


# ------------------------------------------------------------------ the caravanserai: walls built in layers, every opening cut right through its layer
def W(F, u, d):
    x, y, nx, ny = F
    return x - ny * u + nx * d, y + nx * u + ny * d


def lbox(role, F, u0, u1, d0, d1, z0, z1):
    (ax, ay), (bx, by) = W(F, u0, d0), W(F, u1, d1)
    K.box(role, ax, ay, bx, by, z0, z1)


def quad(u0, u1, z0, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def arch(w, h, u=0.0, z=0.0, shape='pointed', n=6):
    """An opening's outline from its foot, (u, z) points: foot left, foot right, up the right side, over, down the left;
    a Persian two-centred pointed arch, a round one or a rectangle."""
    if shape == 'rect':
        pts = [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, h), (-w / 2, h)]
    elif shape == 'round':
        r = w / 2
        pts = [(-w / 2, 0.0), (w / 2, 0.0)] + [(r * math.cos(math.pi * k / (2 * n)), h - r + r * math.sin(math.pi * k / (2 * n))) for k in range(2 * n + 1)]
    else:
        R = 0.6 * w
        c = R - w / 2
        ta = math.acos(c / R)
        hs = max(0.05, h - R * math.sin(ta))
        right = [(-c + R * math.cos(ta * k / n), hs + R * math.sin(ta * k / n)) for k in range(n + 1)]
        pts = [(-w / 2, 0.0), (w / 2, 0.0)] + right + [(-x, zz) for x, zz in reversed(right[:-1])]
    return [(u + a, z + b) for a, b in pts]


def band(wo, ho, wi, hi, u=0.0, z=0.0, shape='pointed'):
    """The band between two arches with the same foot: a frame, an order, a rib."""
    o, i = arch(wo, ho, u, z, shape), arch(wi, hi, u, z, shape)
    return o[1:] + o[:1] + list(reversed(i[1:] + i[:1]))


def spandrels(wo, ho, a, top, z):
    """The two spandrels between an arch (its outline wo x ho from z) and the square frame round it (a either side, up to top)."""
    o = arch(wo, ho, 0.0, z)
    n = (len(o) - 3) // 2
    right, apex, left = o[2:2 + n], o[2 + n], o[3 + n:]
    hs = o[2][1]
    return [[(-a, hs), (-a, top), (0.0, top), apex] + left, [(a, hs), (a, top), (0.0, top), apex] + list(reversed(right))]


def holed(role, F, d0, d1, outer, holes=()):
    """A wall's layer from d0 to d1 off its face: the outline `outer` of (u, z) points with `holes` cut right through it."""
    loops = [outer] + list(holes)
    tris = tessellate_polygon([[Vector((u, z, 0.0)) for u, z in lp] for lp in loops])
    flat = [p for lp in loops for p in lp]
    bm_ = K.bm(role)
    fr = [bm_.verts.new(PL.p(*W(F, u, d1), z)) for u, z in flat]
    bk = [bm_.verts.new(PL.p(*W(F, u, d0), z)) for u, z in flat]
    for a, b, c in tris:
        bm_.faces.new((fr[a], fr[b], fr[c]))
        bm_.faces.new((bk[c], bk[b], bk[a]))
    i = 0
    for lp in loops:
        n = len(lp)
        for k in range(n):
            j = (k + 1) % n
            bm_.faces.new((fr[i + k], fr[i + j], bk[i + j], bk[i + k]))
        i += n


def rel(role, F, d0, d1, profile):
    K.relief(role, F[0], F[1], F[2], F[3], d0, d1, profile)


def frame(F, d, u, z, w, h, shape='pointed', t=0.28, out=0.1, role='trim'):
    """A moulded frame standing out round an opening."""
    rel(role, F, d - 0.08, d + out, band(w + 2 * t, h + t, w + 0.05, h + 0.03, u, z, shape))


def door(F, d_back, u, z, w, h, shape='pointed'):
    """A door's leaf set into the wall at the back of its opening, its iron bands across it."""
    rel('door', F, d_back - 0.05, d_back + 0.09, arch(w + 0.14, h + 0.08, u, z - 0.04, shape))
    for zz in (z + h * 0.22, z + h * 0.52):
        rel('iron', F, d_back, d_back + 0.13, quad(u - w / 2 - 0.05, u + w / 2 + 0.05, zz, zz + 0.09))
    rel('iron', F, d_back, d_back + 0.12, quad(u - 0.035, u + 0.035, z, z + h * 0.78))


def window(F, d_back, u, z, w, h, shape='round', bars=3):
    """A window's dark at the back of its opening, its grille standing in front of it."""
    rel('dark', F, d_back - 0.05, d_back + 0.04, arch(w + 0.14, h + 0.08, u, z - 0.04, shape))
    for k in range(bars):
        uu = u - w / 2 + w * (k + 1) / (bars + 1)
        rel('iron', F, d_back + 0.04, d_back + 0.16, quad(uu - 0.04, uu + 0.04, z - 0.05, z + h + 0.05))
    rel('iron', F, d_back + 0.04, d_back + 0.16, quad(u - w / 2 - 0.05, u + w / 2 + 0.05, z + h * 0.45, z + h * 0.45 + 0.08))


def letters(F, d, u0, u1, z, h, n):
    """White calligraphy standing out on a tile band: tall strokes and short ones on a running line."""
    rr = random.Random(int(abs(u0) * 100 + z * 10))
    for k in range(n):
        u = u0 + (u1 - u0) * (k + 0.5) / n
        hh = h * (0.92 if k % 3 == 0 else rr.uniform(0.35, 0.6))
        rel('letter', F, d - 0.05, d + 0.05, quad(u - 0.07, u + 0.07, z, z + hh))
    rel('letter', F, d - 0.05, d + 0.04, quad(u0, u1, z, z + 0.09))


def shaft(name, x, y, z0, z1, r):
    """A slender corner shaft (guldasta) with its ring and a little tiled cupola."""
    h = z1 - z0
    lathe(name, BRICK, [(r * 1.25 * S, 0.0), (r * 1.25 * S, 1.3 * S), (r * S, 1.4 * S), (r * S, (h - 0.6) * S), (r * 1.35 * S, (h - 0.55) * S),
                        (r * 1.35 * S, h * S), (0.0, h * S)], PL.p(x, y, z0), segs=16)
    lathe(name + 'Cap', TILE, [(r * 1.2 * S, 0.0), (r * 1.1 * S, r * 0.7 * S), (r * 0.7 * S, r * 1.35 * S), (r * 0.25 * S, r * 1.8 * S), (0.0, r * 1.95 * S)],
          PL.p(x, y, z1 - 0.02), segs=16, smooth=True)


def vault(F, d0, d1, half, z):
    """An iwan's barrel vault showing over the roof behind its pishtaq: a brick half-cylinder on a low wall."""
    lbox('brick', F, -half, half, d0, d1, z - 0.1, z + 0.35)
    r = half - 0.1
    rel('brick', F, d0 + 0.15, d1 - 0.05, [(r * math.cos(math.pi * k / 12), z + 0.3 + 0.32 * r * math.sin(math.pi * k / 12)) for k in range(13)])


def court_side(F, lh, cornered, iwd, outer, mid_from=None):
    """One side of the court in frame F (d = 0 on the court's face, out into the court): the range's mass, the cells' wall
    with their doors and windows, the arcade of pointed arches on its raised floor in front of them, each arch framed with
    a tiled panel over it, the iwan in its pishtaq in the middle. Returns the bays' places along the side."""
    ext = lh + PORT if cornered else lh
    ext2 = lh + PORT + CELL if cornered else lh + PORT
    core = lh + RD if cornered else lh + PORT + CELL
    a0, a1 = PW / 2 + 0.75, lh - 0.75
    nb = max(2, int((a1 - a0) / 3.3 + 0.5))
    pitch = (a1 - a0) / nb
    right = [a0 + pitch * (k + 0.5) for k in range(nb)]
    bays = [-b for b in reversed(right)] + right
    bw, bh = pitch - 1.05, 4.5
    for sg in (-1.0, 1.0):
        ua, ub = sorted((sg * PW / 2, sg * ext))
        mine = [b for b in bays if ua < b < ub]
        holed('brick', F, -PORT, 0.0, quad(ua, ub, -0.4, WH), [arch(bw, bh, b, FL) for b in mine])
        ua2, ub2 = sorted((sg * PW / 2, sg * ext2))
        holes = []
        for b in mine:
            holes += [arch(1.3, 2.45, b, FL), arch(0.8, 1.05, b, FL + 3.05, 'round')]
        holed('brick2', F, -PORT - CELL, -PORT, quad(ua2, ub2, -0.4, WH), holes)
        uc0, uc1 = sorted((sg * PW / 2, sg * core))
        lbox('brick', F, uc0, uc1, -RD + outer, -PORT - CELL, -0.4, WH)
        sa, sb = sorted((sg * PW / 2, sg * lh))
        lbox('trim', F, sa, sb, -0.1, 0.13, 6.95, 7.2)
        for b in mine:
            frame(F, 0.0, b, FL, bw, bh)
            door(F, -PORT - CELL, b, FL, 1.3, 2.45)
            window(F, -PORT - CELL, b, FL + 3.05, 0.8, 1.05)
            rel('stone', F, -0.1, 0.14, quad(b - bw / 2 - 0.35, b + bw / 2 + 0.35, FL - 0.22, FL + 0.03))
            pz = FL + bh + 0.55
            rel('tile2', F, -0.08, 0.04, quad(b - 0.5, b + 0.5, pz, pz + 0.6))
            for q in (quad(b - 0.62, b + 0.62, pz - 0.12, pz), quad(b - 0.62, b + 0.62, pz + 0.6, pz + 0.72),
                      quad(b - 0.62, b - 0.5, pz, pz + 0.6), quad(b + 0.5, b + 0.62, pz, pz + 0.6)):
                rel('trim', F, -0.08, 0.12, q)
            K.blob('letter', *W(F, b, 0.08), pz + 0.3, 0.17, 0.9)
    # the iwan: its vault through the pishtaq, the pishtaq's face with its niches, the back wall with its door and window
    holed('brick', F, -iwd, -1.0, quad(-PW / 2, PW / 2, -0.4, WH + 0.5), [arch(IW, IH, 0.0, FL)])
    holed('brick', F, -1.0, 0.0, quad(-PW / 2, PW / 2, -0.4, PH), [arch(IW, IH, 0.0, FL)])
    vault(F, -iwd - CELL, -0.9, IW / 2 + 0.7, WH + 0.5)
    holed('brick', F, 0.0, 0.55, quad(-PW / 2, PW / 2, -0.4, PH),
          [arch(IW, IH, 0.0, FL)] + [arch(0.62, 1.9, sg * 3.95, zz) for sg in (-1.0, 1.0) for zz in (1.4, 4.4)])
    holed('brick2', F, -iwd - CELL, -iwd, quad(-PW / 2, PW / 2, -0.4, WH + 0.5), [arch(1.6, 2.8, 0.0, FL), arch(1.3, 1.5, 0.0, FL + 3.55)])
    door(F, -iwd - CELL, 0.0, FL, 1.6, 2.8)
    window(F, -iwd - CELL, 0.0, FL + 3.55, 1.3, 1.5, 'pointed', 4)
    lbox('brick', F, -PW / 2, PW / 2, -RD + outer if mid_from is None else mid_from, -iwd - CELL, -0.4, WH)
    rel('stone', F, 0.4, 0.68, quad(-IW / 2 - 0.3, IW / 2 + 0.3, FL - 0.22, FL + 0.03))
    a, top = IW / 2 + 0.6, FL + IH + 0.75
    rel('trim', F, 0.45, 0.72, band(IW + 0.9, IH + 0.5, IW + 0.06, IH + 0.03, 0.0, FL))
    rel('tile2', F, 0.45, 0.7, [(a + 0.32, FL), (a + 0.32, top + 0.32), (-a - 0.32, top + 0.32), (-a - 0.32, FL), (-a, FL), (-a, top), (a, top), (a, FL)])
    for poly in spandrels(IW + 0.8, IH + 0.45, a + 0.05, top + 0.05, FL):
        rel('tile', F, 0.45, 0.62, poly)
    for sg in (-1.0, 1.0):
        K.blob('letter', *W(F, sg * (a - 0.55), 0.62), top - 0.55, 0.22, 0.9)
    zb = top + 0.6
    rel('tile', F, 0.45, 0.62, quad(-PW / 2 + 0.45, PW / 2 - 0.45, zb, zb + 0.85))
    rel('trim', F, 0.45, 0.74, quad(-PW / 2 + 0.3, PW / 2 - 0.3, zb - 0.18, zb))
    rel('trim', F, 0.45, 0.74, quad(-PW / 2 + 0.3, PW / 2 - 0.3, zb + 0.85, zb + 1.03))
    letters(F, 0.62, -PW / 2 + 0.75, PW / 2 - 0.75, zb + 0.12, 0.62, 15)
    rel('trim', F, -1.1, 0.75, quad(-PW / 2 - 0.15, PW / 2 + 0.15, PH - 0.05, PH + 0.3))
    for sg in (-1.0, 1.0):
        shaft(f'iwanShaft{F[0]:.0f}{F[1]:.0f}{sg:+.0f}', *W(F, sg * PW / 2, 0.55), -0.4, PH + 0.9, 0.26)
    return bays


BRICK = cavity(ashlar('biBrick', '#c9a476', '#dccaa6', '#bf9a6c', 0.9, 0.32, S), 0.012, 0.5)
BRICK2 = cavity(ashlar('biBrickIn', '#b99468', '#d0bd98', '#ae8a5f', 0.9, 0.32, S), 0.012, 0.45)
TRIM = cavity(material('biTrim', '#dcc59c', 0.85, vary='#d2b98f', vary_scale=1.0 / (1.5 * S)), 0.01, 0.5)
STONE = cavity(ashlar('biStone', '#bdb6a6', '#a59e8e', '#b4ad9d', 1.2, 0.6, S), 0.01, 0.5)
TILE = material('biTile', '#2f8d9e', 0.35, vary='#28779a', vary_scale=1.0 / (0.7 * S), coat=0.3)
TILE2 = material('biTileDeep', '#285f8f', 0.35, vary='#2f7aa0', vary_scale=1.0 / (0.7 * S), coat=0.3)
LETTER = material('biLetter', '#f0ead9', 0.45)
DOOR = material('biDoor', '#5b3e27', 0.7, vary='#4a321f', vary_scale=1.0 / (0.4 * S))
DARK = material('biDark', '#2e2924', 0.95)
IRON = material('biIron', '#3d3a36', 0.5, metallic=0.4)
ROOF = material('biRoof', '#cbb68f', 0.92, vary='#c0aa83', vary_scale=1.0 / (4.0 * S), bump=0.25, bump_scale=1.0 / (0.3 * S))
DOME = banded(cavity(material('biDome', '#c79f6c', 0.88, vary='#bb9463', vary_scale=1.0 / (1.0 * S)), 0.01, 0.55), 'Z', 0.314 / (0.36 * S), 0.35)
PAVE = cavity(ashlar('biPave', '#cdb994', '#b6a27e', '#c4b08a', 1.0, 1.0, S), 0.01, 0.6)

BAYS = {}
BAYS['N'] = court_side(CN, (IX1 - IX0) / 2, True, 5.0, 0.0)
BAYS['S'] = court_side(CS, (IX1 - IX0) / 2, True, 3.2, 1.75, mid_from=-4.6)
BAYS['W'] = court_side(CW, (IY1 - IY0) / 2, False, 5.0, 0.5)
BAYS['E'] = court_side(CE, (IY1 - IY0) / 2, False, 5.0, 0.0)

# the entrance: the pishtaq's vault, its face with its niches, the gate in the wall at the back of the iwan
holed('brick', FS, -3.9, PRJ - 1.6, quad(-PWE / 2, PWE / 2, -0.4, 11.4), [arch(IWE, IHE, 0.0, 0.2)])
holed('brick', FS, PRJ - 1.6, PRJ - 0.6, quad(-PWE / 2, PWE / 2, -0.4, PHE), [arch(IWE, IHE, 0.0, 0.2)])
vault(FS, -3.9, PRJ - 1.5, IWE / 2 + 0.8, 11.4)
holed('brick', FS, PRJ - 0.6, PRJ, quad(-PWE / 2, PWE / 2, -0.4, PHE),
      [arch(IWE, IHE, 0.0, 0.2)] + [arch(1.25, h, sg * 5.8, z) for sg in (-1.0, 1.0) for z, h in ((1.4, 4.2), (6.4, 4.0))])
holed('brick2', FS, -3.9, -3.5, arch(IWE + 0.3, IHE + 0.15, 0.0, 0.1), [arch(2.6, 4.4, 0.0, 0.24), arch(2.0, 2.3, 0.0, 5.3)])
door(FS, -3.9, 0.0, 0.24, 2.6, 4.4)
window(FS, -3.9, 0.0, 5.3, 2.0, 2.3, 'pointed', 5)
for d0, d1 in ((-0.55, -0.15), (-2.55, -2.15)):                                # transverse ribs across the vault
    rel('brick2', FS, d0, d1, band(IWE + 0.1, IHE + 0.05, IWE - 0.5, IHE - 0.3, 0.0, 0.2))
rel('trim', FS, 1.2, PRJ + 0.08, band(IWE + 0.1, IHE + 0.05, IWE - 0.45, IHE - 0.28, 0.0, 0.2))      # the inner order at the mouth
for sg, fx in ((1.0, (CXm + IWE / 2, Y0 - 0.85, -1.0, 0.0)), (-1.0, (CXm - IWE / 2, Y0 - 0.85, 1.0, 0.0))):
    for u in (-1.6, 1.6):                                                    # blind panels in the iwan's side walls
        for z, h in ((1.2, 3.4), (5.0, 1.6)):
            frame(fx, 0.0, u, z, 1.5, h, t=0.22, out=0.12)
            rel('brick2', fx, -0.08, 0.03, quad(u - 0.75, u + 0.75, z, z + 0.12))
aE, topE = IWE / 2 + 0.9, 0.2 + IHE + 1.2
rel('tile', FS, PRJ - 0.1, PRJ + 0.17, band(IWE + 1.0, IHE + 0.6, IWE + 0.06, IHE + 0.03, 0.0, 0.2))     # the tile frame round the arch
rel('letter', FS, PRJ - 0.1, PRJ + 0.2, band(IWE + 0.22, IHE + 0.13, IWE + 0.06, IHE + 0.03, 0.0, 0.2))
rel('tile2', FS, PRJ - 0.1, PRJ + 0.15, [(aE + 0.45, 0.2), (aE + 0.45, topE + 0.45), (-aE - 0.45, topE + 0.45), (-aE - 0.45, 0.2), (-aE, 0.2),
                                         (-aE, topE), (aE, topE), (aE, 0.2)])
for poly in spandrels(IWE + 0.9, IHE + 0.55, aE + 0.05, topE + 0.05, 0.2):
    rel('tile', FS, PRJ - 0.1, PRJ + 0.08, poly)
for sg in (-1.0, 1.0):
    K.blob('letter', *W(FS, sg * (aE - 0.75), PRJ + 0.08), topE - 0.8, 0.32, 0.9)
    for z, h in ((1.4, 4.2), (6.4, 4.0)):
        frame(FS, PRJ, sg * 5.8, z, 1.25, h, t=0.25, out=0.12)
zbE = topE + 0.75                                                            # the band of tile over the gate, its white letters
rel('tile', FS, PRJ - 0.1, PRJ + 0.1, quad(-PWE / 2 + 0.45, PWE / 2 - 0.45, zbE, zbE + 1.1))
rel('trim', FS, PRJ - 0.1, PRJ + 0.22, quad(-PWE / 2 + 0.3, PWE / 2 - 0.3, zbE - 0.2, zbE))
rel('trim', FS, PRJ - 0.1, PRJ + 0.22, quad(-PWE / 2 + 0.3, PWE / 2 - 0.3, zbE + 1.1, zbE + 1.3))
letters(FS, PRJ + 0.1, -PWE / 2 + 0.8, PWE / 2 - 0.8, zbE + 0.14, 0.82, 27)
rel('trim', FS, PRJ - 1.7, PRJ + 0.22, quad(-PWE / 2 - 0.2, PWE / 2 + 0.2, PHE - 0.05, PHE + 0.32))
for sg in (-1.0, 1.0):
    shaft(f'guldasta{sg:+.0f}', *W(FS, sg * PWE / 2, PRJ), -0.4, PHE + 1.8, 0.45)
    rel('stone', FS, PRJ - 0.3, PRJ + 0.25, quad(min(sg * 3.3, sg * (PWE / 2 + 0.25)), max(sg * 3.3, sg * (PWE / 2 + 0.25)), -0.4, 0.95))
rel('stone', FS, 1.6, PRJ + 0.5, quad(-IWE / 2 - 0.05, IWE / 2 + 0.05, -0.4, 0.27))                  # the threshold

# the front: deep niches with windows at their backs; the west side: slit windows; plinths, string courses, dentils, parapets
NICHES = (9.5, 13.0, 16.5, 20.0)
for sg in (-1.0, 1.0):
    ua, ub = sorted((sg * PWE / 2, sg * HX))
    holed('brick', FS, -1.4, 0.0, quad(ua, ub, -0.4, WH), [arch(2.6, 5.0, sg * c, 1.0) for c in NICHES])
    holed('brick2', FS, -1.75, -1.4, quad(ua, ub, -0.4, WH), [arch(0.8, 1.2, sg * c, 2.9, 'round') for c in NICHES])
    for c in NICHES:
        frame(FS, 0.0, sg * c, 1.0, 2.6, 5.0, t=0.32)
        window(FS, -1.75, sg * c, 2.9, 0.8, 1.2)
        rel('tile2', FS, -0.08, 0.05, quad(sg * c - 0.55, sg * c + 0.55, 6.5, 6.75))
SLITS = (4.0, 8.0, 12.0)
holed('brick', FW, -0.5, 0.0, quad(-15.5, 15.5, -0.4, WH), [arch(0.55, 1.6, sg * c, 4.4, 'round') for sg in (-1.0, 1.0) for c in SLITS])
for sg in (-1.0, 1.0):
    for c in SLITS:
        window(FW, -0.5, sg * c, 4.4, 0.55, 1.6, 'round', 1)
        frame(FW, 0.0, sg * c, 4.4, 0.55, 1.6, 'round', t=0.22)
K.box('stone', X0 - 0.25, Y0 - 0.28, CXm - PWE / 2, Y0 + 0.3, -0.4, 0.95)
K.box('stone', CXm + PWE / 2, Y0 - 0.28, X1 + 0.25, Y0 + 0.3, -0.4, 0.95)
K.box('stone', X0 - 0.28, Y0 + 0.3, X0 + 0.3, Y1 + 0.25, -0.4, 0.93)
K.box('stone', X0 + 0.3, Y1 - 0.3, X1 - 0.3, Y1 + 0.28, -0.4, 0.95)
K.box('stone', X1 - 0.3, Y0 + 0.3, X1 + 0.28, Y1 - 0.3, -0.4, 0.93)
for F, spans in ((FS, ((-HX + 3.2, -PWE / 2), (PWE / 2, HX - 3.2))), (FW, ((-17.8, -3.0), (3.0, 17.8)))):
    for ua, ub in spans:
        lbox('trim', F, ua, ub, -0.1, 0.16, 6.95, 7.2)
        u = ua + 0.3
        while u < ub - 0.2:
            lbox('trim', F, u - 0.15, u + 0.15, -0.1, 0.25, 7.35, 7.6)
            u += 0.6
for F, ua, ub in ((FS, -HX, -PWE / 2), (FS, PWE / 2, HX), (FW, -21.0, 21.0), ((CXm, Y1, 0.0, 1.0), -HX, HX), ((X1, CY, 1.0, 0.0), -21.0, 21.0)):
    lbox('brick', F, ua, ub, -0.6, 0.06, 7.85, 8.95)
    lbox('trim', F, ua, ub, -0.7, 0.2, 8.93, 9.15)
COURT = [(IX0, IY0), (IX1, IY0), (IX1, IY1), (IX0, IY1)]
K.band('brick', offset_outline(COURT, -0.06), 7.85, 8.6, 0.51)
K.band('trim', offset_outline(COURT, -0.12), 8.58, 8.75, 0.63)
for x0, y0, x1, y1 in ((X0 + 0.3, Y0 + 0.3, CXm - PWE / 2, IY0 - 0.2), (CXm + PWE / 2, Y0 + 0.3, X1 - 0.3, IY0 - 0.2), (CXm - PWE / 2, Y0 + 3.9, CXm + PWE / 2, IY0 - 0.2),
                       (X0 + 0.3, IY1 + 0.2, X1 - 0.3, Y1 - 0.3), (X0 + 0.3, IY0 - 0.2, IX0 - 0.2, IY1 + 0.2), (IX1 + 0.2, IY0 - 0.2, X1 - 0.3, IY1 + 0.2)):
    K.box('roof', x0, y0, x1, y1, 7.85, 8.1)


def dome(name, x, y, r, rise, drum, courses=7):
    """A brick dome over a cell on its square drum, laid in courses, each standing a lip out from the one above."""
    K.box('brick', x - drum / 2, y - drum / 2, x + drum / 2, y + drum / 2, 7.95, 8.42)
    K.box('trim', x - drum / 2 - 0.12, y - drum / 2 - 0.12, x + drum / 2 + 0.12, y + drum / 2 + 0.12, 8.3, 8.5)
    prof = []
    for k in range(courses):
        a0, a1 = 0.465 * math.pi * k / courses, 0.465 * math.pi * (k + 1) / courses
        prof += [(r * math.cos(a0) + 0.07, rise * math.sin(a0)), (r * math.cos(a1), rise * math.sin(a1))]
    prof.append((0.0, rise * 1.01))
    lathe(name, DOME, [(a * S, b * S) for a, b in prof], PL.p(x, y, 8.47), segs=36)


for side, F in (('N', CN), ('S', CS), ('W', CW), ('E', CE)):
    for b in BAYS[side]:
        x, y = W(F, b, -5.6)
        if side == 'S' and abs(x - CXm) < PWE / 2 + 1.6:
            continue
        dome(f'dome{side}{b:+.0f}', x, y, 1.35, 1.0, 3.0)
for x, y in ((X0 + 4.4, Y0 + 4.4), (X1 - 4.4, Y0 + 4.4), (X0 + 4.4, Y1 - 4.4), (X1 - 4.4, Y1 - 4.4)):
    dome(f'domeCorner{x:+.0f}{y:+.0f}', x, y, 2.0, 1.45, 4.4, courses=9)


def tower(name, x, y, r, h):
    """A round tower of brick: its battered base, a moulded ring, a band of blind arches, its parapet and coping."""
    lathe(name, BRICK, [((r + 0.25) * S, -0.4 * S), ((r + 0.25) * S, 1.0 * S), ((r + 0.05) * S, 1.15 * S), (r * S, (h - 2.6) * S),
                        ((r + 0.22) * S, (h - 2.55) * S), ((r + 0.22) * S, (h - 2.2) * S), ((r - 0.05) * S, (h - 2.15) * S),
                        ((r - 0.1) * S, h * S), (0.0, h * S)], PL.p(x, y, 0.0), segs=48)
    annulus(name + 'Parapet', BRICK, (r + 0.02) * S, (r - 0.45) * S, G + (h - 0.05) * S, G + (h + 0.85) * S, segs=48, center=PL.xy(x, y))
    annulus(name + 'Coping', TRIM, (r + 0.18) * S, (r - 0.58) * S, G + (h + 0.83) * S, G + (h + 1.05) * S, segs=48, center=PL.xy(x, y))
    n = int(2 * math.pi * r / 1.45)
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        c, s_ = math.cos(a), math.sin(a)
        F = (x + (r - 0.08) * c, y + (r - 0.08) * s_, c, s_)
        frame(F, 0.0, 0.0, h - 1.95, 0.8, 1.45, t=0.2, out=0.12)


for k, (x, y) in enumerate(((X0, Y0), (X1, Y0), (X0, Y1), (X1, Y1))):
    tower(f'cornerTower{k}', x, y, 3.3, 10.0)
for k, (x, y) in enumerate(((X0, CY), (CXm, Y1), (X1, CY))):
    tower(f'sideTower{k}', x, y, 2.7, 9.4)

# the court: paved, the platform in its middle with steps and a pool
K.box('pave', IX0, IY0, IX1, IY1, -0.3, 0.12)
for x0, y0, x1, y1 in ((-3.4, -3.4, 3.4, -2.2), (-3.4, 2.2, 3.4, 3.4), (-3.4, -2.2, -2.2, 2.2), (2.2, -2.2, 3.4, 2.2)):
    K.box('stone', CXm + x0, CY + y0, CXm + x1, CY + y1, -0.3, 0.8)
K.band('stone', [(CXm - 3.4, CY - 3.4), (CXm + 3.4, CY - 3.4), (CXm + 3.4, CY + 3.4), (CXm - 3.4, CY + 3.4)], 0.72, 0.88, 0.14)
K.box('stone', CXm - 2.25, CY - 2.25, CXm + 2.25, CY + 2.25, -0.3, 0.33)
K.box('water', CXm - 2.25, CY - 2.25, CXm + 2.25, CY + 2.25, 0.32, 0.64)
for nx, ny in ((0.0, -1.0), (0.0, 1.0), (-1.0, 0.0), (1.0, 0.0)):
    F = (CXm + 3.4 * nx, CY + 3.4 * ny, nx, ny)
    lbox('stone', F, -1.0, 1.0, -0.05, 0.55, -0.3, 0.27)
    lbox('stone', F, -1.0, 1.0, -0.05, 0.28, -0.3, 0.54)


# ------------------------------------------------------------------ trees: poplars in groves, willows by the water
TRUNK = material('biTrunk', '#5e4b38', 0.9)
POPLAR = [material(f'biPoplar{k}', c, 0.85, vary=v, vary_scale=1.0 / (1.5 * S), bump=0.4, bump_scale=1.0 / (0.35 * S))
          for k, (c, v) in enumerate((('#6a8a3a', '#5f7f34'), ('#78964a', '#6c8a42'), ('#5d7c36', '#53702f')))]
WILLOW = [material(f'biWillow{k}', c, 0.85, vary=v, vary_scale=1.0 / (1.5 * S), bump=0.4, bump_scale=1.0 / (0.35 * S))
          for k, (c, v) in enumerate((('#93a65e', '#869a54'), ('#86995a', '#7a8d4f')))]
POP, WIL = [[], [], []], [[], []]


def free(x, y, m):
    return (math.hypot(x, y) * S < 1.36 - m * S and not in_serai(x, y, m) and pool_q(x, y) > 1.3 and not near_herakles(x, y, m)
            and SCREE.clear(x * S, y * S, m * S) and TRK.clear(x * S, y * S, m * S))


def poplar(x, y, h, tone, rr):
    """A Lombardy poplar: a tall narrow crown of lumps, its trunk showing below."""
    z = gz(x, y)
    R = h * rr.uniform(0.12, 0.145)
    z0 = z + 0.3 * h
    for k in range(6):
        t = (k + 0.5) / 6
        r = R * (1.0 - 0.6 * t ** 1.7) * rr.uniform(0.92, 1.08)
        POP[tone].append((PL.p(x + rr.uniform(-0.12, 0.12) * R, y + rr.uniform(-0.12, 0.12) * R, z0 + (z + h - z0) * t - 0.2 * R), r * S, 1.5))
    for k in range(5):
        t = rr.uniform(0.15, 0.8)
        a = rr.uniform(0.0, 2.0 * math.pi)
        r = R * (1.0 - 0.6 * t ** 1.7) * 0.6
        POP[tone].append((PL.p(x + 0.62 * R * math.cos(a), y + 0.62 * R * math.sin(a), z0 + (z + h - z0) * t), r * S, 1.3))
    K.box('trunk', x - 0.16, y - 0.16, x + 0.16, y + 0.16, z - 0.3, z0 + 1.0)


def willow(x, y, h, tone, rr):
    """A willow: a broad round crown with its branches hanging round it nearly to the ground."""
    z = gz(x, y)
    R = h * 0.4
    zc = z + h * 0.6
    WIL[tone].append((PL.p(x, y, zc), R * S, 0.75))
    for k in range(8):
        a = 2 * math.pi * k / 8 + rr.uniform(-0.3, 0.3)
        o = R * rr.uniform(0.55, 0.75)
        WIL[tone].append((PL.p(x + o * math.cos(a), y + o * math.sin(a), zc - R * rr.uniform(0.3, 0.5)), R * rr.uniform(0.4, 0.52) * S, 1.35))
    for k in range(3):
        a = rr.uniform(0.0, 2.0 * math.pi)
        WIL[tone].append((PL.p(x + 0.3 * R * math.cos(a), y + 0.3 * R * math.sin(a), zc + 0.35 * R), R * 0.55 * S, 0.8))
    K.box('trunk', x - 0.25, y - 0.25, x + 0.25, y + 0.25, z - 0.3, zc - 0.2 * R)


_rr = random.Random(902)
for xs, y_top in (((0.97, 1.06, 1.15, 1.24), -0.42), ((-1.08, -1.17, -1.26), -0.5)):
    for i, xt in enumerate(xs):
        yt = y_top - 0.035 * (i % 2)
        while True:
            x, y = (xt + _rr.uniform(-0.015, 0.015)) / S, (yt + _rr.uniform(-0.015, 0.015)) / S
            if math.hypot(xt, yt) > 1.36:
                break
            if free(x, y, 2.0):
                poplar(x, y, _rr.uniform(12.5, 16.0), int(_rr.random() * 3), _rr)
            yt -= 0.075
for xt, yt, h in ((-0.4, 0.13, 9.0), (-1.1, 0.12, 10.0), (-1.18, -0.02, 9.0), (-0.62, -1.05, 9.5), (-0.86, -0.86, 9.0)):
    if free(xt / S, yt / S, 1.0):
        willow(xt / S, yt / S, h, int(_rr.random() * 2), _rr)
for k in range(3):
    if POP[k]:
        blob_cloud(f'biPoplars{k}', POPLAR[k], POP[k], subdivisions=2)
for k in range(2):
    if WIL[k]:
        blob_cloud(f'biWillows{k}', WILLOW[k], WIL[k], subdivisions=2)
grass_drifts(land, None, size=0.03, density=1.1, cap=420, seed=64, colours=('#a7a064', '#9a945a', '#b3ab70'),
             avoid=lambda x, y, r: in_serai(x / S, y / S, r / S + 1.0) or pool_q(x / S, y / S) < 1.4 or near_herakles(x / S, y / S))


# ------------------------------------------------------------------ camels, sculpted, drawn half as large again as life like the people
CAMEL = material('biCamel', '#c19a66', 0.85, vary='#b08a58', vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.15 * S))
CAMEL_PARTS = [('ell', (0.0, 0.0, 1.55), 0.42, (2.0, 0.95, 1.0)), ('ell', (-0.1, 0.0, 1.98), 0.3, (1.35, 0.95, 1.0)), ('ball', (0.62, 0.0, 1.5), 0.33),
               ('ell', (-0.62, 0.0, 1.55), 0.32, (1.0, 1.0, 1.05)), ('cap', (0.78, 0.0, 1.62), (1.18, 0.0, 1.42), 0.15),
               ('cap', (1.18, 0.0, 1.42), (1.38, 0.0, 2.05), 0.13), ('ell', (1.55, 0.0, 2.1), 0.15, (1.9, 0.85, 0.95)),
               ('cap', (-0.98, 0.0, 1.6), (-1.06, 0.0, 1.1), 0.04)]
for _b in (0.19, -0.19):
    CAMEL_PARTS += [('cap', (0.58, _b, 1.3), (0.6, _b, 0.68), 0.1), ('cap', (0.6, _b, 0.68), (0.62, _b, 0.08), 0.065), ('ell', (0.66, _b, 0.06), 0.09, (1.5, 1.0, 0.6)),
                    ('cap', (-0.62, _b, 1.35), (-0.5, _b, 0.75), 0.13), ('cap', (-0.5, _b, 0.75), (-0.62, _b, 0.08), 0.065), ('ell', (-0.58, _b, 0.06), 0.09, (1.5, 1.0, 0.6))]
CE_ = 1.5


def scaled(parts, f):
    out = []
    for el in parts:
        if el[0] == 'cap':
            out.append(('cap', tuple(c * f for c in el[1]), tuple(c * f for c in el[2]), el[3] * f))
        elif el[0] == 'ell':
            out.append(('ell', tuple(c * f for c in el[1]), el[2] * f, el[3]))
        else:
            out.append(('ball', tuple(c * f for c in el[1]), el[2] * f))
    return out


def camel(name, x, y, a, load):
    z = gz(x, y) - 0.05
    meta(name, CAMEL, scaled(CAMEL_PARTS, CE_), Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(a, 4, 'Z'), res=0.035)
    if load:
        c, s_ = math.cos(a), math.sin(a)
        K.turned_box('rug', x - 0.1 * CE_ * c, y - 0.1 * CE_ * s_, 1.0 * CE_, 1.05 * CE_, z + 2.05 * CE_, z + 2.2 * CE_, a)
        for b in (-1.0, 1.0):
            bx, by = x - 0.15 * CE_ * c - b * 0.5 * CE_ * s_, y - 0.15 * CE_ * s_ + b * 0.5 * CE_ * c
            K.turned_box('bundle', bx, by, 0.75 * CE_, 0.3 * CE_, z + 1.35 * CE_, z + 1.95 * CE_, a)


for k, (x, y, a, load) in enumerate(((-5.5, -56.2, 0.03, True), (-10.6, -56.4, 0.0, True), (-15.7, -56.5, -0.05, True), (CXm + 5.5, CY + 5.2, -0.7, False))):
    camel(f'camel{"ABCD"[k]}', x, y, a, load)

# people at the gate, on the track, in the court, by the pool, at Herakles and at the cliff's foot
spots = [(CXm - 2.4, Y0 - PRJ - 1.2), (CXm + 2.8, Y0 - PRJ - 0.9), (CXm + 0.6, Y0 - PRJ - 3.0), (-1.6, -55.6), (-24.0, -55.0), (-20.6, -55.6),
         (CXm - 4.0, CY + 4.5), (CXm + 6.5, CY - 2.0), (CXm + 1.2, CY + 7.5), (CXm - 8.0, CY - 5.0), (CXm + 11.0, CY + 9.0)]
spots = [(x, y, gz(x, y)) for x, y in spots[:6]] + [(x, y, 0.12) for x, y in spots[6:]]
for xt, yt in ((-0.47, -0.06), (-0.66, -0.04), (-0.27, 0.02), (0.6, 0.27), (0.78, 0.3)):
    spots.append((xt / S, yt / S, gz(xt / S, yt / S)))
for u, d in ((-2.4, 2.2), (1.6, 2.6)):
    x, y = hp_(u, d)
    spots.append((x, y, gz(x, y)))
K.people(spots, PL.people_scale(1.5), seed=6547)

K.build({'brick': BRICK, 'brick2': BRICK2, 'trim': TRIM, 'stone': STONE, 'tile': TILE, 'tile2': TILE2, 'letter': LETTER, 'door': DOOR,
         'dark': DARK, 'iron': IRON, 'roof': ROOF, 'pave': PAVE, 'kerb': STONE, 'water': WATER, 'carved': CARVED, 'toolmark': TOOLMARK, 'trunk': TRUNK,
         'rug': material('biRug', '#3f6d8c', 0.85), 'bundle': material('biBundle', '#c8963e', 0.85)})

R_TURN = Matrix.Rotation(math.radians(-24.0), 4, 'Z')   # the cliff nearly square to the camera, the caravanserai's west side just showing
for ob in set(bpy.data.objects) - BEFORE:
    if ob.parent is None:
        ob.matrix_world = R_TURN @ ob.matrix_world

render('bisotun')
