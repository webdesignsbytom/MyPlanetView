# The Kazan Kremlin in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and drawn closer together
# than its buildings stand, seen from the south-south-west over the Spasskaya gate. Every window, door, loophole and
# arch is cut into its wall, the glass, the door leaf or the dark set back, frames, sills, hoods and archivolts standing
# proud. The white kremlin wall: its battered plinth, loopholes cut through the curtain, a string course, the
# breastwork with merlons each pierced by a loophole and capped, the paved wall walk behind, the deep arched niches of
# the inner side; round towers with their battered feet, loopholes and windows, a corbel table and tent roofs of green
# sheet iron in courses with standing seams, little gabled dormers and gilt finials; two with a look-out lantern and a
# second tent; square towers with the same tent on four sides. The Spasskaya gate tower: the deep arched gateway in its
# orders, the icon niche over it, the second square tier with its windows, the octagon with its clock dials set in
# round recesses, the open belfry octagon and the tall tent with two rows of dormers under the gilt star. The Qolsharif
# Mosque: its stylobate and steps, white walls between pilasters, tall pointed windows of blue glass with tracery in
# their recessed frames, the deep portal arch, the crown of pointed merlons, the corner domes, the octagon and the drum
# with their windows, the turquoise dome with its white ribs and lantern, the four minarets in octagonal tiers with
# windows, corbelled balconies and railings and turquoise tents under gilt crescents. The Annunciation Cathedral: its
# bays between pilaster strips under zakomara gables with their barrel roofs, framed windows, the kokoshnik tier round
# the drum, five drums with their windows and blue onion domes strewn with gilt stars under Orthodox crosses, the
# refectory before it. The leaning Soyembika Tower of red brick with white trim: seven tiers, square then octagonal,
# the arched passage, windows and open arcades cut into each, the green tent spire with its crescent. The Governor's
# Palace: its rusticated ground floor, pilasters, round-headed windows with hoods, the cornice, the pedimented middle
# with its porch, the hipped roof in courses with chimneys. Paved ways between lawns with grouped trees; visitors.
# The ground is one piece with the base (scenery's Land).
# Run: blender -b --factory-startup -P kazan-kremlin.py -- kazan-kremlin-1024.png 1024 kazan-kremlin.blend [samples]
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
S = 0.0271
CX0, CY0 = 0.0, 2.0
PL = Plan(S, origin=(CX0, CY0))
K = Kit(PL)
rng = random.Random(1552)
UID = itertools.count()
CAMV = (-math.sin(math.radians(32.0)), -math.cos(math.radians(32.0)))     # towards the camera, in plan
CAM = math.atan2(CAMV[1], CAMV[0])


def nm(prefix):
    return f'{prefix}{next(UID)}'


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def faces_cam(a, lim=0.0):
    return math.cos(a - CAM) > lim


# ------------------------------------------------------------------ the plan, in metres (x east, y north; the camera looks from the south-south-west)
KX, KY = 0.0, 2.0                                   # the mosque
AX, AY = 30.0, 7.0                                  # the cathedral
SX, SY = -28.0, 21.0                                # the Soyembika Tower
PX0, PX1, PY0, PY1 = -16.0, 18.0, 30.0, 40.0        # the Governor's Palace
R_WALL = 47.5
TOWERS = [(-115.0, 'round'), (-65.0, 'round'), (-25.0, 'watch'), (15.0, 'round'), (55.0, 'square'), (92.0, 'round'),
          (130.0, 'square'), (165.0, 'round'), (200.0, 'watch')]
TP = [(CX0 + R_WALL * math.cos(math.radians(b)), CY0 + R_WALL * math.sin(math.radians(b)), kind, math.radians(b)) for b, kind in TOWERS]
TR = {'round': 3.9, 'watch': 4.2, 'square': 4.0}
GATE_Y = TP[0][1]                                   # the front wall's line
GX, GY = 0.0, GATE_Y - 1.5                          # the Spasskaya gate tower
WT, WH = 2.6, 7.0                                   # the wall's thickness and its height to the wall walk

PATHS = [((0.0, GATE_Y - 9.0), (0.0, -15.0), 5.0), ((-15.0, -17.5), (-24.0, 14.5), 2.2), ((15.0, -17.5), (24.0, -6.5), 2.2),
         ((-16.0, 27.2), (18.0, 27.2), 2.2), ((17.5, 12.0), (17.5, 26.0), 1.8)]
PLAZA = (-19.0, -23.5, 19.0, -16.0)
BUILT = [(KX - 17.4, KY - 19.2, KX + 17.4, KY + 17.4), (AX - 8.0, AY - 13.4, AX + 9.0, AY + 7.0), (SX - 5.0, SY - 5.0, SX + 5.0, SY + 5.0),
         (PX0, PY0 - 3.6, PX1, PY1), (GX - 6.5, GY - 6.5, GX + 6.5, GY + 6.5)]


def seg_d(px, py, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - a[0] - t * dx, py - a[1] - t * dy)


def path_d(x, y):
    d = min(seg_d(x, y, a, b) - w for a, b, w in PATHS)
    x0, y0, x1, y1 = PLAZA
    return min(d, max(x0 - x, x - x1, y0 - y, y - y1))


def near_built(x, y, m):
    return any(x0 - m < x < x1 + m and y0 - m < y < y1 + m for x0, y0, x1, y1 in BUILT)


def wall_d(x, y):
    """How far a spot lies inside the wall's line (below 0 outside it)."""
    pts = [(p[0], p[1]) for p in TP]
    inside = False
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            inside = not inside
    d = min(seg_d(x, y, a, b) for a, b in zip(pts, pts[1:] + pts[:1]))
    return d if inside else -d


# ------------------------------------------------------------------ materials
def plaster(name, colour, vary, rough=0.8):
    return cavity(material(name, colour, rough, vary=vary, vary_scale=1.0 / (2.0 * S), bump=0.05, bump_scale=1.0 / (0.12 * S)), 0.012, 0.55)


WHITE = plaster('kzWhite', '#eeebe3', '#e3dfd5')
TRIM = plaster('kzTrim', '#f9f7f2', '#f0ede6', 0.7)
PALACE = plaster('kzPalace', '#efd8a0', '#e5cc8e')
GLASS = material('kzGlass', '#3b4b5c', 0.35, vary='#475a6d', vary_scale=1.0 / (1.5 * S))
BLUE = material('kzBlueGlass', '#2c66a6', 0.3, vary='#3a76b6', vary_scale=1.0 / (1.2 * S))
SHADE = material('kzShade', '#2e2b28', 0.95)
DOOR = material('kzDoor', '#5c3b26', 0.7, vary='#4a2f1e', vary_scale=1.0 / (0.4 * S))
TURQ = cavity(material('kzTurq', '#35a7b6', 0.35, vary='#2d97a6', vary_scale=1.0 / (3.0 * S), coat=0.25), 0.012, 0.6)
GREEN = cavity(material('kzGreen', '#4f8268', 0.5, vary='#477a60', vary_scale=1.0 / (3.0 * S), metallic=0.2), 0.012, 0.6)
SEAM = material('kzSeam', '#3f6d55', 0.5, metallic=0.25)
ROOF = cavity(material('kzRoof', '#5f8571', 0.5, vary='#577c68', vary_scale=1.0 / (3.0 * S), metallic=0.2), 0.012, 0.6)
ONION = material('kzOnion', '#2a5cb0', 0.35, vary='#2753a2', vary_scale=1.0 / (2.0 * S), metallic=0.25, coat=0.2)
BRICK = cavity(ashlar('kzBrick', '#b3533b', '#dccfbd', '#a04834', 0.62, 0.26, S), 0.015, 0.5)
PAVE = cavity(rubble('kzSetts', '#cfc8ba', '#aaa294', 0.7, 0.7, S, rough=0.86, vary='#d8d1c3', joint=0.05), 0.01, 0.6)
DIAL = material('kzDial', '#f4f0e4', 0.5)
INK = material('kzInk', '#23262c', 0.5)
ICON = material('kzIcon', '#2d4f86', 0.5)
ROLES = {'white': WHITE, 'trim': TRIM, 'palace': PALACE, 'glass': GLASS, 'blue': BLUE, 'shade': SHADE, 'door': DOOR, 'turq': TURQ,
         'green': GREEN, 'seam': SEAM, 'roof': ROOF, 'onion': ONION, 'brick': BRICK, 'pave': PAVE, 'dial': DIAL, 'ink': INK,
         'icon': ICON, 'gold': M['gold'], 'iron': M['iron']}

# ------------------------------------------------------------------ the ground: lawns, the paved ways and the margins round the buildings
land = Land(base=lambda x, y: 0.0, grass=('#6a9b45', '#74a44c'))
I_PAVE = land.mat(PAVE)


class Site:
    """The paving inside the walls: the way from the gate to the mosque and its plaza, the paths, a margin round each building."""
    order = 1

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > 1.36:
            return None
        xm, ym = x / S + CX0, y / S + CY0
        if near_built(xm, ym, 1.4) or path_d(xm, ym) < 0.0:
            return I_PAVE
        return None

    def clear(self, x, y, r):
        xm, ym, rm = x / S + CX0, y / S + CY0, r / S
        return not near_built(xm, ym, rm + 2.0) and path_d(xm, ym) > rm + 1.0 and wall_d(xm, ym) > rm + 4.5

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
    return K.arch_band(wo, ho, wi, hi, shape)


def circle(uc, zc, r, n=24):
    return [(uc + r * math.cos(2 * math.pi * k / n), zc + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def ngon(cx, cy, r, n, rot=0.0):
    return [(cx + r * math.cos(rot + 2 * math.pi * k / n), cy + r * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


def square(cx, cy, h, th=-math.pi / 2):
    """A square's corners counter-clockwise, its first face turned to the bearing th."""
    return [(cx + h * math.sqrt(2.0) * math.cos(th + a), cy + h * math.sqrt(2.0) * math.sin(th + a)) for a in (-math.pi / 4, math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4)]


def keel(w, h, n=7):
    """A keel arch's top, from its right foot over to its left (a kokoshnik)."""
    right = [(w / 2 * (1.0 - (k / n) ** 1.6), h * math.sin(math.pi / 2 * k / n) ** 0.8) for k in range(n)]
    return right + [(0.0, h)] + [(-u, z) for u, z in reversed(right)]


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

    def __init__(self, ax, ay, bx, by, kit=None, full=None):
        self.K = kit or K
        self.ax, self.ay = ax, ay
        self.L = math.hypot(bx - ax, by - ay)
        self.full = full or self.L
        self.ux, self.uy = (bx - ax) / self.L, (by - ay) / self.L
        self.nx, self.ny = self.uy, -self.ux
        self.holes = []

    def xy(self, u, d=0.0):
        return self.ax + self.ux * u + self.nx * d, self.ay + self.uy * u + self.ny * d

    def F(self, u, z, d):
        x, y = self.xy(u, d)
        return (x, y, z)

    def seen(self, lim=-0.12):
        return self.nx * CAMV[0] + self.ny * CAMV[1] > lim

    def prism(self, role, pts, d0, d1):
        bm = self.K.bm(role)
        add_prism(bm, [bm.verts.new(PL.p(*self.F(u, z, d1))) for u, z in pts], [bm.verts.new(PL.p(*self.F(u, z, d0))) for u, z in pts])

    def run(self, role, prof, u0, u1):
        """An outline of (d, z) points run along the face from u0 to u1 (a plinth, a coping, a deck)."""
        bm = self.K.bm(role)
        add_prism(bm, [bm.verts.new(PL.p(*self.F(u0, z, d))) for d, z in prof], [bm.verts.new(PL.p(*self.F(u1, z, d))) for d, z in prof])

    def build(self, role, outline, t):
        plate(self.K.bm(role), self.F, outline, self.holes, -t, 0.0)


def course(g, role, z0, z1, d0, d1):
    """A string course or plinth along a face, run past its corner (a left face, its plate stopping short of the front's,
    runs on in front of the front's end, a hair higher so their tops never lie on each other)."""
    if g.full > g.L + 0.01:
        g.prism(role, quad(-0.05, z0 - 0.01, g.full + 0.05, z1 + 0.01), d0, d1 + 0.01)
    else:
        g.prism(role, quad(-0.05, z0, g.L + 0.05, z1), d0, d1)


def strip(f, role, p, q, t, d0, d1):
    """A straight bar on a face from p to q ((u, z) points), t wide."""
    (u0, z0), (u1, z1) = p, q
    L = math.hypot(u1 - u0, z1 - z0)
    pu, pz = -(z1 - z0) / L * t / 2, (u1 - u0) / L * t / 2
    f.prism(role, [(u0 + pu, z0 + pz), (u1 + pu, z1 + pz), (u1 - pu, z1 - pz), (u0 - pu, z0 - pz)], d0, d1)


def ring_relief(f, role, uc, zc, ro, ri, d0, d1):
    b = band(2 * ro, ro + 0.02, 2 * ri, ri + 0.02, 'round')
    f.prism(role, [(uc + a, zc + v) for a, v in b], d0, d1)
    f.prism(role, [(uc + a, zc - v) for a, v in b], d0, d1)


def beam(role, A, B, w, h=None, kit=None):
    """A square bar between two plan points (x, y, z metres)."""
    PA, PB = PL.p(*A), PL.p(*B)
    d = PB - PA
    if d.length < 1e-7:
        return
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube((kit or K).bm(role), size=1.0, matrix=Matrix.Translation((PA + PB) / 2) @ rot @ Matrix.Diagonal((w * S, (h or w) * S, d.length, 1.0)))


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


def ribs(role, prof, x, y, z, n, rot, w, out=0.05, kit=None, only_seen=True):
    """Ribs standing on a solid of revolution: n of them up its profile, from the bearing rot."""
    for k in range(n):
        a = rot + 2 * math.pi * k / n
        if only_seen and not faces_cam(a, -0.35):
            continue
        c, s_ = math.cos(a), math.sin(a)
        pts = [(x + (r + out) * c, y + (r + out) * s_, z + zz) for r, zz in prof]
        for A, B in zip(pts, pts[1:]):
            beam(role, A, B, w, kit=kit)


def drum(name, mats, cx, cy, r, z0, z1, holes, segs=56):
    """A round wall from z0 to z1, its openings cut into it as recesses: holes (a, w, zb, zt, dep, back), a the bearing, w the
    width and zb to zt the height in metres, dep the recess's depth and back the index in mats of what closes it."""
    key = lambda a: round(a % (2 * math.pi), 5)
    angs = {key(2 * math.pi * k / segs) for k in range(segs)}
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
            a_next = angs[(j + 1) % na] + (2 * math.pi if j == na - 1 else 0.0)
            if within(((angs[j] + a_next) / 2) % (2 * math.pi), zm):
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


def drum_frames(kit, cx, cy, r, holes, arch=True, role='trim'):
    """Each drum opening's frame standing proud: a round-headed band over it (its head arching across the opening's top
    corners), a sill under it."""
    for a, w, zb, zt, dep, back in holes:
        c, s_ = math.cos(a), math.sin(a)
        if arch:
            kit.relief(role, cx + r * c, cy + r * s_, c, s_, -0.15, 0.14, [(u, zb + v) for u, v in band(w + 0.42, zt - zb + 0.24, w + 0.02, zt - zb + 0.04, 'round')])
        else:
            kit.relief(role, cx + r * c, cy + r * s_, c, s_, -0.15, 0.12, quad(-w / 2 - 0.2, zt + 0.02, w / 2 + 0.2, zt + 0.26))
        kit.relief(role, cx + r * c, cy + r * s_, c, s_, -0.15, 0.2, quad(-w / 2 - 0.22, zb - 0.22, w / 2 + 0.22, zb - 0.02))


# ------------------------------------------------------------------ openings, all cut into their walls
def window(f, u, z, w, h, shape='round', frame='trim', glass='glass', dep=0.42, bars=True, sill=True, fw=0.22, hood=None):
    """A window cut into its wall: the glass set back `dep`, glazing bars before it, a frame standing proud round the hole,
    a sill under it and a hood over it: 'cornice', 'pediment' or 'keel'."""
    out = window_outline(w, h, shape)
    f.holes.append(put(out, u, z))
    f.prism(glass, put(offset_outline(out, 0.07), u, z), -dep - 0.12, -dep)
    if bars:
        f.prism(frame, quad(u - 0.05, z - 0.04, u + 0.05, z + h + 0.04), -dep - 0.03, -dep + 0.07)
        spring = h - (w / 2 if shape == 'round' else (0.62 * w if shape == 'pointed' else 0.0))
        zb = z + spring * (0.62 if shape == 'rect' else 0.72)
        f.prism(frame, quad(u - w / 2 - 0.04, zb - 0.05, u + w / 2 + 0.04, zb + 0.05), -dep - 0.03, -dep + 0.07)
    if fw:
        f.prism(frame, put(band(w + 2 * fw, h + fw, w + 0.04, h + 0.02, shape), u, z), -0.06, 0.14)
    if sill:
        f.prism(frame, quad(u - w / 2 - fw - 0.12, z - 0.22, u + w / 2 + fw + 0.12, z - 0.02), -0.1, 0.24)
    top = z + h + fw
    hw = w / 2 + fw + 0.22
    if hood == 'cornice':
        f.prism(frame, quad(u - hw, top + 0.04, u + hw, top + 0.28), -0.08, 0.3)
    elif hood == 'pediment':
        f.prism(frame, [(u - hw, top + 0.04), (u + hw, top + 0.04), (u + hw, top + 0.2), (u, top + 0.2 + hw * 0.5), (u - hw, top + 0.2)], -0.08, 0.3)
    elif hood == 'keel':
        f.prism(frame, put(band(w + 2 * fw + 0.5, h + fw + 0.62, w + 2 * fw + 0.06, h + fw + 0.36, 'pointed'), u, z), -0.06, 0.22)


def slit(f, u, z, w=0.3, h=1.4, dep=0.6, lintel='trim'):
    """A loophole cut into a wall, dark at its back, a dressed lintel over it."""
    out = quad(-w / 2, 0, w / 2, h)
    f.holes.append(put(out, u, z))
    f.prism('shade', put(offset_outline(out, 0.06), u, z), -dep - 0.1, -dep)
    if lintel:
        f.prism(lintel, quad(u - w / 2 - 0.2, z + h + 0.02, u + w / 2 + 0.2, z + h + 0.24), -0.06, 0.1)


def niche(f, role, u, z, w, h, shape='round', dep=0.3):
    """A blind niche: cut into the wall, its back the wall's own."""
    out = window_outline(w, h, shape)
    f.holes.append(put(out, u, z))
    f.prism(role, put(offset_outline(out, 0.07), u, z), -dep - 0.12, -dep)


def tracery(f, u, z, w, h, dep, role='trim', transom=True):
    """A pointed window's tracery standing out from its glass: the mullion, two lights under their own arches, a transom
    and a ring in the head."""
    d0, d1 = -dep - 0.03, -dep + 0.12
    wl = w / 2
    spring = h - 0.62 * w
    hs = spring + 0.62 * wl
    f.prism(role, quad(u - 0.08, z - 0.04, u + 0.08, z + hs - 0.05), d0, d1)
    for k in (0, 1):
        uu = u - w / 2 + wl * (k + 0.5)
        f.prism(role, put(band(wl + 0.02, hs, wl - 0.22, hs - 0.11, 'pointed'), uu, z), d0, d1)
    if transom:
        f.prism(role, quad(u - w / 2, z + spring * 0.45 - 0.07, u + w / 2, z + spring * 0.45 + 0.07), d0, d1)
    rr = min(0.3 * w, (h - hs) * 0.42)
    if rr > 0.2:
        ring_relief(f, role, u, z + hs + rr * 0.95, rr, rr - 0.12, d0, d1)


def doorway(f, u, z, w, h, shape='round', frame='trim', dep=0.5, orders=2, step=True):
    """A doorway cut into its wall: the leaf set back with its iron straps, the surround in orders standing proud, a step."""
    out = window_outline(w, h, shape)
    f.holes.append(put(out, u, z))
    f.prism('door', put(offset_outline(out, 0.07), u, z), -dep - 0.12, -dep)
    f.prism('iron', quad(u - 0.03, z, u + 0.03, z + h - 0.1), -dep - 0.03, -dep + 0.05)
    for zz in (0.5, h * 0.55):
        f.prism('iron', quad(u - w / 2, z + zz, u + w / 2, z + zz + 0.07), -dep - 0.03, -dep + 0.04)
    for k in range(orders):
        wi, hi = w + 0.5 * k + 0.04, h + 0.28 * k + 0.02
        f.prism(frame, put(band(wi + 0.46, hi + 0.26, wi, hi, shape), u, z), -0.06, 0.12 + 0.1 * (orders - 1 - k))
    if step:
        f.prism(frame, quad(u - w / 2 - 0.4, z - 0.45, u + w / 2 + 0.4, z - 0.03), -0.2, 0.55)


def star_outline(r, inner=0.42):
    return [((r if k % 2 == 0 else r * inner) * math.cos(math.pi / 2 + k * math.pi / 5),
             (r if k % 2 == 0 else r * inner) * math.sin(math.pi / 2 + k * math.pi / 5)) for k in range(10)]


def crescent_outline(r):
    """A crescent with its horns up (the Tatar crescent), as (u, z) points about its middle."""
    out = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in [142.4 + (397.6 - 142.4) * k / 16 for k in range(17)]]
    inn = [(0.82 * r * math.cos(math.radians(a)), 0.4 * r + 0.82 * r * math.sin(math.radians(a))) for a in [374.8 - (374.8 - 165.2) * k / 14 for k in range(1, 14)]]
    return out + inn


def crescent(x, y, z, r, kit=None):
    """A gilt finial: a rod, two balls, and the crescent on top, its face to the camera."""
    kit = kit or K
    kit.box('gold', x - 0.08, y - 0.08, x + 0.08, y + 0.08, z, z + r * 2.4)
    kit.blob('gold', x, y, z + r * 0.4, r * 0.34)
    kit.blob('gold', x, y, z + r * 1.1, r * 0.24)
    kit.relief('gold', x, y, CAMV[0], CAMV[1], -0.07, 0.07, [(u, z + r * 2.4 + v) for u, v in crescent_outline(r)])


def cross(x, y, z, h, kit=None):
    """A gilt Orthodox cross on its ball, a crescent at its foot (as Kazan's crosses have)."""
    kit = kit or K
    kit.blob('gold', x, y, z + 0.25, 0.32)
    kit.box('gold', x - 0.07, y - 0.07, x + 0.07, y + 0.07, z + 0.4, z + h)
    for zz, hw in ((0.84, 0.22), (0.64, 0.46)):
        kit.turned_box('gold', x, y, 2 * hw, 0.12, z + h * zz, z + h * zz + 0.13, math.atan2(CAMV[0], -CAMV[1]))
    px, py = -CAMV[1], CAMV[0]
    beam('gold', (x - px * 0.3, y - py * 0.3, z + h * 0.3), (x + px * 0.3, y + py * 0.3, z + h * 0.4), 0.11, kit=kit)
    kit.relief('gold', x, y, CAMV[0], CAMV[1], -0.05, 0.05, [(u, z + 0.35 + v) for u, v in crescent_outline(0.42)])


def star_finial(x, y, z, r, kit=None):
    kit = kit or K
    kit.blob('gold', x, y, z + 0.3, 0.45)
    kit.box('gold', x - 0.1, y - 0.1, x + 0.1, y + 0.1, z, z + 2.0 + r)
    kit.relief('gold', x, y, CAMV[0], CAMV[1], -0.16, 0.16, [(u, z + 2.0 + r + v) for u, v in star_outline(r)])


# ------------------------------------------------------------------ roofs of green sheet iron
def tent(x, y, z, R, h, sides=0, rot=0.0, seams=20, course=1.0, lip=0.06, upto=1.0, kit=None, name='tent', dormers=(), mat=None, seam='seam'):
    """A tent roof of sheet iron: its sheets in courses (each lower edge a lip), standing seams up it, its hips ribbed when
    it has sides; little gabled dormers (bearing, t up it, width, height) standing out of it."""
    kit = kit or K
    segs = sides or 64
    n = max(4, round(math.hypot(R, h) * upto / course))
    rad = lambda t: R * (1.0 - t)
    prof, flags = [(0.0, 0.0), (R, 0.0)], [False]
    for c in range(n):
        t0, t1 = upto * c / n, upto * (c + 1) / n
        prof += [(rad(t0), h * t0 + lip), (rad(t1), h * t1)]
        flags += [False, not sides]
    rev(nm(name), mat or GREEN, prof, x, y, z, segs=segs, smooth=flags, rot=rot)
    tt = upto * (0.97 if upto >= 1.0 else 1.0)
    if sides:
        corners = [rot + 2 * math.pi * k / sides for k in range(sides)]
        per = max(0, seams // sides - 1)
        for k, a in enumerate(corners):
            b = corners[(k + 1) % sides]
            c0 = (math.cos(a), math.sin(a))
            c1 = (math.cos(b), math.sin(b))
            mid = (a + b) / 2 + (math.pi if b < a else 0.0)
            if not faces_cam(mid, -0.45):
                continue
            beam(seam, (x + (R + 0.06) * c0[0], y + (R + 0.06) * c0[1], z + 0.02), (x + (rad(tt) + 0.06) * c0[0], y + (rad(tt) + 0.06) * c0[1], z + h * tt), 0.24, kit=kit)
            fn = (math.cos(mid), math.sin(mid))
            for j in range(1, per + 1):
                f_ = j / (per + 1)
                px, py = c0[0] + (c1[0] - c0[0]) * f_, c0[1] + (c1[1] - c0[1]) * f_
                beam(seam, (x + R * px + 0.07 * fn[0], y + R * py + 0.07 * fn[1], z + 0.04),
                     (x + rad(tt) * px + 0.07 * fn[0], y + rad(tt) * py + 0.07 * fn[1], z + h * tt), 0.13, kit=kit)
    else:
        for k in range(seams):
            a = rot + 2 * math.pi * k / seams
            if not faces_cam(a, -0.45):
                continue
            c, s_ = math.cos(a), math.sin(a)
            beam(seam, (x + (R + 0.07) * c, y + (R + 0.07) * s_, z + 0.04), (x + (rad(tt) + 0.07) * c, y + (rad(tt) + 0.07) * s_, z + h * tt), 0.14, kit=kit)
    for a, t, w, hd in dormers:
        dormer(x, y, z, R, h, sides, a, t, w, hd, kit)


def dormer(x, y, z, R, h, sides, a, t, w, hd, kit):
    """A little gabled dormer standing out of a tent's slope at bearing a, t up it: its front cut with a round-headed
    opening, dark behind, framed in white, under its own gable."""
    k_ = math.cos(math.pi / sides) if sides else 1.0
    rr = R * (1.0 - t) * k_
    zb = z + h * t
    slope = R * k_ / h
    nx, ny = math.cos(a), math.sin(a)
    cx, cy = x + nx * (rr + 0.3), y + ny * (rr + 0.3)
    f = Face(cx + ny * w / 2, cy - nx * w / 2, cx - ny * w / 2, cy + nx * w / 2, kit)
    ge = zb + hd
    ap = ge + w * 0.5
    depth = 0.3 + (ap + 0.3 - zb) * slope + 0.5
    hw, hh = w * 0.48, hd * 0.78
    hole = window_outline(hw, hh, 'round')
    f.holes.append(put(hole, w / 2, zb + 0.18))
    f.prism('shade', put(offset_outline(hole, 0.05), w / 2, zb + 0.18), -0.36, -0.26)
    f.prism('trim', put(band(hw + 0.26, hh + 0.13, hw + 0.02, hh + 0.01, 'round'), w / 2, zb + 0.18), -0.05, 0.1)
    f.build('green', [(0.0, zb - 1.0), (w, zb - 1.0), (w, ge), (w / 2, ap), (0.0, ge)], depth)
    f.prism('green', [(-0.12, ge - 0.14), (w / 2, ap - 0.08), (w + 0.12, ge - 0.14), (w + 0.12, ge + 0.1), (w / 2, ap + 0.2), (-0.12, ge + 0.1)], -depth, 0.12)
    kit.blob('gold', *f.xy(w / 2, 0.0), ap + 0.32, 0.14)


def hip_courses(role, x0, y0, x1, y1, z, rise, over=0.4, courses=6, lip=0.1, seam_step=1.3, kit=None):
    """A hipped roof in courses (each a frustum stepping in, its lower edge standing proud) with standing seams down the
    slopes turned to the camera."""
    kit = kit or K
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    cx, cy = (xa + xb) / 2, (ya + yb) / 2
    hx, hy = (xb - xa) / 2, (yb - ya) / 2
    m = min(hx, hy)
    bm = kit.bm(role)
    for c in range(courses):
        t0, t1 = c / courses, (c + 1) / courses
        a0, a1 = m * t0, m * t1 - 0.001
        lo = [(cx - hx + a0, cy - hy + a0), (cx + hx - a0, cy - hy + a0), (cx + hx - a0, cy + hy - a0), (cx - hx + a0, cy + hy - a0)]
        hi = [(cx - hx + a1, cy - hy + a1), (cx + hx - a1, cy - hy + a1), (cx + hx - a1, cy + hy - a1), (cx - hx + a1, cy + hy - a1)]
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
    zr = lambda s: z + rise * s / m + 0.08
    n = int((xb - xa) / seam_step)
    for k in range(1, n):
        xs = xa + (xb - xa) * k / n
        s1 = min(xs - xa, xb - xs, m) - 0.05
        beam('seam', (xs, ya + 0.05, zr(0.05)), (xs, ya + s1, zr(s1)), 0.12, kit=kit)
    n = int((yb - ya) / seam_step)
    for k in range(1, n):
        ys = ya + (yb - ya) * k / n
        s1 = min(ys - ya, yb - ys, m) - 0.05
        beam('seam', (xa + 0.05, ys, zr(0.05)), (xa + s1, ys, zr(s1)), 0.12, kit=kit)


def shell(pts, z0, z1, role, t, dress=None, kit=None, outline=None):
    """A tier of a tower as plates round a polygon (counter-clockwise): each face its own plate t thick with its openings
    cut (dress(f, k) on the faces the camera sees); a square's corners taken by the next face."""
    n = len(pts)
    trim = t if n == 4 else 0.0
    out = []
    for k in range(n):
        (ax, ay), (bx, by) = pts[k], pts[(k + 1) % n]
        L = math.hypot(bx - ax, by - ay)
        f = Face(ax, ay, ax + (bx - ax) * (L - trim) / L, ay + (by - ay) * (L - trim) / L, kit, full=L)
        if dress and f.seen():
            dress(f, k)
        f.build(role, outline(f) if outline else quad(0.0, z0, f.L, z1), t)
        out.append(f)
    return out


def cap(pts, z, out=0.3, h=0.32, role='trim', kit=None):
    """A tier's cornice: a slab over its top standing out beyond its walls, a moulding under it."""
    kit = kit or K
    kit.solid(role, offset_outline(pts, out), z - h * 0.5, z + h * 0.5)
    kit.band(role, pts, z - h * 0.5 - 0.3, z - h * 0.5 + 0.02, out * 0.5)


def onion_stars(x, y, z, prof, size, gap, kit=None):
    """Gilt five-pointed stars strewn over an onion: each a little plate lying on the dome, on the camera's side."""
    bm = (kit or K).bm('gold')
    seglen = [math.hypot(r1 - r0, z1 - z0) for (r0, z0), (r1, z1) in zip(prof, prof[1:])]
    total = sum(seglen)
    shape = star_outline(size)
    row = 0
    s = gap * 0.7
    while s < total - gap * 1.1:
        acc, i = 0.0, 0
        while acc + seglen[i] < s:
            acc += seglen[i]
            i += 1
        f = (s - acc) / seglen[i]
        (r0, z0), (r1, z1) = prof[i], prof[i + 1]
        r, zz = r0 + (r1 - r0) * f, z0 + (z1 - z0) * f
        dr, dz = (r1 - r0) / seglen[i], (z1 - z0) / seglen[i]
        n = max(3, int(2 * math.pi * r / gap))
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (row % 2)) / n
            if not faces_cam(a, -0.15):
                continue
            ca, sa = math.cos(a), math.sin(a)
            eu = Vector((-sa, ca, 0.0))
            ev = Vector((dr * ca, dr * sa, dz))
            en = Vector((dz * ca, dz * sa, -dr))
            c = Vector((x + r * ca, y + r * sa, z + zz))
            front = [bm.verts.new(PL.p(*(c + en * 0.07 + eu * su + ev * sv))) for su, sv in shape]
            back = [bm.verts.new(PL.p(*(c - en * 0.05 + eu * su + ev * sv))) for su, sv in shape]
            add_prism(bm, front, back)
        s += gap
        row += 1


ONION_PROF = [(0.92, 0.0), (1.1, 0.2), (1.24, 0.5), (1.22, 0.82), (1.05, 1.15), (0.74, 1.48), (0.42, 1.76), (0.2, 2.02), (0.09, 2.28), (0.0, 2.5)]


def onion(x, y, z, R, holes_n, drum_h, name, kit=None, stars=True):
    """An onion dome on its drum: the drum with its round-headed windows cut in, frames and colonnettes between them, an
    arched frieze and cornice; the blue onion with gilt stars, and its cross."""
    kit = kit or K
    holes = []
    for k in range(holes_n):
        a = 2 * math.pi * (k + 0.5) / holes_n
        if faces_cam(a, -0.3):
            holes.append((a, min(0.8, R * 0.32), z + drum_h * 0.2, z + drum_h * 0.7, 0.35, 1))
    drum(nm(name + 'Drum'), [WHITE, GLASS], x, y, R, z - 0.4, z + drum_h, holes, segs=48)
    drum_frames(kit, x, y, R, holes)
    for k in range(holes_n):
        a = 2 * math.pi * k / holes_n
        if faces_cam(a, -0.4):
            c, s_ = math.cos(a), math.sin(a)
            kit.relief('trim', x + R * c, y + R * s_, c, s_, -0.15, 0.2, quad(-0.14, z, 0.14, z + drum_h * 0.82))
    rev(nm(name + 'Base'), TRIM, [(R - 0.2, z - 0.4), (R + 0.3, z - 0.4), (R + 0.3, z + 0.05), (R - 0.2, z + 0.05)], x, y, 0.0, segs=48, ring=True)
    nf = max(8, int(2 * math.pi * R / 0.9))
    for k in range(nf):
        a = 2 * math.pi * (k + 0.5) / nf
        if faces_cam(a, -0.3):
            c, s_ = math.cos(a), math.sin(a)
            kit.relief('trim', x + R * c, y + R * s_, c, s_, -0.1, 0.12, [(u, z + drum_h * 0.8 + v) for u, v in band(0.72, 0.5, 0.5, 0.38, 'round')])
    rev(nm(name + 'Cornice'), TRIM, [(R - 0.2, z + drum_h * 0.93), (R + 0.2, z + drum_h * 0.93), (R + 0.45, z + drum_h + 0.15), (R - 0.2, z + drum_h + 0.15)],
        x, y, 0.0, segs=48, ring=True)
    prof = [(R * a, R * b) for a, b in ONION_PROF]
    zo = z + drum_h + 0.1
    rev(nm(name), ONION, prof, x, y, zo, segs=48, smooth=True)
    if stars:
        onion_stars(x, y, zo, prof, max(0.2, R * 0.11), max(0.75, R * 0.42), kit)
    cross(x, y, zo + R * 2.5 - 0.1, max(1.8, R * 0.9), kit)


# ------------------------------------------------------------------ the kremlin wall
def wall_piece(px, py, qx, qy, nx, ny):
    """The wall from (px, py) to (qx, qy) on its centre line: two plates, the outer cut with loopholes, the inner with deep
    arched niches; the battered plinth and the string course, the breastwork with its capped merlons, each pierced, the
    wall walk."""
    f = Face(px + nx * WT / 2, py + ny * WT / 2, qx + nx * WT / 2, qy + ny * WT / 2)
    g = Face(qx - nx * WT / 2, qy - ny * WT / 2, px - nx * WT / 2, py - ny * WT / 2)
    L = f.L
    seen_out, seen_in = f.seen(-0.3), g.seen(-0.3)
    if seen_out:
        u = 2.8
        while u < L - 2.4:
            slit(f, u, 2.6, 0.5, 0.8, dep=0.75)
            u += 5.4
    f.build('white', quad(0.0, -0.8, L, WH), WT / 2)
    if seen_in:
        nn = int((L - 2.0) / 4.8)
        for j in range(nn):
            niche(g, 'white', (L - nn * 4.8) / 2 + 4.8 * (j + 0.5), -0.4, 3.2, 4.6, 'round', dep=0.9)
    g.build('white', quad(0.0, -0.8, g.L, WH), WT / 2)
    f.run('white', [(-0.2, -0.8), (0.5, -0.8), (0.5, 0.3), (0.0, 1.25), (-0.2, 1.25)], 0.0, L)
    f.run('trim', [(-0.2, 6.7), (0.28, 6.7), (0.28, 6.98), (0.16, 7.14), (-0.2, 7.14)], 0.0, L)
    mw = 1.25
    nm_ = max(1, int(L / 2.3))
    pitch = L / nm_
    outline = [(0.0, 7.0), (L, 7.0), (L, 7.75)]
    holes = []
    for j in reversed(range(nm_)):
        c = (j + 0.5) * pitch
        outline += [(c + mw / 2, 7.75), (c + mw / 2, 9.4), (c - mw / 2, 9.4), (c - mw / 2, 7.75)]
        if seen_out or seen_in:
            holes.append(quad(c - 0.11, 8.05, c + 0.11, 8.95))
            f.prism('shade', quad(c - 0.17, 8.0, c + 0.17, 9.0), -0.47, -0.35)
        f.run('trim', [(0.1, 9.34), (0.1, 9.5), (-0.4, 9.74), (-0.9, 9.5), (-0.9, 9.34)], c - mw / 2 - 0.07, c + mw / 2 + 0.07)
    outline.append((0.0, 7.75))
    plate(K.bm('white'), f.F, outline, holes, -0.8, 0.0)
    f.run('pave', [(-0.76, 6.92), (-0.76, 7.08), (-WT - 0.15, 7.08), (-WT - 0.15, 6.92)], 0.0, L)


for k in range(len(TP)):
    (ax, ay, ka, _), (bx, by, kb, _) = TP[k], TP[(k + 1) % len(TP)]
    L0 = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L0, (by - ay) / L0
    u0, u1 = TR[ka] - 0.6, L0 - TR[kb] + 0.6
    spans = [(u0, L0 / 2 - 6.0), (L0 / 2 + 6.0, u1)] if k == 0 else [(u0, u1)]
    for s0, s1 in spans:
        wall_piece(ax + ux * s0, ay + uy * s0, ax + ux * s1, ay + uy * s1, uy, -ux)


# ------------------------------------------------------------------ the towers on the wall
def round_tower(x, y, th, r, kind, wa, wb):
    """A round tower: its battered foot, the drum with loopholes and windows cut in on the side seen, a string course, a
    corbel table under the eaves and the tent roof with its dormers; a look-out and a second tent on a 'watch' tower."""
    H = 12.6 if kind == 'round' else 13.6
    holes = []
    for k in range(-5, 6):
        a = th + 0.36 * k
        if not faces_cam(a, 0.05) or math.cos(a - th) < -0.25:
            continue
        if min(abs(math.atan2(math.sin(a - w), math.cos(a - w))) for w in (wa, wb)) < 0.55:
            continue
        stag = 0.5 * (k % 2)
        holes.append((a, 0.5, 2.8 + stag, 3.6 + stag, 0.7, 1))
        holes.append((a, 0.3, 6.0 - stag, 7.4 - stag, 0.6, 1))
        if k % 2 == 0:
            holes.append((a, 0.85, H - 3.6, H - 2.3, 0.5, 1))
    drum(nm('kzDrum'), [WHITE, SHADE], x, y, r, -0.8, H, holes, segs=64)
    drum_frames(K, x, y, r, [h for h in holes if h[1] > 0.6], arch=True)
    for a, w, zb, zt, dep, back in holes:
        if w < 0.6:
            c, s_ = math.cos(a), math.sin(a)
            K.relief('trim', x + r * c, y + r * s_, c, s_, -0.15, 0.1, quad(-w / 2 - 0.2, zt + 0.02, w / 2 + 0.2, zt + 0.24))
    rev(nm('kzBatter'), WHITE, [(0.0, -0.8), (r + 0.75, -0.8), (r + 0.75, -0.2), (r + 0.04, 2.1), (0.0, 2.1)], x, y, 0.0, segs=64)
    rev(nm('kzCourse'), TRIM, [(r - 0.2, 8.6), (r + 0.25, 8.6), (r + 0.25, 8.9), (r - 0.2, 8.9)], x, y, 0.0, segs=64, ring=True)
    nc = int(2 * math.pi * r / 0.95)
    for k in range(nc):
        a = 2 * math.pi * k / nc
        if faces_cam(a, -0.3):
            K.turned_box('trim', x + (r + 0.12) * math.cos(a), y + (r + 0.12) * math.sin(a), 0.5, 0.36, H - 1.9, H - 1.15, a)
    rev(nm('kzCorbel'), TRIM, [(r - 0.2, H - 1.17), (r + 0.5, H - 1.17), (r + 0.5, H - 0.85), (r - 0.2, H - 0.85)], x, y, 0.0, segs=64, ring=True)
    dz = [(CAM + 0.38, 0.28, 0.95, 1.25), (CAM - 0.38, 0.28, 0.95, 1.25)]
    if kind == 'round':
        tent(x, y, H - 0.9, r + 0.85, r * 2.35, seams=24, dormers=dz, name='kzTent')
        top = H - 0.9 + r * 2.35
        K.box('iron', x - 0.07, y - 0.07, x + 0.07, y + 0.07, top - 0.3, top + 2.2)
        K.blob('gold', x, y, top + 0.35, 0.32)
        K.blob('gold', x, y, top + 2.3, 0.16)
        K.relief('gold', x, y, CAMV[0], CAMV[1], -0.03, 0.03, [(0.06, top + 1.2), (1.0, top + 1.3), (0.8, top + 1.55), (1.0, top + 1.8), (0.06, top + 1.9)])
        return
    th_ = 0.5
    tent(x, y, H - 0.9, r + 0.85, r * 2.1, seams=24, upto=th_, dormers=dz, name='kzTent')
    z1 = H - 0.9 + r * 2.1 * th_
    R2 = 1.6
    pts = ngon(x, y, R2, 8, math.pi / 8)

    def lookout(f, k):
        window(f, f.L / 2, z1 + 0.5, 0.6, 1.5, 'round', 'trim', glass='shade', dep=0.25, bars=False, fw=0.12, sill=False)
    shell(pts, z1 - 0.2, z1 + 2.4, 'white', 0.3, lookout)
    cap(pts, z1 + 2.45, out=0.25, h=0.24)
    tent(x, y, z1 + 2.58, R2 + 0.45, 4.6, sides=8, rot=math.pi / 8, seams=16, course=0.8, name='kzTent2')
    top = z1 + 2.58 + 4.6
    K.box('iron', x - 0.06, y - 0.06, x + 0.06, y + 0.06, top - 0.3, top + 1.8)
    K.blob('gold', x, y, top + 0.3, 0.28)
    K.blob('gold', x, y, top + 1.9, 0.15)


def square_tower(x, y, th):
    """A square tower turned to the outside: its plates cut with loopholes and windows, a corbelled cornice and a four-sided
    tent in courses with its hips ribbed and a dormer, a gilt ball and vane."""
    h_, H = 4.0, 13.2
    pts = square(x, y, h_, th)

    def dress(f, k):
        c = f.full / 2
        for u in (c - 1.6, c + 1.6):
            slit(f, u, 2.6, 0.5, 0.8, dep=0.7)
        slit(f, c, 6.0, 0.32, 1.4, dep=0.6)
        window(f, c, H - 3.7, 0.9, 1.5, 'round', 'trim', glass='shade', dep=0.45, bars=False, fw=0.18)
    shell(pts, -0.8, H, 'white', 0.9, dress)
    K.band('white', pts, -0.8, 1.2, 0.35)
    K.band('trim', pts, 8.5, 8.8, 0.22)
    nc = int(2 * h_ / 0.95)
    for k in range(4):
        (ax, ay), (bx, by) = pts[k], pts[(k + 1) % 4]
        nx_, ny_ = (by - ay) / (2 * h_), -(bx - ax) / (2 * h_)
        if nx_ * CAMV[0] + ny_ * CAMV[1] < -0.3:
            continue
        for j in range(nc):
            t = (j + 0.5) / nc
            K.turned_box('trim', ax + (bx - ax) * t + nx_ * 0.12, ay + (by - ay) * t + ny_ * 0.12, 0.5, 0.36, H - 1.9, H - 1.15, math.atan2(ny_, nx_))
    cap(pts, H - 0.95, out=0.5, h=0.3)
    R = (h_ + 0.75) * math.sqrt(2.0)
    face_a = [th + k * math.pi / 2 for k in range(4)]
    dz = [(a, 0.24, 1.0, 1.3) for a in face_a if faces_cam(a, 0.2)]
    tent(x, y, H - 0.8, R, 9.0, sides=4, rot=th + math.pi / 4, seams=16, dormers=dz, name='kzSqTent')
    top = H - 0.8 + 9.0
    K.box('iron', x - 0.07, y - 0.07, x + 0.07, y + 0.07, top - 0.3, top + 2.2)
    K.blob('gold', x, y, top + 0.35, 0.32)
    K.blob('gold', x, y, top + 2.3, 0.16)
    K.relief('gold', x, y, CAMV[0], CAMV[1], -0.03, 0.03, [(0.06, top + 1.2), (1.0, top + 1.3), (0.8, top + 1.55), (1.0, top + 1.8), (0.06, top + 1.9)])


for k, (x, y, kind, th) in enumerate(TP):
    pa, pb = TP[k - 1], TP[(k + 1) % len(TP)]
    wa, wb = math.atan2(pa[1] - y, pa[0] - x), math.atan2(pb[1] - y, pb[0] - x)
    if kind == 'square':
        square_tower(x, y, th)
    else:
        round_tower(x, y, th, TR[kind], kind, wa, wb)


# ------------------------------------------------------------------ the Spasskaya gate tower
x0, y0, x1, y1 = GX - 6.5, GY - 6.5, GX + 6.5, GY + 6.5
fr = Face(x0, y0, x1, y0)
lf = Face(x0, y1, x0, y0 + 4.6, full=13.0)
GW, GH = 4.4, 7.6
fr.holes.append(put(window_outline(GW, GH, 'round'), 6.5, -0.3))
fr.prism('shade', put(offset_outline(window_outline(GW, GH, 'round'), 0.08), 6.5, -0.3), -4.5, -4.35)
fr.prism('trim', put(band(GW + 0.9, GH + 0.45, GW + 0.04, GH + 0.02, 'round'), 6.5, -0.3), -0.1, 0.32)
fr.prism('white', put(band(GW + 1.7, GH + 0.85, GW + 0.9, GH + 0.45, 'round'), 6.5, -0.3), -0.1, 0.2)
fr.prism('trim', put(band(GW + 3.0, GH + 1.6, GW + 2.4, GH + 1.3, 'rect'), 6.5, -0.3), -0.1, 0.16)
for s_ in (-1, 1):
    fr.prism('trim', quad(6.5 + s_ * (GW / 2 + 0.45) - 0.45, GH - 2.75, 6.5 + s_ * (GW / 2 + 0.45) + 0.45, GH - 2.35), -0.1, 0.42)
niche(fr, 'icon', 6.5, 9.6, 1.5, 2.1, 'round', dep=0.35)
fr.prism('gold', put(band(1.85, 2.3, 1.52, 2.12, 'round'), 6.5, 9.6), -0.1, 0.12)
fr.prism('trim', [(6.5 - 1.35, 11.85), (6.5 + 1.35, 11.85), (6.5 + 1.35, 12.05), (6.5, 12.75), (6.5 - 1.35, 12.05)], -0.1, 0.5)
fr.prism('trim', quad(6.5 - 1.2, 9.35, 6.5 + 1.2, 9.58), -0.1, 0.4)
for u in (0.0, 13.0):
    fr.prism('white', quad(u - 0.45, -0.8, u + 0.45, 14.4), -0.3, 0.2)
window(lf, lf.full / 2, 3.4, 0.9, 1.8, 'round', 'trim', dep=0.4, fw=0.2)
window(lf, lf.full / 2, 9.4, 1.1, 2.4, 'round', 'trim', dep=0.4, fw=0.22, hood='keel')
fr.build('white', quad(0.0, -0.8, fr.L, 14.9), 4.6)
lf.build('white', quad(0.0, -0.8, lf.L, 14.9), 1.0)
K.box('white', x0 + 1.0, y0 + 4.6, x1, y1, -0.8, 14.87)
T1 = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
K.band('white', T1, -0.8, 0.9, 0.3)
K.band('trim', T1, 13.6, 14.0, 0.22)
cap(T1, 14.95, out=0.4, h=0.32)
K.merlons(offset_outline(T1, -0.45), 15.1, closed=True, w=0.7, h=0.9, step=1.45, depth=0.5, role='white', caps='trim')
# the second tier
x0, y0, x1, y1 = GX - 4.8, GY - 4.8, GX + 4.8, GY + 4.8
T2 = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def spass2(f, k):
    c = f.full / 2
    window(f, c, 17.0, 1.5, 3.6, 'round', 'trim', dep=0.45, fw=0.24, hood='keel')
    for u in (0.37, f.full - 0.37):
        f.prism('trim', quad(u - 0.35, 14.9, u + 0.35, 22.4), -0.1, 0.22)


shell(T2, 14.8, 22.6, 'white', 1.0, spass2)
K.band('trim', T2, 21.7, 22.1, 0.2)
cap(T2, 22.7, out=0.35, h=0.3)
# the clock octagon
O3 = ngon(GX, GY, 5.0, 8, math.pi / 8)


def clock(f, k):
    a = math.atan2(f.ny, f.nx)
    c = f.L / 2
    if abs(math.cos(a)) > 0.9 or abs(math.sin(a)) > 0.9:
        zc, r = 26.0, 1.25
        f.holes.append(circle(c, zc, r))
        f.prism('dial', circle(c, zc, r + 0.07), -0.3, -0.18)
        for j in range(12):
            b = 2 * math.pi * j / 12
            f.prism('ink', quad(c + 0.98 * math.cos(b) - 0.06, zc + 0.98 * math.sin(b) - 0.06, c + 0.98 * math.cos(b) + 0.06, zc + 0.98 * math.sin(b) + 0.06), -0.2, -0.13)
        strip(f, 'ink', (c, zc), (c + 0.35, zc + 0.6), 0.1, -0.19, -0.12)
        strip(f, 'ink', (c, zc), (c - 0.75, zc + 0.15), 0.08, -0.17, -0.1)
        ring_relief(f, 'gold', c, zc, r + 0.28, r + 0.02, -0.08, 0.12)
    else:
        window(f, c, 24.3, 0.8, 2.2, 'round', 'trim', dep=0.4, fw=0.18)
    for u in (0.18, f.L - 0.18):
        f.prism('trim', quad(u - 0.18, 22.6, u + 0.18, 29.2), -0.1, 0.16)


shell(O3, 22.6, 29.5, 'white', 0.8, clock)
cap(O3, 29.6, out=0.35, h=0.3)
# the belfry octagon
O4 = ngon(GX, GY, 3.7, 8, math.pi / 8)


def belfry(f, k):
    window(f, f.L / 2, 30.6, 1.1, 3.0, 'round', 'trim', glass='shade', dep=0.45, bars=False, fw=0.16, sill=True)


shell(O4, 29.5, 34.9, 'white', 0.6, belfry)
cap(O4, 35.0, out=0.4, h=0.3)
FA = [k * math.pi / 4 for k in range(8)]
SPD = [(a, 0.17, 1.0, 1.3) for a in FA if faces_cam(a, 0.3)] + [(a, 0.47, 0.7, 0.95) for a in FA if faces_cam(a, 0.3)]
tent(GX, GY, 35.12, 4.1, 12.6, sides=8, rot=math.pi / 8, seams=24, course=0.9, dormers=SPD, name='kzSpassTent')
star_finial(GX, GY, 35.12 + 12.5, 1.35)

# ------------------------------------------------------------------ the Qolsharif Mosque
H0 = 1.48
K.box('white', KX - 17.0, KY - 17.0, KX + 17.0, KY + 17.0, -0.6, 0.7)
K.box('trim', KX - 17.3, KY - 17.3, KX + 17.3, KY + 17.3, 0.62, 0.8)
K.box('white', KX - 16.2, KY - 16.2, KX + 16.2, KY + 16.2, 0.7, 1.4)
K.box('trim', KX - 16.5, KY - 16.5, KX + 16.5, KY + 16.5, 1.32, H0)
for i in range(4):
    K.box('trim', KX - 6.6 - 0.06 * i, KY - 17.3 - 0.45 * (4 - i), KX + 6.6 + 0.06 * i, KY - 16.0, -0.6, 0.37 * (i + 1) - 0.02)
MB = 13.0


def mosque_window(f, u, z, w, h):
    window(f, u, z, w, h, 'pointed', 'trim', glass='blue', dep=0.55, bars=False, fw=0.3, sill=True)
    tracery(f, u, z, w, h, 0.55)
    f.prism('trim', put(band(w + 1.5, h + 1.05, w + 0.95, h + 0.72, 'pointed'), u, z), -0.08, 0.2)
    f.prism('trim', put(band(w + 2.5, h + 1.6, w + 2.06, h + 1.38, 'rect'), u, z - 0.2), -0.08, 0.14)


fm = Face(KX - MB, KY - MB, KX + MB, KY - MB)
lm = Face(KX - MB, KY + MB, KX - MB, KY - MB + 1.0, full=2 * MB)
for c in (-8.4, 8.4):
    mosque_window(fm, MB + c, 3.3, 3.4, 8.2)
for c in (-8.0, 0.0, 8.0):
    mosque_window(lm, MB - c, 3.3, 3.4, 8.2)
for g in (fm, lm):
    for u in (0.57, g.L - 0.57, MB - 4.0, MB + 4.0):
        if g is fm and abs(u - MB) < 5.0:
            continue
        g.prism('trim', quad(u - 0.55, H0 - 0.1, u + 0.55, 14.6), -0.1, 0.3)
        g.prism('trim', quad(u - 0.7, 13.9, u + 0.7, 14.6), -0.1, 0.45)
        g.prism('trim', quad(u - 0.7, H0 - 0.1, u + 0.7, H0 + 0.5), -0.1, 0.42)
fm.build('white', quad(0.0, 1.3, fm.L, 15.0), 1.0)
lm.build('white', quad(0.0, 1.3, lm.L, 15.0), 1.0)
K.box('white', KX - MB + 1.0, KY - MB + 1.0, KX + MB, KY + MB, 1.3, 14.97)
K.box('white', KX - MB + 0.1, KY - MB + 0.1, KX + MB - 0.1, KY + MB - 0.1, 14.6, 15.3)
MQ = [(KX - MB, KY - MB), (KX + MB, KY - MB), (KX + MB, KY + MB), (KX - MB, KY + MB)]
K.band('trim', MQ, H0 - 0.05, H0 + 0.35, 0.25)
K.cornice('trim', MQ, 15.5, out=0.6, h=0.9)
K.merlons(offset_outline(MQ, 0.2), 15.5, closed=True, w=0.62, h=0.75, step=1.3, depth=0.4, role='white', caps='trim')
# the portal
pf = Face(KX - 5.2, KY - 15.2, KX + 5.2, KY - 15.2)
PW, PH = 6.0, 11.6
pf.holes.append(put(window_outline(PW, PH, 'pointed'), 5.2, H0 + 0.02))
for k, (wo, ho, wi, hi, d1) in enumerate(((PW + 0.7, PH + 0.42, PW + 0.02, PH + 0.02, 0.3), (PW + 1.4, PH + 0.84, PW + 0.7, PH + 0.42, 0.16))):
    pf.prism('trim', put(band(wo, ho, wi, hi, 'pointed'), 5.2, H0), -0.1, d1)
pf.prism('trim', put(band(9.4, 14.9, 8.8, 14.5, 'rect'), 5.2, H0 - 0.2), -0.1, 0.2)
pf.prism('trim', quad(-0.3, 16.0, 10.7, 16.5), -2.3, 0.45)
pf.build('white', quad(0.0, 0.5, pf.L, 16.1), 2.3)
for k in range(7):
    u = 0.75 + k * 1.45
    pf.prism('white', quad(u - 0.3, 16.45, u + 0.3, 17.2), -0.6, 0.0)
    pf.prism('trim', [(u - 0.36, 17.15), (u + 0.36, 17.15), (u, 17.75)], -0.66, 0.06)
pb = Face(KX - 5.2, KY - 13.5, KX + 5.2, KY - 13.5)
pb.holes.append(put(window_outline(2.8, 4.2, 'round'), 5.2, H0))
pb.prism('door', put(offset_outline(window_outline(2.8, 4.2, 'round'), 0.07), 5.2, H0), -0.42, -0.3)
pb.prism('gold', quad(5.2 - 0.04, H0, 5.2 + 0.04, H0 + 4.1), -0.33, -0.25)
doorway_frame = band(3.5, 4.55, 2.84, 4.22, 'round')
pb.prism('trim', put(doorway_frame, 5.2, H0), -0.05, 0.2)
window(pb, 5.2, 6.6, 3.0, 5.4, 'pointed', 'trim', glass='blue', dep=0.3, bars=False, fw=0.22, sill=True)
tracery(pb, 5.2, 6.6, 3.0, 5.4, 0.3)
pb.build('white', put(offset_outline(window_outline(PW, PH, 'pointed'), 0.1), 5.2, H0), 0.25)
# the corner domes
for sx in (-1, 1):
    for sy in (-1, 1):
        cx, cy = KX + sx * 9.6, KY + sy * 9.6
        hl = [(2 * math.pi * (k + 0.5) / 8, 0.55, 16.0, 17.4, 0.3, 1) for k in range(8) if faces_cam(2 * math.pi * (k + 0.5) / 8, -0.2)]
        drum(nm('kzCornerDrum'), [WHITE, BLUE], cx, cy, 2.2, 15.0, 18.0, hl, segs=40)
        drum_frames(K, cx, cy, 2.2, hl)
        rev(nm('kzCornerCornice'), TRIM, [(2.0, 17.8), (2.55, 17.8), (2.55, 18.15), (2.0, 18.15)], cx, cy, 0.0, segs=40, ring=True)
        CD = [(2.4, 0.0), (2.45, 0.5), (2.2, 1.6), (1.6, 2.6), (0.8, 3.3), (0.2, 3.7)]
        rev(nm('kzCornerDome'), TURQ, CD, cx, cy, 18.1, segs=40, smooth=True)
        ribs('trim', CD, cx, cy, 18.1, 8, math.pi / 8, 0.16, out=0.04)
        crescent(cx, cy, 21.7, 0.55)
# the octagon
OM = ngon(KX, KY, 10.8, 8, math.pi / 8)


def oct_window(f, k):
    window(f, f.L / 2, 16.4, 2.4, 4.4, 'pointed', 'trim', glass='blue', dep=0.5, bars=False, fw=0.26, sill=True)
    tracery(f, f.L / 2, 16.4, 2.4, 4.4, 0.5, transom=False)
    f.prism('trim', put(band(4.1, 5.6, 3.7, 5.35, 'rect'), f.L / 2, 16.2), -0.08, 0.14)
    for u in (0.3, f.L - 0.3):
        f.prism('trim', quad(u - 0.3, 15.3, u + 0.3, 21.4), -0.1, 0.22)


shell(OM, 14.9, 21.9, 'white', 1.0, oct_window)
cap(OM, 22.0, out=0.45, h=0.36)
DR = 9.3
hl = [(2 * math.pi * (k + 0.5) / 28, 0.95, 22.75, 24.35, 0.3, 1) for k in range(28) if faces_cam(2 * math.pi * (k + 0.5) / 28, -0.25)]
drum(nm('kzMainDrum'), [WHITE, BLUE], KX, KY, DR, 21.9, 25.1, hl, segs=112)
drum_frames(K, KX, KY, DR, hl)
rev(nm('kzMainDrumCornice'), TRIM, [(DR - 0.2, 24.9), (DR + 0.5, 24.9), (DR + 0.6, 25.3), (DR - 0.2, 25.3)], KX, KY, 0.0, segs=112, ring=True)
DOME = [(9.65, 0.0), (9.75, 1.2), (9.5, 3.6), (8.65, 6.4), (7.1, 9.2), (5.1, 11.6), (3.1, 13.4), (1.45, 14.6), (0.6, 15.15)]
DZ = 25.2
rev(nm('kzDome'), TURQ, DOME, KX, KY, DZ, segs=128, smooth=True)
ribs('trim', DOME, KX, KY, DZ, 16, 0.0, 0.34, out=0.06)


def dome_r(zz):
    for (r0, z0), (r1, z1) in zip(DOME, DOME[1:]):
        if z0 <= zz <= z1:
            return r0 + (r1 - r0) * (zz - z0) / (z1 - z0)
    return DOME[-1][0]


for zz in (1.6, 7.2):
    rev(nm('kzDomeBand'), TRIM, [(dome_r(zz) - 0.1, DZ + zz), (dome_r(zz) + 0.12, DZ + zz), (dome_r(zz + 0.4) + 0.12, DZ + zz + 0.4), (dome_r(zz + 0.4) - 0.1, DZ + zz + 0.4)],
        KX, KY, 0.0, segs=128, ring=True)
LZ = DZ + 14.4
LO = ngon(KX, KY, 1.6, 8, math.pi / 8)


def lantern(f, k):
    window(f, f.L / 2, LZ + 0.4, 0.55, 1.5, 'pointed', 'trim', glass='shade', dep=0.2, bars=False, fw=0.1, sill=False)


shell(LO, LZ, LZ + 2.3, 'white', 0.28, lantern)
cap(LO, LZ + 2.35, out=0.25, h=0.22)
rev(nm('kzLanternCap'), TURQ, [(1.75, 0.0), (1.7, 0.5), (1.2, 1.4), (0.5, 2.1), (0.12, 2.5)], KX, KY, LZ + 2.45, segs=32, smooth=True)
crescent(KX, KY, LZ + 4.85, 1.2)
# the four minarets


def minaret(mx, my):
    def base_dress(f, k):
        for zz in (4.0, 9.5):
            window(f, f.L / 2, zz, 0.55, 2.0, 'pointed', 'trim', glass='blue', dep=0.3, bars=False, fw=0.14, sill=True)
    MO = ngon(mx, my, 2.8, 8, math.pi / 8)
    shell(MO, -0.6, 16.0, 'white', 0.6, base_dress)
    K.band('trim', MO, -0.6, 1.2, 0.25)
    cap(MO, 16.05, out=0.35, h=0.36)
    tiers = ((2.15, 16.0, 30.0, (19.5, 24.5)), (1.85, 31.1, 43.0, (35.0,)), (1.55, 44.1, 50.6, ()))
    for ti, (R, z0, z1, wz) in enumerate(tiers):
        pts = ngon(mx, my, R, 8, math.pi / 8)

        def dress(f, k, wz=wz, ti=ti, z0=z0):
            if ti == 2:
                window(f, f.L / 2, z0 + 1.2, 0.62, 3.0, 'pointed', 'trim', glass='shade', dep=0.3, bars=False, fw=0.1, sill=False)
            for zz in wz:
                window(f, f.L / 2, zz, 0.42, 1.8, 'pointed', 'trim', glass='blue', dep=0.25, bars=False, fw=0.1, sill=True)
        shell(pts, z0 - 0.15, z1, 'white', 0.45, dress)
        if ti < 2:
            K.band('trim', pts, z0 + (z1 - z0) * 0.5 - 0.15, z0 + (z1 - z0) * 0.5 + 0.15, 0.12)
            # the balcony: corbelled out in steps, its floor, the railing of posts under a rail
            Rb = R + 1.0
            rev(nm('kzBalcony'), TRIM, [(R - 0.3, z1 - 1.7), (R + 0.25, z1 - 1.7), (R + 0.25, z1 - 1.2), (R + 0.6, z1 - 1.2), (R + 0.6, z1 - 0.65),
                                        (Rb - 0.1, z1 - 0.65), (Rb - 0.1, z1 - 0.2), (Rb, z1 - 0.2), (Rb, z1 + 0.15), (R - 0.3, z1 + 0.15)],
                mx, my, 0.0, segs=8, rot=math.pi / 8, ring=True)
            for j in range(24):
                a = 2 * math.pi * j / 24
                if faces_cam(a, -0.6):
                    rr = (Rb - 0.12) * math.cos(math.pi / 8) / math.cos((a - math.pi / 8) % (math.pi / 4) - math.pi / 8)
                    K.box('trim', mx + rr * math.cos(a) - 0.06, my + rr * math.sin(a) - 0.06, mx + rr * math.cos(a) + 0.06, my + rr * math.sin(a) + 0.06, z1 + 0.1, z1 + 1.05)
            rev(nm('kzRail'), TRIM, [(Rb - 0.25, z1 + 1.0), (Rb + 0.02, z1 + 1.0), (Rb + 0.02, z1 + 1.18), (Rb - 0.25, z1 + 1.18)], mx, my, 0.0, segs=8, rot=math.pi / 8, ring=True)
            rev(nm('kzRailLow'), TRIM, [(Rb - 0.2, z1 + 0.45), (Rb - 0.04, z1 + 0.45), (Rb - 0.04, z1 + 0.53), (Rb - 0.2, z1 + 0.53)], mx, my, 0.0, segs=8, rot=math.pi / 8, ring=True)
    top = ngon(mx, my, 1.55, 8, math.pi / 8)
    cap(top, 50.7, out=0.35, h=0.3)
    tent(mx, my, 50.85, 1.95, 9.2, sides=8, rot=math.pi / 8, seams=16, course=0.8, mat=TURQ, seam='turq', name='kzMinTent')
    crescent(mx, my, 50.85 + 9.1, 0.85)


for sx in (-1, 1):
    for sy in (-1, 1):
        minaret(KX + sx * 15.0, KY + sy * 15.0)

# ------------------------------------------------------------------ the Annunciation Cathedral
CB0, CB1, CC0, CC1 = AX - 8.0, AX + 8.0, AY - 7.0, AY + 7.0
EAVE = 13.0


def zak_outline(L, z0, n):
    """A front's outline under its zakomaras: n bays each crowned by a semicircular gable."""
    bw = L / n
    pts = [(0.0, -0.8), (L, -0.8), (L, z0)]
    for b in reversed(range(n)):
        uc = (b + 0.5) * bw
        for k in range(1, 15):
            a = math.pi * k / 14
            pts.append((uc + bw / 2 * math.cos(a), z0 + bw / 2 * math.sin(a)))
    return pts


fc = Face(CB0, CC0, CB1, CC0)
lc = Face(CB0, CC1, CB0, CC0 + 1.0, full=14.0)
for g, n in ((fc, 3), (lc, 3)):
    bw = g.L / n
    for b in range(n):
        uc = (b + 0.5) * bw
        window(g, uc, 2.4, 1.2, 3.0, 'round', 'trim', dep=0.45, fw=0.22, hood='keel')
        window(g, uc, 8.2, 1.05, 2.5, 'round', 'trim', dep=0.42, fw=0.2, hood='keel')
        g.prism('trim', put(band(bw + 0.4, bw / 2 + 0.22, bw - 0.2, bw / 2 - 0.08, 'round'), uc, EAVE), -0.1, 0.2)
        g.prism('roof', put(window_outline(bw + 0.3, bw / 2 + 0.17, 'round'), uc, EAVE - 0.02), -3.4, -0.6)
    for u in [0.37] + [b * bw for b in range(1, n)] + [g.full - 0.37]:
        g.prism('trim', quad(u - 0.35, -0.8, u + 0.35, EAVE), -0.1, 0.24)
    course(g, 'trim', 6.6, 6.95, -0.1, 0.24)
    course(g, 'white', -0.8, 0.9, -0.1, 0.32)
    g.build('white', zak_outline(g.L, EAVE, n), 1.0)
K.box('white', CB0 + 1.0, CC0 + 1.0, CB1, CC1, -0.8, EAVE - 0.03)
hip_courses('roof', CB0 + 0.8, CC0 + 0.8, CB1, CC1, EAVE - 0.05, 4.0, over=0.0, courses=6, lip=0.08)
# the kokoshnik podium under the great drum
kx0, ky0, kx1, ky1 = AX - 4.0, AY - 4.0, AX + 4.0, AY + 4.0


def kok_outline(L, z0, n, h):
    bw = L / n
    pts = [(0.0, z0 - 6.0), (L, z0 - 6.0), (L, z0)]
    for b in reversed(range(n)):
        uc = (b + 0.5) * bw
        pts += [(uc + u, z0 + v) for u, v in keel(bw, h)[1:]]
    return pts


fk = Face(kx0, ky0, kx1, ky0)
lk = Face(kx0, ky1, kx0, ky0 + 0.8)
for g in (fk, lk):
    bw = g.L / 3
    for b in range(3):
        uc = (b + 0.5) * bw
        outer = [(u * 1.0, v) for u, v in keel(bw, 2.3)]
        inner = [(u * (bw - 0.5) / bw, v * 1.85 / 2.3) for u, v in reversed(keel(bw, 2.3))]
        g.prism('trim', [(uc + u, 18.0 + v) for u, v in outer + inner], -0.1, 0.2)
        niche(g, 'white', uc, 18.25, bw - 1.1, 1.35, 'round', dep=0.25)
        g.prism('roof', [(uc + u, 17.9 + v) for u, v in keel(bw + 0.2, 2.45)], -2.4, -0.4)
    g.build('white', kok_outline(g.L, 18.0, 3, 2.3), 0.8)
K.box('white', kx0 + 0.8, ky0 + 0.8, kx1, ky1, 12.0, 17.95)
K.solid('roof', [(kx0 + 0.3, ky0 + 0.3), (kx1 - 0.1, ky0 + 0.3), (kx1 - 0.1, ky1 - 0.1), (kx0 + 0.3, ky1 - 0.1)], 17.8, 18.05)
K.band('trim', [(kx0, ky0), (kx1, ky0), (kx1, ky1), (kx0, ky1)], 17.6, 17.95, 0.2)
onion(AX, AY, 18.0, 2.8, 8, 6.0, 'kzCathMain')
for dx, dy in ((-5.0, -4.0), (5.0, -4.0), (-5.0, 4.0), (5.0, 4.0)):
    x, y = AX + dx, AY + dy
    K.box('white', x - 1.5, y - 1.5, x + 1.5, y + 1.5, 13.0, 15.7)
    K.band('trim', [(x - 1.5, y - 1.5), (x + 1.5, y - 1.5), (x + 1.5, y + 1.5), (x - 1.5, y + 1.5)], 15.4, 15.75, 0.2)
    onion(x, y, 15.7, 1.65, 6, 3.6, 'kzCathSmall')
# the refectory before it
rx0, rx1, ry0, ry1 = AX - 7.0, AX + 7.0, AY - 13.0, CC0 + 0.4
RE = 8.0
fr2 = Face(rx0, ry0, rx1, ry0)
lr2 = Face(rx0, ry1, rx0, ry0 + 0.9, full=ry1 - ry0)
doorway(fr2, 7.0, 0.0, 1.8, 3.2, 'round', 'trim', dep=0.5, orders=3)
for u in (2.6, 11.4):
    window(fr2, u, 2.6, 1.1, 2.4, 'round', 'trim', dep=0.42, fw=0.2, hood='keel')
for u in (3.2, 7.0, 10.8):
    window(fr2, u, 5.6 if u != 7.0 else 5.4, 0.9, 1.8 if u != 7.0 else 1.5, 'round', 'trim', dep=0.4, fw=0.18)
fr2.holes.append(circle(7.0, 9.5, 0.6))
fr2.prism('glass', circle(7.0, 9.5, 0.67), -0.48, -0.36)
ring_relief(fr2, 'trim', 7.0, 9.5, 0.85, 0.62, -0.08, 0.16)
for u in (2.0, 4.4):
    window(lr2, u, 2.6, 1.1, 2.4, 'round', 'trim', dep=0.42, fw=0.2, hood='keel')
for g in (fr2, lr2):
    course(g, 'trim', RE - 0.45, RE, -0.1, 0.3)
    course(g, 'white', -0.8, 0.8, -0.1, 0.3)
fr2.build('white', [(0.0, -0.8), (14.0, -0.8), (14.0, RE), (7.0, RE + 3.4), (0.0, RE)], 0.9)
lr2.build('white', quad(0.0, -0.8, lr2.L, RE), 0.9)
K.box('white', rx0 + 0.9, ry0 + 0.9, rx1, ry1, -0.8, RE - 0.03)
strip(fr2, 'trim', (14.25, RE - 0.12), (7.0, RE + 3.5), 0.32, -0.3, 0.2)
strip(fr2, 'trim', (7.0, RE + 3.5), (-0.25, RE - 0.12), 0.32, -0.3, 0.2)
K.prism_y('roof', ry0 - 0.3, ry1 - 0.2, coursed_profile(rx0 - 0.45, rx1 + 0.45, RE - 0.22, AX, RE + 3.55, 6, 0.08))
K.prism_y('seam', ry0 - 0.3, ry1 - 0.2, [(AX - 0.2, RE + 3.4), (AX + 0.2, RE + 3.4), (AX + 0.12, RE + 3.75), (AX - 0.12, RE + 3.75)])
for k in range(1, 6):
    yy = ry0 - 0.3 + (ry1 - ry0 - 0.1) * k / 6
    beam('seam', (rx0 - 0.4, yy, RE - 0.1), (AX - 0.15, yy, RE + 3.52), 0.12)

# ------------------------------------------------------------------ the Soyembika Tower, leaning
SOY0 = set(bpy.data.objects)
KS = Kit(PL)


def soy_square(half, z0, z1, tf, tl, dress):
    x0, y0, x1, y1 = SX - half, SY - half, SX + half, SY + half
    f = Face(x0, y0, x1, y0, KS)
    l = Face(x0, y1, x0, y0 + tf, KS, full=2 * half)
    dress(f)
    dress(l)
    f.build('brick', quad(0.0, z0, f.L, z1), tf)
    l.build('brick', quad(0.0, z0, l.L, z1), tl)
    KS.box('brick', x0 + tl, y0 + tf, x1, y1, z0, z1 - 0.03)
    for g in (f, l):
        for u in (0.32, g.full - 0.32):
            g.prism('trim', quad(u - 0.3, z0 + 0.6, u + 0.3, z1 - 0.3), -0.05, 0.14)
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    KS.band('trim', pts, z1 - 0.75, z1 - 0.4, 0.18)
    cap(pts, z1 + 0.05, out=0.32, h=0.3, kit=KS)
    return pts


def soy1(f):
    c = f.full / 2
    if f.ny < -0.5:
        f.holes.append(put(window_outline(3.4, 6.0, 'round'), c, -0.4))
        f.prism('shade', put(offset_outline(window_outline(3.4, 6.0, 'round'), 0.08), c, -0.4), -3.5, -3.35)
        f.prism('trim', put(band(4.2, 6.4, 3.44, 6.02, 'round'), c, -0.4), -0.08, 0.26)
        f.prism('trim', quad(c - 0.3, 5.0, c + 0.3, 5.85), -0.08, 0.34)
        for s_ in (-1, 1):
            f.prism('trim', quad(c + s_ * 2.1 - 0.3, 3.7, c + s_ * 2.1 + 0.3, 4.1), -0.08, 0.3)
        window(f, c, 7.4, 1.0, 1.9, 'round', 'trim', dep=0.42, fw=0.2, hood='keel')
    else:
        window(f, c, 2.0, 1.2, 2.8, 'round', 'trim', dep=0.45, fw=0.22, hood='keel')
        window(f, c, 7.2, 1.0, 2.0, 'round', 'trim', dep=0.42, fw=0.2)


def soy2(f):
    for u in (f.full / 2 - 1.6, f.full / 2 + 1.6):
        window(f, u, 12.6, 1.1, 3.2, 'round', 'trim', dep=0.45, fw=0.22, hood='keel')


def soy3(f):
    c = f.full / 2
    window(f, c, 19.6, 2.0, 4.0, 'round', 'trim', glass='shade', dep=0.6, bars=False, fw=0.24)
    for s_ in (-1, 1):
        f.prism('trim', quad(c + s_ * 1.42 - 0.16, 19.4, c + s_ * 1.42 + 0.16, 22.6), -0.05, 0.3)


soy_square(5.0, -1.0, 11.0, 3.6, 1.0, soy1)
soy_square(4.3, 10.8, 18.5, 0.9, 0.9, soy2)
soy_square(3.7, 18.3, 25.0, 0.8, 0.8, soy3)
for R, z0, z1, t, kind in ((3.95, 24.8, 31.0, 0.65, 'arch'), (3.3, 30.8, 36.0, 0.55, 'window'), (2.7, 35.8, 40.0, 0.5, 'oculus')):
    pts = ngon(SX, SY, R, 8, math.pi / 8)

    def dress(f, k, kind=kind, z0=z0):
        c = f.L / 2
        if kind == 'arch':
            window(f, c, z0 + 1.0, 1.05, 3.1, 'round', 'trim', glass='shade', dep=0.45, bars=False, fw=0.17)
        elif kind == 'window':
            window(f, c, z0 + 1.0, 0.8, 2.4, 'round', 'trim', dep=0.36, bars=False, fw=0.15)
        else:
            f.holes.append(circle(c, z0 + 2.2, 0.42, 16))
            f.prism('glass', circle(c, z0 + 2.2, 0.48, 16), -0.36, -0.26)
            ring_relief(f, 'trim', c, z0 + 2.2, 0.62, 0.43, -0.05, 0.12)
        for u in (0.12, f.L - 0.12):
            f.prism('trim', quad(u - 0.12, z0 + 0.4, u + 0.12, z1 - 0.4), -0.05, 0.1)
    shell(pts, z0, z1, 'brick', t, dress, kit=KS)
    KS.band('trim', pts, z1 - 0.7, z1 - 0.4, 0.14)
    cap(pts, z1 + 0.05, out=0.3, h=0.28, kit=KS)
SFA = [k * math.pi / 4 for k in range(8)]
tent(SX, SY, 40.18, 2.95, 13.0, sides=8, rot=math.pi / 8, seams=16, course=0.85, kit=KS, name='kzSoyTent',
     dormers=[(a, 0.16, 0.8, 1.05) for a in SFA if faces_cam(a, 0.3)])
crescent(SX, SY, 40.18 + 12.9, 0.95, kit=KS)
KS.build(ROLES, 'soy')
LEAN = Vector((0.9, 0.44, 0.0)).normalized()
lean = Matrix.Translation(PL.p(SX, SY, 0.0)) @ Matrix.Rotation(math.radians(1.9), 4, Vector((-LEAN.y, LEAN.x, 0.0))) @ Matrix.Translation(-PL.p(SX, SY, 0.0))
for ob in set(bpy.data.objects) - SOY0:
    ob.matrix_world = lean @ ob.matrix_world

# ------------------------------------------------------------------ the Governor's Palace
RX0, RX1, RYF = -4.0, 6.0, PY0 - 1.4
PE = 14.2
fp = Face(PX0, PY0, PX1, PY0)
lp = Face(PX0, PY1, PX0, PY0 + 1.0, full=PY1 - PY0)


def palace_bay(g, u):
    window(g, u, 1.5, 1.3, 2.6, 'round', 'palace', dep=0.42, fw=0.2)
    window(g, u, 7.4, 1.3, 3.3, 'round', 'trim', dep=0.45, fw=0.2, hood='cornice')


def rustic(g, ua, ub):
    for k in range(8):
        z = 0.1 + 0.7 * k
        g.prism('palace', quad(ua, z, ub, z + 0.58), -0.05, 0.1)


for g, bays in ((fp, [1.8 + 2.8 * k for k in range(4)] + [23.8 + 2.8 * k for k in range(4)]), (lp, [1.8, 4.6, 7.4])):
    edges = sorted({round(b + s_ * 1.4, 3) for b in bays for s_ in (-1, 1)})
    edges = [0.37] + edges[1:-1] + [g.full - 0.37]
    for u in bays:
        palace_bay(g, u)
    for u in edges:
        if g is fp and RX0 - PX0 - 0.6 < u < RX1 - PX0 + 0.6:
            continue
        g.prism('trim', quad(u - 0.35, 6.3, u + 0.35, 12.8), -0.08, 0.24)
        g.prism('trim', quad(u - 0.47, 12.4, u + 0.47, 12.85), -0.08, 0.36)
    for ua, ub in zip([0.02] + [b + 0.9 for b in bays], [b - 0.9 for b in bays] + [g.full - 0.02]):
        if ub - ua > 0.2:
            rustic(g, ua, ub)
    course(g, 'trim', 5.95, 6.35, -0.1, 0.34)
    course(g, 'trim', 12.85, 13.15, -0.1, 0.26)
fp.build('palace', quad(0.0, -0.8, fp.L, PE), 1.0)
lp.build('palace', quad(0.0, -0.8, lp.L, PE), 1.0)
K.box('palace', PX0 + 1.0, PY0 + 1.0, PX1, PY1, -0.8, PE - 0.03)
PQ = [(PX0, PY0), (PX1, PY0), (PX1, PY1), (PX0, PY1)]
K.cornice('trim', PQ, PE + 0.6, out=0.75, h=1.0)
nd = int((PX1 - PX0) / 0.7)
for k in range(nd):
    x = PX0 + (k + 0.5) * (PX1 - PX0) / nd
    if not RX0 - 0.6 < x < RX1 + 0.6:
        K.box('trim', x - 0.14, PY0 - 0.3, x + 0.14, PY0 + 0.2, 13.3, 13.75)
hip_courses('roof', PX0, PY0, PX1, PY1, PE + 0.55, 4.4, over=0.55, courses=7, lip=0.09)
for x, y in ((-10.0, 36.5), (0.0, 37.5), (12.0, 36.5)):
    K.box('palace', x - 0.55, y - 0.55, x + 0.55, y + 0.55, PE + 2.0, PE + 5.6)
    K.box('trim', x - 0.72, y - 0.72, x + 0.72, y + 0.72, PE + 5.5, PE + 5.85)
# its pedimented middle with the porch
rf = Face(RX0, RYF, RX1, RYF)
for u in (1.8, 8.2):
    palace_bay(rf, u)
    rustic(rf, u - 1.3, u - 0.9)
    rustic(rf, u + 0.9, u + 1.3)
window(rf, 5.0, 7.4, 1.6, 3.6, 'round', 'trim', dep=0.45, fw=0.24, hood='pediment')
doorway(rf, 5.0, 0.0, 2.0, 3.5, 'round', 'trim', dep=0.5, orders=2, step=False)
for u in (0.42, 3.4, 6.6, 9.58):
    rf.prism('trim', quad(u - 0.4, 6.3, u + 0.4, 14.9), -0.08, 0.3)
    rf.prism('trim', quad(u - 0.55, 14.4, u + 0.55, 14.9), -0.08, 0.44)
for ua, ub in ((0.02, 0.5), (3.1, 3.7), (6.3, 6.9), (9.5, 9.98)):
    rustic(rf, ua, ub)
rf.prism('trim', quad(-0.05, 5.95, rf.L + 0.05, 6.35), -0.1, 0.34)
rf.prism('trim', quad(-0.4, 15.4, rf.L + 0.4, 16.2), -1.6, 0.6)
rf.prism('trim', quad(-0.2, 15.0, rf.L + 0.2, 15.42), -1.5, 0.38)
rf.build('palace', quad(0.0, -0.8, rf.L, 15.42), 1.5)
K.pediment(RX0, RYF, RX1, RYF, 16.2, 3.0, out=0.6, role='trim', fill='palace')
K.prism_y('roof', RYF + 0.2, PY0 + 4.2, coursed_profile(RX0 - 0.3, RX1 + 0.3, 16.1, (RX0 + RX1) / 2, 19.15, 5, 0.08))
K.colonnade(RX0 + 2.2, RYF - 2.4, RX1 - 2.2, RYF - 2.4, 4, 0.0, 5.3, 0.3, TRIM, name='kzPorchCol')
K.box('trim', RX0 + 1.5, RYF - 3.1, RX1 - 1.5, RYF + 0.05, 5.3, 6.0)
K.box('trim', RX0 + 1.7, RYF - 2.9, RX1 - 1.7, RYF - 0.1, -0.6, 0.3)
K.parapet([(RX0 + 1.65, RYF - 0.1), (RX0 + 1.65, RYF - 2.95), (RX1 - 1.65, RYF - 2.95), (RX1 - 1.65, RYF - 0.1)], 6.0, closed=False, h=0.95, spacing=0.5, role='trim')

K.build(ROLES, 'kz')

# ------------------------------------------------------------------ trees grouped on the lawns, visitors


def avoid(x, y, r):
    return not land.clear(x, y, r)


GROVES = [(-37.0, -4.0, 9.5, 18), (-35.5, 9.0, 4.5, 5), (24.0, -18.5, 7.0, 12), (24.5, 25.0, 6.0, 9), (-15.5, -30.0, 5.0, 6),
          (18.5, -30.0, 5.0, 6), (-17.0, 33.0, 3.5, 3)]
for k, (x, y, r, cap_) in enumerate(GROVES):
    tx, ty = PL.xy(x, y)
    wood(land, (tx, ty, r * S), kind='broadleaf', size=0.064, density=1.7, cap=cap_, seed=11 + 5 * k, edge=0.1, gaps=0.0,
         colours=('#4a8a34', '#56973b', '#3f7a2e'), avoid=avoid)
SPOTS = [(-1.5, -33.0), (2.0, -30.0), (-2.5, -26.5), (1.5, -24.0), (-4.0, -21.0), (5.5, -20.5), (-9.0, -19.0), (11.0, -19.5),
         (-14.5, -21.5), (15.0, -22.0), (3.0, -18.0), (-1.0, -36.5), (19.5, -12.0), (-19.0, -6.0), (7.5, 26.8), (-8.0, 27.5)]
K2 = Kit(PL)
K2.people(SPOTS, PL.people_scale(1.5), seed=1552)

render('kazan-kremlin')
