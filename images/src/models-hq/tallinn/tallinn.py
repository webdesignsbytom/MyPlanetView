# Tallinn's Old Town in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and drawn closer
# together, to fit; seen from the south-east over the walls. The town wall curving round the Lower Town with its
# round towers: each drum's slits and windows cut into it, a corbel table under the eaves, its conical roof laid in
# tile courses with ridge ribs and an iron finial and vane; the twin Viru Gate towers with the street running in
# between them, and squat Fat Margaret; the curtain's arrow slits and loopholes cut through it, and the covered wall
# walk on the inside: the timber deck on its braces, posts and a tiled pent roof. Inside, the Hanseatic merchant
# houses in their rows, gables to the street: stepped gables with coped steps, pointed gables with their coping,
# finial and tall blind niches; every window, door and loading door cut into its wall with the glass or the leaf
# set back, frames, sills and string courses standing proud; hoist beams at the gables' tops; tiled roofs in
# courses with ridge tiles and chimneys; pastel plaster or grey limestone. The Town Hall on its square: the Gothic
# arcade cut into its front, the loggia behind it, tall traceried windows above, battlements on a corbel table,
# dragon spouts, the stepped west gable and the steep roof; its slender octagonal tower with the gallery and the
# Baroque spire of two bells and two open lanterns, Old Thomas on top. St Olaf's tower with its clasping buttresses,
# deep portal, traceried and lancet windows and louvred belfry, corner pinnacles and a gallery round the tall green
# spire, its seams standing out, the nave with its buttresses behind. Toompea on its limestone cliff (scenery's
# bedded escarpment): Toompea Castle's walls with their battlements, the pink palace rising behind them, round
# Landskrone and Tall Hermann flying the blue, black and white flag; the Alexander Nevsky Cathedral with its ribbed
# onion domes on windowed drums and its belfry; the Dome Church's white tower under its black Baroque helm and
# lantern; a few houses. Trees grouped in woods on Toompea's slopes and by the walls; people on the squares.
# The ground is one piece with the base (scenery's Land).
# Run: blender -b --factory-startup -P tallinn.py -- tallinn-1024.png 1024 tallinn.blend [samples]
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
S = 0.019
PL = Plan(S)
K = Kit(PL)
rng = random.Random(1248)
UID = itertools.count()
CAM = math.radians(238.0)                       # the camera's bearing from the middle


def nm(prefix):
    return f'{prefix}{next(UID)}'


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


# ------------------------------------------------------------------ the plan, in metres (the camera looks from the front left)
RW = 65.0                                       # the town wall's line from the middle
OPEN_R = 75.0                                   # where the wall is gone (the front left), the town runs out to here


def walled(x, y):
    """Whether (x, y) lies in the sector the wall still rings (Viru Gate round the right and the back)."""
    b = math.degrees(math.atan2(y, x)) % 360.0
    return b > 255.0 or b < 76.0
CLIFF = [(-76.0, -16.0), (-58.0, -9.0), (-44.0, -5.0), (-32.0, 2.0), (-22.0, 14.0), (-12.0, 32.0), (-6.0, 54.0), (-2.0, 78.0)]
TH = 0.40                                       # Toompea's height over the Lower Town (tile units)
TX0, TX1, TY0, TY1 = -6.0, 22.0, -6.0, 6.0      # the Town Hall
TTX0, TTX1, TTY0, TTY1 = 22.0, 28.0, -7.0, -1.0  # its tower
OX0, OY0, OX1, OY1 = 14.0, 24.0, 26.0, 36.0     # St Olaf's tower; its nave runs on east to NX
NAVE_X1 = 44.0

# ------------------------------------------------------------------ the ground: the Lower Town's setts, Toompea's cliff, grass outside the walls
SETTS = cavity(rubble('tlSetts', '#a7a196', '#969085', 0.6, 0.6, S, rough=0.86, vary='#b0aa9e', joint=0.05), 0.01, 0.6)
land = Land(base=lambda x, y: 0.0, grass=('#69a443', '#73ad4a'))
cliff(land, [(x * S, y * S) for x, y in CLIFF], TH, seed=11, colours=('#b4ab95', '#a49c87', '#beb6a1', '#988f7b'), talus='#a29b89',
      fade=0.06, back=None)
I_SETTS = land.mat(SETTS)
TOP_PAVED = [(-48.0, 8.0, 16.0), (-30.0, 27.0, 13.0), (-20.0, 47.0, 10.0)]


class Site:
    """The paving: setts over the whole Lower Town inside the walls, and round the buildings on Toompea's top."""
    order = 1

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if nzv < 0.8:
            return None
        xm, ym = x / S, y / S
        if z < 0.003 and math.hypot(xm, ym) < (RW - 0.4 if walled(xm, ym) else OPEN_R):
            return I_SETTS
        if z > 0.2 and any(math.hypot(xm - cx, ym - cy) < r for cx, cy, r in TOP_PAVED):
            return I_SETTS
        return None

    def clear(self, x, y, r):
        return True

    def dress(self):
        """Nothing to lay: the setts are the ground's own paint."""


land.add(Site())
land.build()


def gz(x, y):
    """The ground's height in metres at plan (x, y)."""
    tx, ty = PL.xy(x, y)
    return land.z(tx, ty) / S


def footing(x0, y0, x1, y1):
    hs = [gz(x0 + (x1 - x0) * i / 3, y0 + (y1 - y0) * j / 3) for i in range(4) for j in range(4)]
    return min(hs), max(hs)


# ------------------------------------------------------------------ materials
def plaster(name, colour):
    return cavity(material(name, colour, 0.86, vary=scenery._shade(colour, 0.95), vary_scale=1.0 / (2.0 * S), bump=0.06,
                           bump_scale=1.0 / (0.12 * S)), 0.012, 0.55)


def tiles(name, axis):
    return cavity(banded(material(name, '#b9553b', 0.72, vary='#a6472f', vary_scale=1.0 / (5.0 * S), bump=0.1, bump_scale=1.0 / (0.2 * S)),
                         axis, 0.314 / (0.34 * S), strength=0.3), 0.012, 0.6)


LIME = cavity(rubble('tlLime', '#bab4a6', '#8e897e', 0.95, 0.42, S, vary='#a7a193'), 0.015, 0.5)
DRESS = cavity(material('tlDress', '#d6d0c1', 0.75, vary='#c9c2b2', vary_scale=1.0 / S, bump=0.15, bump_scale=1.0 / (0.1 * S)), 0.012, 0.55)
TRIM = cavity(material('tlTrim', '#f3eee4', 0.7, vary='#e8e2d6', vary_scale=1.0 / S), 0.012, 0.6)
GLASS = material('tlGlass', '#3e4c5a', 0.35, vary='#4a5a6a', vary_scale=1.0 / (1.5 * S))
SHADE = material('tlShade', '#302c27', 0.95)
DOOR = material('tlDoor', '#5e3c25', 0.7, vary='#4c301d', vary_scale=1.0 / (0.4 * S))
TIMBER = material('tlTimber', '#714d33', 0.78, vary='#5f3f29', vary_scale=1.0 / (0.6 * S))
ROOFX, ROOFY = tiles('tlRoofX', 'X'), tiles('tlRoofY', 'Y')
ROOFC = cavity(material('tlRoofC', '#b8553b', 0.72, vary='#a4472f', vary_scale=1.0 / (4.0 * S), bump=0.12, bump_scale=1.0 / (0.25 * S)), 0.012, 0.6)
RIDGE = cavity(material('tlRidge', '#a9492f', 0.7, vary='#98402a', vary_scale=1.0 / S), 0.012, 0.6)
COPPER = cavity(material('tlCopper', '#5f9c80', 0.5, vary='#548f75', vary_scale=1.0 / (3.0 * S), metallic=0.25, bump=0.05,
                         bump_scale=1.0 / (0.3 * S)), 0.012, 0.6)
DARKCU = cavity(material('tlDarkCu', '#404d49', 0.45, vary='#37433f', vary_scale=1.0 / (3.0 * S), metallic=0.35), 0.012, 0.65)
ONION = material('tlOnion', '#2c2e34', 0.32, vary='#34373d', vary_scale=1.0 / (2.0 * S), metallic=0.55)
PLASTERS = ['#efc35a', '#e6977a', '#a8cc8a', '#93bddb', '#f2e0ae', '#e3a456', '#d99088', '#f1d077', '#c2b0da']
ROLES = {'lime': LIME, 'dress': DRESS, 'trim': TRIM, 'glass': GLASS, 'shade': SHADE, 'door': DOOR, 'timber': TIMBER,
         'roofX': ROOFX, 'roofY': ROOFY, 'roofC': ROOFC, 'ridge': RIDGE, 'copper': COPPER, 'darkcu': DARKCU, 'onion': ONION,
         'gold': M['gold'], 'iron': M['iron'], 'white': M['white'], 'flagBlue': material('tlFlagBlue', '#1f6fca', 0.6),
         'flagBlack': material('tlFlagBlack', '#1d1d20', 0.6), 'nevsky': plaster('tlNevsky', '#dba797'),
         'palace': plaster('tlPalace', '#e8b4a6'), 'domew': plaster('tlDomeW', '#ece6da')}
for _k, _c in enumerate(PLASTERS):
    ROLES[f'p{_k}'] = plaster(f'tlPlaster{_k}', _c)


# ------------------------------------------------------------------ shapes
def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def put(pts, u, z):
    return [(u + a, z + b) for a, b in pts]


def band(wo, ho, wi, hi, shape):
    return K.arch_band(wo, ho, wi, hi, shape)


def plate(bm, F, outer, holes, d0, d1):
    """A slab from depth d0 to d1 in the frame F(u, z, d): its outline `outer` cut right through by `holes`."""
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

    def prism(self, role, pts, d0, d1):
        bm = K.bm(role)
        add_prism(bm, [bm.verts.new(PL.p(*self.F(u, z, d1))) for u, z in pts], [bm.verts.new(PL.p(*self.F(u, z, d0))) for u, z in pts])

    def run(self, role, prof, u0, u1):
        """An outline of (d, z) points run along the face from u0 to u1 (a coping, a deck, a pent roof)."""
        bm = K.bm(role)
        add_prism(bm, [bm.verts.new(PL.p(*self.F(u0, z, d))) for d, z in prof], [bm.verts.new(PL.p(*self.F(u1, z, d))) for d, z in prof])

    def blob(self, role, u, z, d, r, squat=1.0):
        x, y = self.xy(u, d)
        K.blob(role, x, y, z, r, squat)

    def build(self, role, outline, t):
        plate(K.bm(role), self.F, outline, self.holes, -t, 0.0)


def strip(f, role, p, q, t, d0, d1):
    """A straight bar on a face from p to q ((u, z) points), t wide."""
    (u0, z0), (u1, z1) = p, q
    L = math.hypot(u1 - u0, z1 - z0)
    pu, pz = -(z1 - z0) / L * t / 2, (u1 - u0) / L * t / 2
    f.prism(role, [(u0 + pu, z0 + pz), (u1 + pu, z1 + pz), (u1 - pu, z1 - pz), (u0 - pu, z0 - pz)], d0, d1)


def beam(role, A, B, w, h=None):
    """A square bar between two plan points (x, y, z metres)."""
    PA, PB = PL.p(*A), PL.p(*B)
    d = PB - PA
    if d.length < 1e-7:
        return
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(K.bm(role), size=1.0, matrix=Matrix.Translation((PA + PB) / 2) @ rot @ Matrix.Diagonal((w * S, (h or w) * S, d.length, 1.0)))


def rev(name, mat, prof, x, y, z, segs=48, smooth=False, rot=0.0, ring=False):
    """A solid of revolution from (r, z) metres about (x, y, z); `smooth` a flag or one per band of the profile."""
    bm = bmesh.new()
    rows = [[bm.verts.new(PL.p(x + r * math.cos(rot + 2 * math.pi * k / segs), y + r * math.sin(rot + 2 * math.pi * k / segs), z + zz))
             for k in range(segs)] for r, zz in prof]
    pairs = list(zip(rows, rows[1:])) + ([(rows[-1], rows[0])] if ring else [])
    flags = list(smooth) if isinstance(smooth, (list, tuple)) else [smooth] * len(pairs)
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


def ribs(role, prof, x, y, z, n, rot, w, out=0.05):
    """Ribs standing on a solid of revolution: n of them up its profile, from the bearing rot."""
    for k in range(n):
        a = rot + 2 * math.pi * k / n
        c, s_ = math.cos(a), math.sin(a)
        pts = [(x + (r + out) * c, y + (r + out) * s_, z + zz) for r, zz in prof]
        for A, B in zip(pts, pts[1:]):
            beam(role, A, B, w)


def drum(name, mats, cx, cy, r, z0, z1, holes, segs=56):
    """A round tower's wall from z0 to z1, its openings cut into it as recesses: holes (a, w, zb, zt, dep, back), a the
    bearing, w the width and zb to zt the height in metres, dep the recess's depth and back the index in mats of what
    closes it (glass, shadow). The wall shaded smooth, the reveals flat."""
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


# ------------------------------------------------------------------ openings, all cut into their walls
def window(f, u, z, w, h, shape='rect', frame='trim', glass='glass', dep=0.42, bars=True, sill=True, fw=0.2, hood=False):
    """A window cut into its wall: the glass set back `dep`, glazing bars before it, a frame standing proud round the
    hole, a sill under it and, with `hood`, a little cornice over it."""
    out = window_outline(w, h, shape)
    f.holes.append(put(out, u, z))
    f.prism(glass, put(offset_outline(out, 0.07), u, z), -dep - 0.12, -dep)
    if bars:
        f.prism(frame, quad(u - 0.055, z - 0.04, u + 0.055, z + h + 0.04), -dep - 0.03, -dep + 0.07)
        spring = h - (w / 2 if shape == 'round' else (0.62 * w if shape == 'pointed' else 0.0))
        zb = z + spring * (0.62 if shape == 'rect' else 0.75)
        f.prism(frame, quad(u - w / 2 - 0.04, zb - 0.05, u + w / 2 + 0.04, zb + 0.05), -dep - 0.03, -dep + 0.07)
    if fw:
        f.prism(frame, put(band(w + 2 * fw, h + fw, w + 0.04, h + 0.02, shape), u, z), -0.06, 0.13)
    if sill:
        f.prism(frame, quad(u - w / 2 - fw - 0.12, z - 0.2, u + w / 2 + fw + 0.12, z - 0.02), -0.1, 0.2)
    if hood:
        f.prism(frame, quad(u - w / 2 - fw - 0.2, z + h + fw + 0.02, u + w / 2 + fw + 0.2, z + h + fw + 0.24), -0.08, 0.26)


def doorway(f, u, z, w, h, shape='round', frame='trim', dep=0.5, orders=2, step=True):
    """A doorway cut into its wall: the leaf set back with its iron straps, the surround in orders standing proud, a step."""
    out = window_outline(w, h, shape)
    f.holes.append(put(out, u, z))
    f.prism('door', put(offset_outline(out, 0.07), u, z), -dep - 0.12, -dep)
    for zz in (0.55, min(h - 0.5, 0.55 + (h - 0.9) * 0.6)):
        f.prism('iron', quad(u - w / 2, z + zz, u + w / 2, z + zz + 0.07), -dep - 0.03, -dep + 0.04)
    for k in range(orders):
        wi, hi = w + 0.5 * k + 0.04, h + 0.28 * k + 0.02
        f.prism(frame, put(band(wi + 0.46, hi + 0.26, wi, hi, shape), u, z), -0.06, 0.12 + 0.1 * (orders - 1 - k))
    if step:
        f.prism(frame, quad(u - w / 2 - 0.4, z - 0.45, u + w / 2 + 0.4, z - 0.03), -0.2, 0.55)


def hatch(f, u, z, w, h, frame):
    """A loft's loading door cut into a gable: its boarded leaf set back, frame and sill."""
    out = quad(-w / 2, 0, w / 2, h)
    f.holes.append(put(out, u, z))
    f.prism('door', put(offset_outline(out, 0.07), u, z), -0.44, -0.32)
    f.prism('iron', quad(u - w / 2, z + h * 0.3, u + w / 2, z + h * 0.3 + 0.07), -0.35, -0.28)
    f.prism('iron', quad(u - w / 2, z + h * 0.72, u + w / 2, z + h * 0.72 + 0.07), -0.35, -0.28)
    f.prism(frame, put(band(w + 0.36, h + 0.18, w + 0.04, h + 0.02, 'rect'), u, z), -0.06, 0.13)
    f.prism(frame, quad(u - w / 2 - 0.25, z - 0.2, u + w / 2 + 0.25, z - 0.02), -0.1, 0.2)


def slit(f, u, z, w=0.3, h=1.6, dep=0.6):
    """An arrow slit or loophole cut into a wall, dark at its back, a dressed lintel over it."""
    out = quad(-w / 2, 0, w / 2, h)
    f.holes.append(put(out, u, z))
    f.prism('shade', put(offset_outline(out, 0.06), u, z), -dep - 0.1, -dep)
    f.prism('dress', quad(u - w / 2 - 0.22, z + h + 0.02, u + w / 2 + 0.22, z + h + 0.3), -0.08, 0.1)


def niche(f, role, u, z, w, h, shape='pointed', dep=0.3):
    """A blind niche: cut into the wall, its back the wall's own plaster."""
    out = window_outline(w, h, shape)
    f.holes.append(put(out, u, z))
    f.prism(role, put(offset_outline(out, 0.07), u, z), -dep - 0.12, -dep)


def louvres(f, u, z, w, h, dep):
    """A belfry opening's louvre boards across it, before its dark back."""
    for k in range(int((h - 0.62 * w - 0.4) / 0.5)):
        f.prism('timber', quad(u - w / 2 - 0.03, z + 0.35 + 0.5 * k, u + w / 2 + 0.03, z + 0.47 + 0.5 * k), -dep - 0.02, -dep + 0.2)


def half_ring(f, uc, zc, ro, ri, d0, d1, role='dress'):
    b = band(2 * ro, ro + 0.02, 2 * ri, ri + 0.02, 'round')
    f.prism(role, [(uc + a, zc + v) for a, v in b], d0, d1)
    f.prism(role, [(uc + a, zc - v) for a, v in b], d0, d1)


def tracery(f, u, z, w, h, dep, lights=2, role='dress'):
    """Mullions dividing a pointed window into lights under their own arches, a ring of tracery in its head."""
    d0, d1 = -dep - 0.03, -dep + 0.11
    wl = w / lights
    spring = h - 0.62 * w
    hs = spring + 0.62 * wl
    for k in range(1, lights):
        uu = u - w / 2 + wl * k
        f.prism(role, quad(uu - 0.08, z - 0.04, uu + 0.08, z + hs - 0.05), d0, d1)
    for k in range(lights):
        uu = u - w / 2 + wl * (k + 0.5)
        f.prism(role, put(band(wl + 0.02, hs, wl - 0.24, hs - 0.12, 'pointed'), uu, z), d0, d1)
    room = h - hs
    rr = min(0.3 * w, room * 0.42)
    if rr > 0.25:
        half_ring(f, u, z + hs + rr * 0.95, rr, rr - 0.13, d0, d1, role)


def portal(f, u, z, w, h, orders=3, step=0.35, dstep=0.28, frame='dress'):
    """A Gothic doorway cut deep into its wall, its orders of arches stepping in, the door far back."""
    sizes = [(w + 2 * step * k, h + 1.1 * step * k) for k in range(orders + 1)]
    wo, ho = sizes[-1]
    f.holes.append(put(window_outline(wo, ho, 'pointed'), u, z))
    back = -dstep * orders - 0.45
    for k in range(orders, 0, -1):
        (a, b), (c, d) = sizes[k], sizes[k - 1]
        f.prism(frame if k % 2 else 'lime', put(band(a + 0.08, b + 0.04, c, d, 'pointed'), u, z), back, -dstep * (orders - k) + 0.12)
    f.prism('door', put(offset_outline(window_outline(w, h, 'pointed'), 0.07), u, z), back - 0.05, -dstep * orders - 0.15)
    f.prism(frame, quad(u - wo / 2 - 0.4, z - 0.45, u + wo / 2 + 0.4, z - 0.03), -0.3, 0.6)


# ------------------------------------------------------------------ roofs
def cone(x, y, z, R, h, course=0.72, lip=0.13, nribs=8, rot=0.0, vane=True, name='cone'):
    """A conical roof laid in courses of tiles, flaring at its eaves, ridge ribs up it, an iron finial with its vane."""
    slant = math.hypot(R, h)
    n = max(5, round(slant / course))
    rad = lambda t: R * (1.0 - t) ** 1.18
    prof, flags = [(0.0, 0.0), (R, 0.0)], [False]
    for c in range(n):
        t0, t1 = c / n, (c + 1) / n
        prof += [(rad(t0), h * t0 + lip), (rad(t1), h * t1)]
        flags += [False, True]
    rev(nm(name), ROOFC, prof, x, y, z, segs=64, smooth=flags)
    tops = [(rad(c / n) + 0.04, h * c / n + lip) for c in range(n)] + [(0.04, h + 0.05)]
    ribs('ridge', tops, x, y, z, nribs, rot, 0.2)
    K.box('iron', x - 0.07, y - 0.07, x + 0.07, y + 0.07, z + h - 0.4, z + h + 2.6)
    K.blob('iron', x, y, z + h + 0.55, 0.3)
    K.blob('gold', x, y, z + h + 2.75, 0.17)
    if vane:
        K.relief('iron', x, y, 0.0, -1.0, -0.03, 0.03, [(0.06, z + h + 1.35), (1.15, z + h + 1.45), (0.9, z + h + 1.7), (1.15, z + h + 1.95),
                                                         (0.06, z + h + 2.05)])


def gable_roof_y(role, x0, x1, y0, y1, eave, apex, over=0.35, lip=0.1, course=0.62):
    """A tiled roof whose ridge runs along y over x0..x1, laid in courses, its ridge tiles on top."""
    xc, hw = (x0 + x1) / 2, (x1 - x0) / 2
    sl = (apex - eave) / hw
    n = max(6, round(hw * math.hypot(1.0, sl) / course))
    K.prism_y(role, y0, y1, coursed_profile(x0 - over, x1 + over, eave - over * sl, xc, apex, n, lip))
    K.prism_y('ridge', y0, y1, [(xc - 0.22, apex - 0.12), (xc + 0.22, apex - 0.12), (xc + 0.15, apex + 0.15), (xc, apex + 0.24), (xc - 0.15, apex + 0.15)])


def gable_roof_x(role, x0, x1, y0, y1, eave, apex, over=0.35, lip=0.1, course=0.62):
    """A tiled roof whose ridge runs along x over y0..y1."""
    yc, hw = (y0 + y1) / 2, (y1 - y0) / 2
    sl = (apex - eave) / hw
    n = max(6, round(hw * math.hypot(1.0, sl) / course))
    K.prism_x(role, x0, x1, coursed_profile(y0 - over, y1 + over, eave - over * sl, yc, apex, n, lip))
    K.prism_x('ridge', x0, x1, [(yc - 0.22, apex - 0.12), (yc + 0.22, apex - 0.12), (yc + 0.15, apex + 0.15), (yc, apex + 0.24), (yc - 0.15, apex + 0.15)])


def hip_tiled(role, x0, y0, x1, y1, z, rise, over=0.4, courses=6, lip=0.1):
    """A hipped roof in courses: each course a frustum stepping in, its lower edge standing proud."""
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    cx, cy = (xa + xb) / 2, (ya + yb) / 2
    hx, hy = (xb - xa) / 2, (yb - ya) / 2
    m = min(hx, hy)
    for c in range(courses):
        t0, t1 = c / courses, (c + 1) / courses
        a0, a1 = m * t0, m * t1 - 0.001
        lo = [(cx - hx + a0, cy - hy + a0), (cx + hx - a0, cy - hy + a0), (cx + hx - a0, cy + hy - a0), (cx - hx + a0, cy + hy - a0)]
        hi = [(cx - hx + a1, cy - hy + a1), (cx + hx - a1, cy - hy + a1), (cx + hx - a1, cy + hy - a1), (cx - hx + a1, cy + hy - a1)]
        bm = K.bm(role)
        za, zb = z + rise * t0, z + rise * t1
        ring_lo = [bm.verts.new(PL.p(px, py, za - lip * 0.4)) for px, py in lo]
        ring_lip = [bm.verts.new(PL.p(px, py, za + lip)) for px, py in lo]
        ring_hi = [bm.verts.new(PL.p(px, py, zb)) for px, py in hi]
        for k in range(4):
            j = (k + 1) % 4
            bm.faces.new((ring_lo[k], ring_lo[j], ring_lip[j], ring_lip[k]))
            bm.faces.new((ring_lip[k], ring_lip[j], ring_hi[j], ring_hi[k]))
        bm.faces.new(list(reversed(ring_lo)))
        bm.faces.new(ring_hi)


# ------------------------------------------------------------------ the merchant houses
def stepped(ua, w, zb, e, sl, apex, n):
    """A crow-stepped gable's outline over a front from ua to w: each step's top over the roof at its inner end."""
    hw, tw = w / 2, 0.55
    sw = (hw - tw) / n
    tops = [e + sl * (k + 1) * sw + 0.5 for k in range(n)]
    pts = [(ua, zb), (w, zb)]
    for k in range(n):
        pts += [(w - k * sw, tops[k]), (w - (k + 1) * sw, tops[k])]
    pts += [(hw + tw, apex + 0.9), (hw - tw, apex + 0.9)]
    for k in reversed(range(n)):
        pts += [((k + 1) * sw, tops[k]), (k * sw if k else ua, tops[k])]
    return pts, sw, tops, tw


def gable_front(f, kind, ua, w, zb, e, sl, apex, wall, trim, steps=5):
    """A front's outline with its gable, the gable's coping and finial."""
    hw = w / 2
    if kind == 'stepped':
        out, sw, tops, tw = stepped(ua, w, zb, e, sl, apex, steps)
        for k in range(steps):
            for u0, u1 in ((w - (k + 1) * sw, w - k * sw), (k * sw if k else ua, (k + 1) * sw)):
                f.prism(trim, quad(u0 - 0.06, tops[k] - 0.03, u1 + 0.06, tops[k] + 0.2), -0.72, 0.1)
        f.prism(trim, quad(hw - tw - 0.06, apex + 0.87, hw + tw + 0.06, apex + 1.1), -0.72, 0.1)
        f.prism(trim, quad(hw - 0.12, apex + 1.08, hw + 0.12, apex + 1.6), -0.42, -0.18)
        f.blob(trim, hw, apex + 1.75, -0.3, 0.24)
        return out
    out = [(ua, zb), (w, zb), (w, e + 0.45), (hw, apex + 0.45), (ua, e + 0.45)]
    strip(f, trim, (w + 0.12, e + 0.45 - 0.12 * sl), (hw, apex + 0.45), 0.34, -0.72, 0.12)
    strip(f, trim, (hw, apex + 0.45), (ua - 0.12, e + 0.45 - 0.12 * sl), 0.34, -0.72, 0.12)
    f.prism(trim, quad(hw - 0.16, apex + 0.55, hw + 0.16, apex + 1.25), -0.45, -0.13)
    f.blob(trim, hw, apex + 1.45, -0.29, 0.26, 1.3)
    return out


def house(x0, x1, yf, yb, floors, kind, wall, z0=0.0, zb=None, left_open=False, seed=0):
    """A Hanseatic merchant house, its gable to the street (facing -y): its front with every window and door cut in,
    string courses, plinth, the loading doors up the gable under a hoist beam, the side wall too when it ends a row;
    the roof in tile courses with its ridge tiles, sometimes a chimney."""
    r_ = random.Random(seed)
    w, hw, xc = x1 - x0, (x1 - x0) / 2, (x0 + x1) / 2
    zb = z0 - 0.9 if zb is None else zb
    e = z0 + 3.8 + 3.1 * (floors - 1) + 0.4
    sl = 1.72 if w < 7.6 else 1.55
    apex = e + hw * sl
    trim = 'dress' if wall == 'lime' else 'trim'
    ua = -0.03 if left_open else 0.0
    f = Face(x0, yf, x1, yf)
    n = 2 if w < 6.6 else (3 if w < 9.6 else 4)
    us = [(k + 0.5) * w / n for k in range(n)]
    dk = r_.randrange(n)
    for k, u in enumerate(us):
        if k == dk:
            doorway(f, u, z0 + 0.2, 1.35, 2.7, r_.choice(('round', 'pointed', 'round', 'rect')), trim)
        else:
            window(f, u, z0 + 1.05, 1.2, 1.9, 'rect', trim)
    du = us[dk]
    for u0, u1 in ((ua, du - 1.35), (du + 1.35, w)):
        if u1 - u0 > 0.3:
            f.prism('dress', quad(u0, zb, u1, z0 + 0.55), -0.1, 0.14)
    for fl in range(1, floors):
        zf = z0 + 3.8 + 3.1 * (fl - 1)
        f.prism(trim, quad(ua, zf - 0.13, w, zf + 0.13), -0.1, 0.12)
        for u in us:
            window(f, u, zf + 0.75, 1.05, 1.75, 'rect', trim, hood=(fl == 1 and kind == 'stepped'))
    f.prism(trim, quad(ua, e - 0.2, w, e + 0.18), -0.1, 0.22)
    # the gable: its loading doors one over another, side windows, blind niches, the hoist beam
    gw = lambda z: 2.0 * (apex - z) / sl
    z, tops = e + 0.6, []
    while gw(z + 2.25) > 1.9:
        hatch(f, hw, z, 1.0, 1.65, trim)
        if not tops and kind != 'niches' and gw(z + 1.4) > 5.6:
            for s in (-1, 1):
                window(f, hw + s * 1.9, z + 0.3, 0.72, 1.15, 'rect', trim, dep=0.35)
        tops.append(z + 1.65)
        z += 2.55
    if kind == 'niches':
        rake = lambda u: e + 0.45 + sl * (hw - abs(u - hw))
        for s in (-1, 1):
            for off in (1.6, 3.0):
                uc = hw + s * off
                if off + 0.45 > hw - 0.35:
                    continue
                ztop = rake(uc + s * 0.45) - 0.75
                if ztop - (e + 0.55) > 1.6:
                    niche(f, wall, uc, e + 0.55, 0.85, ztop - e - 0.55)
    if tops and tops[-1] + 1.0 < apex:
        zt = tops[-1] + 0.4
        f.prism('timber', quad(hw - 0.15, zt, hw + 0.15, zt + 0.3), -0.45, 1.4)
        f.prism('timber', quad(hw - 0.1, zt - 0.75, hw + 0.1, zt), -0.3, -0.1)
        f.prism('iron', quad(hw - 0.04, zt - 0.55, hw + 0.04, zt), 1.15, 1.23)
    f.build(wall, gable_front(f, kind, ua, w, zb, e, sl, apex, wall, trim, steps=4 if w < 7.4 else 5), 0.6)
    if left_open:
        g = Face(x0, yb, x0, yf + 0.3)
        L = g.L
        m = max(1, int((L - 1.5) / 3.0))
        for fl in range(floors):
            zf = z0 + 1.05 if fl == 0 else z0 + 3.8 + 3.1 * (fl - 1) + 0.75
            for k in range(m):
                window(g, 0.4 + (k + 0.5) * (L - 1.6) / m, zf, 0.95, 1.7, 'rect', trim)
            if fl:
                g.prism(trim, quad(0, zf - 0.88, L, zf - 0.62), -0.1, 0.12)
        g.prism('dress', quad(0, zb, L, z0 + 0.55), -0.1, 0.14)
        g.prism(trim, quad(0, e - 0.28, L, e - 0.02), -0.1, 0.18)
        g.build(wall, quad(0, zb, L, e), 0.6)
    K.box(wall, x0 + 0.02, yf + 0.5, x1 - 0.02, yb, zb, e)
    gable_roof_y('roofY', x0, x1, yf + 0.45, yb + 0.35, e, apex)
    if r_.random() < 0.5:
        cx_ = xc + r_.choice((-1, 1)) * r_.uniform(0.7, min(1.6, hw - 1.0))
        cy_ = yb - r_.uniform(2.0, 4.5)
        zr = apex - sl * abs(cx_ - xc)
        K.chimney(cx_, cy_, zr - 0.8, apex - zr + 2.0, 0.85, role='lime', cap='dress')


# ------------------------------------------------------------------ the town wall's towers
def tower(cx, cy, r, H, kind, zg):
    """A round tower: its battered foot, the drum with slits and windows cut in on the sides seen, a string course and a
    corbel table under the eaves, the conical tiled roof."""
    th = math.atan2(cy, cx)
    zt = zg + H
    holes = []
    for k in range(-3, 4):
        b = CAM + 0.42 * k
        side = min(abs(math.atan2(math.sin(b - th - math.pi / 2), math.cos(b - th - math.pi / 2))),
                   abs(math.atan2(math.sin(b - th + math.pi / 2), math.cos(b - th + math.pi / 2))))
        if side < 0.5 or math.cos(b - th) < -0.55:
            continue
        stag = 0.9 * (k % 2)
        holes.append((b, 0.34, zg + 3.6 + stag, zg + 5.3 + stag, 0.7, 2))
        if kind != 'viru' and H > 16:
            holes.append((b, 0.34, zg + 8.6 - stag, zg + 10.3 - stag, 0.7, 2))
        if k % 2 == 0:
            holes.append((b, 0.85 if kind != 'fat' else 1.0, zt - 6.0, zt - 4.6, 0.5, 1))
        elif kind == 'fat':
            holes.append((b, 0.9, zt - 8.6, zt - 7.4, 0.5, 1))
    drum(nm('tlDrum'), [LIME, GLASS, SHADE], cx, cy, r, zg - 1.5, zt, holes, segs=max(48, int(r * 12)))
    for b, w, zb, zt_, dep, back in holes:
        c, s_ = math.cos(b), math.sin(b)
        K.relief('dress', cx + r * c, cy + r * s_, c, s_, -0.15, 0.12, [(-w / 2 - 0.25, zt_ + 0.02), (w / 2 + 0.25, zt_ + 0.02),
                                                                          (w / 2 + 0.25, zt_ + 0.3), (-w / 2 - 0.25, zt_ + 0.3)])
        if back == 1:
            K.relief('dress', cx + r * c, cy + r * s_, c, s_, -0.15, 0.18, [(-w / 2 - 0.25, zb - 0.22), (w / 2 + 0.25, zb - 0.22),
                                                                              (w / 2 + 0.25, zb - 0.03), (-w / 2 - 0.25, zb - 0.03)])
            K.relief('dress', cx + (r - 0.3) * c, cy + (r - 0.3) * s_, c, s_, -0.05, 0.08, [(-0.05, zb), (0.05, zb), (0.05, zt_), (-0.05, zt_)])
    rev(nm('tlBatter'), LIME, [(0.0, zg - 1.5), (r + 0.85, zg - 1.5), (r + 0.85, zg - 0.6), (r + 0.06, zg + 2.6), (0.0, zg + 2.6)], cx, cy, 0.0,
        segs=64)
    rev(nm('tlCourse'), DRESS, [(r - 0.2, zt - 3.4), (r + 0.25, zt - 3.4), (r + 0.25, zt - 3.1), (r - 0.2, zt - 3.1)], cx, cy, 0.0, segs=64, ring=True)
    nc = int(2 * math.pi * r / 0.95)
    for k in range(nc):
        a = 2 * math.pi * k / nc
        K.turned_box('dress', cx + (r + 0.12) * math.cos(a), cy + (r + 0.12) * math.sin(a), 0.5, 0.36, zt - 1.75, zt - 1.05, a)
    rev(nm('tlCorbel'), DRESS, [(r - 0.2, zt - 1.07), (r + 0.48, zt - 1.07), (r + 0.48, zt - 0.8), (r - 0.2, zt - 0.8)], cx, cy, 0.0, segs=64, ring=True)
    if kind == 'fat':
        cone(cx, cy, zt - 0.05, r + 0.8, r * 0.55, nribs=12, rot=th, name='tlFatCone')
    else:
        cone(cx, cy, zt - 0.05, r + 0.75, r * (2.7 if kind == 'viru' else 2.25), nribs=8, rot=th + math.pi / 8, name='tlCone')


TOWERS = [(262, 3.2, 15.0, 'viru'), (271, 3.2, 15.0, 'viru'), (293, 4.4, 18.0, 'a'), (313, 4.8, 20.5, 'a'),
          (331, 4.4, 18.5, 'a'), (351, 7.4, 13.5, 'fat'), (14, 4.5, 19.5, 'a'), (33, 4.7, 20.5, 'a'),
          (51, 4.4, 18.5, 'a'), (68, 4.5, 19.0, 'a')]


def tpos(adeg, rr=RW):
    a = math.radians(adeg)
    return rr * math.cos(a), rr * math.sin(a)


TP = []
for adeg, r, H, kind in TOWERS:
    cx, cy = tpos(adeg, RW + (1.6 if kind == 'viru' else (0.8 if kind == 'fat' else 0.0)))
    lo, hi = footing(cx - r, cy - r, cx + r, cy + r)
    TP.append((cx, cy, r, hi))
    tower(cx, cy, r, H, kind, hi)

# the curtain between them: slits below, loopholes in the parapet, the covered wall walk on the inside
for k in range(len(TOWERS) - 1):
    if TOWERS[k][3] == 'viru' and TOWERS[k + 1][3] == 'viru':
        continue
    (ax, ay, ra, ga), (bx, by, rb, gb) = TP[k], TP[k + 1]
    L0 = math.hypot(bx - ax, by - ay)
    nx_, ny_ = (by - ay) / L0, -(bx - ax) / L0
    zg = max(ga, gb)
    f = Face(ax + nx_ * 1.1, ay + ny_ * 1.1, bx + nx_ * 1.1, by + ny_ * 1.1)
    L = f.L
    p = Face(ax + nx_ * 1.1, ay + ny_ * 1.1, bx + nx_ * 1.1, by + ny_ * 1.1)
    u = ra + 3.0
    while u < L - rb - 2.5:
        slit(f, u, zg + 4.8, 0.3, 1.7, dep=0.7)
        u += 5.4
    u = ra + 1.6
    while u < L - rb - 1.2:
        slit(p, u, zg + 10.55, 0.26, 1.1, dep=0.45)
        u += 2.6
    f.build('lime', quad(0, zg - 1.5, L, zg + 10.0), 2.2)
    p.build('lime', quad(0, zg + 9.9, L, zg + 12.25), 0.8)
    f.run('dress', [(0.12, zg + 12.18), (0.12, zg + 12.4), (-0.95, zg + 12.4), (-0.95, zg + 12.18)], 0.0, L)
    u0, u1 = ra * 0.55, L - rb * 0.55
    f.run('timber', [(-2.1, zg + 9.78), (-3.9, zg + 9.78), (-3.9, zg + 10.06), (-2.1, zg + 10.06)], u0, u1)
    lean = [(-4.3, zg + 10.55), (-4.3, zg + 10.8)]
    nl = 6
    for i in range(nl):
        t0, t1 = i / nl, (i + 1) / nl
        lean += [(-4.3 + 4.0 * t0, zg + 10.8 + 1.7 * t0 + 0.1), (-4.3 + 4.0 * t1, zg + 10.8 + 1.7 * t1)]
    lean += [(-0.3, zg + 12.25)]
    f.run('roofC', lean, u0, u1)
    u = u0 + 1.2
    while u < u1 - 0.6:
        px, py = f.xy(u, -3.75)
        K.box('timber', px - 0.11, py - 0.11, px + 0.11, py + 0.11, zg + 10.0, zg + 11.0)
        qa, qb = f.xy(u, -2.15), f.xy(u, -3.7)
        beam('timber', (qa[0], qa[1], zg + 8.5), (qb[0], qb[1], zg + 9.85), 0.16)
        u += 2.4

# ------------------------------------------------------------------ the Town Hall on its square
TW = TX1 - TX0
AR, UP = 5.6, 12.8
fr = Face(TX0, TY0, TX1, TY0)
NA, AW, AH = 7, 2.75, 4.7
pier = (TW - NA * AW) / (NA + 1)
AU = [pier * (k + 1) + AW * (k + 0.5) for k in range(NA)]
for u in AU:
    fr.holes.append(put(window_outline(AW, AH, 'pointed'), u, -0.4))
    fr.prism('dress', put(band(AW + 0.7, AH + 0.38, AW + 0.04, AH + 0.02, 'pointed'), u, -0.4), -0.08, 0.2)
    fr.prism('dress', put(band(AW + 0.3, AH + 0.17, AW + 0.04, AH + 0.02, 'pointed'), u, -0.4), -0.3, 0.32)
    window(fr, u, 6.6, 1.5, 4.2, 'pointed', 'dress', dep=0.5, bars=False, fw=0.24, sill=True)
    tracery(fr, u, 6.6, 1.5, 4.2, 0.5)
for k in range(NA + 1):
    u = pier * (k + 0.5) + AW * k
    spring = -0.4 + AH - 0.62 * AW
    fr.prism('dress', quad(u - pier / 2 - 0.12, spring - 0.3, u + pier / 2 + 0.12, spring + 0.05), -0.1, 0.36)
    fr.prism('dress', quad(u - pier / 2 - 0.08, -0.8, u + pier / 2 + 0.08, 0.35), -0.1, 0.3)
fr.prism('dress', quad(-0.03, AR - 0.05, TW, AR + 0.3), -0.1, 0.22)
for k in range(int(TW / 1.0)):
    u = 0.5 + k * 1.0
    fr.prism('dress', quad(u - 0.17, UP - 1.0, u + 0.17, UP - 0.55), -0.1, 0.22)
    fr.prism('dress', quad(u - 0.2, UP - 0.55, u + 0.2, UP - 0.1), -0.1, 0.44)
fr.prism('lime', quad(-0.45, UP - 0.12, TW, UP + 1.0), -0.7, 0.46)
NM = 14
for k in range(NM):
    u = (k + 0.5) * TW / NM
    fr.prism('lime', quad(u - 0.55, UP + 0.95, u + 0.55, UP + 2.2), -0.7, 0.46)
    fr.prism('dress', quad(u - 0.63, UP + 2.15, u + 0.63, UP + 2.36), -0.78, 0.54)
for u in (3.2, TW - 4.0):                                                    # the dragon spouts
    x, y = fr.xy(u, 0.0)
    beam('copper', (x, y - 0.2, UP + 0.35), (x, y - 2.3, UP + 0.55), 0.28)
    K.blob('copper', x, y - 2.45, UP + 0.6, 0.3, 0.8)
    K.blob('copper', x, y - 1.3, UP + 0.72, 0.18)
fr.build('lime', quad(-0.03, -0.8, TW, UP), 1.0)
# the loggia behind the arcade: its back wall with doors and windows, its vault
lb = Face(TX0, -3.2, TX1, -3.2)
for k, u in enumerate(AU):
    if k % 2 == 0:
        doorway(lb, u, 0.1, 1.4, 3.0, 'pointed', 'dress', dep=0.4, orders=1, step=False)
    else:
        window(lb, u, 1.6, 1.0, 1.5, 'rect', 'dress', dep=0.35)
lb.build('lime', quad(0, -0.8, TW, AR + 0.3), 0.8)
K.box('lime', TX0 + 0.1, -5.1, TX1, -3.0, AR - 0.1, AR + 0.5)
# the west end with its stepped gable
we = Face(TX0, TY1, TX0, TY0 + 0.5)
WL = we.L
doorway(we, 7.5, 0.2, 1.4, 2.8, 'pointed', 'dress', orders=2)
window(we, 3.2, 1.4, 1.1, 1.8, 'rect', 'dress')
for u in (3.2, 8.3):
    window(we, u, 6.6, 1.4, 4.0, 'pointed', 'dress', dep=0.5, bars=False, fw=0.22)
    tracery(we, u, 6.6, 1.4, 4.0, 0.5)
we.prism('dress', quad(0, AR - 0.05, WL, AR + 0.3), -0.1, 0.22)
SLW = 2.0
APW = UP + SLW * WL / 2
for s in (-1, 1):
    window(we, WL / 2 + s * 1.7, UP + 1.0, 0.75, 1.4, 'pointed', 'dress', dep=0.4, fw=0.16)
window(we, WL / 2, UP + 4.4, 0.8, 1.6, 'pointed', 'dress', dep=0.4, fw=0.16)
window(we, WL / 2, UP + 7.4, 0.7, 0.8, 'round', 'dress', dep=0.35, fw=0.14, bars=False)
we.build('lime', gable_front(we, 'stepped', 0.0, WL, -0.8, UP, SLW, APW, 'lime', 'dress', steps=6), 1.0)
YC = TY1 - WL / 2
K.box('lime', TX0 + 0.3, -3.0, TX1, TY1, -0.8, UP)
gable_roof_x('roofX', TX0 + 0.4, TX1 - 0.3, YC - 5.45, YC + 5.45, UP - 0.1, UP + 10.7, over=0.0, lip=0.11)
K.prism_x('lime', TX1 - 0.7, TX1 - 0.1, [(YC - 5.6, UP - 0.2), (YC + 5.6, UP - 0.2), (YC, UP + 10.9)])
# its tower: the square foot, the octagon with its windows, the gallery, and the spire of two bells and two lanterns
SQ = 15.6
tf = Face(TTX0, TTY0, TTX1, TTY0)
portal(tf, 3.0, 0.1, 1.3, 2.7, orders=2, step=0.3, dstep=0.25)
slit(tf, 3.0, 4.6, 0.36, 1.6, dep=0.6)
window(tf, 3.0, 7.4, 0.9, 1.6, 'round', 'dress', dep=0.45, fw=0.18)
window(tf, 3.0, 11.2, 0.9, 1.7, 'round', 'dress', dep=0.45, fw=0.18)
tf.build('lime', quad(-0.03, -0.8, TTX1 - TTX0, SQ), 1.1)
K.box('lime', TTX0 - 0.1, TTY0 + 0.6, TTX1, TTY1, -0.8, SQ)
SQO = [(TTX0, TTY0), (TTX1, TTY0), (TTX1, TTY1), (TTX0, TTY1)]
K.cornice('dress', SQO, SQ + 0.1, out=0.5, h=0.75)
OC, R8, OT = ((TTX0 + TTX1) / 2, (TTY0 + TTY1) / 2), 2.75, 30.4
OCT = [(OC[0] + R8 * math.cos((k + 0.5) * math.pi / 4), OC[1] + R8 * math.sin((k + 0.5) * math.pi / 4)) for k in range(8)]
for k in range(8):
    (ax, ay), (bx, by) = OCT[k], OCT[(k + 1) % 8]
    of = Face(ax, ay, bx, by)
    if math.cos((k + 1) * math.pi / 4 - CAM) > -0.35:
        window(of, of.L / 2, SQ + 2.0, 0.66, 1.5, 'round', 'dress', dep=0.32, bars=False, fw=0.14)
        window(of, of.L / 2, SQ + 7.6, 0.66, 1.7, 'round', 'dress', dep=0.32, bars=False, fw=0.14)
    of.build('lime', quad(0, SQ - 0.2, of.L, OT), 0.5)
    K.solid('dress', [(ax + 0.16 * math.cos(2 * math.pi * j / 6), ay + 0.16 * math.sin(2 * math.pi * j / 6)) for j in range(6)], SQ, OT)
K.solid('lime', offset_outline(OCT, -0.4), SQ - 0.2, OT - 0.1)
K.band('dress', OCT, SQ + 5.5, SQ + 5.85, 0.22)
K.solid('dress', offset_outline(OCT, 0.55), OT - 0.02, OT + 0.35)
K.band('dress', OCT, OT - 0.7, OT - 0.02, 0.3)
K.parapet(offset_outline(OCT, 0.38), OT + 0.33, closed=True, h=0.95, spacing=0.55, role='dress')
SPB = OT + 0.33
BELL1 = [(2.45, 0.0), (2.45, 0.5), (2.62, 1.2), (2.48, 2.0), (2.0, 2.9), (1.35, 3.7), (1.0, 4.3), (0.95, 4.5)]
rev(nm('thBell'), DARKCU, BELL1, OC[0], OC[1], SPB, segs=8, rot=math.pi / 8)
ribs('darkcu', BELL1[1:], OC[0], OC[1], SPB, 8, math.pi / 8, 0.16, out=0.03)
rev(nm('thLanternFloor'), DARKCU, [(1.3, 0.0), (1.3, 0.2)], OC[0], OC[1], SPB + 4.45, segs=8, rot=math.pi / 8)
for k in range(8):
    a = math.pi / 8 + k * math.pi / 4
    beam('darkcu', (OC[0] + 1.05 * math.cos(a), OC[1] + 1.05 * math.sin(a), SPB + 4.6), (OC[0] + 1.05 * math.cos(a), OC[1] + 1.05 * math.sin(a), SPB + 6.45), 0.2)
rev(nm('thLanternCore'), SHADE, [(0.45, 0.0), (0.45, 1.9)], OC[0], OC[1], SPB + 4.6, segs=8)
rev(nm('thLanternCap'), DARKCU, [(1.32, 0.0), (1.32, 0.28)], OC[0], OC[1], SPB + 6.4, segs=8, rot=math.pi / 8)
BELL2 = [(1.15, 0.0), (1.25, 0.5), (1.0, 1.2), (0.62, 1.8), (0.44, 2.1)]
rev(nm('thBell2'), DARKCU, BELL2, OC[0], OC[1], SPB + 6.65, segs=8, rot=math.pi / 8)
ribs('darkcu', BELL2, OC[0], OC[1], SPB + 6.65, 8, math.pi / 8, 0.12, out=0.02)
for k in range(8):
    a = math.pi / 8 + k * math.pi / 4
    beam('darkcu', (OC[0] + 0.42 * math.cos(a), OC[1] + 0.42 * math.sin(a), SPB + 8.7), (OC[0] + 0.42 * math.cos(a), OC[1] + 0.42 * math.sin(a), SPB + 9.9), 0.12)
rev(nm('thLantern2Cap'), DARKCU, [(0.58, 0.0), (0.58, 0.18)], OC[0], OC[1], SPB + 9.85, segs=8, rot=math.pi / 8)
NEEDLE = [(0.5, 0.0), (0.5, 0.25), (0.05, 5.0), (0.0, 5.2)]
rev(nm('thNeedle'), DARKCU, NEEDLE, OC[0], OC[1], SPB + 10.0, segs=8, rot=math.pi / 8)
ribs('darkcu', NEEDLE[1:3], OC[0], OC[1], SPB + 10.0, 8, math.pi / 8, 0.09, out=0.02)
TOPZ = SPB + 15.2
K.blob('gold', OC[0], OC[1], TOPZ, 0.3)
K.box('iron', OC[0] - 0.05, OC[1] - 0.05, OC[0] + 0.05, OC[1] + 0.05, TOPZ, TOPZ + 2.3)
beam('gold', (OC[0], OC[1], TOPZ + 0.35), (OC[0], OC[1], TOPZ + 1.25), 0.34, 0.24)            # Old Thomas: his body,
K.blob('gold', OC[0], OC[1], TOPZ + 1.45, 0.17)                                               # his head,
beam('gold', (OC[0] + 0.3, OC[1], TOPZ + 0.3), (OC[0] + 0.3, OC[1], TOPZ + 2.2), 0.07)       # his pole and banner
K.relief('gold', OC[0] + 0.3, OC[1], 0.0, -1.0, -0.03, 0.03, [(0.0, TOPZ + 1.45), (1.0, TOPZ + 1.5), (0.95, TOPZ + 2.15), (0.0, TOPZ + 2.2)])

# ------------------------------------------------------------------ St Olaf's: the tower, its spire, its nave
OW, OH = OX1 - OX0, 46.0
ofr = Face(OX0, OY0, OX1, OY0)
portal(ofr, OW / 2, 0.1, 2.4, 5.0, orders=3)
window(ofr, OW / 2, 9.6, 2.6, 7.6, 'pointed', 'dress', dep=0.6, bars=False, fw=0.3)
tracery(ofr, OW / 2, 9.6, 2.6, 7.6, 0.6, lights=3)
for s in (-1, 1):
    window(ofr, OW / 2 + 2.1 * s, 23.2, 1.1, 6.2, 'pointed', 'dress', dep=0.55, bars=False, fw=0.24)
for s in (-1, 0, 1):
    window(ofr, OW / 2 + 2.5 * s, 34.8, 1.05, 6.6, 'pointed', 'dress', glass='shade', dep=0.75, bars=False, fw=0.24)
    louvres(ofr, OW / 2 + 2.5 * s, 34.8, 1.05, 6.6, 0.75)
ofr.build('lime', quad(-0.03, -0.8, OW, OH), 1.5)
oside = Face(OX0, OY1, OX0, OY0 + 0.6)
OL = oside.L
window(oside, OL / 2, 11.0, 1.5, 6.5, 'pointed', 'dress', dep=0.6, bars=False, fw=0.26)
tracery(oside, OL / 2, 11.0, 1.5, 6.5, 0.6)
for s in (-1, 1):
    window(oside, OL / 2 + 2.1 * s, 23.2, 1.1, 6.2, 'pointed', 'dress', dep=0.55, bars=False, fw=0.24)
for s in (-1, 0, 1):
    window(oside, OL / 2 + 2.5 * s, 34.8, 1.05, 6.6, 'pointed', 'dress', glass='shade', dep=0.75, bars=False, fw=0.24)
    louvres(oside, OL / 2 + 2.5 * s, 34.8, 1.05, 6.6, 0.75)
oside.build('lime', quad(0, -0.8, OL, OH), 1.5)
K.box('lime', OX0 + 0.6, OY0 + 0.6, OX1, OY1, -0.8, OH)
OSQ = [(OX0, OY0), (OX1, OY0), (OX1, OY1), (OX0, OY1)]
K.plinth('dress', OSQ, h=1.0, out=0.35)
for z in (8.8, 21.2, 32.8):
    K.string_course('dress', OSQ, z, out=0.3, h=0.4)
for x, y, nx_, ny_ in ((OX0 + 0.9, OY0, 0, -1), (OX0, OY0 + 0.9, -1, 0), (OX1 - 0.9, OY0, 0, -1), (OX0, OY1 - 0.9, -1, 0)):
    K.buttress(x, y, nx_, ny_, 1.7, 2.0, 32.0, steps=4, role='lime')
K.cornice('dress', OSQ, OH + 0.6, out=0.7, h=1.0)
K.solid('dress', OSQ, OH - 0.05, OH + 0.6)
K.parapet(offset_outline(OSQ, -0.35), OH + 0.6, closed=True, h=1.1, spacing=0.7, role='dress')
for x, y in OSQ:
    K.pinnacle(x + (0.7 if x == OX0 else -0.7), y + (0.7 if y == OY0 else -0.7), OH + 0.6, 6.5, 1.3, shaft='lime', top='dress', crockets='dress')
OCX, OCY = (OX0 + OX1) / 2, (OY0 + OY1) / 2
SPZ = OH + 0.6
SPIRE = [(4.9, 0.0), (4.9, 1.3), (0.28, 32.5), (0.0, 33.8)]
rev(nm('olafSpire'), COPPER, SPIRE, OCX, OCY, SPZ, segs=8, rot=math.pi / 8)
rev(nm('olafSpireFoot'), COPPER, [(5.15, 0.0), (5.15, 0.45), (4.9, 0.6)], OCX, OCY, SPZ + 1.1, segs=8, rot=math.pi / 8)
ribs('copper', SPIRE[1:3], OCX, OCY, SPZ, 8, math.pi / 8, 0.2, out=0.04)
for k in range(8):                                                           # the standing seams up each face
    a0, a1 = math.pi / 8 + k * math.pi / 4, math.pi / 8 + (k + 1) * math.pi / 4
    for t in (1 / 3, 2 / 3):
        bx = (1 - t) * math.cos(a0) + t * math.cos(a1)
        by = (1 - t) * math.sin(a0) + t * math.sin(a1)
        nrm = math.hypot(bx, by)
        A = (OCX + 4.9 * bx + 0.05 * bx / nrm, OCY + 4.9 * by + 0.05 * by / nrm, SPZ + 1.3)
        B = (OCX + 0.28 * bx + 0.03 * bx / nrm, OCY + 0.28 * by + 0.03 * by / nrm, SPZ + 32.5)
        beam('copper', A, B, 0.12)
for k in (0, 2, 4, 6):                                                       # the little gabled lucarnes on the spire
    a = k * math.pi / 4
    c, s_ = math.cos(a), math.sin(a)
    rr = 4.9 * math.cos(math.pi / 8) * (1 - 7.0 / 31.2)
    x, y, z = OCX + (rr + 0.55) * c, OCY + (rr + 0.55) * s_, SPZ + 7.0
    K.side_prism('copper', x, y, c, s_, 1.3, [(-1.6, z - 0.4), (0.0, z - 0.4), (0.0, z + 1.4), (-1.6, z + 1.4)])
    K.relief('copper', x, y, c, s_, -1.8, 0.15, [(-0.85, z + 1.35), (0.85, z + 1.35), (0.0, z + 2.3)])
    K.opening('shade', x, y, z, 0.55, 1.1, c, s_, 'round', 0.12)
    K.relief('copper', x, y, c, s_, -0.1, 0.12, [(u, z + v) for u, v in band(0.85, 1.25, 0.55, 1.12, 'round')])
K.blob('gold', OCX, OCY, SPZ + 34.0, 0.45)
K.box('gold', OCX - 0.09, OCY - 0.09, OCX + 0.09, OCY + 0.09, SPZ + 34.2, SPZ + 36.8)
K.box('gold', OCX - 0.8, OCY - 0.09, OCX + 0.8, OCY + 0.09, SPZ + 35.7, SPZ + 35.95)
# the nave
NY0, NY1 = OY0 + 1.0, OY1 - 1.0
NE = 16.5
nf = Face(OX1, NY0, NAVE_X1, NY0)
for j in range(3):
    u = (j + 0.5) * nf.L / 3
    window(nf, u, 4.6, 2.0, 9.0, 'pointed', 'dress', dep=0.55, bars=False, fw=0.26)
    tracery(nf, u, 4.6, 2.0, 9.0, 0.55)
nf.prism('dress', quad(0, NE - 0.6, nf.L, NE - 0.1), -0.1, 0.35)
nf.build('lime', quad(0, -0.8, nf.L, NE), 1.0)
for j in range(4):
    K.buttress(OX1 + 0.6 + j * (nf.L - 1.2) / 3, NY0, 0, -1, 1.4, 2.1, NE - 2.5, steps=2, role='lime')
K.box('lime', OX1 - 0.2, NY0 + 0.6, NAVE_X1, NY1, -0.8, NE)
gable_roof_x('roofX', OX1 - 0.3, NAVE_X1 + 0.4, NY0, NY1, NE - 0.05, NE + 10.0, lip=0.11)

# ------------------------------------------------------------------ Toompea: the castle, Tall Hermann, Landskrone, the palace
CX0, CY0, CX1, CY1 = -56.0, 1.0, -38.0, 15.0
clo, chi = footing(CX0, CY0, CX1, CY1)
CZ, CW = chi, 13.0
cf = Face(CX0, CY0, CX1, CY0)
for u in (4.2, 9.0, 13.8):
    slit(cf, u, CZ + 3.0, 0.34, 1.6, dep=0.6)
    window(cf, u, CZ + 7.4, 0.8, 1.3, 'rect', 'dress', dep=0.42, fw=0.16)
cf.build('lime', quad(-0.03, clo - 1.0, cf.L, CZ + CW), 2.0)
cl = Face(CX0, CY1, CX0, CY0 + 0.6)
for u in (3.5, 8.5):
    slit(cl, u, CZ + 3.0, 0.34, 1.6, dep=0.6)
    window(cl, u, CZ + 7.4, 0.8, 1.3, 'rect', 'dress', dep=0.42, fw=0.16)
cl.build('lime', quad(0, clo - 1.0, cl.L, CZ + CW), 2.0)
K.box('lime', CX1 - 2.0, CY0 + 0.5, CX1, CY1, clo - 1.0, CZ + CW)
K.box('lime', CX0 + 0.5, CY1 - 2.0, CX1, CY1, clo - 1.0, CZ + CW)
K.merlons([(CX0 + 0.4, CY0 + 0.6), (CX1 - 0.4, CY0 + 0.6), (CX1 - 0.4, CY1 - 0.6), (CX0 + 0.4, CY1 - 0.6)], CZ + CW, closed=True, w=1.0, h=1.4,
          step=1.9, depth=1.6, role='lime')
for z in (CZ + CW - 0.05,):
    K.solid('dress', [(CX0 - 0.05, CY0 - 0.05), (CX1 + 0.05, CY0 - 0.05), (CX1 + 0.05, CY0 + 2.0), (CX0 + 2.0, CY0 + 2.0), (CX0 + 2.0, CY1 + 0.05),
                      (CX0 - 0.05, CY1 + 0.05)], z, z + 0.12)
# the palace inside the walls, its pink front over them
PX0, PY0, PX1, PY1 = CX0 + 2.0, CY0 + 3.2, CX1 - 2.0, CY1 - 2.0
PH = 18.5
pf = Face(PX0, PY0, PX1, PY0)
for j in range(7):
    u = (j + 0.5) * pf.L / 7
    window(pf, u, CZ + 13.8, 1.0, 1.9, 'rect', 'trim', dep=0.4, hood=True)
    window(pf, u, CZ + 9.6, 1.0, 2.1, 'rect', 'trim', dep=0.4)
for j in range(8):
    u = j * pf.L / 7
    pf.prism('trim', quad(u - 0.3, CZ + 12.6, u + 0.3, CZ + PH - 0.6), -0.1, 0.2)
pf.prism('trim', quad(-0.03, CZ + 12.75, pf.L, CZ + 13.15), -0.1, 0.22)
pf.build('palace', quad(-0.03, clo - 1.0, pf.L, CZ + PH), 0.6)
pl_ = Face(PX0, PY1, PX0, PY0 + 0.3)
for j in range(3):
    u = (j + 0.5) * pl_.L / 3
    window(pl_, u, CZ + 13.8, 1.0, 1.9, 'rect', 'trim', dep=0.4, hood=True)
pl_.build('palace', quad(0, clo - 1.0, pl_.L, CZ + PH), 0.6)
K.box('palace', PX0 + 0.4, PY0 + 0.5, PX1, PY1, clo - 1.0, CZ + PH)
K.cornice('trim', [(PX0, PY0), (PX1, PY0), (PX1, PY1), (PX0, PY1)], CZ + PH + 0.1, out=0.55, h=0.8)
hip_tiled('roofC', PX0, PY0, PX1, PY1, CZ + PH + 0.05, 4.6, over=0.5, courses=7)
# Tall Hermann at the corner, flying the flag
HX0, HY0, HX1, HY1 = CX0 - 3.6, CY0 - 3.6, CX0 + 3.6, CY0 + 3.6
hlo, hhi = footing(HX0, HY0, HX1, HY1)
HZ, HH = max(hhi, CZ), 31.0
for (ax, ay, bx, by) in ((HX0, HY0, HX1, HY0), (HX0, HY1, HX0, HY0 + 0.6)):
    hf = Face(ax, ay, bx, by)
    hL = hf.L
    for z in (HZ + 3.4, HZ + 13.2, HZ + 21.6):
        for t in (0.28, 0.72):
            slit(hf, hL * t, z, 0.4, 1.9, dep=0.6)
    window(hf, hL / 2, HZ + 8.2, 0.95, 1.7, 'rect', 'dress', dep=0.45, fw=0.18, bars=False)
    window(hf, hL / 2, HZ + 17.4, 0.95, 1.8, 'round', 'dress', dep=0.45, fw=0.18, bars=False)
    for t in (0.3, 0.7):
        window(hf, hL * t, HZ + 24.7, 0.8, 1.5, 'round', 'dress', dep=0.45, fw=0.16, bars=False)
    ue = hL + 0.47 if ax == bx else hL
    for zc in (HZ + 11.3, HZ + 20.3):
        hf.prism('dress', quad(-0.12 if ay == by else 0.0, zc, ue, zc + 0.3), -0.1, 0.12)
    hf.build('lime', quad(-0.03, hlo - 1.0, hL, HZ + HH - 3.0), 1.2)
K.box('lime', HX0 + 0.6, HY0 + 0.6, HX1, HY1, hlo - 1.0, HZ + HH - 3.0)
HSQ = [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)]
for k in range(4):
    (ax, ay), (bx, by) = HSQ[k], HSQ[(k + 1) % 4]
    L = math.hypot(bx - ax, by - ay)
    for j in range(7):
        t = (j + 0.5) / 7
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        nx_, ny_ = (by - ay) / L, -(bx - ax) / L
        K.side_prism('dress', x, y, nx_, ny_, 0.42, [(-0.2, HZ + HH - 3.8), (0.25, HZ + HH - 3.8), (0.6, HZ + HH - 3.0), (-0.2, HZ + HH - 3.0)])
K.solid('lime', offset_outline(HSQ, 0.6), HZ + HH - 3.05, HZ + HH)
K.merlons(offset_outline(HSQ, 0.3), HZ + HH, closed=True, w=0.9, h=1.2, step=1.75, depth=0.8, role='lime')
FX, FY = (HX0 + HX1) / 2, (HY0 + HY1) / 2
K.box('white', FX - 0.11, FY - 0.11, FX + 0.11, FY + 0.11, HZ + HH, HZ + HH + 10.5)
K.blob('gold', FX, FY, HZ + HH + 10.6, 0.22)
for k, role in enumerate(('flagBlue', 'flagBlack', 'white')):
    z1 = HZ + HH + 10.2 - 1.15 * k
    K.relief(role, FX + 0.12, FY, 0.0, -1.0, -0.05, 0.05, [(0.0, z1 - 1.15), (6.4, z1 - 1.15 - 0.35), (6.4, z1 - 0.35), (0.0, z1)])
# Landskrone at the other corner
lx, ly = CX1 + 0.5, CY0 - 0.5
lo, hi = footing(lx - 3.6, ly - 3.6, lx + 3.6, ly + 3.6)
tower(lx, ly, 3.6, CW + 6.0 + (CZ - hi), 'a', hi)

# ------------------------------------------------------------------ the Alexander Nevsky Cathedral
NX0, NYA, NX1, NYB = -36.0, 23.0, -20.0, 34.0
nlo, nhi = footing(NX0 - 5.0, NYA, NX1, NYB)
NZ, NEH = nhi, 11.0
nfr = Face(NX0, NYA, NX1, NYA)
NL = nfr.L
for u in (2.4, 5.4, NL - 5.4, NL - 2.4):
    window(nfr, u, NZ + 1.3, 1.15, 2.9, 'round', 'trim', dep=0.42, fw=0.2, hood=True)
    window(nfr, u, NZ + 6.3, 1.0, 2.5, 'round', 'trim', dep=0.42, fw=0.18)
doorway(nfr, NL / 2, NZ + 0.2, 1.8, 3.6, 'round', 'trim', orders=2)
window(nfr, NL / 2, NZ + 5.6, 1.4, 3.2, 'round', 'trim', dep=0.45, fw=0.22)
for u in (0.0, 3.9, 6.6, NL - 6.6, NL - 3.9, NL):
    nfr.prism('trim', quad(u - 0.32, NZ - 0.2, u + 0.32, NZ + NEH - 0.4), -0.1, 0.24)
nfr.build('nevsky', quad(-0.03, nlo - 1.0, NL, NZ + NEH), 0.7)
K.pediment(NX0 + 3.6, NYA, NX0 + NL - 3.6, NYA, NZ + NEH - 0.2, 3.2, out=0.7, role='trim', fill='nevsky')
nsd = Face(NX0, NYB, NX0, NYA + 0.4)
for u in (2.5, nsd.L - 2.8):
    window(nsd, u, NZ + 1.3, 1.15, 2.9, 'round', 'trim', dep=0.42, fw=0.2, hood=True)
    window(nsd, u, NZ + 6.3, 1.0, 2.5, 'round', 'trim', dep=0.42, fw=0.18)
nsd.build('nevsky', quad(0, nlo - 1.0, nsd.L, NZ + NEH), 0.7)
K.box('nevsky', NX0 + 0.4, NYA + 0.5, NX1, NYB, nlo - 1.0, NZ + NEH)
NOUT = [(NX0, NYA), (NX1, NYA), (NX1, NYB), (NX0, NYB)]
K.cornice('trim', NOUT, NZ + NEH + 0.15, out=0.55, h=0.8)
K.plinth('trim', NOUT, h=0.8, out=0.22)
K.hip('onion', NX0, NYA, NX1, NYB, NZ + NEH + 0.1, 2.4, over=0.45)


def onion(x, y, z, R, drum_h, wins, name):
    """An onion dome on its drum: the drum with its round-headed windows cut in and its cornice, the onion with ribs
    standing on it, a gilt ball and an Orthodox cross."""
    holes = [(2 * math.pi * (k + 0.5) / wins, R * 0.42, z + drum_h * 0.22, z + drum_h * 0.78, 0.35, 1) for k in range(wins)]
    drum(nm(name + 'Drum'), [ROLES['nevsky'], GLASS], x, y, R, z - 0.3, z + drum_h, holes, segs=48)
    for a, w, zb, zt, dep, back in holes:
        c, s_ = math.cos(a), math.sin(a)
        K.relief('trim', x + R * c, y + R * s_, c, s_, -0.15, 0.14, [(u, zb + v) for u, v in band(w + 0.4, zt - zb + 0.25, w + 0.04, zt - zb + 0.06, 'round')])
        K.relief('trim', x + R * c, y + R * s_, c, s_, -0.15, 0.2, quad(-w / 2 - 0.25, zb - 0.22, w / 2 + 0.25, zb - 0.03))
        ca, sa = math.cos(a + math.pi / wins), math.sin(a + math.pi / wins)
        K.relief('trim', x + R * ca, y + R * sa, ca, sa, -0.15, 0.16, quad(-0.18, z, 0.18, z + drum_h))
    rev(nm(name + 'Cornice'), TRIM, [(R - 0.2, z + drum_h - 0.1), (R + 0.35, z + drum_h - 0.1), (R + 0.35, z + drum_h + 0.25), (R - 0.2, z + drum_h + 0.25)],
        x, y, 0.0, segs=48, ring=True)
    prof = [(0.95, 0.0), (1.12, 0.18), (1.22, 0.45), (1.16, 0.75), (0.95, 1.05), (0.62, 1.38), (0.33, 1.65), (0.15, 1.92), (0.06, 2.2), (0.0, 2.45)]
    prof = [(R * a, R * b) for a, b in prof]
    zo = z + drum_h + 0.2
    rev(nm(name), ONION, prof, x, y, zo, segs=40, smooth=True)
    ribs('onion', prof[:-1], x, y, zo, 16, 0.0, max(0.1, R / 20.0), out=0.03)
    top = zo + R * 2.45
    K.blob('gold', x, y, top + 0.15, max(0.18, R * 0.1))
    ch = max(1.6, R * 0.95)
    K.box('gold', x - 0.07, y - 0.07, x + 0.07, y + 0.07, top, top + ch)
    for zz, hw in ((0.82, 0.18), (0.62, 0.36)):
        K.box('gold', x - hw, y - 0.07, x + hw, y + 0.07, top + ch * zz, top + ch * zz + 0.12)
    beam('gold', (x - 0.28, y, top + ch * 0.25), (x + 0.28, y, top + ch * 0.35), 0.1)


NCX, NCY = (NX0 + NX1) / 2, (NYA + NYB) / 2
K.box('nevsky', NCX - 3.6, NCY - 3.6, NCX + 3.6, NCY + 3.6, NZ + NEH - 0.5, NZ + NEH + 1.5)
K.cornice('trim', [(NCX - 3.6, NCY - 3.6), (NCX + 3.6, NCY - 3.6), (NCX + 3.6, NCY + 3.6), (NCX - 3.6, NCY + 3.6)], NZ + NEH + 1.6, out=0.35, h=0.5)
onion(NCX, NCY, NZ + NEH + 1.5, 3.0, 5.4, 8, 'nvMain')
for dx, dy in ((-5.2, -3.2), (5.2, -3.2), (-5.2, 3.2), (5.2, 3.2)):
    onion(NCX + dx, NCY + dy, NZ + NEH + 0.9, 1.55, 3.0, 6, 'nvSmall')
# its belfry at the west end
BX0, BY0, BX1, BY1 = NX0 - 4.8, NCY - 2.6, NX0 + 0.2, NCY + 2.6
bf = Face(BX0, BY0, BX1, BY0)
bfl = Face(BX0, BY1, BX0, BY0 + 0.4)
for g in (bf, bfl):
    window(g, g.L / 2, NZ + 1.6, 1.0, 2.6, 'round', 'trim', dep=0.4, fw=0.2)
    window(g, g.L / 2, NZ + 12.6, 1.3, 3.2, 'round', 'trim', glass='shade', dep=0.6, bars=False, fw=0.22)
    louvres(g, g.L / 2, NZ + 12.6, 1.3, 3.2, 0.6)
    g.prism('trim', quad(-0.03, NZ + NEH - 0.3, g.L, NZ + NEH + 0.15), -0.1, 0.3)
bf.build('nevsky', quad(-0.03, nlo - 1.0, bf.L, NZ + 16.8), 0.6)
bfl.build('nevsky', quad(0, nlo - 1.0, bfl.L, NZ + 16.8), 0.6)
K.box('nevsky', BX0 + 0.4, BY0 + 0.4, BX1, BY1, nlo - 1.0, NZ + 16.8)
K.cornice('trim', [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)], NZ + 17.0, out=0.4, h=0.6)
onion((BX0 + BX1) / 2, (BY0 + BY1) / 2, NZ + 16.95, 1.55, 2.2, 4, 'nvBelfry')

# ------------------------------------------------------------------ the Dome Church: its white tower under the black helm, its nave
DX0, DY0, DX1, DY1 = -20.0, 43.0, -12.0, 51.0
dlo, dhi = footing(DX0 - 12.0, DY0, DX1, DY1)
DZ, DH = dhi, 25.0
for (ax, ay, bx, by) in ((DX0, DY0, DX1, DY0), (DX0, DY1, DX0, DY0 + 0.5)):
    g = Face(ax, ay, bx, by)
    window(g, g.L / 2, DZ + 2.0, 1.1, 2.6, 'round', 'trim', dep=0.42, fw=0.2)
    window(g, g.L / 2, DZ + 8.4, 1.1, 2.6, 'round', 'trim', dep=0.42, fw=0.2, hood=True)
    window(g, g.L / 2, DZ + 18.8, 1.5, 4.0, 'round', 'trim', glass='shade', dep=0.6, bars=False, fw=0.24)
    louvres(g, g.L / 2, DZ + 18.8, 1.5, 4.0, 0.6)
    for u in (0.35, g.L - 0.35):
        g.prism('trim', quad(u - 0.35, DZ - 0.2, u + 0.35, DZ + DH - 0.5), -0.1, 0.22)
    for z in (DZ + 6.8, DZ + 15.4):
        g.prism('trim', quad(-0.03, z, g.L, z + 0.35), -0.1, 0.26)
    g.build('domew', quad(-0.03, dlo - 1.0, g.L, DZ + DH), 0.7)
K.box('domew', DX0 + 0.5, DY0 + 0.5, DX1, DY1, dlo - 1.0, DZ + DH)
K.cornice('trim', [(DX0, DY0), (DX1, DY0), (DX1, DY1), (DX0, DY1)], DZ + DH + 0.2, out=0.6, h=0.9)
DCX, DCY = (DX0 + DX1) / 2, (DY0 + DY1) / 2
HELM = [(3.7, 0.0), (3.7, 0.4), (3.95, 1.3), (3.55, 2.5), (2.45, 3.7), (1.35, 4.6), (0.95, 5.0)]
rev(nm('domeHelm'), ONION, HELM, DCX, DCY, DZ + DH + 0.15, segs=8, rot=math.pi / 8)
ribs('onion', HELM[1:], DCX, DCY, DZ + DH + 0.15, 8, math.pi / 8, 0.18, out=0.03)
LZ = DZ + DH + 5.1
rev(nm('domeLanternFloor'), ONION, [(1.25, 0.0), (1.25, 0.2)], DCX, DCY, LZ - 0.1, segs=8, rot=math.pi / 8)
for k in range(8):
    a = math.pi / 8 + k * math.pi / 4
    beam('onion', (DCX + 1.0 * math.cos(a), DCY + 1.0 * math.sin(a), LZ + 0.1), (DCX + 1.0 * math.cos(a), DCY + 1.0 * math.sin(a), LZ + 2.0), 0.2)
rev(nm('domeLanternCore'), SHADE, [(0.42, 0.0), (0.42, 1.9)], DCX, DCY, LZ + 0.1, segs=8)
CUP = [(1.3, 0.0), (1.3, 0.25), (1.15, 0.7), (0.7, 1.35), (0.3, 1.8), (0.0, 4.6)]
rev(nm('domeCupola'), ONION, CUP, DCX, DCY, LZ + 2.0, segs=8, rot=math.pi / 8)
ribs('onion', CUP[1:5], DCX, DCY, LZ + 2.0, 8, math.pi / 8, 0.12, out=0.02)
K.blob('gold', DCX, DCY, LZ + 6.0, 0.3)
K.box('gold', DCX - 0.06, DCY - 0.06, DCX + 0.06, DCY + 0.06, LZ + 6.0, LZ + 7.8)
K.relief('gold', DCX, DCY, 0.0, -1.0, -0.03, 0.03, [(-0.5, LZ + 7.0), (0.6, LZ + 7.0), (0.75, LZ + 7.5), (0.2, LZ + 7.9), (-0.3, LZ + 7.6)])
DNX0 = -32.5
dn = Face(DNX0, DY0 + 1.0, DX0, DY0 + 1.0)
for j in range(3):
    u = (j + 0.5) * dn.L / 3
    window(dn, u, DZ + 3.4, 1.5, 4.6, 'round', 'trim', dep=0.45, fw=0.24)
dn.prism('trim', quad(0, DZ + 11.2, dn.L, DZ + 11.6), -0.1, 0.3)
dn.build('domew', quad(0, dlo - 1.0, dn.L, DZ + 11.6), 0.7)
dnl = Face(DNX0, DY1 - 0.5, DNX0, DY0 + 1.4)
window(dnl, dnl.L / 2, DZ + 3.4, 1.5, 4.6, 'round', 'trim', dep=0.45, fw=0.24)
dnl.build('domew', gable_front(dnl, 'pointed', 0.0, dnl.L, dlo - 1.0, DZ + 11.6, 1.6, DZ + 11.6 + 1.6 * dnl.L / 2, 'domew', 'trim'), 0.7)
K.box('domew', DNX0 + 0.5, DY0 + 1.5, DX0 + 0.2, DY1 - 0.5, dlo - 1.0, DZ + 11.6)
gable_roof_x('roofX', DNX0 + 0.4, DX0 + 0.3, DY0 + 1.0, DY1 - 0.5, DZ + 11.55, DZ + 11.55 + 1.6 * (DY1 - DY0 - 1.5) / 2, lip=0.1)

# ------------------------------------------------------------------ the Lower Town's houses in their rows, and a few on Toompea
GATE = tpos(266.5, RW)
SQ_CORNER = (4.0, TY0 - 22.0)
VIEW = [(TX0 - 4.0, TY0 - 24.0), (TTX1 + 4.0, TY0 - 24.0), (TTX1 + 4.0 - 0.53 * 14, TY0 - 24.0 - 0.85 * 14), (TX0 - 4.0 - 0.53 * 14, TY0 - 24.0 - 0.85 * 14)]


def in_poly(x, y, poly):
    inside = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            inside = not inside
    return inside


def seg_d(px, py, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - a[0] - t * dx, py - a[1] - t * dy)


def town_blocked(x, y):
    if math.hypot(x, y) > (RW - 8.0 if walled(x, y) else OPEN_R - 2.0):
        return True
    if TX0 - 4.0 < x < TTX1 + 4.0 and TY0 - 24.0 < y < TY1 + 3.0:
        return True
    if in_poly(x, y, VIEW):
        return True
    if OX0 - 3.5 < x < NAVE_X1 + 3.0 and OY0 - 3.5 < y < OY1 + 3.0:
        return True
    if seg_d(x, y, GATE, SQ_CORNER) < 6.0:
        return True
    return max(gz(x + i, y + j) for i in (-4.0, 0.0, 4.0) for j in (-4.0, 0.0, 4.0)) > 0.08


ROWS = [(-57.0, 3, 4), (-41.0, 3, 4), (-25.0, 3, 4), (-9.0, 3, 4), (7.0, 3, 4), (23.0, 3, 4), (39.0, 3, 4)]
HOUSES = []
for yf, f0, f1 in ROWS:
    x, prev = -OPEN_R, False
    while x < OPEN_R:
        w = rng.uniform(6.3, 8.9)
        d = rng.uniform(11.0, 13.0)
        if prev and rng.random() < 0.1:
            x += rng.uniform(2.6, 4.0)
            prev = False
            continue
        pts = [(x, yf), (x + w, yf), (x, yf + d), (x + w, yf + d), (x + w / 2, yf), (x + w / 2, yf + d)]
        if any(town_blocked(px, py) for px, py in pts):
            x += 1.0
            prev = False
            continue
        HOUSES.append((x, x + w, yf, yf + d, rng.randint(f0, f1), not prev))
        prev = True
        x += w
KINDS = ('stepped', 'pointed', 'niches')
for k, (x0, x1, yf, yb, floors, open_) in enumerate(HOUSES):
    wall = 'lime' if rng.random() < 0.12 else f'p{rng.randrange(len(PLASTERS))}'
    house(x0, x1, yf, yb, floors, rng.choice(KINDS), wall, left_open=open_, seed=300 + k)
for k, (x0, x1, yf, yb, floors, kind) in enumerate(((-35.5, -29.5, 13.5, 20.5, 2, 'stepped'), (-29.5, -24.0, 14.0, 21.0, 2, 'pointed'),
                                                     (-58.0, -51.5, 19.0, 27.0, 2, 'niches'), (-51.5, -45.0, 19.0, 27.0, 2, 'stepped'))):
    lo, hi = footing(x0, yf, x1, yb)
    house(x0, x1, yf, yb, floors, kind, f'p{(3 * k + 1) % len(PLASTERS)}', z0=hi, zb=lo - 1.0, left_open=True, seed=900 + k)

K.build(ROLES)

# ------------------------------------------------------------------ trees in groups on Toompea's slopes and by the walls, people
BUILT = [(TX0, TTY0, TTX1, TY1), (OX0, OY0, NAVE_X1, OY1), (CX0 - 4.0, CY0 - 4.0, CX1 + 4.0, CY1), (NX0 - 5.0, NYA, NX1, NYB),
         (DNX0, DY0, DX1, DY1)] + [(x0, yf, x1, yb) for x0, x1, yf, yb, *_ in HOUSES]


def near_built(tx, ty, r):
    x, y, rr = tx / S, ty / S, r / S + 2.0
    b = math.degrees(math.atan2(y, x)) % 360.0
    if (b > 255.0 or b < 76.0) and abs(math.hypot(x, y) - RW) < 9.0:
        return True
    return any(x0 - rr < x < x1 + rr and y0 - rr < y < y1 + rr for x0, y0, x1, y1 in BUILT)


GREENS = ('#4a8a34', '#56973b', '#3f7a2e')


def toompea_slope(x, y):
    """Toompea's park slopes, from behind its buildings round to the left rim (tile units; above 0 inside)."""
    r, b = math.hypot(x, y), math.degrees(math.atan2(y, x)) % 360.0
    return min((r - 1.0) * 5.0, (1.46 - r) * 5.0, (b - 112.0) / 25.0, (214.0 - b) / 25.0)


wood(land, area=toompea_slope, kind='broadleaf', size=0.05, cap=150, seed=21, colours=GREENS, gaps=0.08, avoid=near_built)


BUILT_TIGHT = [(HX0, HY0, CX1 + 1.0, CY1), (NX0 - 5.0, NYA, NX1, NYB), (DNX0, DY0, DX1, DY1), (-58.0, 19.0, -45.0, 27.0), (-35.5, 13.5, -24.0, 21.0)] + [(x0, yf, x1, yb) for x0, x1, yf, yb, *_ in HOUSES]


def bank_wood(seed=41, cap=320):
    """Crowns grouped over Toompea's slopes down to the rim, where the woods leave a bare lawn (they keep off ground that steep),
    clear of its paving: the same soft lumpy crowns, in the same three greens, each set on the lowest ground under it."""
    r_ = random.Random(seed)
    mats = [material(nm('tlBank'), c, 0.85, vary=scenery._shade(c, 0.9), vary_scale=40.0, bump=0.35, bump_scale=120.0) for c in GREENS]
    blobs = [[] for _ in GREENS]
    placed = 0
    for _ in range(cap * 300):
        if placed >= cap:
            break
        x, y = r_.uniform(-1.5, 0.3), r_.uniform(-0.6, 1.5)
        if toompea_slope(x, y) <= 0.0 or (land.z(x, y) > 0.2 and land.slope(x, y) < 0.75
                                             and any(math.hypot(x / S - cx, y / S - cy) < rr for cx, cy, rr in TOP_PAVED)):
            continue
        r = 0.05 * (0.6 + 0.7 * r_.random())
        xm, ym, rm = x / S, y / S, 0.35 * r / S + 0.3
        if any(x0 - rm < xm < x1 + rm and y0 - rm < ym < y1 + rm for x0, y0, x1, y1 in BUILT_TIGHT):
            continue
        if math.hypot(x, y) + 1.35 * r > scenery.REACH - 0.02 or not land.clear(x, y, 0.5 * r):
            continue
        ti = int(1.5 * (math.sin(x * 9.0 + 1.3) + math.cos(y * 7.0)) + 3.0 + r_.uniform(-0.6, 0.6)) % 3
        cz = land.ground(x, y, 0.5 * r) + r * r_.uniform(1.1, 1.35)
        blobs[ti].append(((x, y, G + cz), r * r_.uniform(0.85, 1.0), r_.uniform(0.66, 0.82)))
        for _ in range(r_.randint(2, 4)):
            a, o = r_.uniform(0.0, 2 * math.pi), r_.uniform(0.45, 0.7) * r
            blobs[ti].append(((x + o * math.cos(a), y + o * math.sin(a), G + cz - r_.uniform(0.05, 0.4) * r), r * r_.uniform(0.42, 0.66),
                              r_.uniform(0.65, 0.85)))
        land.occupy(x, y, r)
        placed += 1
    for mat, bl in zip(mats, blobs):
        if bl:
            blob_cloud(nm('tlBankWood'), mat, bl, subdivisions=2)


bank_wood()
wood(land, area=(0.12, 1.28, 0.14), kind='broadleaf', size=0.045, cap=14, seed=23, colours=GREENS, gaps=0.1, avoid=near_built)
wood(land, area=(1.36, -0.32, 0.09), kind='broadleaf', size=0.045, cap=8, seed=29, colours=GREENS, gaps=0.1, avoid=near_built)

SPOTS = [(-2.0, -14.0), (3.0, -18.0), (9.0, -12.0), (14.0, -20.0), (19.0, -15.0), (-4.0, -24.0), (6.0, -27.0), (24.0, -24.0),
         (-12.0, -34.0), (-17.0, -40.0), (-22.0, -45.0), (12.0, -9.0), (-1.0, -9.5)]
SPOTS += [(x, y, gz(x, y)) for x, y in ((-44.0, 18.5), (-40.0, 20.0), (-26.0, 21.0), (-21.0, 22.0), (-12.0, 41.0))]
K2 = Kit(PL)
K2.people(SPOTS, PL.people_scale(1.5), seed=5)

render('tallinn')
