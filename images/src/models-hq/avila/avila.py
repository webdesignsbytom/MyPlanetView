# The Walls of Ávila and its old town in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and seen
# from the east, the plaza before the Puerta del Alcázar in front. The walls in coursed granite: the east wall running
# across the front and the south wall back from the great corner tower, each a thick curtain with its wall walk, the
# breastwork on its outer edge and the merlons with their pyramid caps, arrow slits cut through them; the round towers
# (cubos) close-set along both, each drum's slits cut into it, its flared foot and its crown of capped merlons, the corner
# tower's crown on stepped corbels. The Puerta del Alcázar: its two great towers joined high up by the round arch with its
# voussoirs, the gallery over it on stepped corbels with the machicolations open between them, merlons on its parapet;
# under the arch, deep in, the gateway cut through the wall with its voussoirs, its leaves standing open. The cathedral
# rising inside: its apse, the cimorro, a great granite drum built into the east wall with the machicolated gallery round
# its top, a second crenellated tier and the chevet above it, traceried windows between pinnacled buttresses under a roof
# in tile courses; the battlemented choir, transept and nave with traceried windows, buttresses, pinnacles and flying
# buttresses over the aisle; the south transept's deep portal, great window and rose under its coped gable; the unfinished
# south tower and the tall north tower with its belfry and bells, the balls up its edges and its pinnacled top. The old
# town inside: granite and plastered houses along winding streets, every window and door cut into its wall with the glass
# or the leaf set back, frames, sills, iron grilles and balconies, arched granite doorways of great voussoirs, quoins and
# eaves courses, tiled roofs in courses with their ridges and chimneys; two noble palaces with their battlemented towers.
# Outside: the plaza's granite setts and the hill's grass with grouped trees and granite boulders; people in the plaza,
# the streets and on the wall walk. The ground is one piece with the base (scenery's Land).
# Run: blender -b --factory-startup -P avila.py -- avila-1024.png 1024 avila.blend [samples]
import itertools, math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import window_outline
from parts import *
from scenery import *
import scenery
from mathutils.geometry import tessellate_polygon

setup(base=False)
BEFORE = set(bpy.data.objects)
S = 0.021
PL = Plan(S)
K = Kit(PL)
rng = random.Random(1090)
UID = itertools.count()
TURN = math.radians(-8.0)                       # the whole plan is turned this much at the end
CAMB = math.radians(238.0) - TURN               # the camera's bearing in the plan
CAMV = (math.cos(CAMB), math.sin(CAMB))
REACH_M = PL.reach


def nm(prefix):
    return f'{prefix}{next(UID)}'


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


# ------------------------------------------------------------------ materials
def stone_mat(name, base, vary, rough=0.84, bump=0.15):
    return cavity(material(name, base, rough, vary=vary, vary_scale=1.0 / (1.5 * S), bump=bump, bump_scale=1.0 / (0.1 * S)), 0.012, 0.55)


def plaster(name, colour):
    return cavity(material(name, colour, 0.86, vary=scenery._shade(colour, 0.94), vary_scale=1.0 / (2.0 * S), bump=0.06,
                           bump_scale=1.0 / (0.12 * S)), 0.012, 0.55)


def tiles(name, colour, axis):
    return cavity(banded(material(name, colour, 0.74, vary=scenery._shade(colour, 0.88), vary_scale=1.0 / (4.0 * S), bump=0.1,
                                  bump_scale=1.0 / (0.2 * S)), axis, 0.314 / (0.42 * S), strength=0.32), 0.012, 0.6)


GRANITE = cavity(ashlar('avGranite', '#b9a587', '#6c5f4f', '#a18d70', 1.45, 0.7, S, rough=0.9), 0.015, 0.5)
ASHLAR = cavity(ashlar('avAshlar', '#c6b79c', '#8c7f6b', '#b8a98d', 1.3, 0.62, S), 0.012, 0.55)
HOUSEGR = cavity(ashlar('avHouseGranite', '#bcac90', '#857866', '#ad9c80', 0.9, 0.45, S), 0.012, 0.55)
DRESS = stone_mat('avDress', '#d2c5aa', '#c3b598')
SHADE = material('avShade', '#2a2521', 0.95)
GLASS = material('avGlass', '#3c4854', 0.35, vary='#4a5764', vary_scale=1.0 / (1.5 * S))
DOOR = material('avDoor', '#5c3b25', 0.72, vary='#4b2f1d', vary_scale=1.0 / (0.4 * S))
SASH = cavity(material('avSash', '#efe9df', 0.6), 0.01, 0.6)
IRON = material('avIron', '#36312d', 0.45, vary='#2b2724', vary_scale=1.0 / S, metallic=0.5)
BRONZE = material('avBronze', '#8a6a3a', 0.4, metallic=0.7)
RIDGE = cavity(material('avRidge', '#a4553c', 0.7, vary='#93492f', vary_scale=1.0 / S), 0.012, 0.6)
TILE_TONES = ['#b9674a', '#ab5d42', '#c2744f']
TILESX = [tiles(f'avTileX{k}', c, 'X') for k, c in enumerate(TILE_TONES)]
TILEY = tiles('avTileY', TILE_TONES[0], 'Y')
TILEC = cavity(material('avTileC', TILE_TONES[1], 0.74, vary='#9e533b', vary_scale=1.0 / (4.0 * S), bump=0.12, bump_scale=1.0 / (0.25 * S)), 0.012, 0.6)
SETTS = cavity(ashlar('avSetts', '#aba293', '#6a645a', '#bdb4a4', 1.0, 0.55, S, rough=0.86), 0.01, 0.6)
ROCK = cavity(material('avRock', '#a99f8e', 0.9, vary='#968b79', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.3 * S)), 0.02, 0.5)
LAMP = material('avLamp', '#f4e7c4', 0.4)
PLASTERS = ['#efe5d0', '#e9d4a6', '#dfbd80', '#f4efe5', '#dcb38f', '#e8dcc3']
ROLES = {'granite': GRANITE, 'ashlar': ASHLAR, 'hg': HOUSEGR, 'dress': DRESS, 'shade': SHADE, 'glass': GLASS, 'door': DOOR,
         'sash': SASH, 'iron': IRON, 'bronze': BRONZE, 'ridge': RIDGE, 'rock': ROCK, 'lampGlass': LAMP}
for _k, _c in enumerate(PLASTERS):
    ROLES[f'p{_k}'] = plaster(f'avPlaster{_k}', _c)

# ------------------------------------------------------------------ the plan, in metres (the plan's -y is east, towards the camera)
FY = -41.0                      # the east wall's outer face
XC = -43.0                      # its south-east corner
WT, WH = 3.2, 12.0              # the walls' thickness and the wall walk's height
_l = math.hypot(0.34, 0.94)
LD = (-0.34 / _l, 0.94 / _l)    # the south wall runs back from the corner along LD
NL = (-LD[1], LD[0])            # its outward normal
LL = 64.0                       # the south wall's length on the tile
XE = 54.5                       # where the east wall runs off
GX = -8.0                       # the Puerta del Alcázar's middle
CX, CY = 32.5, FY + 1.5         # the cimorro's centre, on the cathedral's axis
BERM = 1.7                      # the hill's rise to the walls' foot
RC, R2, RA = 11.5, 9.0, 5.0     # the cimorro's radius, its second tier's, the apse's (and the nave's half width)
Z1, Z2, ZE, ZR, ZA = 15.5, 20.0, 27.5, 32.0, 14.0   # the cimorro's gallery, its second tier, the eaves, the ridge, the aisles
TY0, TY1 = -22.0, -12.0         # the transept
TX0, TX1 = CX - 16.0, CX + 16.0
AX0, AX1 = CX - 11.5, CX + 11.5 # the aisles' outer walls
TWY, WF = 8.5, 18.5             # the towers' east faces, the west front
STX0, STX1, ZTS = 19.0, 28.5, 22.5
NTX0, NTX1, ZTN = 37.0, 46.5, 37.0


def smooth(a, b, x):
    return sst(a, b, x)


def d_front(x, y):
    return FY - y


def d_left(x, y):
    return NL[0] * (x - XC) + NL[1] * (y - FY)


def s_left(x, y):
    return LD[0] * (x - XC) + LD[1] * (y - FY)


def outside(x, y):
    """How far (x, y) lies outside the walls' outer faces (below 0 inside them)."""
    return max(d_front(x, y), d_left(x, y))


def plaza_out(x, y):
    """How far (x, y) lies outside the plaza before the gate (below 0 inside it)."""
    t = max(0.0, FY - y)
    return max(GX - 21.0 - 0.3 * t - x, x - (GX + 19.0 + 0.4 * t), y - FY - 1.0)


def ground_m(x, y):
    """The ground's height in metres: the town and the plaza level, the hill's grass rising to the walls' foot."""
    d = outside(x, y)
    if d < -0.6:
        return 0.0
    po = plaza_out(x, y)
    h = BERM * (1.0 - smooth(2.0, 18.0, d)) * smooth(0.0, 8.0, po)
    if d_front(x, y) >= d_left(x, y):
        h *= 1.0 - smooth(XE - 9.0, XE - 1.0, x)
    else:
        h *= 1.0 - smooth(LL - 9.0, LL - 1.0, s_left(x, y))
    h += 0.55 * scenery._nz(0.07 * x, 0.07 * y, 2.3) * smooth(5.0, 16.0, d) * smooth(0.0, 8.0, po)
    return max(0.0, h)


# ------------------------------------------------------------------ the ground: setts in the town and the plaza, grass on the hill
land = Land(base=lambda x, y: ground_m(x / S, y / S) * S, grass=('#7b9c46', '#86a54f'))
I_SETTS = land.mat(SETTS)


class Site:
    order = 1

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        xm, ym = x / S, y / S
        if outside(xm, ym) < -0.4 or plaza_out(xm, ym) < 0.0:
            return I_SETTS
        return None

    def clear(self, x, y, r):
        return True

    def dress(self):
        """Nothing to lay: the setts are the ground's own paint."""


land.add(Site())
land.build()


# ------------------------------------------------------------------ shapes
def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def put(pts, u, z):
    return [(u + a, z + b) for a, b in pts]


def band(wo, ho, wi, hi, shape):
    return Kit.arch_band(wo, ho, wi, hi, shape)


def circ(u, z, r, n=28):
    return [(u + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def plate(bm, F, outer, holes, d0, d1):
    """A slab from depth d0 to d1 in the frame F(u, z, d): its outline cut right through by its holes."""
    loops = [outer] + list(holes)
    tris = tessellate_polygon([[Vector((u, z, 0.0)) for u, z in lp] for lp in loops])
    fv = [bm.verts.new(PL.p(*F(u, z, d1))) for lp in loops for u, z in lp]
    bv = [bm.verts.new(PL.p(*F(u, z, d0))) for lp in loops for u, z in lp]
    for a, b, c in tris:
        if len({a, b, c}) == 3:
            bm.faces.new((fv[a], fv[b], fv[c]))
            bm.faces.new((bv[c], bv[b], bv[a]))
    off = 0
    for lp in loops:
        n = len(lp)
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((fv[off + j], fv[off + k], bv[off + k], bv[off + j]))
        off += n


class Face:
    """A wall's face from (ax, ay) to (bx, by), its outward normal to the right: u metres along it, z up, d out."""

    def __init__(self, ax, ay, bx, by):
        self.ax, self.ay = ax, ay
        self.L = math.hypot(bx - ax, by - ay)
        self.ux, self.uy = (bx - ax) / self.L, (by - ay) / self.L
        self.nx, self.ny = self.uy, -self.ux
        self.holes = []

    def xy(self, u, d=0.0):
        return self.ax + self.ux * u + self.nx * d, self.ay + self.uy * u + self.ny * d

    def F(self, u, z, d):
        x, y = self.xy(u, d)
        return (x, y, z)

    def seen(self, m=0.1):
        return self.nx * CAMV[0] + self.ny * CAMV[1] > m

    def prism(self, role, pts, d0, d1):
        bm = K.bm(role)
        add_prism(bm, [bm.verts.new(PL.p(*self.F(u, z, d1))) for u, z in pts], [bm.verts.new(PL.p(*self.F(u, z, d0))) for u, z in pts])

    def run(self, role, prof, u0, u1):
        """An outline of (d, z) points run along the face from u0 to u1."""
        bm = K.bm(role)
        add_prism(bm, [bm.verts.new(PL.p(*self.F(u0, z, d))) for d, z in prof], [bm.verts.new(PL.p(*self.F(u1, z, d))) for d, z in prof])

    def build(self, role, outline, t):
        plate(K.bm(role), self.F, outline, self.holes, -t, 0.0)
        self.holes = []


def uof(f, x, y):
    return (x - f.ax) * f.ux + (y - f.ay) * f.uy


def dof(f, x, y):
    return (x - f.ax) * f.nx + (y - f.ay) * f.ny


def strip(f, role, p, q, t, d0, d1):
    """A straight bar on a face from p to q ((u, z) points), t wide."""
    (u0, z0), (u1, z1) = p, q
    L = math.hypot(u1 - u0, z1 - z0)
    pu, pz = -(z1 - z0) / L * t / 2, (u1 - u0) / L * t / 2
    f.prism(role, [(u0 + pu, z0 + pz), (u1 + pu, z1 + pz), (u1 - pu, z1 - pz), (u0 - pu, z0 - pz)], d0, d1)


def beam(role, A, B, w):
    """A square bar between two plan points (x, y, z metres)."""
    PA, PB = PL.p(*A), PL.p(*B)
    d = PB - PA
    if d.length < 1e-7:
        return
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(K.bm(role), size=1.0, matrix=Matrix.Translation((PA + PB) / 2) @ rot @ Matrix.Diagonal((w * S, w * S, d.length, 1.0)))


def rev(name, mat, prof, x, y, z, segs=48, smooth_=False, ring=False):
    """A solid of revolution from (r, z) metres about (x, y, z); smooth_ a flag or one per band of the profile."""
    bm = bmesh.new()
    rows = [[bm.verts.new(PL.p(x + r * math.cos(2 * math.pi * k / segs), y + r * math.sin(2 * math.pi * k / segs), z + zz))
             for k in range(segs)] for r, zz in prof]
    pairs = list(zip(rows, rows[1:])) + ([(rows[-1], rows[0])] if ring else [])
    flags = list(smooth_) if isinstance(smooth_, (list, tuple)) else [smooth_] * len(pairs)
    for (a, b), fl in zip(pairs, flags):
        for k in range(segs):
            j = (k + 1) % segs
            bm.faces.new((a[k], a[j], b[j], b[k])).smooth = bool(fl)
    if not ring:
        if prof[0][0] > 1e-4:
            bm.faces.new(list(reversed(rows[0])))
        if prof[-1][0] > 1e-4:
            bm.faces.new(rows[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


def drum(name, mats, cx, cy, r, z0, z1, holes, segs=56):
    """A round tower's wall from z0 to z1, its openings cut into it as recesses: holes (a, w, zb, zt, dep, back), a the
    bearing, w the width and zb to zt the height, dep the recess's depth and back the index in mats of what closes it."""
    TW_ = 2 * math.pi
    key = lambda a: round(a % TW_, 5)
    angs = {key(TW_ * k / segs) for k in range(segs)}
    hs = []
    for a, w, zb, zt, dep, back in holes:
        da = w / 2 / r
        a0, a1 = key(a - da), key(a + da)
        angs |= {a0, a1}
        hs.append((a0, a1, round(zb, 4), round(zt, 4), dep, back))
    angs = sorted(angs)
    zs = sorted({round(z0, 4), round(z1, 4)} | {h[2] for h in hs} | {h[3] for h in hs})
    na = len(angs)
    jof = {a: j for j, a in enumerate(angs)}
    iof = {z: i for i, z in enumerate(zs)}
    V, Fc, sm, mi = [], [], [], []

    def pt(a, z, rr):
        return tuple(PL.p(cx + rr * math.cos(a), cy + rr * math.sin(a), z))

    for z in zs:
        for a in angs:
            V.append(pt(a, z, r))

    def within(a, z):
        for a0, a1, zb, zt, _, _ in hs:
            ina = (a0 < a < a1) if a0 < a1 else (a > a0 or a < a1)
            if ina and zb < z < zt:
                return True
        return False

    for i in range(len(zs) - 1):
        zm = (zs[i] + zs[i + 1]) / 2
        for j in range(na):
            a_next = angs[(j + 1) % na] + (TW_ if j == na - 1 else 0.0)
            if within(((angs[j] + a_next) / 2) % TW_, zm):
                continue
            Fc.append((i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j))
            sm.append(True)
            mi.append(0)
    for a0, a1, zb, zt, dep, back in hs:
        j0, j1, i0, i1 = jof[a0], jof[a1], iof[zb], iof[zt]
        js, j = [], j0
        while True:
            js.append(j)
            if j == j1:
                break
            j = (j + 1) % na
        loop = ([(angs[j], zs[i0]) for j in js] + [(angs[j1], zs[i]) for i in range(i0 + 1, i1 + 1)]
                + [(angs[j], zs[i1]) for j in reversed(js[:-1])] + [(angs[j0], zs[i]) for i in range(i1 - 1, i0, -1)])
        n, base = len(loop), len(V)
        V += [pt(a, z, r) for a, z in loop] + [pt(a, z, r - dep) for a, z in loop]
        for k in range(n):
            q = (k + 1) % n
            Fc.append((base + k, base + q, base + n + q, base + n + k))
            sm.append(False)
            mi.append(0)
        Fc.append(tuple(base + n + k for k in range(n)))
        sm.append(False)
        mi.append(back)
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], Fc)
    me.polygons.foreach_set('use_smooth', sm)
    me.polygons.foreach_set('material_index', mi)
    for m in mats:
        me.materials.append(m)
    me.update()
    return link(bpy.data.objects.new(name, me))


def ring(role, cx, cy, r0, r1, z0, z1, a0=0.0, a1=2 * math.pi):
    """An annular solid (a breastwork round a tower, a gallery's parapet) from bearing a0 to a1."""
    full = a1 - a0 >= 2 * math.pi - 1e-6
    n = max(8, int((a1 - a0) * r1 / 0.7))
    m = n if full else n + 1
    bm = K.bm(role)
    rows = [[bm.verts.new(PL.p(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n), z)) for k in range(m)]
            for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))]
    for i in range(4):
        A, B = rows[i], rows[(i + 1) % 4]
        for k in range(n):
            j = (k + 1) % m
            bm.faces.new((A[k], A[j], B[j], B[k]))
    if not full:
        bm.faces.new([rows[i][0] for i in range(4)])
        bm.faces.new([rows[i][-1] for i in reversed(range(4))])


def pyr(role, cx, cy, a, w, d, z, h):
    """A merlon's pyramid cap, w x d at its foot, turned by a."""
    bm = K.bm(role)
    c, s_ = math.cos(a), math.sin(a)
    base = [bm.verts.new(PL.p(cx + c * u - s_ * v, cy + s_ * u + c * v, z)) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
    top = bm.verts.new(PL.p(cx, cy, z + h))
    bm.faces.new(list(reversed(base)))
    for k in range(4):
        bm.faces.new((base[k], base[(k + 1) % 4], top))


def merlon(x, y, a, z0, w=1.25, d=0.85, h=1.62, slit_=False, role='granite'):
    """A merlon w wide along the bearing a (its face out to the right of a), its pyramid cap; an arrow slit through it."""
    ux, uy = math.cos(a), math.sin(a)
    if slit_:
        f = Face(x - ux * w / 2, y - uy * w / 2, x + ux * w / 2, y + uy * w / 2)
        plate(K.bm(role), f.F, quad(0.0, z0, w, z0 + h), [quad(w / 2 - 0.075, z0 + 0.32, w / 2 + 0.075, z0 + 1.22)], -d / 2, d / 2)
    else:
        K.turned_box(role, x, y, w, d, z0, z0 + h, a)
    pyr('dress', x, y, a, w + 0.1, d + 0.1, z0 + h - 0.03, 0.72)


def ring_merlons(cx, cy, rc, z0, a0, a1, d=0.85, w=1.25, step=2.35, slits=True):
    n = max(2, int((a1 - a0) * rc / step))
    for k in range(n):
        t = a0 + (a1 - a0) * (k + 0.5) / n
        merlon(cx + rc * math.cos(t), cy + rc * math.sin(t), t + math.pi / 2, z0, w=w, d=d, slit_=slits and k % 2 == 1)


def parapet_run(f, ua, ub, z, d0=-0.85, d1=0.05, slits=True, skip=(), role='granite', w=1.25, step=2.35):
    """A breastwork along a wall's top from ua to ub, its merlons with their caps (none within a metre of `skip`)."""
    f.prism(role, quad(ua, z - 0.3, ub, z + 1.15), d0, d1)
    n = max(1, int((ub - ua) / step))
    a = math.atan2(f.uy, f.ux)
    for k in range(n):
        u = ua + (ub - ua) * (k + 0.5) / n
        if any(abs(u - s_) < 1.1 for s_ in skip):
            continue
        x, y = f.xy(u, (d0 + d1) / 2)
        merlon(x, y, a, z + 1.13, w=w, d=(d1 - d0) - 0.05, slit_=slits and k % 2 == 1, role=role)


# ------------------------------------------------------------------ openings, all cut into their walls
def window(f, u, z, w, h, shape='rect', dep=0.3, bars=True, sill=True, fw=0.17, reja=False, hood=False, frame='dress'):
    """A window cut into its wall: the glass set back `dep`, its sash bars, a frame standing proud round the hole, a sill,
    an iron grille in the reveal, a hood over it."""
    out = window_outline(w, h, shape)
    f.holes.append(put(out, u, z))
    f.prism('glass', put(offset_outline(out, 0.06), u, z), -dep - 0.08, -dep)
    if bars:
        spring = h - (w / 2 if shape == 'round' else (0.62 * w if shape == 'pointed' else 0.0))
        f.prism('sash', quad(u - 0.045, z, u + 0.045, z + h - 0.02), -dep - 0.02, -dep + 0.05)
        zb = z + spring * 0.62
        f.prism('sash', quad(u - w / 2, zb - 0.04, u + w / 2, zb + 0.04), -dep - 0.02, -dep + 0.05)
        f.prism('sash', put(band(w + 0.04, h + 0.02, w - 0.14, h - 0.07, shape), u, z), -dep - 0.02, -dep + 0.05)
    if fw:
        f.prism(frame, put(band(w + 2 * fw, h + fw, w + 0.02, h + 0.01, shape), u, z), -0.05, 0.1)
    if sill:
        f.prism(frame, quad(u - w / 2 - fw - 0.08, z - 0.16, u + w / 2 + fw + 0.08, z + 0.02), -0.03, 0.17)
    if hood:
        f.prism(frame, quad(u - w / 2 - fw - 0.14, z + h + fw + 0.02, u + w / 2 + fw + 0.14, z + h + fw + 0.22), -0.06, 0.22)
    if reja:
        k = max(3, int(w / 0.2))
        for i in range(1, k):
            uu = u - w / 2 + w * i / k
            f.prism('iron', quad(uu - 0.025, z + 0.03, uu + 0.025, z + h - 0.03), -0.12, -0.06)
        for zz in (z + 0.3, z + h - 0.3):
            f.prism('iron', quad(u - w / 2 + 0.01, zz - 0.025, u + w / 2 - 0.01, zz + 0.025), -0.13, -0.05)


def voussoirs(f, u, zc, ri, ro, n, d0=-0.04, d1=0.09, role='dress'):
    """The wedge stones of a round arch about (u, zc), each its own block."""
    for k in range(n):
        a0, a1 = math.pi * k / n + 0.012, math.pi * (k + 1) / n - 0.012
        f.prism(role, [(u + ri * math.cos(a0), zc + ri * math.sin(a0)), (u + ro * math.cos(a0), zc + ro * math.sin(a0)),
                       (u + ro * math.cos(a1), zc + ro * math.sin(a1)), (u + ri * math.cos(a1), zc + ri * math.sin(a1))], d0, d1)


def doorway(f, u, z, w, h, shape='rect', dep=0.38, vous=False, frame='dress'):
    """A doorway cut into its wall: the leaf set back with its iron straps, a surround standing proud (great voussoirs and
    jambs round a granite arch), the step."""
    out = window_outline(w, h, shape)
    f.holes.append(put(window_outline(w, h + 0.25, shape), u, z - 0.25))      # from below the ground, so its floor is the street's
    f.prism('door', put(offset_outline(out, 0.06), u, z), -dep - 0.1, -dep)
    spring = h - (w / 2 if shape == 'round' else 0.0)
    f.prism('iron', quad(u - 0.03, z + 0.05, u + 0.03, z + spring - 0.05), -dep - 0.02, -dep + 0.03)
    for zz in (z + 0.5, z + spring * 0.75):
        f.prism('iron', quad(u - w / 2 + 0.02, zz, u + w / 2 - 0.02, zz + 0.06), -dep - 0.02, -dep + 0.03)
    if vous and shape == 'round':
        zc = z + spring
        voussoirs(f, u, zc, w / 2 + 0.01, w / 2 + 0.62, 9)
        zj, k = z + 0.02, 0
        while zj < zc - 0.15:
            hh = min(0.55, zc - zj)
            ext = 0.62 if k % 2 == 0 else 0.42
            for s_ in (-1, 1):
                a, b = u + s_ * (w / 2 + 0.01), u + s_ * (w / 2 + ext)
                f.prism(frame, quad(min(a, b), zj, max(a, b), zj + hh - 0.03), -0.04, 0.09)
            zj += hh
            k += 1
    else:
        f.prism(frame, put(band(w + 0.5, h + 0.25, w + 0.02, h + 0.01, shape), u, z), -0.05, 0.12)
    f.prism(frame, quad(u - w / 2 - 0.3, z - 0.25, u + w / 2 + 0.3, z + 0.02), -0.05, 0.4)


def slit(f, u, z, w=0.22, h=1.7, dep=0.7, lintel=True):
    """An arrow slit cut deep into a wall, dark at its back, a dressed lintel over it."""
    out = quad(-w / 2, 0, w / 2, h)
    f.holes.append(put(out, u, z))
    f.prism('shade', put(offset_outline(out, 0.06), u, z), -dep - 0.1, -dep)
    if lintel:
        f.prism('dress', quad(u - w / 2 - 0.22, z + h + 0.02, u + w / 2 + 0.22, z + h + 0.3), -0.06, 0.1)


def balcony(f, u, z, w, out=0.75):
    """An iron balcony: its granite slab on iron brackets, the railing with its bars."""
    f.prism('dress', quad(u - w / 2, z - 0.16, u + w / 2, z), 0.0, out)
    for s_ in (-1, 1):
        ub = u + s_ * (w / 2 - 0.2)
        f.prism('iron', quad(ub - 0.03, z - 0.55, ub + 0.03, z - 0.16), 0.0, out * 0.7)
    f.prism('iron', quad(u - w / 2 + 0.03, z + 0.92, u + w / 2 - 0.03, z + 0.98), out - 0.1, out - 0.04)
    for s_ in (-1, 1):
        us = u + s_ * (w / 2 - 0.06)
        f.prism('iron', quad(us - 0.03, z + 0.92, us + 0.03, z + 0.98), 0.0, out - 0.04)
        for dd in (0.25, 0.5):
            f.prism('iron', quad(us - 0.015, z, us + 0.015, z + 0.93), dd - 0.015, dd + 0.015)
    k = max(4, int(w / 0.14))
    for i in range(k + 1):
        uu = u - w / 2 + 0.06 + (w - 0.12) * i / k
        f.prism('iron', quad(uu - 0.015, z, uu + 0.015, z + 0.93), out - 0.09, out - 0.06)


def tracery(f, u, z, w, h, dep, lights=2, role='dress'):
    """Mullions dividing a pointed window into lights under their own arches, a ring of tracery in its head."""
    d0, d1 = -dep - 0.03, -dep + 0.12
    wl = w / lights
    spring = h - 0.62 * w
    hs = spring + 0.62 * wl
    for k in range(1, lights):
        uu = u - w / 2 + wl * k
        f.prism(role, quad(uu - 0.08, z, uu + 0.08, z + hs - 0.05), d0, d1)
    for k in range(lights):
        uu = u - w / 2 + wl * (k + 0.5)
        f.prism(role, put(band(wl + 0.02, hs, wl - 0.24, hs - 0.12, 'pointed'), uu, z), d0, d1)
    room = h - hs
    rr = min(0.3 * w, room * 0.42)
    if rr > 0.25:
        plate(K.bm(role), f.F, circ(u, z + hs + rr * 0.95, rr, 20), [circ(u, z + hs + rr * 0.95, rr - 0.13, 20)], d0, d1)


def gothic(f, u, z, w, h, lights=2, dep=0.45, frame='dress', sill=True, back='glass'):
    """A Gothic window cut into its wall: the glass set back, its tracery, a chamfered frame and a sill."""
    out = window_outline(w, h, 'pointed')
    f.holes.append(put(out, u, z))
    f.prism(back, put(offset_outline(out, 0.06), u, z), -dep - 0.1, -dep)
    f.prism(frame, put(band(w + 0.5, h + 0.3, w + 0.02, h + 0.01, 'pointed'), u, z), -0.06, 0.1)
    f.prism(frame, put(band(w + 0.9, h + 0.55, w + 0.48, h + 0.3, 'pointed'), u, z), -0.06, 0.05)
    if lights > 1:
        tracery(f, u, z, w, h, dep, lights)
    if sill:
        f.prism(frame, quad(u - w / 2 - 0.4, z - 0.25, u + w / 2 + 0.4, z + 0.02), -0.05, 0.25)


def portal(f, u, z, w, h, orders=3, step=0.35, dstep=0.3, frame='dress', wall='ashlar'):
    """A Gothic doorway cut deep into its wall, its orders of arches stepping in, the door far back, a step before it."""
    sizes = [(w + 2 * step * k, h + 1.1 * step * k) for k in range(orders + 1)]
    wo, ho = sizes[-1]
    f.holes.append(put(window_outline(wo, ho + 0.3, 'pointed'), u, z - 0.3))
    back = -dstep * orders - 0.45
    for k in range(orders, 0, -1):
        (a, b), (c, d) = sizes[k], sizes[k - 1]
        f.prism(frame if k % 2 else wall, put(band(a + 0.08, b + 0.04, c, d, 'pointed'), u, z), back, -dstep * (orders - k) + 0.12)
    f.prism('door', put(offset_outline(window_outline(w, h, 'pointed'), 0.07), u, z), back - 0.05, -dstep * orders - 0.15)
    f.prism('iron', quad(u - 0.03, z + 0.05, u + 0.03, z + h - 0.62 * w), -dstep * orders - 0.2, -dstep * orders - 0.1)
    f.prism(frame, quad(u - wo / 2 - 0.4, z - 0.45, u + wo / 2 + 0.4, z + 0.02), -0.3, 0.6)


def rose(f, u, zc, R, spokes=12):
    """A rose window: the glass set back in its hole, a moulded ring round it, spokes from a hub to an inner ring."""
    f.holes.append(circ(u, zc, R, 32))
    f.prism('glass', circ(u, zc, R + 0.06, 32), -0.7, -0.6)
    plate(K.bm('dress'), f.F, circ(u, zc, R + 0.38, 32), [circ(u, zc, R + 0.01, 32)], -0.05, 0.14)
    plate(K.bm('dress'), f.F, circ(u, zc, R * 0.5 + 0.08, 24), [circ(u, zc, R * 0.5 - 0.06, 24)], -0.62, -0.48)
    f.prism('dress', circ(u, zc, 0.3, 12), -0.62, -0.46)
    for k in range(spokes):
        a = 2 * math.pi * k / spokes
        strip(f, 'dress', (u + 0.25 * math.cos(a), zc + 0.25 * math.sin(a)), (u + (R + 0.05) * math.cos(a), zc + (R + 0.05) * math.sin(a)),
              0.1, -0.62, -0.48)


# ------------------------------------------------------------------ roofs in tile courses, each its own object (its tiles run down its slopes)
class Local:
    """Geometry in a turned frame (u along the bearing th, v a quarter turn left of it, about (ox, oy) in metres), built as
    one object whose own axes are that frame, so its tiles' rows run down its slopes."""

    def __init__(self, ox, oy, th, mats):
        self.bm = bmesh.new()
        self.ox, self.oy, self.th, self.mats = ox, oy, th, mats

    def vt(self, u, v, z):
        return self.bm.verts.new((u * S, v * S, G + z * S))

    def prism(self, mi, front, back):
        bm = self.bm
        fs = [bm.faces.new(front), bm.faces.new(list(reversed(back)))]
        n = len(front)
        for k in range(n):
            j = (k + 1) % n
            fs.append(bm.faces.new((front[j], front[k], back[k], back[j])))
        for f in fs:
            f.material_index = mi

    def along_u(self, mi, prof, u0, u1):
        self.prism(mi, [self.vt(u0, v, z) for v, z in prof], [self.vt(u1, v, z) for v, z in prof])

    def along_v(self, mi, prof, v0, v1):
        self.prism(mi, [self.vt(u, v0, z) for u, z in prof], [self.vt(u, v1, z) for u, z in prof])

    def box(self, mi, u0, v0, u1, v1, z0, z1):
        self.along_u(mi, [(v0, z0), (v1, z0), (v1, z1), (v0, z1)], u0, u1)

    def build(self, name):
        ob = multi(name, self.bm, self.mats, smooth=False)
        ob.matrix_world = Matrix.Translation((self.ox * S, self.oy * S, 0.0)) @ Matrix.Rotation(self.th, 4, 'Z')
        return ob


def roof_prof(a0, a1, z0, ridge, z1, n, lip=0.09, th=0.22):
    """A gable roof's end as a slab: its top in courses of tiles, its underside th below."""
    return coursed_profile(a0, a1, z0, ridge, z1, n, lip) + [(a1, z0 - th), (ridge, z1 - th), (a0, z0 - th)]


def lean_prof(a0, z0, a1, z1, n, lip=0.09, th=0.22):
    """A lean-to roof's end as a slab, its one slope in courses."""
    pts = [(a0, z0)]
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        pts.append((a0 + (a1 - a0) * t0, z0 + (z1 - z0) * t0 + lip))
        pts.append((a0 + (a1 - a0) * t1, z0 + (z1 - z0) * t1))
    return pts + [(a1, z1 - th), (a0, z0 - th)]


def ridge_prof(c, z):
    return [(c - 0.2, z - 0.1), (c + 0.2, z - 0.1), (c + 0.13, z + 0.14), (c, z + 0.22), (c - 0.13, z + 0.14)]


def hip_courses(loc, mi, u0, v0, u1, v1, z, rise, courses, lip=0.09):
    """A hipped roof in courses, each a frustum stepping in, its lower edge standing proud; its ridge on top."""
    cx, cy = (u0 + u1) / 2, (v0 + v1) / 2
    hx, hy = (u1 - u0) / 2, (v1 - v0) / 2
    m = min(hx, hy)
    for c in range(courses):
        t0, t1 = c / courses, (c + 1) / courses
        a0, a1 = m * t0, m * t1 - 0.002
        lo = [(cx - hx + a0, cy - hy + a0), (cx + hx - a0, cy - hy + a0), (cx + hx - a0, cy + hy - a0), (cx - hx + a0, cy + hy - a0)]
        hi = [(cx - hx + a1, cy - hy + a1), (cx + hx - a1, cy - hy + a1), (cx + hx - a1, cy + hy - a1), (cx - hx + a1, cy + hy - a1)]
        za, zb = z + rise * t0, z + rise * t1
        r_lo = [loc.vt(px, py, za - lip * 0.4) for px, py in lo]
        r_lip = [loc.vt(px, py, za + lip) for px, py in lo]
        r_hi = [loc.vt(px, py, zb) for px, py in hi]
        fs = []
        for k in range(4):
            j = (k + 1) % 4
            fs.append(loc.bm.faces.new((r_lo[k], r_lo[j], r_lip[j], r_lip[k])))
            fs.append(loc.bm.faces.new((r_lip[k], r_lip[j], r_hi[j], r_hi[k])))
        fs.append(loc.bm.faces.new(list(reversed(r_lo))))
        fs.append(loc.bm.faces.new(r_hi))
        for f in fs:
            f.material_index = mi
    zt = z + rise
    if hx > hy + 0.05:
        loc.along_u(1, ridge_prof(cy, zt), cx - (hx - m) - 0.1, cx + (hx - m) + 0.1)
    elif hy > hx + 0.05:
        loc.along_v(1, ridge_prof(cx, zt), cy - (hy - m) - 0.1, cy + (hy - m) + 0.1)


def coursed_cone(loc, mi, outline, apex, z0, z1, n, lip=0.1):
    """A polygon roof rising in courses from its outline to an apex point."""
    for c in range(n):
        t0, t1 = c / n, min(0.995, (c + 1) / n)
        lo = [(x + (apex[0] - x) * t0, y + (apex[1] - y) * t0) for x, y in outline]
        hi = [(x + (apex[0] - x) * t1, y + (apex[1] - y) * t1) for x, y in outline]
        za, zb = z0 + (z1 - z0) * t0, z0 + (z1 - z0) * t1
        r_lo = [loc.vt(x, y, za - lip * 0.4) for x, y in lo]
        r_lip = [loc.vt(x, y, za + lip) for x, y in lo]
        r_hi = [loc.vt(x, y, zb) for x, y in hi]
        m = len(outline)
        fs = []
        for k in range(m):
            j = (k + 1) % m
            fs.append(loc.bm.faces.new((r_lo[k], r_lo[j], r_lip[j], r_lip[k])))
            fs.append(loc.bm.faces.new((r_lip[k], r_lip[j], r_hi[j], r_hi[k])))
        fs.append(loc.bm.faces.new(list(reversed(r_lo))))
        fs.append(loc.bm.faces.new(r_hi))
        for f in fs:
            f.material_index = mi


# ------------------------------------------------------------------ the round towers
def crown(cx, cy, r, top, a0, a1, corbels=False, slits=True):
    """A tower's crown over its outer side: the breastwork (on stepped corbels for the great towers) and capped merlons."""
    if corbels:
        n = int((a1 - a0) * r / 1.25)
        for k in range(n):
            t = a0 + (a1 - a0) * (k + 0.5) / n
            for i in range(3):
                out = 0.3 * (i + 1)
                rm = (r - 0.25 + r + out) / 2
                K.turned_box('granite', cx + rm * math.cos(t), cy + rm * math.sin(t), out + 0.25, 0.5, top - 1.35 + 0.45 * i,
                             top - 0.9 + 0.45 * i, t)
        ring('granite', cx, cy, r - 0.3, r + 0.9, top - 0.1, top + 1.25, a0, a1)
        ring_merlons(cx, cy, r + 0.3, top + 1.23, a0, a1, d=0.9, slits=slits)
    else:
        ring('granite', cx, cy, r - 0.85, r + 0.04, top - 0.25, top + 1.15, a0, a1)
        ring_merlons(cx, cy, r - 0.4, top + 1.13, a0, a1, slits=slits)


def cubo(cx, cy, r, top, out_a, rows=None, corbels=False, spread=math.radians(115), g=None):
    """A round tower: its drum with arrow slits cut into the side seen, each under a dressed lintel, its flared foot, the
    platform and the crown."""
    if g is None:
        g = ground_m(cx + math.cos(out_a) * (r + 1.5), cy + math.sin(out_a) * (r + 1.5))
    rows = rows or ([g + 4.5, g + 8.2] if top > 14 else [g + 4.5])
    holes = []
    for i, zb in enumerate(rows):
        for k in (-3, -2, -1, 0, 1, 2, 3):
            if (k + i) % 2:
                continue
            a = out_a + 0.36 * k * (4.6 / max(r, 4.6)) ** 0.5
            if math.cos(a - CAMB) < 0.08:
                continue
            holes.append((a, 0.24, zb, zb + 1.7, 0.75, 1))
    segs = max(56, int(r * 12))
    drum(nm('avDrum'), [GRANITE, SHADE, GLASS], cx, cy, r, -1.5, top, holes, segs)
    for a, w, zb, zt, dep, back in holes:
        c, s_ = math.cos(a), math.sin(a)
        K.relief('dress', cx + r * c, cy + r * s_, c, s_, -0.12, 0.1, [(-0.34, zt + 0.02), (0.34, zt + 0.02), (0.34, zt + 0.3), (-0.34, zt + 0.3)])
    rev(nm('avFoot'), GRANITE, [(0.0, -1.5), (r + 0.85, -1.5), (r + 0.85, g + 0.3), (r + 0.03, g + 2.6), (0.0, g + 2.6)], cx, cy, 0.0,
        segs=segs, smooth_=[False, True, True, False])
    rev(nm('avDeck'), GRANITE, [(r - 0.02, top - 0.3), (r - 0.02, top)], cx, cy, 0.0, segs=segs)
    crown(cx, cy, r, top, out_a - spread, out_a + spread, corbels=corbels)


# ------------------------------------------------------------------ the walls: the east wall across the front, the south wall back from the corner
FRONT = Face(XC, FY, XE, FY)
BL = (XC + LD[0] * LL, FY + LD[1] * LL)
LEFT = Face(BL[0], BL[1], XC, FY)
_nb = (NL[0] + 0.0, NL[1] - 1.0)
_nbl = math.hypot(*_nb)
NB = (_nb[0] / _nbl, _nb[1] / _nbl)
GU = GX - XC
TOWERS = []                                                      # (cx, cy, r, top, out bearing, kind)
TOWERS.append((XC + NB[0] * 1.2, FY + NB[1] * 1.2, 6.6, 16.5, math.atan2(NB[1], NB[0]), 'corner'))
for s_ in (-1, 1):
    TOWERS.append((GX + s_ * 9.6, FY - 1.8, 6.2, 19.5, -math.pi / 2, 'gate'))
TOWERS.append((14.5, FY - 0.8, 4.3, WH + 1.0, -math.pi / 2, 'cubo'))
for s in (17.0, 35.0, 53.0):
    TOWERS.append((XC + LD[0] * s + NL[0] * 0.8, FY + LD[1] * s + NL[1] * 0.8, 4.4, WH + 1.0, math.atan2(NL[1], NL[0]), 'cubo'))

for cx, cy, r, top, oa, kind in TOWERS:
    if kind == 'corner':
        cubo(cx, cy, r, top, oa, corbels=True, spread=math.radians(150))
    elif kind == 'gate':
        g = 0.0
        cubo(cx, cy, r, top, oa, rows=[4.5, 8.5, 12.5], spread=math.radians(150), g=g)
        rev(nm('avGateCourse'), DRESS, [(r - 0.2, top - 4.2), (r + 0.18, top - 4.2), (r + 0.18, top - 3.9), (r - 0.2, top - 3.9)], cx, cy, 0.0,
            segs=72, ring=True)
    else:
        cubo(cx, cy, r, top, oa)


def spans(f, extra=()):
    out = list(extra)
    for cx, cy, r, top, oa, kind in TOWERS + [(CX, CY, RC, Z1, 0.0, 'cimorro')]:
        dd = dof(f, cx, cy) + 0.4
        if abs(dd) < r:
            h = math.sqrt(r * r - dd * dd) - 0.35
            u = uof(f, cx, cy)
            if -h < u < f.L + h:
                out.append((u - h, u + h))
    return sorted(out)


def gaps(f, sp):
    out, u = [], 0.0
    for a, b in sp:
        if a > u + 1.5:
            out.append((u, min(a, f.L)))
        u = max(u, b)
    if f.L > u + 1.5:
        out.append((u, f.L))
    return out


WALK_SPOTS = []
for f, extra in ((FRONT, [(GU - 9.6, GU + 9.6)]), (LEFT, [])):
    segs_ = gaps(f, spans(f, extra))
    for ua, ub in segs_:
        parapet_run(f, ua, ub, WH)
        if ub - ua > 6.0:
            for k in range(1 if ub - ua < 12 else 2):
                u = ua + (ub - ua) * (k + 1) / (2 if ub - ua < 12 else 3)
                slit(f, u, ground_m(*f.xy(u, 2.0)) + 4.6, 0.24, 1.8, 0.8)
        if ub - ua > 4.0:
            WALK_SPOTS.append(f.xy((ua + ub) / 2, -1.7))
    if f is FRONT:
        f.holes.append(put(window_outline(4.4, 7.3, 'round'), GU, -0.3))       # the gateway through the wall
    f.build('granite', quad(0.0, -1.5, f.L, WH), WT)
    if f is FRONT:
        FRONT.holes = []
# the gateway's voussoirs and jambs, its leaves standing open against the passage's sides
voussoirs(FRONT, GU, 4.8, 2.21, 2.95, 11)
zj, k = 0.02, 0
while zj < 4.65:
    hh = min(0.62, 4.8 - zj)
    for s_ in (-1, 1):
        a, b = GU + s_ * 2.21, GU + s_ * (2.95 if k % 2 == 0 else 2.7)
        FRONT.prism('dress', quad(min(a, b), zj, max(a, b), zj + hh - 0.03), -0.04, 0.09)
    zj += hh
    k += 1
for s_ in (-1, 1):
    ul = GU + s_ * 2.2
    FRONT.prism('door', quad(min(ul, ul - s_ * 0.14), 0.0, max(ul, ul - s_ * 0.14), 4.7), -2.5, -0.35)
    for zz in (0.8, 2.4, 4.0):
        FRONT.prism('iron', quad(min(ul - s_ * 0.13, ul - s_ * 0.17), zz, max(ul - s_ * 0.13, ul - s_ * 0.17), zz + 0.08), -2.4, -0.45)

# ------------------------------------------------------------------ the Puerta del Alcázar: the arch between the towers, the gallery over it
BF = Face(GX - 7.2, FY - 5.0, GX + 7.2, FY - 5.0)
ZS, ZW = 10.4, 17.2
_arc = [(7.2 + 4.3 * math.cos(math.pi - math.pi * k / 16), ZS + 4.3 * math.sin(math.pi * k / 16)) for k in range(17)]
BF.build('granite', [(0.0, ZS)] + _arc + [(14.4, ZS), (14.4, ZW), (0.0, ZW)], 5.5)
voussoirs(BF, 7.2, ZS, 4.31, 5.05, 15)
for u in (3.0, 5.1, 7.2, 9.3, 11.4):
    for i, (dout, zz) in enumerate(((0.45, 15.7), (0.9, 16.2), (1.35, 16.7))):
        BF.prism('granite', quad(u - 0.4, zz, u + 0.4, zz + 0.5), -0.1, dout)
BF.prism('granite', quad(2.0, ZW - 0.02, 12.4, ZW + 1.25), 0.62, 1.32)
for u in (3.6, 5.95, 8.45, 10.8):
    x, y = BF.xy(u, 0.97)
    merlon(x, y, 0.0, ZW + 1.23, w=1.2, d=0.66, slit_=(u > 5 and u < 9))

# ------------------------------------------------------------------ the cimorro: the cathedral's apse built into the wall
def mullions(cx, cy, r, a, w, zb, zt, dep):
    """A drum window's stone mullion and transom, standing in its recess in front of the glass."""
    rm = r - dep * 0.55
    x, y = cx + rm * math.cos(a), cy + rm * math.sin(a)
    K.turned_box('dress', x, y, dep * 0.8, 0.13, zb, zt, a)
    zt_ = zb + (zt - zb) * 0.62
    K.turned_box('dress', x, y, dep * 0.8, w, zt_, zt_ + 0.12, a)


cim_holes = []
for adeg, zb in ((230, 5.5), (246, 9.6), (262, 5.5), (278, 9.6), (294, 5.5), (310, 9.6), (326, 5.5)):
    a = math.radians(adeg)
    if math.cos(a - CAMB) > 0.0:
        cim_holes.append((a, 0.26, zb, zb + 1.9, 0.9, 1))
for adeg in (254, 288):
    cim_holes.append((math.radians(adeg), 0.95, 12.2, 14.0, 0.6, 2))
drum('avCimorro', [GRANITE, SHADE, GLASS], CX, CY, RC, -1.5, Z1, cim_holes, segs=140)
for a, w, zb, zt, dep, back in cim_holes:
    c, s_ = math.cos(a), math.sin(a)
    if back == 1:
        K.relief('dress', CX + RC * c, CY + RC * s_, c, s_, -0.12, 0.1, [(-0.36, zt + 0.02), (0.36, zt + 0.02), (0.36, zt + 0.3), (-0.36, zt + 0.3)])
    else:
        K.relief('dress', CX + RC * c, CY + RC * s_, c, s_, -0.1, 0.12, put(band(w + 0.5, zt - zb + 0.25, w + 0.02, zt - zb + 0.01, 'rect'), 0.0, zb))
        mullions(CX, CY, RC, a, w, zb, zt, dep)
gc = ground_m(CX, CY - RC - 2.0)
rev('avCimorroFoot', GRANITE, [(0.0, -1.5), (RC + 1.2, -1.5), (RC + 1.2, gc + 0.4), (RC + 0.03, gc + 3.6), (0.0, gc + 3.6)], CX, CY, 0.0,
    segs=140, smooth_=[False, True, True, False])
_half = [(CX + RC * math.cos(math.pi + math.pi * k / 70), CY + RC * math.sin(math.pi + math.pi * k / 70)) for k in range(71)]
_bm = K.bm('granite')
_bm.faces.new([_bm.verts.new(PL.p(x, y, Z1)) for x, y in _half])
# its machicolated gallery: stepped corbels round the drum, the parapet standing out on them, the slots open between
A0, A1 = math.radians(186), math.radians(354)
n = int((A1 - A0) * RC / 1.6)
for k in range(n + 1):
    t = A0 + (A1 - A0) * k / n
    for i in range(3):
        out = 0.38 * (i + 1)
        rm = (RC - 0.25 + RC + out) / 2
        K.turned_box('dress', CX + rm * math.cos(t), CY + rm * math.sin(t), out + 0.25, 0.5, Z1 - 1.5 + 0.48 * i, Z1 - 1.02 + 0.48 * i, t)
ring('granite', CX, CY, RC + 0.45, RC + 1.12, Z1 - 0.1, Z1 + 1.3, A0, A1)
ring_merlons(CX, CY, RC + 0.785, Z1 + 1.28, A0 + 0.01, A1 - 0.01, d=0.62, w=1.2)
# the second tier: its drum with small windows, its crown
t2_holes = [(math.radians(a), 0.9, Z1 + 1.1, Z1 + 3.0, 0.5, 2) for a in (238, 270, 302)]
drum('avCimorro2', [GRANITE, SHADE, GLASS], CX, CY, R2, Z1 - 0.4, Z2, t2_holes, segs=110)
for a, w, zb, zt, dep, back in t2_holes:
    c, s_ = math.cos(a), math.sin(a)
    K.relief('dress', CX + R2 * c, CY + R2 * s_, c, s_, -0.1, 0.12, put(band(1.4, 2.15, 0.92, 1.91, 'round'), 0.0, zb))
    mullions(CX, CY, R2, a, w, zb, zt, dep)
rev('avCimorro2Deck', GRANITE, [(R2 - 0.02, Z2 - 0.3), (R2 - 0.02, Z2)], CX, CY, 0.0, segs=110)
ring('granite', CX, CY, R2 - 0.8, R2 + 0.04, Z2 - 0.25, Z2 + 1.15, math.radians(178), math.radians(362))
ring_merlons(CX, CY, R2 - 0.38, Z2 + 1.13, math.radians(178), math.radians(362), d=0.8)

# ------------------------------------------------------------------ the chevet over the cimorro: the apse's five sides with their windows and buttresses
APSE = [(CX + RA * math.cos(math.radians(180 + 36 * k)), CY + RA * math.sin(math.radians(180 + 36 * k))) for k in range(6)]
for k in range(5):
    f = Face(*APSE[k], *APSE[k + 1])
    gothic(f, f.L / 2, Z2 + 1.3, 1.3, 5.0, lights=2, dep=0.45)
    f.build('ashlar', quad(0.0, Z2 - 0.4, f.L, ZE), 0.9)
    f2 = Face(*APSE[k], *APSE[k + 1])
    f2.prism('ashlar', quad(0.0, ZE - 0.25, f2.L, ZE + 1.05), -0.6, 0.04)
    x, y = f2.xy(f2.L / 2, -0.28)
    merlon(x, y, math.atan2(f2.uy, f2.ux), ZE + 1.03, w=1.1, d=0.6, role='ashlar')
for k in range(1, 5):
    a = math.radians(180 + 36 * k)
    x, y = APSE[k]
    K.buttress(x, y, math.cos(a), math.sin(a), 0.8, 1.1, ZE - 1.2, steps=2, role='ashlar', z0=Z2 - 0.3)
    K.pinnacle(x + math.cos(a) * 0.65, y + math.sin(a) * 0.65, ZE - 1.2, 4.6, 0.8, shaft='ashlar', top='dress', crockets='dress')

# ------------------------------------------------------------------ the choir behind it: the terrace over the ambulatory, the clerestory
CH = Face(AX0, TY0 + 0.3, AX0, CY)                                # the ambulatory's south wall, facing out of the town's side
for u in (4.6, 11.6):
    gothic(CH, u, 6.5, 1.6, 4.6, lights=2, dep=0.45)
CH.build('ashlar', quad(0.0, -1.5, CH.L, Z1), 1.2)
for u in (8.1, 1.0):
    x, y = CH.xy(u)
    K.buttress(x, y, -1.0, 0.0, 1.2, 1.8, Z1 - 1.5, steps=2, role='ashlar', z0=-1.0)
parapet_run(Face(AX0, TY0 + 0.3, AX0, CY + 0.6), 0.0, CH.L - 0.6, Z1, d0=-0.8, d1=0.04, role='ashlar', slits=False)
K.box('ashlar', AX0 + 1.15, CY, AX1 - 0.02, TY0 + 0.3, -1.5, Z1 - 0.06)
CC = Face(CX - RA, TY0 + 0.3, CX - RA, CY)                         # the choir's clerestory
gothic(CC, 5.2, 19.3, 1.8, 5.8, lights=2)
CC.build('ashlar', quad(0.0, Z1 - 0.3, CC.L, ZE), 1.0)
parapet_run(Face(CX - RA, TY0 + 0.3, CX - RA, CY), 0.0, CC.L, ZE, d0=-0.7, d1=0.04, role='ashlar', slits=False)
parapet_run(Face(CX + RA, CY, CX + RA, TY0 + 0.3), 0.0, CC.L, ZE, d0=-0.7, d1=0.04, role='ashlar', slits=False)

# ------------------------------------------------------------------ the transept: the south front with its portal, great window, rose and coped gable
TF = Face(TX0, TY1, TX0, TY0)
portal(TF, 5.0, 0.0, 2.4, 5.0, orders=3)
gothic(TF, 5.0, 9.8, 3.2, 7.6, lights=3, dep=0.5)
rose(TF, 5.0, 22.8, 1.7)
TF.build('ashlar', [(0.0, -1.5), (10.02, -1.5), (10.02, ZE + 0.35), (5.0, ZR + 0.55), (0.0, ZE + 0.35)], 1.6)
TG = Face(TX0, TY1, TX0, TY0)
for p, q in (((-0.1, ZE + 0.25), (5.0, ZR + 0.65)), ((5.0, ZR + 0.65), (10.12, ZE + 0.25))):
    strip(TG, 'dress', p, q, 0.42, -1.7, 0.16)
TG.prism('dress', quad(4.85, ZR + 0.6, 5.15, ZR + 2.2), -0.95, -0.65)
TG.prism('dress', quad(4.4, ZR + 1.55, 5.6, ZR + 1.83), -0.95, -0.65)
TG.prism('dress', quad(0.0, ZE - 0.35, 10.02, ZE - 0.05), -0.1, 0.22)
for u in (0.6, 9.4):
    x, y = TG.xy(u)
    K.buttress(x, y, -1.0, 0.0, 1.3, 1.9, ZE - 2.5, steps=3, role='ashlar', z0=-1.0)
    K.pinnacle(x - 1.0, y, ZE - 2.5, 5.6, 1.1, shaft='ashlar', top='dress', crockets='dress')
TS = Face(TX0, TY0, TX1, TY0)                                       # the transept's east side
gothic(TS, 2.25, 4.8, 1.4, 4.6, lights=1, dep=0.4)
gothic(TS, 7.6, 18.4, 1.9, 6.0, lights=2)
gothic(TS, 26.4, 18.4, 1.9, 6.0, lights=2)
TS.build('ashlar', [(0.02, -1.5), (4.8, -1.5), (4.8, Z1 - 0.3), (32.0, Z1 - 0.3), (32.0, ZE), (0.02, ZE)], 1.0)
x, y = TS.xy(0.75)
K.buttress(x, y, 0.0, -1.0, 1.3, 1.9, ZE - 2.5, steps=3, role='ashlar', z0=-1.0)
for ua, ub in ((0.0, 10.6), (21.4, 32.0)):
    parapet_run(Face(TX0, TY0, TX1, TY0), ua, ub, ZE, d0=-0.7, d1=0.04, role='ashlar', slits=False)
K.box('ashlar', TX0 + 1.55, TY0 + 0.95, TX1 - 0.02, TY1 - 0.02, -1.5, ZE - 0.1)

# ------------------------------------------------------------------ the nave: the south aisle with its buttresses and flyers, the clerestory, the towers
NA = Face(AX0, TWY, AX0, TY1 - 0.2)
BAYS = [TWY - 20.5 * k / 3 for k in range(4)]                     # y of the bays' edges, west to east
for k in range(3):
    gothic(NA, (TWY - (BAYS[k] + BAYS[k + 1]) / 2), 6.3, 2.0, 5.0, lights=2)
NA.build('ashlar', quad(0.0, -1.5, NA.L, ZA), 1.0)
FLY = [BAYS[1], BAYS[2]]
parapet_run(Face(AX0, TWY, AX0, TY1), 0.0, TWY - TY1, ZA, d0=-0.7, d1=0.04, role='ashlar', slits=False,
            skip=[TWY - y for y in FLY])
for y in FLY:
    K.buttress(AX0, y, -1.0, 0.0, 1.3, 2.0, ZA + 1.0, steps=2, role='ashlar', z0=-1.0)
    K.box('ashlar', AX0 - 1.75, y - 0.62, AX0 - 0.25, y + 0.62, ZA + 0.9, ZA + 3.2)
    K.pinnacle(AX0 - 1.0, y, ZA + 3.2, 4.2, 1.05, shaft='ashlar', top='dress', crockets='dress')
    K.flying_buttress(AX0 - 0.6, y, ZA + 2.3, CX - RA, y, ZE - 4.2, w=0.75, thick=0.9, drop=2.6, role='ashlar')
    K.buttress(CX - RA, y, -1.0, 0.0, 1.0, 0.6, ZE - 0.6, steps=1, role='ashlar', z0=ZA + 2.0)
    K.pinnacle(CX - RA - 0.3, y, ZE - 0.6, 4.0, 0.9, shaft='ashlar', top='dress', crockets='dress')
K.box('ashlar', AX0 + 0.95, TY1 - 0.3, CX - RA + 0.3, TWY + 0.3, -1.5, ZA - 0.1)
NC = Face(CX - RA, TWY, CX - RA, TY1)
for k in range(3):
    gothic(NC, TWY - (BAYS[k] + BAYS[k + 1]) / 2, 18.9, 2.0, 5.6, lights=2)
NC.build('ashlar', quad(0.0, ZA - 0.4, NC.L, ZE), 1.0)
parapet_run(Face(CX - RA, TWY, CX - RA, TY1), 0.0, TWY - TY1, ZE, d0=-0.7, d1=0.04, role='ashlar', slits=False,
            skip=[TWY - y for y in FLY])
parapet_run(Face(CX + RA, TY1, CX + RA, TWY), 0.0, TWY - TY1, ZE, d0=-0.7, d1=0.04, role='ashlar', slits=False)
K.box('ashlar', CX - RA + 0.95, CY - 0.2, CX + RA - 0.02, WF, -1.5, ZE - 0.1)
K.box('ashlar', CX + RA - 0.3, TY1 - 0.3, AX1, TWY + 0.3, -1.5, ZA - 0.1)


def square_tower(x0, y0, x1, y1, top, stages, name):
    """A square tower's two faces seen, with the openings `stages` puts into each, its core."""
    fx = Face(x0, y1, x0, y0)                                      # facing west... the plan's -x
    fy = Face(x0, y0, x1, y0)                                      # facing the plan's -y
    for f, last in ((fx, True), (fy, False)):
        stages(f)
        u0 = 0.0 if last else 0.02
        u1 = f.L + 0.02 if last else f.L
        f.build('ashlar', quad(u0, -1.5, u1, top), 1.2)
    K.box('ashlar', x0 + 1.15, y0 + 1.15, x1 - 0.02, y1 - 0.02, -1.5, top - 0.05)
    return fx, fy


def south_stages(f):
    if f.ux == 0.0:                                                # the face to the plan's -x
        gothic(f, 5.0, 3.6, 1.3, 3.4, lights=1, dep=0.4)
        slit(f, 5.0, 9.2, 0.26, 1.9, 0.8)
        gothic(f, 5.0, 15.6, 1.6, 4.4, lights=2)
    else:
        gothic(f, 6.0, 18.2, 1.3, 3.4, lights=1, dep=0.4)


square_tower(STX0, TWY, STX1, WF, ZTS, south_stages, 'south')
for f in (Face(STX0, WF, STX0, TWY), Face(STX0, TWY, STX1, TWY)):
    f.prism('dress', quad(0.0, 14.25, f.L + 0.05, 14.6), -0.1, 0.16)
for f in (Face(STX0, TWY, STX1, TWY), Face(STX1, TWY, STX1, WF), Face(STX1, WF, STX0, WF), Face(STX0, WF, STX0, TWY)):
    parapet_run(f, 0.0, f.L, ZTS, d0=-0.75, d1=0.06, role='ashlar', step=2.5)
    f.prism('dress', quad(0.0, ZTS - 0.6, f.L, ZTS - 0.32), -0.1, 0.2)


def north_stages(f):
    if f.ux == 0.0:
        for u in (3.0, 7.0):
            gothic(f, u, 29.6, 1.5, 5.0, lights=1, dep=1.1, back='shade')
    else:
        gothic(f, 4.75, 19.0, 1.5, 4.4, lights=2)
        for u in (2.75, 6.75):
            gothic(f, u, 29.6, 1.5, 5.0, lights=1, dep=1.1, back='shade')


NFX, NFY = square_tower(NTX0, TWY, NTX1, WF, ZTN, north_stages, 'north')
_bells = []
for f, us in ((Face(NTX0, WF, NTX0, TWY), (3.0, 7.0)), (Face(NTX0, TWY, NTX1, TWY), (2.75, 6.75))):
    for u in us:
        x, y = f.xy(u, -0.75)
        _bells.append(rev(nm('avBell'), BRONZE, [(0.0, 0.0), (0.62, 0.0), (0.66, 0.12), (0.5, 0.35), (0.42, 0.85), (0.3, 1.05), (0.0, 1.1)],
                          x, y, 30.6, segs=24, smooth_=True))
for f in (Face(NTX0, WF, NTX0, TWY), Face(NTX0, TWY, NTX1, TWY)):
    for zc in (14.6, 24.6, 28.5):
        f.prism('dress', quad(0.0, zc - 0.17, f.L + 0.05, zc + 0.17), -0.1, 0.18)
for f in (Face(NTX0, TWY, NTX1, TWY), Face(NTX1, TWY, NTX1, WF), Face(NTX1, WF, NTX0, WF), Face(NTX0, WF, NTX0, TWY)):
    f.prism('dress', quad(0.0, ZTN - 0.55, f.L, ZTN - 0.2), -0.1, 0.25)
    f.prism('dress', quad(0.0, ZTN - 0.2, f.L, ZTN + 0.05), -0.1, 0.45)
    f.prism('ashlar', quad(0.0, ZTN, f.L, ZTN + 1.3), -0.6, 0.12)
    for k in range(1, int(f.L / 0.95)):
        x, y = f.xy(k * f.L / int(f.L / 0.95), -0.24)
        K.blob('dress', x, y, ZTN + 1.55, 0.26)
for x, y, sx, sy in ((NTX0, TWY, -1, -1), (NTX1, TWY, 1, -1), (NTX1, WF, 1, 1), (NTX0, WF, -1, 1)):
    K.pinnacle(x - sx * 0.55, y - sy * 0.55, ZTN + 1.2, 5.2, 1.1, shaft='ashlar', top='dress', crockets='dress')
    z = 15.0
    while z < ZTN - 0.8:
        K.blob('dress', x + sx * 0.1, y + sy * 0.1, z, 0.24)
        z += 0.78

# ------------------------------------------------------------------ the cathedral's roofs in tile courses
CATH = Local(0.0, 0.0, 0.0, [TILEY, RIDGE, TILESX[0], TILEC])
CATH.along_v(0, roof_prof(CX - RA + 0.6, CX + RA - 0.6, ZE + 0.05, CX, ZR, 9), CY - 0.4, WF + 0.3)
CATH.along_v(1, ridge_prof(CX, ZR), CY - 0.4, WF + 0.3)
CATH.along_u(2, roof_prof(TY0 + 0.6, TY1 - 0.6, ZE + 0.05, (TY0 + TY1) / 2, ZR, 9), TX0 + 0.6, TX1 + 0.3)
CATH.along_u(1, ridge_prof((TY0 + TY1) / 2, ZR), TX0 + 0.6, TX1 + 0.3)
CATH.along_v(0, lean_prof(AX0 + 0.75, ZA + 0.05, CX - RA + 0.08, ZA + 3.6, 6), TY1, TWY)
CATH.along_v(0, lean_prof(AX1 - 0.75, ZA + 0.05, CX + RA - 0.08, ZA + 3.6, 6), TY1, TWY)
_apse_out = [(CX + (RA - 0.6) * math.cos(math.radians(180 + 36 * k)), CY + (RA - 0.6) * math.sin(math.radians(180 + 36 * k))) for k in range(6)]
coursed_cone(CATH, 3, _apse_out, (CX, CY), ZE + 0.05, ZR, 7)
CATH.build('avCathedralRoofs')
for k in range(1, 5):
    x, y = _apse_out[k]
    beam('ridge', (x, y, ZE + 0.2), (CX, CY, ZR + 0.12), 0.24)

# ------------------------------------------------------------------ the old town: streets, then houses along them, then into the gaps
STREETS = [
    ([(GX, -38.0), (-8.5, -29.0), (-12.0, -19.0), (-10.5, -8.0), (-14.0, 3.0), (-13.0, 14.0), (-17.0, 26.0), (-15.0, 38.0), (-20.0, 52.0),
      (-18.0, 68.0)], 5.0),
    ([(-52.0, -9.0), (-37.0, -5.0), (-24.0, -8.5), (-10.5, -8.0), (0.0, -4.0), (11.0, -7.0)], 4.2),
    ([(11.5, -37.0), (12.0, -25.0), (10.5, -13.0), (11.0, -2.0), (13.0, 10.0), (15.0, 20.0)], 4.5),
    ([(-62.0, 22.0), (-46.0, 15.0), (-30.0, 17.0), (-13.0, 14.0), (-1.0, 20.0), (9.0, 22.5), (16.0, 24.0)], 4.2),
    ([(-56.0, 44.0), (-36.0, 41.0), (-17.0, 38.0), (-3.0, 44.0), (12.0, 40.0), (27.0, 37.0), (43.0, 39.0), (62.0, 34.0)], 4.2),
    ([(28.0, 37.0), (26.0, 50.0), (30.0, 66.0)], 4.0),
    ([(52.5, -36.0), (52.0, -22.0), (53.0, -8.0), (52.5, 6.0), (51.5, 20.0)], 4.0),
]
SEGS = []
for pts, w in STREETS:
    for a, b in zip(pts, pts[1:]):
        SEGS.append((a[0], a[1], b[0], b[1], w / 2))


def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def street_gap(x, y):
    return min(seg_d(x, y, ax, ay, bx, by) - hw for ax, ay, bx, by, hw in SEGS)


KEEP = [(13.0, 52.0, -46.0, -9.0), (15.5, 50.0, -12.0, 21.0), (18.0, 46.0, 18.0, 28.5)]


def town_ok(x, y):
    if outside(x, y) > -(WT + 3.4) or math.hypot(x, y) > REACH_M - 3.5:
        return False
    if any(x0 < x < x1 and y0 < y < y1 for x0, x1, y0, y1 in KEEP):
        return False
    return street_gap(x, y) > 0.15


def frame_pts(O, th, W, D):
    ux, uy = math.cos(th), math.sin(th)
    vx, vy = -uy, ux
    ox, oy = O
    return [(ox, oy), (ox + ux * W, oy + uy * W), (ox + ux * W + vx * D, oy + uy * W + vy * D), (ox + vx * D, oy + vy * D)]


def quad_pts(C):
    pts = []
    for k in range(4):
        (ax, ay), (bx, by) = C[k], C[(k + 1) % 4]
        for t in (0.0, 0.25, 0.5, 0.75):
            pts.append((ax + (bx - ax) * t, ay + (by - ay) * t))
    return pts + [(sum(p[0] for p in C) / 4, sum(p[1] for p in C) / 4)]


def sat(A, B, gap):
    for P in (A, B):
        for k in range(4):
            (ax, ay), (bx, by) = P[k], P[(k + 1) % 4]
            nx, ny = by - ay, ax - bx
            L = math.hypot(nx, ny)
            nx, ny = nx / L, ny / L
            pa = [x * nx + y * ny for x, y in A]
            pb = [x * nx + y * ny for x, y in B]
            if max(pa) + gap <= min(pb) or max(pb) + gap <= min(pa):
                return False
    return True


def in_quad(x, y, C, m=0.0):
    for k in range(4):
        (ax, ay), (bx, by) = C[k], C[(k + 1) % 4]
        L = math.hypot(bx - ax, by - ay)
        if ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / L < -m:
            return False
    return True


HOUSES = []


def try_house(O, th, W, D, **kw):
    C = frame_pts(O, th, W, D)
    if not all(town_ok(x, y) for x, y in quad_pts(C)):
        return False
    cx, cy = sum(p[0] for p in C) / 4, sum(p[1] for p in C) / 4
    rad = 0.5 * math.hypot(W, D)
    for H in HOUSES:
        if math.hypot(cx - H['cx'], cy - H['cy']) < rad + H['rad'] + 0.1 and sat(C, H['C'], 0.06):
            return False
    HOUSES.append(dict(C=C, O=O, th=th, W=W, D=D, cx=cx, cy=cy, rad=rad, **kw))
    return True


def street_at(pts, cum, s):
    s = max(0.0, min(cum[-1], s))
    for k in range(len(pts) - 1):
        if s <= cum[k + 1] or k == len(pts) - 2:
            t = (s - cum[k]) / (cum[k + 1] - cum[k])
            (ax, ay), (bx, by) = pts[k], pts[k + 1]
            return ax + (bx - ax) * t, ay + (by - ay) * t


def frontage(pts, width, side, s, W):
    """The frame of a house fronting a street at arclength s, on its left (side 1) or right (-1)."""
    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    p0, p1 = street_at(pts, cum, s), street_at(pts, cum, s + W)
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    if L < W * 0.8:
        return None
    T = ((p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L)
    Lv = (-T[1], T[0])
    off = width / 2 + 0.5
    if side > 0:
        return (p0[0] + Lv[0] * off, p0[1] + Lv[1] * off), math.atan2(T[1], T[0]), cum[-1]
    return (p0[0] + T[0] * W - Lv[0] * off, p0[1] + T[1] * W - Lv[1] * off), math.atan2(-T[1], -T[0]), cum[-1]


# the two noble palaces first, each with its battlemented tower
for si, side, s, W, D in ((1, 1, 12.0, 14.0, 12.5), (0, -1, 47.5, 13.0, 12.0)):
    pts, w = STREETS[si]
    fr = frontage(pts, w, side, s, W)
    if fr:
        try_house(fr[0], fr[1], W, D, door=True, kind='palace')
hr0 = random.Random(77)
for si, (pts, w) in enumerate(STREETS):
    for side in (1, -1):
        s = hr0.uniform(0.0, 2.0)
        while True:
            W = hr0.uniform(6.5, 10.5)
            fr = frontage(pts, w, side, s, W)
            if fr is None:
                if s > 5.0:
                    break
                s += 1.0
                continue
            placed = False
            for D in (hr0.uniform(9.5, 12.5), 8.0, 6.5):
                if try_house(fr[0], fr[1], W, D, door=True, kind='house'):
                    placed = True
                    break
            s += (W + 0.06) if placed else 1.0
            if s > fr[2]:
                break
# then into the gaps behind, turned to the nearest street
for j in range(-17, 18):
    for i in range(-17, 18):
        x, y = i * 4.4 + hr0.uniform(-1.0, 1.0), j * 4.4 + hr0.uniform(-1.0, 1.0)
        if not town_ok(x, y) or any(in_quad(x, y, H['C']) for H in HOUSES):
            continue
        best = min(SEGS, key=lambda s_: seg_d(x, y, *s_[:4]))
        th = math.atan2(best[3] - best[1], best[2] - best[0]) + (math.pi / 2 if hr0.random() < 0.3 else 0.0)
        for W, D in ((hr0.uniform(8.0, 10.0), hr0.uniform(8.5, 11.0)), (7.0, 8.0), (6.0, 6.5)):
            ux, uy = math.cos(th), math.sin(th)
            vx, vy = -uy, ux
            if try_house((x - ux * W / 2 - vx * D / 2, y - uy * W / 2 - vy * D / 2), th, W, D, door=False, kind='house'):
                break
print('AVILA houses', len(HOUSES))


def party_wall(f, H):
    for t in (0.25, 0.5, 0.75):
        x, y = f.xy(f.L * t, 0.45)
        for O in HOUSES:
            if O is not H and math.hypot(x - O['cx'], y - O['cy']) < O['rad'] + 0.5 and in_quad(x, y, O['C'], 0.05):
                return True
    return False


def quoin_run(f, u_end, at_end, ext, top):
    """Granite quoins up a corner of face f, long and short in turn."""
    z, k = -0.3, 0
    while z < top - 0.5:
        q = 0.7 if (k + (0 if at_end else 1)) % 2 == 0 else 0.42
        if at_end:
            f.prism('hg', quad(u_end - q, z, u_end + ext, z + 0.46), -0.25, 0.06)
        else:
            f.prism('hg', quad(u_end - ext, z, u_end + q, z + 0.46), -0.25, 0.06)
        z += 0.5
        k += 1


def arms(f, u, z):
    """A coat of arms over a palace's door: the shield on its moulded panel, the crest over it."""
    f.prism('dress', quad(u - 0.85, z - 0.1, u + 0.85, z + 1.75), -0.02, 0.08)
    f.prism('hg', [(u - 0.55, z + 1.45), (u + 0.55, z + 1.45), (u + 0.55, z + 0.55), (u, z + 0.05), (u - 0.55, z + 0.55)], 0.0, 0.18)
    x, y = f.xy(u, 0.12)
    K.blob('dress', x, y, z + 1.78, 0.34, 0.8)


def house(H):
    hr = random.Random(H['seed'])
    C, th, W, D, fl = H['C'], H['th'], H['W'], H['D'], H['fl']
    sh0, sh = H['sh0'], H['sh']
    wall = H['wall']
    palace = H['kind'] == 'palace'
    hip = H['roof'] == 'hip'
    e = sh0 + sh * (fl - 1) + 0.25
    H['e'] = e
    sl = 0.52
    apex = e + sl * D / 2
    faces = [Face(*C[k], *C[(k + 1) % 4]) for k in range(4)]
    vis = [f.seen(0.12) for f in faces]
    party = [vis[k] and party_wall(faces[k], H) for k in range(4)]
    plated = [vis[k] and not party[k] for k in range(4)]
    tower_u = {0: (-1.0, 6.4), 3: (D - 6.4, D + 1.0)} if palace else {}
    for k in range(4):
        if not plated[k]:
            continue
        f = faces[k]
        L = f.L
        u0 = 0.02 if plated[k - 1] else 0.0
        u1 = L + 0.02 if plated[(k + 1) % 4] else L
        gable = (k % 2 == 1) and not hip
        front = k == 0
        n = max(1, round((L - 0.8) / (3.2 if palace else 2.7))) if front else max(1, int((L - 1.2) / 3.0))
        us = [(i + 0.5) * L / n for i in range(n)]
        if k in tower_u:
            us = [u for u in us if not (tower_u[k][0] - 0.9 < u < tower_u[k][1] + 0.9)]
        dk = None
        if front and H['door'] and us:
            dk = us[len(us) // 2] if palace else us[hr.randrange(len(us))]
        cut = []
        for u in us:
            if u == dk:
                if palace:
                    doorway(f, u, 0.0, 2.2, 3.9, 'round', vous=True)
                    arms(f, u, 4.75)
                    cut.append((u - 1.8, u + 1.8))
                elif wall == 'hg' or hr.random() < 0.35:
                    doorway(f, u, 0.0, 1.5, 3.0, 'round', vous=True)
                    cut.append((u - 1.45, u + 1.45))
                else:
                    doorway(f, u, 0.0, 1.35, 2.6, 'rect')
                    cut.append((u - 1.0, u + 1.0))
            elif front or hr.random() < 0.7:
                window(f, u, 1.15, 0.95, 1.45, reja=hr.random() < 0.75)
        if wall != 'hg':
            a = u0
            for c0, c1 in sorted(cut) + [(u1, u1)]:
                if c0 - a > 0.2:
                    f.prism('hg', quad(a, -0.6, c0, 0.72), -0.1, 0.07)
                a = c1
        for j in range(1, fl):
            zf = sh0 + sh * (j - 1)
            if H['courses']:
                f.prism('dress', quad(u0, zf - 0.12, u1, zf + 0.1), -0.08, 0.1)
            for u in us:
                if hr.random() < (0.34 if front else 0.12):
                    window(f, u, zf + 0.06, 1.0, 2.3, sill=False, hood=palace)
                    balcony(f, u, zf + 0.06, 1.6)
                else:
                    window(f, u, zf + 0.75, 1.0, 1.6, hood=palace)
        if gable and apex - e > 1.7:
            window(f, L / 2, e + 0.2, 0.7, 0.95, fw=0.12)
        f.prism('dress', quad(u0, e - 0.42, u1, e - 0.14), -0.08, 0.24)
        if H['quoins']:
            if plated[(k + 1) % 4]:
                quoin_run(f, L, True, 0.05, e - 0.4)
            elif not vis[(k + 1) % 4]:
                quoin_run(f, L, True, 0.0, e - 0.4)
            if plated[k - 1]:
                quoin_run(f, 0.0, False, 0.04, e - 0.4)
            elif not vis[k - 1]:
                quoin_run(f, 0.0, False, 0.0, e - 0.4)
        if gable:
            outline = [(u0, -0.6), (u1, -0.6), (u1, e - 0.08), (L / 2, apex - 0.17), (u0, e - 0.08)]
        else:
            outline = quad(u0, -0.6, u1, e - 0.08)
        f.build(wall, outline, 0.45)
    # the core behind the faces
    ins = [0.4 if plated[k] else 0.02 for k in range(4)]
    ux, uy = math.cos(th), math.sin(th)
    vx, vy = -uy, ux
    ox, oy = H['O']
    P = lambda u, v, z: PL.p(ox + ux * u + vx * v, oy + uy * u + vy * v, z)
    if hip:
        prof = [(ins[0], -0.6), (D - ins[2], -0.6), (D - ins[2], e - 0.1), (ins[0], e - 0.1)]
    else:
        prof = [(ins[0], -0.6), (D - ins[2], -0.6), (D - ins[2], e - 0.1), (D / 2, apex - 0.26), (ins[0], e - 0.1)]
    bm = K.bm(wall)
    add_prism(bm, [bm.verts.new(P(ins[3], v, z)) for v, z in prof], [bm.verts.new(P(W - ins[1], v, z)) for v, z in prof])
    # the roof in tile courses, its ridge, a chimney
    loc = Local(ox, oy, th, [TILESX[H['tile']], RIDGE, ROLES[wall], DRESS])
    if hip:
        rise = sl * (min(W, D) / 2 + 0.45)
        hip_courses(loc, 0, -0.45, -0.45, W + 0.45, D + 0.45, e - 0.06, rise, max(5, int(rise / 0.42)))
        ztop = e - 0.06 + rise
    else:
        n = max(5, round((D / 2 + 0.45) * math.hypot(1.0, sl) / 0.62))
        loc.along_u(0, roof_prof(-0.45, D + 0.45, e - 0.45 * sl, D / 2, apex, n), -0.3, W + 0.3)
        loc.along_u(1, ridge_prof(D / 2, apex), -0.3, W + 0.3)
        ztop = apex
    if hr.random() < 0.6:
        cu = W * hr.uniform(0.2, 0.8)
        cv = D / 2 + 0.75
        zb = ztop - 1.6
        loc.box(2, cu - 0.38, cv - 0.38, cu + 0.38, cv + 0.38, zb, ztop + 1.15)
        loc.box(3, cu - 0.5, cv - 0.5, cu + 0.5, cv + 0.5, ztop + 1.15, ztop + 1.33)
        loc.box(3, cu - 0.16, cv - 0.16, cu + 0.16, cv + 0.16, ztop + 1.33, ztop + 1.62)
    loc.build(nm('avRoof'))
    if palace:
        palace_tower(H, P, ux, uy, vx, vy)


def palace_tower(H, P, ux, uy, vx, vy):
    ox, oy = H['O']
    Q = lambda u, v: (ox + ux * u + vx * v, oy + uy * u + vy * v)
    s = 6.4
    zt = H['e'] + 6.8
    C = [Q(-0.6, -0.6), Q(s - 0.6, -0.6), Q(s - 0.6, s - 0.6), Q(-0.6, s - 0.6)]
    faces = [Face(*C[k], *C[(k + 1) % 4]) for k in range(4)]
    plated = [f.seen(0.1) for f in faces]
    for k, f in enumerate(faces):
        if not plated[k]:
            continue
        L = f.L
        u0 = 0.02 if plated[k - 1] else 0.0
        u1 = L + 0.02 if plated[(k + 1) % 4] else L
        window(f, L / 2, zt - 4.4, 0.95, 1.7, 'round', hood=True)
        slit(f, L / 2, zt - 9.2, 0.22, 1.5, 0.6)
        if zt - 13.0 > 2.0:
            slit(f, L / 2, zt - 13.0, 0.22, 1.5, 0.6)
        f.prism('dress', quad(u0, zt - 2.3, u1, zt - 2.0), -0.08, 0.14)
        f.build('hg', quad(u0, -0.6, u1, zt), 0.8)
    ins = [0.75 if plated[k] else 0.02 for k in range(4)]
    bm = K.bm('hg')
    prof = [(-0.6 + ins[0], -0.6), (s - 0.6 - ins[2], -0.6), (s - 0.6 - ins[2], zt - 0.05), (-0.6 + ins[0], zt - 0.05)]
    add_prism(bm, [bm.verts.new(P(-0.6 + ins[3], v, z)) for v, z in prof], [bm.verts.new(P(s - 0.6 - ins[1], v, z)) for v, z in prof])
    for f in faces:
        f2 = Face(f.ax, f.ay, *f.xy(f.L))
        f2.prism('hg', quad(0.0, zt - 0.25, f2.L, zt + 1.1), -0.65, 0.04)
        a = math.atan2(f2.uy, f2.ux)
        for t in (0.27, 0.73):
            x, y = f2.xy(f2.L * t, -0.3)
            merlon(x, y, a, zt + 1.08, w=1.15, d=0.62, slit_=(t > 0.5), role='hg')


for k, H in enumerate(HOUSES):
    hr = random.Random(500 + k)
    H['seed'] = 900 + k
    if H['kind'] == 'palace':
        H.update(fl=3, sh0=4.4, sh=3.9, wall='hg', roof='hip', courses=True, quoins=False, tile=1)
    else:
        H.update(fl=hr.choice((2, 2, 3, 3, 3)), sh0=3.8, sh=3.1, wall='hg' if hr.random() < 0.28 else f'p{hr.randrange(len(PLASTERS))}',
                 roof='hip' if hr.random() < 0.18 else 'gable', courses=hr.random() < 0.45, quoins=hr.random() < 0.6,
                 tile=hr.randrange(len(TILESX)))
for H in HOUSES:
    house(H)

# ------------------------------------------------------------------ the plaza: its lamps
for x, y in ((GX - 13.0, FY - 9.0), (GX + 12.0, FY - 9.0), (GX - 19.0, FY - 21.0), (GX + 17.0, FY - 21.0)):
    K.lamp(x, y, 4.2, role='iron')
    K.box('iron', x - 0.18, y - 0.18, x + 0.18, y + 0.18, 0.0, 0.5)

K.build(ROLES)

# ------------------------------------------------------------------ the hill outside: granite boulders, grouped trees; trees in the town's yards
GREENS = ('#4d7a37', '#5a8a3f', '#44703a')


def m_left(x, y):
    xm, ym = x / S, y / S
    return min(d_left(xm, ym) - 8.0, s_left(xm, ym) - 12.0, -d_front(xm, ym) - 4.0) / 8.0


def m_right(x, y):
    xm, ym = x / S, y / S
    return min(d_front(xm, ym) - 8.0, xm - 40.0) / 8.0


def m_corner(x, y):
    xm, ym = x / S, y / S
    return min(outside(xm, ym) - 9.0, plaza_out(xm, ym) - 5.0, -xm - 38.0) / 6.0


def keep_clear(x, y, r):
    xm, ym, rm = x / S, y / S, r / S
    return plaza_out(xm, ym) < 2.0 + rm or outside(xm, ym) < 6.5 + rm


wood(land, area=m_left, kind='broadleaf', size=0.055, cap=34, seed=21, colours=GREENS, gaps=0.2, avoid=keep_clear)
wood(land, area=m_right, kind='broadleaf', size=0.052, cap=12, seed=23, colours=GREENS, gaps=0.15, avoid=keep_clear)
wood(land, area=m_corner, kind='broadleaf', size=0.045, cap=7, seed=27, colours=GREENS, gaps=0.1, avoid=keep_clear)

rr_ = random.Random(31)
BOULDERS = []
for _ in range(4000):
    if len(BOULDERS) >= 7:
        break
    x, y = rr_.uniform(-REACH_M, REACH_M), rr_.uniform(-REACH_M, REACH_M)
    if outside(x, y) < 7.5 or plaza_out(x, y) < 5.0 or math.hypot(x, y) > REACH_M - 5.0 or not land.clear(x * S, y * S, 0.06):
        continue
    if any(math.hypot(x - bx, y - by) < 12.0 for bx, by in BOULDERS):
        continue
    BOULDERS.append((x, y))
blobs = []
for bx, by in BOULDERS:
    for _ in range(rr_.randint(3, 5)):
        x, y = bx + rr_.uniform(-2.5, 2.5), by + rr_.uniform(-2.5, 2.5)
        r = rr_.uniform(0.7, 1.7)
        if math.hypot(x, y) + r > REACH_M - 3.0:
            continue
        blobs.append((PL.p(x, y, ground_m(x, y) + r * 0.2), r * S, rr_.uniform(0.55, 0.8)))
        land.occupy(x * S, y * S, r * S)
if blobs:
    blob_cloud('avBoulders', ROCK, blobs, subdivisions=2)

# the hill strip before the south wall and the corner tower: grouped trees, low shrubs and more granite boulders
def free(x, y, r):
    """Nothing else stands within reach of (x, y) metres: the woods' trees and what this strip has set down already."""
    tx, ty, tr = x * S, y * S, r * S
    cx, cy = int(math.floor(tx / 0.1)), int(math.floor(ty / 0.1))
    return not any(math.hypot(tx - ox, ty - oy) < 0.8 * (tr + orr) for i in (-1, 0, 1) for j in (-1, 0, 1)
                   for ox, oy, orr in land.taken.get((cx + i, cy + j), ()))


def strip_ok(x, y, near, r):
    return (outside(x, y) > near + r and plaza_out(x, y) > 3.0 + r and (d_left(x, y) > 0.0 or x < GX - 16.0)
            and math.hypot(x, y) + r < REACH_M - 1.5 and free(x, y, r))


def leaf_mats(prefix, cols):
    return [material(nm(prefix), c, 0.85, vary=scenery._shade(c, 0.9), vary_scale=40.0, bump=0.35, bump_scale=120.0) for c in cols]


sr = random.Random(41)
STRIP_TREES = leaf_mats('avStripTree', GREENS)
crowns = [[] for _ in GREENS]
TK = Kit(PL)
groups = 0
for _ in range(6000):
    if groups >= 7:
        break
    x, y = sr.uniform(-REACH_M, REACH_M), sr.uniform(-REACH_M, REACH_M)
    if not strip_ok(x, y, 5.0, 2.0):
        continue
    groups += 1
    a0, n = sr.uniform(0, 2 * math.pi), sr.randint(2, 3)
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        o = sr.uniform(1.9, 2.5) if n > 1 else 0.0
        tx, ty = x + o * math.cos(a), y + o * math.sin(a)
        r = sr.uniform(1.5, 2.0)
        if outside(tx, ty) < 4.5 + r or plaza_out(tx, ty) < 2.5 + r or math.hypot(tx, ty) + 1.5 * r > REACH_M - 1.5:
            continue
        g = ground_m(tx, ty)
        cz = g + r * 1.5 + 1.3
        ti = sr.randrange(len(GREENS))
        crowns[ti].append((PL.p(tx, ty, cz), r * S, 0.82))
        for _ in range(3):
            b, q = sr.uniform(0, 2 * math.pi), sr.uniform(0.5, 0.8) * r
            crowns[ti].append((PL.p(tx + q * math.cos(b), ty + q * math.sin(b), cz - sr.uniform(0.2, 0.6) * r), r * S * sr.uniform(0.5, 0.7), 0.78))
        TK.box('iron', tx - 0.14, ty - 0.14, tx + 0.14, ty + 0.14, g - 0.3, cz - r * 0.6)
    land.occupy(x * S, y * S, 4.2 * S)
for mat, bl in zip(STRIP_TREES, crowns):
    if bl:
        blob_cloud(nm('avStripTrees'), mat, bl, subdivisions=2)
TK.build({'iron': M['trunk']}, name=nm('avStripTrunk'))
rocks = []
nrk = 0
for _ in range(6000):
    if nrk >= 13:
        break
    x, y = sr.uniform(-REACH_M, REACH_M), sr.uniform(-REACH_M, REACH_M)
    if not strip_ok(x, y, 3.0, 1.2):
        continue
    nrk += 1
    for k in range(sr.randint(2, 4)):
        bx, by = x + sr.uniform(-1.4, 1.4), y + sr.uniform(-1.4, 1.4)
        r = sr.uniform(0.55, 1.35)
        if outside(bx, by) < 2.4 + r or plaza_out(bx, by) < 2.0 + r or math.hypot(bx, by) + r > REACH_M - 1.5:
            continue
        rocks.append((PL.p(bx, by, ground_m(bx, by) + r * 0.2), r * S, sr.uniform(0.55, 0.8)))
    land.occupy(x * S, y * S, 1.8 * S)
if rocks:
    blob_cloud('avStripBoulders', ROCK, rocks, subdivisions=2)
SHRUBS = leaf_mats('avShrub', ('#3e6830', '#4f7a36', '#5d8640'))
shrubs = [[] for _ in SHRUBS]
nsh = 0
for _ in range(6000):
    if nsh >= 28:
        break
    x, y = sr.uniform(-REACH_M, REACH_M), sr.uniform(-REACH_M, REACH_M)
    if not strip_ok(x, y, 2.6, 1.0):
        continue
    nsh += 1
    ti = sr.randrange(len(SHRUBS))
    for k in range(sr.randint(3, 5)):
        sx, sy = x + sr.uniform(-1.3, 1.3), y + sr.uniform(-1.3, 1.3)
        r = sr.uniform(0.55, 0.95)
        if outside(sx, sy) < 2.4 + r or plaza_out(sx, sy) < 2.0 + r or math.hypot(sx, sy) + r > REACH_M - 1.5:
            continue
        shrubs[ti].append((PL.p(sx, sy, ground_m(sx, sy) + r * 0.45), r * S, 0.72))
    land.occupy(x * S, y * S, 1.6 * S)
for mat, bl in zip(SHRUBS, shrubs):
    if bl:
        blob_cloud(nm('avShrubs'), mat, bl, subdivisions=2)
print('AVILA strip', groups, nsh, nrk)

yard_mats = [material(nm('avYard'), c, 0.85, vary=scenery._shade(c, 0.9), vary_scale=40.0, bump=0.35, bump_scale=120.0) for c in GREENS]
yard = [[] for _ in GREENS]
YARDS = 0
for _ in range(3000):
    if YARDS >= 9:
        break
    x, y = rr_.uniform(-60.0, 60.0), rr_.uniform(-30.0, 66.0)
    if not town_ok(x, y) or street_gap(x, y) < 1.8:
        continue
    if any(in_quad(x + 3.0 * math.cos(a), y + 3.0 * math.sin(a), H['C'], 0.2) for a in (0, 1.57, 3.14, 4.71, 0.8, 2.4, 3.9, 5.5) for H in HOUSES
           if math.hypot(x - H['cx'], y - H['cy']) < H['rad'] + 4.0):
        continue
    r = rr_.uniform(1.9, 2.5)
    ti = rr_.randrange(3)
    cz = r * 1.6 + 2.0
    yard[ti].append((PL.p(x, y, cz), r * S, 0.8))
    for _ in range(3):
        a, o = rr_.uniform(0, 2 * math.pi), rr_.uniform(0.5, 0.8) * r
        yard[ti].append((PL.p(x + o * math.cos(a), y + o * math.sin(a), cz - rr_.uniform(0.2, 0.6) * r), r * S * rr_.uniform(0.5, 0.7), 0.78))
    K2b = Kit(PL)
    K2b.box('iron', x - 0.15, y - 0.15, x + 0.15, y + 0.15, 0.0, cz - r * 0.6)
    K2b.build({'iron': M['trunk']}, name=nm('avYardTrunk'))
    YARDS += 1
for mat, bl in zip(yard_mats, yard):
    if bl:
        blob_cloud(nm('avYardTrees'), mat, bl, subdivisions=2)

# ------------------------------------------------------------------ people: in the plaza, the gateway, the streets, the cathedral's square, on the wall walk
pr = random.Random(5)
SPOTS = []
for _ in range(400):
    if len(SPOTS) >= 16:
        break
    x, y = GX + pr.uniform(-20.0, 20.0), FY - pr.uniform(7.0, 26.0)
    if plaza_out(x, y) < -1.5 and math.hypot(x, y) < REACH_M - 4.0 and all(math.hypot(x - a, y - b) > 2.0 for a, b, *_ in SPOTS):
        SPOTS.append((x, y))
SPOTS += [(GX - 0.8, FY + 1.2), (GX + 1.0, FY + 2.4), (GX + 0.5, FY - 3.0)]
for pts, w in STREETS[:4]:
    for t in (0.3, 0.62):
        k = int(t * (len(pts) - 1))
        (ax, ay), (bx, by) = pts[k], pts[k + 1]
        SPOTS.append((ax + (bx - ax) * 0.5 + pr.uniform(-0.8, 0.8), ay + (by - ay) * 0.5 + pr.uniform(-0.8, 0.8)))
SPOTS += [(22.0, 26.0), (26.0, 24.5), (31.0, 24.0), (36.0, 27.0), (41.0, 22.5), (19.5, 21.5)]
SPOTS += [(x, y, WH) for x, y in WALK_SPOTS[:5]]
SPOTS += [(CX - 3.0, CY - 9.8, Z1), (CX + 4.0, CY - 9.4, Z1)]
K2 = Kit(PL)
K2.people(SPOTS, PL.people_scale(1.5), seed=5)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('avila')
