# The Pantheon in the high-quality look (hq.py, parts.py, scenery.py), alone on the Piazza della Rotonda,
# drawn to its real proportions (laid out in metres). The rotunda of Roman brick, thin courses in thick
# joints with patches of old stucco, its joints pressed in; the marble foot and the three cornices
# projecting in their mouldings; in the lowest zone blind arches, their fields set back inside rings of
# brick voussoirs, and in the two zones above the relieving arches over their brick lintels. The seven
# step-rings round the dome's foot, each with its lip; the dome's lead skin in sheets between standing
# seams; the oculus in its bronze ring. The intermediate block with the cornices carried across it and
# its own pediment, the tympanum framed. The portico: the steps, the podium, sixteen granite columns
# (the front eight grey, the eight behind pink) with unfluted shafts swelling a little, Attic bases on
# their plinths and Corinthian capitals (two rows of curling acanthus leaves, the stalks rising to the
# volutes, the abacus with its hollowed sides and flowers); the architrave in three fasciae, the frieze
# with M·AGRIPPA·L·F·COS·TERTIVM·FECIT standing out in bronze, the cornice on its dentils; the pediment
# with its framed tympanum, the roof in rows of tiles. The great bronze doors set back in their marble
# frame between pilasters, their panels and studs, the bronze grille over them, the niches either side.
# The piazza in sampietrini, each stone standing up from its joints, out over the base's edge; people.
# Run: blender -b --factory-startup -P pantheon.py -- pantheon-1024.png 1024 pantheon.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise
import numpy as np

setup(base=False)
rng = random.Random(125)


class HPlan(Plan):
    """A Plan in metres; set() puts a frame (origin in tile metres, turn, floor) in place."""

    def __init__(self, scale):
        super().__init__(scale)
        self.set()

    def set(self, cx=0.0, cy=0.0, a=0.0, z=0.0):
        self.cx, self.cy, self.c, self.s, self.zoff = cx, cy, math.cos(a), math.sin(a), z

    def xy(self, x, y):
        return ((self.cx + x * self.c - y * self.s) * self.S, (self.cy + x * self.s + y * self.c) * self.S)

    def p(self, x, y, z=0.0):
        X, Y = self.xy(x, y)
        return Vector((X, Y, G + (z + self.zoff) * self.S))

    def opening(self, lst, x, y, z, w, h, nx, ny, shape='rect'):
        q = self.p(x, y, z)
        lst.append((q.x, q.y, q.z, w * self.S, h * self.S, (nx * self.c - ny * self.s, nx * self.s + ny * self.c), shape))


PL = HPlan(0.031)
S = PL.S
K = Kit(PL)
RO, YR = 28.0, 12.75                                       # the rotunda's outer radius and its centre (the portico faces -y)
YB0, YB1 = YR - 34.0, YR - 20.0                            # the intermediate block's front and back
YF = YR - 50.3                                             # the portico's front (the front columns' faces)
Z0 = 1.3                                                   # the portico's floor


def nz(x, y, f=1.0, s=0.29):
    return mnoise.noise(Vector((x * f, y * f, s)))


def under(fx, fy, m=0.0):
    """Inside the temple's footprint (frame metres)."""
    return (math.hypot(fx, fy - YR) < RO + 0.9 + m or (abs(fx) < 18.6 + m and YB0 - 0.5 - m < fy < YB1 + 1.0) or
            (abs(fx) < 18.2 + m and YF - 3.6 - m < fy < YB0 + 0.5))


class Piazza:
    """The joints between the sampietrini (the stones themselves stand on it)."""
    order = 5

    def __init__(self, land):
        self.i = land.mat(material('ptJoint', '#6c6760', 0.95, vary='#625d57', vary_scale=30.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        return self.i

    def clear(self, x, y, r):
        return False

    def dress(self):
        pass


land = Land(base=lambda x, y: 0.0, grass=('#6c6760', '#625d57'), earth='#6c6760', cut='#6c6760')
land.add(Piazza(land))
land.build()
PL.set()


# ------------------------------------------------------------------ materials
def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])


def vnoise(X, Y, sc, seed):
    xs, ys = X / sc + seed * 17.13, Y / sc + seed * 31.71
    xi, yi = np.floor(xs), np.floor(ys)
    u, v = xs - xi, ys - yi
    u, v = u * u * (3.0 - 2.0 * u), v * v * (3.0 - 2.0 * v)
    h = lambda a, b: (np.sin(a * 127.1 + b * 311.7) * 43758.5453) % 1.0
    return (h(xi, yi) * (1 - u) + h(xi + 1, yi) * u) * (1 - v) + (h(xi, yi + 1) * (1 - u) + h(xi + 1, yi + 1) * u) * v


def roman(n=512, courses=20):
    """Roman brickwork: long thin bricks of mixed lengths in thick pale joints, each its own shade, with
    patches of old stucco over them. Returns the colours and the height (joints and bare brick pressed in
    under the stucco)."""
    U, V = np.meshgrid((np.arange(n) + 0.5) / n, (np.arange(n) + 0.5) / n)
    c = np.floor(V * courses)
    fv = V * courses - c
    shift = (np.sin(c * 91.7) * 43758.5) % 1.0
    t = U * 7.0 + shift
    k = np.floor(t)
    fu = t - k
    h = (np.sin(k * 12.9898 + c * 78.233) * 43758.5453) % 1.0
    img = np.empty((n, n, 3))
    img[:] = rgb('#a86c48')
    img *= (0.84 + 0.26 * h)[..., None]
    joint = (fv < 0.3) | (fu < 0.03) | (fu > 0.97)
    img[joint] = rgb('#c9b9a0')
    st = vnoise(U * n, V * n, 70.0, 3) * 0.6 + vnoise(U * n, V * n, 23.0, 5) * 0.4
    stucco = st > 0.7
    img[stucco] = rgb('#cbbfa9') * (0.94 + 0.08 * vnoise(U * n, V * n, 6.0, 7)[stucco])[..., None]
    height = np.where(joint, 0.0, 0.7 + 0.15 * h)
    height[stucco] = 1.0
    return img, np.repeat(height[..., None], 3, axis=2)


def image(name, img):
    hgt, wid, _ = img.shape
    im = bpy.data.images.new(name, wid, hgt, alpha=False)
    px = np.ones((hgt, wid, 4), np.float32)
    px[..., :3] = np.clip(img, 0.0, 1.0)
    im.pixels.foreach_set(px.ravel())
    im.pack()
    return im


def brickwork(name, sx, sz, img_h):
    """A picture wrapped round the walls (sx metres across, sz high), its joints pressed in by a bump."""
    col, hgt = img_h
    mat = material(name, '#ffffff', 0.85)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    obj = n.new('ShaderNodeTexCoord').outputs['Object']
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (sx * S), 1.0 / (sx * S), 1.0 / (sz * S))
    l.new(obj, mp.inputs['Vector'])
    texs = []
    for img, nm in ((col, name + 'Col'), (hgt, name + 'Hgt')):
        tx = n.new('ShaderNodeTexImage')
        tx.image, tx.projection, tx.projection_blend, tx.extension = image(nm, img), 'BOX', 0.25, 'REPEAT'
        if nm.endswith('Hgt'):
            tx.image.colorspace_settings.name = 'Non-Color'
        l.new(mp.outputs['Vector'], tx.inputs['Vector'])
        texs.append(tx)
    bsdf = n['Principled BSDF']
    l.new(texs[0].outputs['Color'], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.8
    bump.inputs['Distance'].default_value = 0.0003
    l.new(texs[1].outputs['Color'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


BRICK = roman()
MATS = {'brick': brickwork('ptBrick', 6.0, 4.2, BRICK),
        'brickDeep': cavity(material('ptBrickDeep', '#9a6748', 0.88, vary='#8c5d40', vary_scale=30.0, bump=0.35, bump_scale=300.0), 0.02, 0.6),
        'voussoir': cavity(material('ptVoussoir', '#a8714d', 0.85, vary='#9b6646', vary_scale=40.0, bump=0.25, bump_scale=400.0), 0.015, 0.55),
        'marble': cavity(material('ptMarble', '#ece6d7', 0.5, vary='#e0d8c5', vary_scale=18.0, bump=0.1, bump_scale=300.0), 0.02, 0.5),
        'marbleShade': cavity(material('ptMarbleShade', '#d3c9b4', 0.55, vary='#c6bba4', vary_scale=18.0, bump=0.1, bump_scale=300.0), 0.02, 0.5),
        'grey': material('ptGreyGranite', '#8b8985', 0.42, vary='#7a7874', vary_scale=60.0, bump=0.14, bump_scale=500.0),
        'pink': material('ptPinkGranite', '#b9897b', 0.42, vary='#a8796b', vary_scale=60.0, bump=0.14, bump_scale=500.0),
        'lead': cavity(material('ptLead', '#9ea3a6', 0.5, vary='#93989b', vary_scale=14.0, bump=0.08, bump_scale=200.0, metallic=0.25), 0.02, 0.6),
        'steps': cavity(material('ptDomeSteps', '#c3bfb6', 0.65, vary='#b7b3aa', vary_scale=14.0, bump=0.15, bump_scale=300.0), 0.02, 0.55),
        'tile': cavity(material('ptRoofTile', '#a7a9a8', 0.45, vary='#9a9c9b', vary_scale=12.0, metallic=0.25), 0.02, 0.6),
        'bronze': material('ptBronze', '#6e5130', 0.35, vary='#5b4226', vary_scale=30.0, metallic=0.9),
        'shade': material('ptShade', '#2b2622', 0.9)}


# ------------------------------------------------------------------ the piazza: sampietrini, each stone standing up from its joints
def stone(bm, x, y, a, t, z0, z1, rot):
    c, s_ = math.cos(rot), math.sin(rot)
    ring = lambda h, z: [bm.verts.new((x + c * u - s_ * v, y + s_ * u + c * v, z)) for u, v in ((-h, -h), (h, -h), (h, h), (-h, h))]
    lo, hi = ring(a / 2, z0), ring(t / 2, z1)
    for k in range(4):
        bm.faces.new((lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k]))
    bm.faces.new(hi)


sr = random.Random(11)
bm = bmesh.new()
P_S = 0.019
for j in range(int(3.0 / P_S) + 1):
    y = -1.5 + j * P_S
    for i in range(int(3.0 / P_S) + 1):
        x = -1.5 + i * P_S + (j % 2) * P_S / 2
        if math.hypot(x, y) > PLINTH_R - 0.02 or under(x / S, y / S):
            continue
        a = P_S * sr.uniform(0.74, 0.84)
        stone(bm, x + sr.uniform(-0.0012, 0.0012), y + sr.uniform(-0.0012, 0.0012), a, a * 0.7, G - 0.0005, G + sr.uniform(0.0016, 0.0026), sr.uniform(-0.08, 0.08))
finish('sampietrini', bm, material('ptSett', '#8e8981', 0.85, vary='#7b766e', vary_scale=90.0, bump=0.2, bump_scale=600.0), smooth_sides=False)


# ------------------------------------------------------------------ the rotunda: its foot, the three cornices, the blind and relieving arches
cylinder('rotunda', MATS['brick'], RO * S, 30.6 * S, PL.p(0.0, YR, -0.3), segs=180)
lathe('rotundaFoot', MATS['marbleShade'], [(RO * S - 0.01, 0.0), ((RO + 0.35) * S, 0.0), ((RO + 0.35) * S, 0.7 * S), ((RO + 0.15) * S, 0.95 * S), (RO * S - 0.01, 0.95 * S)],
      PL.p(0.0, YR, -0.3), segs=180)
CORNICES = ((9.5, 0.9, 0.5), (20.0, 1.2, 0.7), (29.2, 1.5, 1.0))   # bottom, height, projection


def cornice_profile(r, h, out):
    """A cornice in section: a fillet, a cyma, the corona and its crowning moulding."""
    return [(r - 0.2, 0.0), (r + 0.12 * out, 0.0), (r + 0.12 * out, 0.15 * h), (r + 0.35 * out, 0.3 * h), (r + 0.55 * out, 0.42 * h), (r + 0.55 * out, 0.5 * h),
            (r + 0.92 * out, 0.56 * h), (r + 0.92 * out, 0.82 * h), (r + out, 0.86 * h), (r + out, h), (r - 0.2, h)]


for z, h, out in CORNICES:
    lathe(f'rotundaCornice{z}', MATS['marble'], [(r * S, hh * S) for r, hh in cornice_profile(RO, h, out)], PL.p(0.0, YR, z), segs=180)


def on_rotunda(role, a, d0, d1, pts):
    """A relief on the rotunda's face at angle a (u along the wall, z up)."""
    K.relief(role, RO * math.cos(a), YR + RO * math.sin(a), math.cos(a), math.sin(a), d0, d1, pts)


def ring_pts(r, zs, a0, a1, n=8):
    return [(r * math.cos(a0 + (a1 - a0) * j / n), zs + r * math.sin(a0 + (a1 - a0) * j / n)) for j in range(n + 1)]


def arch(a, zs, ri, ro, n, z_foot=None, lintel=False):
    """A brick arch on the wall: its voussoirs, each its own block with a joint between, standing proud;
    the field inside set back (down to z_foot for a blind arch), or a lintel under a relieving arch."""
    for k in range(n):
        t0, t1 = math.pi * (k + 0.06) / n, math.pi * (k + 0.94) / n
        on_rotunda('voussoir', a, -0.35, 0.22, ring_pts(ro, zs, t0, t1, 3) + list(reversed(ring_pts(ri, zs, t0, t1, 3))))
    field = ring_pts(ri - 0.02, zs, 0.0, math.pi, 12)
    if z_foot is not None:
        field = [(ri - 0.02, z_foot)] + field + [(-ri + 0.02, z_foot)]
    on_rotunda('brickDeep', a, -0.35, 0.04, field)
    if lintel:
        on_rotunda('voussoir', a, -0.35, 0.16, [(-ro - 0.2, zs - 0.45), (ro + 0.2, zs - 0.45), (ro + 0.2, zs - 0.05), (-ro - 0.2, zs - 0.05)])
    if z_foot is not None:
        on_rotunda('marbleShade', a, -0.35, 0.2, [(-ri - 0.25, z_foot - 0.3), (ri + 0.25, z_foot - 0.3), (ri + 0.25, z_foot), (-ri - 0.25, z_foot)])


NA = 24
for k in range(NA):
    for zone, (zs, ri, ro, n, foot, lin) in enumerate(((6.4, 1.9, 2.55, 9, 1.8, False), (15.6, 2.2, 2.85, 11, None, True), (25.4, 1.9, 2.5, 9, None, True))):
        a = math.radians(-90.0 + 360.0 * (k + 0.5 * (zone % 2)) / NA)
        if -138.0 < math.degrees(a) < -42.0:                # where the intermediate block stands
            continue
        arch(a, zs, ri, ro, n, z_foot=foot, lintel=lin)

# ------------------------------------------------------------------ the step-rings, the dome's lead skin and its seams, the oculus
ZS0 = 30.3
for i in range(7):
    r = RO - 0.5 - 1.05 * i
    z = ZS0 + 1.12 * i
    lathe(f'domeStep{i}', MATS['steps'], [((r - 1.6) * S, 0.0), ((r + 0.08) * S, 0.0), ((r + 0.08) * S, 0.18 * S), ((r - 0.06) * S, 0.3 * S),
                                          ((r - 0.06) * S, 1.12 * S), ((r - 1.6) * S, 1.12 * S)], PL.p(0.0, YR, z), segs=180)   # each ring with its lip
ZD = ZS0 + 1.12 * 7 - 0.05
DOME = [(21.6 * math.cos(math.radians(78.0 * j / 24)), 6.2 * math.sin(math.radians(78.0 * j / 24))) for j in range(25)]
lathe('dome', MATS['lead'], [(r * S, h * S) for r, h in DOME] + [(4.4 * S, DOME[-1][1] * S - 0.1 * S)], PL.p(0.0, YR, ZD), segs=192, smooth=True)
ZO = ZD + DOME[-1][1]
bm = bmesh.new()
NS = 64                                                    # the standing seams between the lead sheets
for k in range(NS):
    phi = 2 * math.pi * (k + 0.5) / NS
    rows = []
    for j in range(len(DOME) - 1):
        (r0, h0), (r1, h1) = DOME[j], DOME[j + 1]
        L = math.hypot(r1 - r0, h1 - h0)
        nr, nh = (h1 - h0) / L, -(r1 - r0) / L
        r, h = DOME[j]
        hw = 0.09 / max(r, 1.0)
        pts = []
        for dr, dh, dphi in ((0.0, 0.0, -hw), (0.0, 0.0, hw), (nr * 0.11, nh * 0.11, hw * 0.6), (nr * 0.11, nh * 0.11, -hw * 0.6)):
            rr, hh = r - 0.02 * nr + dr, h - 0.02 * nh + dh
            pts.append(bm.verts.new(PL.p(rr * math.cos(phi + dphi), YR + rr * math.sin(phi + dphi), ZD + hh)))
        rows.append(pts)
    for a_, b_ in zip(rows, rows[1:]):
        for q in range(4):
            bm.faces.new((a_[q], a_[(q + 1) % 4], b_[(q + 1) % 4], b_[q]))
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])
finish('domeSeams', bm, MATS['lead'], smooth_sides=False)
for i, (r0, r1, z0, z1) in enumerate(((5.4, 4.45, -0.3, 0.55), (5.1, 4.45, 0.55, 0.8))):   # the oculus's bronze ring
    annulus(f'oculusRing{i}', MATS['bronze'], r0 * S, r1 * S, PL.p(0, 0, ZO + z0).z, PL.p(0, 0, ZO + z1).z, segs=64, center=(0.0, YR * S))
annulus('oculusInside', MATS['shade'], 4.46 * S, 4.3 * S, PL.p(0, 0, ZO - 0.06).z, PL.p(0, 0, ZO + 0.5).z, segs=64, center=(0.0, YR * S))
cylinder('oculusDark', MATS['shade'], 4.42 * S, 0.04 * S, PL.p(0.0, YR, ZO - 0.07), segs=64)   # the open oculus, over the dome's closed top

def framed_pediment(y, hw, z, rise, out, role, tymp, dentils=True):
    """A pediment on a front facing -y at y: the raking cornices as two stepped chevrons standing out, their
    dentils, and the tympanum set back inside them."""
    def chevron(t, below=0.0, e=0.4):
        return [(-hw - e, z - below), (0.0, z + rise - below), (hw + e, z - below), (hw + e, z + t), (0.0, z + rise + t), (-hw - e, z + t)]
    K.relief(role, 0.0, y, 0.0, -1.0, -0.1, out, chevron(1.0))
    K.relief(role, 0.0, y, 0.0, -1.0, -0.1, out - 0.4, chevron(1.0, 0.3, 0.2))
    K.relief(tymp, 0.0, y, 0.0, -1.0, -0.1, 0.12, [(-hw, z), (hw, z), (0.0, z + rise)])
    if dentils:
        n = int(hw / 0.5)
        for side in (-1.0, 1.0):
            for k in range(1, n):
                u = side * hw * k / n
                zz = z + rise * (1.0 - abs(u) / hw) - 0.3
                K.relief(role, 0.0, y, 0.0, -1.0, -0.1, out - 0.55, [(u - 0.14, zz - 0.32), (u + 0.14, zz - 0.32), (u + 0.14, zz), (u - 0.14, zz)])


# ------------------------------------------------------------------ the intermediate block: the cornices carried across, its pediment
BW = 17.5
ob = [(-BW, YB0), (BW, YB0), (BW, YB1 + 3.0), (-BW, YB1 + 3.0)]
K.box('brick', -BW, YB0, BW, YB1 + 3.0, -0.3, 30.6)
K.band('marbleShade', ob, -0.3, 0.65, 0.35)
for z, h, out in CORNICES:
    K.cornice('marble', ob, z + h, out=out, h=h)
for sx in (-1.0, 1.0):                                    # blind arches on its flanks
    for yc in (YB0 + 4.0, YB0 + 10.0):
        for zs, ri, ro, foot in ((6.4, 1.9, 2.55, 1.8), (15.6, 2.0, 2.65, 11.4), (25.4, 1.7, 2.3, 21.6)):
            nx_ = sx
            for k in range(9):
                t0, t1 = math.pi * (k + 0.06) / 9, math.pi * (k + 0.94) / 9
                K.relief('voussoir', sx * BW, yc, nx_, 0.0, -0.1, 0.22, ring_pts(ro, zs, t0, t1, 3) + list(reversed(ring_pts(ri, zs, t0, t1, 3))))
            K.relief('brickDeep', sx * BW, yc, nx_, 0.0, -0.1, 0.04, [(ri - 0.02, foot)] + ring_pts(ri - 0.02, zs, 0.0, math.pi, 12) + [(-ri + 0.02, foot)])
ZBP = 30.6
framed_pediment(YB0, BW + 0.6, ZBP, 7.0, 1.0, 'marble', 'brick')
K.prism_y('brick', YB0, YB0 + 2.0, [(-BW - 0.6, ZBP), (BW + 0.6, ZBP), (0.0, ZBP + 7.0)])            # the gable behind its tympanum
K.prism_y('tile', YB0 + 1.2, YR - 9.0, [(-BW - 0.7, ZBP + 0.35), (BW + 0.7, ZBP + 0.35), (0.0, ZBP + 7.4)])

# ------------------------------------------------------------------ the portico: steps, podium, columns, entablature, pediment, roof
PW = 17.6
K.box('marbleShade', -PW, YF - 0.3, PW, YB0 + 0.5, -0.3, Z0)
K.band('marble', [(-PW, YF - 0.3), (PW, YF - 0.3), (PW, YB0), (-PW, YB0)], Z0 - 0.3, Z0, 0.12)
for j in range(5):                                         # five steps down to the piazza, each its own depth and height
    top = Z0 - 0.26 * (j + 1)
    K.box('marble', -16.6 - 0.05 * j, YF - 0.3 - 0.62 * (j + 1), 16.6 + 0.05 * j, YF - 0.3 - 0.62 * j + 0.01, -0.3, top)
COLX = [-15.3 + 4.371 * k for k in range(8)]
ROWS = [(YF + 0.8, COLX, 'grey'), (YF + 5.4, [COLX[0], COLX[2], COLX[5], COLX[7]], 'pink'), (YF + 10.0, [COLX[0], COLX[2], COLX[5], COLX[7]], 'pink')]
SHAFT = [(0.76, 0.0), (0.77, 0.2), (0.75, 0.42), (0.745, 3.0), (0.735, 6.0), (0.7, 9.0), (0.655, 11.3), (0.71, 11.42), (0.71, 11.62), (0.65, 11.72), (0.65, 11.8)]
BASE = [(0.97, 0.0), (0.97, 0.12), (0.93, 0.26), (0.97, 0.34), (0.84, 0.42), (0.8, 0.5), (0.86, 0.58), (0.86, 0.66), (0.8, 0.74), (0.78, 0.8)]
BELL = [(0.64, 0.0), (0.66, 0.5), (0.72, 1.1), (0.8, 1.5), (0.84, 1.62)]


def lathe_into(bm, profile, x, y, z, segs=24):
    rings = [[bm.verts.new(PL.p(x + r * math.cos(2 * math.pi * k / segs), y + r * math.sin(2 * math.pi * k / segs), z + h)) for k in range(segs)] for r, h in profile]
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(segs):
            bm.faces.new((a_[k], a_[(k + 1) % segs], b_[(k + 1) % segs], b_[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def blade(bm, x, y, a, z0, pts):
    """A curling blade (an acanthus leaf, a stalk) at angle a round the column's axis: pts are (radius,
    height, half-width) up its middle; it has its own thickness."""
    c, s_ = math.cos(a), math.sin(a)
    rows = []
    for r, h, w in pts:
        row = []
        for dr, u in ((0.0, -w), (0.0, w), (-0.07, w * 0.8), (-0.07, -w * 0.8)):
            rr = r + dr
            row.append(bm.verts.new(PL.p(x + c * rr - s_ * u, y + s_ * rr + c * u, z0 + h)))
        rows.append(row)
    for a_, b_ in zip(rows, rows[1:]):
        for q in range(4):
            bm.faces.new((a_[q], a_[(q + 1) % 4], b_[(q + 1) % 4], b_[q]))
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])


def abacus(x, y, z0, z1, half=1.1, hollow=0.2, cut=0.22):
    """The abacus: a square with its sides hollowed and its corners cut."""
    pts = []
    for k in range(4):
        a0 = math.pi / 4 + k * math.pi / 2
        c0 = (half * math.sqrt(2) * math.cos(a0), half * math.sqrt(2) * math.sin(a0))
        c1 = (half * math.sqrt(2) * math.cos(a0 + math.pi / 2), half * math.sqrt(2) * math.sin(a0 + math.pi / 2))
        dx, dy = c1[0] - c0[0], c1[1] - c0[1]
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        mx_, my_ = -(c0[0] + c1[0]) / 2, -(c0[1] + c1[1]) / 2
        mL = math.hypot(mx_, my_)
        for j in range(9):
            t = cut / L + (1 - 2 * cut / L) * j / 8
            bow = hollow * math.sin(math.pi * j / 8)
            pts.append((x + c0[0] + dx * t + mx_ / mL * bow, y + c0[1] + dy * t + my_ / mL * bow))
    K.solid('marble', pts, z0, z1)


WH = K.bm('marble')
for y, xs, role in ROWS:
    for x in xs:
        K.box('marble', x - 0.99, y - 0.99, x + 0.99, y + 0.99, Z0 - 0.05, Z0 + 0.36)    # the plinth
        lathe_into(WH, BASE, x, y, Z0 + 0.36)
        lathe_into(K.bm(role), SHAFT, x, y, Z0 + 1.16)
        zc = Z0 + 1.16 + 11.8
        lathe_into(WH, BELL, x, y, zc, segs=20)
        for k in range(8):                                 # the lower row of acanthus leaves, then the upper between them
            a = 2 * math.pi * k / 8
            blade(WH, x, y, a, zc, [(0.66, 0.0, 0.2), (0.7, 0.3, 0.26), (0.76, 0.55, 0.22), (0.9, 0.72, 0.12), (1.0, 0.68, 0.03)])
            a = 2 * math.pi * (k + 0.5) / 8
            blade(WH, x, y, a, zc, [(0.7, 0.35, 0.2), (0.75, 0.75, 0.25), (0.84, 1.05, 0.2), (1.0, 1.22, 0.1), (1.1, 1.15, 0.03)])
        for k in range(4):                                 # the stalks rising to the volutes under the abacus's corners
            a = math.pi / 4 + k * math.pi / 2
            blade(WH, x, y, a, zc, [(0.78, 0.95, 0.09), (0.86, 1.25, 0.1), (1.02, 1.48, 0.1), (1.18, 1.55, 0.1)])
            c, s_ = math.cos(a), math.sin(a)
            vx, vy = x + 1.16 * c, y + 1.16 * s_
            m = Matrix.Translation(PL.p(vx, vy, zc + 1.45)) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
            bmesh.ops.create_cone(WH, cap_ends=True, segments=14, radius1=0.2 * S, radius2=0.2 * S, depth=0.26 * S, matrix=m)   # the volute's roll
        abacus(x, y, zc + 1.62, zc + 1.98)
        for k in range(4):                                 # the flower on each side of the abacus
            a = k * math.pi / 2
            K.blob('marble', x + 0.98 * math.cos(a), y + 0.98 * math.sin(a), zc + 1.8, 0.17, 1.0)
ZE = Z0 + 1.16 + 11.8 + 1.98                               # the capitals' top
YE0 = YF - 0.25                                            # the entablature's front
EB = YB0 + 0.3
for z0, z1, d in ((ZE, ZE + 0.42, 0.12), (ZE + 0.42, ZE + 0.84, 0.0), (ZE + 0.84, ZE + 1.26, -0.12), (ZE + 1.26, ZE + 1.4, -0.24)):   # the architrave's fasciae
    K.box('marble', -PW + 0.6 - d, YE0 + d, PW - 0.6 + d, EB, z0, z1)
ZF = ZE + 1.4
K.box('marble', -PW + 0.95, YE0 + 0.32, PW - 0.95, EB, ZF, ZF + 1.35)                # the frieze
for k in range(int(2 * (PW - 0.9) / 0.48)):                                         # the dentils
    x = -PW + 1.1 + k * 0.48
    K.box('marble', x - 0.15, YE0 - 0.12, x + 0.15, YE0 + 0.4, ZF + 1.35, ZF + 1.7)
for sx in (-1.0, 1.0):
    for k in range(int((EB - YE0) / 0.48)):
        y = YE0 + 0.3 + k * 0.48
        K.box('marble', sx * (PW - 0.98) - 0.26, y - 0.15, sx * (PW - 0.98) + 0.26, y + 0.15, ZF + 1.35, ZF + 1.7)
PO = [(-PW + 0.95, YE0 + 0.32), (PW - 0.95, YE0 + 0.32), (PW - 0.95, EB), (-PW + 0.95, EB)]
K.band('marble', PO, ZF + 1.3, ZF + 1.75, 0.45)
K.cornice('marble', PO, ZF + 2.65, out=1.1, h=0.9)
ZR = ZF + 2.65
# the inscription in bronze letters standing out from the frieze
cu = bpy.data.curves.new('inscription', 'FONT')
cu.body = 'M·AGRIPPA·L·F·COS·TERTIVM·FECIT'
cu.align_x, cu.align_y = 'CENTER', 'CENTER'
cu.size = 1.0
letters = bpy.data.objects.new('inscription', cu)
bpy.context.scene.collection.objects.link(letters)
letters.data.materials.append(MATS['bronze'])
bpy.context.view_layer.update()
k_ = 27.0 * S / letters.dimensions.x
cu.extrude = 0.12 * S / k_
letters.scale = (k_, k_, k_)
letters.rotation_euler = (math.pi / 2, 0, 0)
letters.location = PL.p(0.0, YE0 + 0.32 - 0.06, ZF + 0.68)
# the pediment: its raking cornices with their dentils, the tympanum set back inside them, the tiled roof behind
framed_pediment(YE0 + 0.32, PW + 0.15, ZR, 6.8, 1.1, 'marble', 'marbleShade')
K.prism_y('marbleShade', YE0 + 0.32, YE0 + 1.4, [(-PW - 0.15, ZR), (PW + 0.15, ZR), (0.0, ZR + 6.8)])
RISE = 7.6
K.prism_y('tile', YE0 + 0.6, YB0 + 1.3, [(-PW - 0.6, ZR + 0.25), (PW + 0.6, ZR + 0.25), (0.0, ZR + RISE)])
TB = K.bm('tile')
for sx in (-1.0, 1.0):                                     # the rows of cover tiles down each slope
    for k in range(int((YB0 + 0.9 - YE0) / 0.8)):
        y = YE0 + 1.1 + k * 0.8
        ends = []
        for x in (sx * 0.25, sx * (PW + 0.5)):
            zs = ZR + RISE - (RISE - 0.25) * abs(x) / (PW + 0.6)
            ends.append([TB.verts.new(PL.p(x, y + u, zs + h)) for u, h in ((-0.17, -0.05), (0.17, -0.05), (0.11, 0.16), (-0.11, 0.16))])
        add_prism(TB, ends[0], ends[1])
K.box('tile', -0.35, YE0 + 0.6, 0.35, YB0 + 1.3, ZR + RISE - 0.15, ZR + RISE + 0.25)   # the ridge

# ------------------------------------------------------------------ the bronze doors in their marble frame, the pilasters, the niches
def wall(role, u0, z0, u1, z1, d1, d0=-0.1):
    K.relief(role, 0.0, YB0, 0.0, -1.0, d0, d1, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])


ZDT = Z0 + 7.6                                             # the doors' top
wall('bronze', -3.7, Z0, 3.7, ZDT, 0.08)                    # the doors, set back in the frame
for u0, u1 in ((-3.5, -0.15), (0.15, 3.5)):
    for z0, z1 in ((Z0 + 0.4, Z0 + 3.6), (Z0 + 4.0, ZDT - 0.3)):
        wall('bronze', u0 + 0.25, z0, u1 - 0.25, z1, 0.22)  # their raised panels
        for j in range(3):
            for q in range(2):
                K.blob('bronze', u0 + 0.25 + (u1 - u0 - 0.5) * (j + 0.5) / 3, YB0 - 0.26, z0 + (z1 - z0) * (q + 0.3) / 1.6, 0.1, 1.0)   # studs
wall('bronze', -0.1, Z0, 0.1, ZDT, 0.26)
wall('shade', -3.7, ZDT + 0.35, 3.7, Z0 + 12.0, 0.03)       # the grille over them
for k in range(15):
    u = -3.5 + 7.0 * k / 14
    wall('bronze', u - 0.06, ZDT + 0.35, u + 0.06, Z0 + 12.0, 0.16)
for z in (ZDT + 0.35, ZDT + 2.2, Z0 + 12.0 - 0.15):
    wall('bronze', -3.7, z - 0.12, 3.7, z + 0.12, 0.2)
for d, o0, o1 in ((0.35, 3.7, 4.25), (0.5, 4.25, 4.55), (0.62, 4.55, 4.8)):   # the frame's fasciae, stepping out
    t0, t1 = Z0 + 12.0 + (o0 - 3.7), Z0 + 12.0 + (o1 - 3.7)
    wall('marble', -o1, Z0, -o0, t1, d)
    wall('marble', o0, Z0, o1, t1, d)
    wall('marble', -o0, t0, o0, t1, d)
ZT_ = Z0 + 13.4
wall('marble', -5.6, ZT_, 5.6, ZT_ + 0.5, 0.8)              # its cornice
for u in (-6.3, 6.3, -15.3, 15.3):                          # the pilasters beside it and behind the corner columns
    wall('marble', u - 0.6, Z0, u + 0.6, ZE - 0.6, 0.42)
    wall('marble', u - 0.75, ZE - 0.6, u + 0.75, ZE, 0.55)
    wall('marble', u - 0.75, Z0, u + 0.75, Z0 + 0.6, 0.55)
for u in (-10.8, 10.8):                                    # the niches either side
    zs = Z0 + 8.2
    K.relief('shade', 0.0, YB0, 0.0, -1.0, -0.1, 0.03, [(u - 1.9, Z0 + 1.4), (u + 1.9, Z0 + 1.4)] + [(u + 1.9 * math.cos(math.pi * j / 12), zs + 1.9 * math.sin(math.pi * j / 12)) for j in range(13)])
    K.relief('marble', 0.0, YB0, 0.0, -1.0, -0.1, 0.36, [(u - 2.3, Z0 + 1.4), (u - 1.9, Z0 + 1.4)] + [(u - 1.9 * math.cos(math.pi * j / 12), zs + 1.9 * math.sin(math.pi * j / 12)) for j in range(13)] +
             [(u + 1.9, Z0 + 1.4), (u + 2.3, Z0 + 1.4)] + [(u + 2.3 * math.cos(math.pi * j / 12), zs + 2.3 * math.sin(math.pi * j / 12)) for j in range(13)])
    wall('marble', u - 2.5, Z0 + 1.0, u + 2.5, Z0 + 1.4, 0.5)

# ------------------------------------------------------------------ people
SC = PL.people_scale(exaggerate=1.5)
spots = [(-9.0, -44.0, 0.07), (4.0, -44.5, 0.07), (13.0, -42.5, 0.07), (-21.0, -37.0, 0.07), (23.0, -35.0, 0.07), (-31.0, -18.0, 0.07),
         (31.0, -20.0, 0.07), (-36.0, 4.0, 0.07), (-1.0, -42.0, 0.07), (-5.0, -35.0, Z0), (7.5, -32.5, Z0), (-12.0, -29.0, Z0), (2.0, -24.0, Z0)]
K.people(spots, SC, seed=21)
K.build(MATS)
render('pantheon')
