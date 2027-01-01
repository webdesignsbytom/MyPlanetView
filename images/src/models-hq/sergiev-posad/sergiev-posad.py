# The Trinity Lavra of St Sergius at Sergiev Posad in the high-quality look (hq.py, parts.py, scenery.py), laid out in
# metres, drawn closer together than its buildings stand and seen from the south-west. Every window, door, loophole and
# arch is cut into its wall, the glass, the door leaf or the dark set back, frames, sills, hoods and archivolts standing
# proud. The white Assumption Cathedral: its plinth, pilaster strips, the arcature belt of little arches on colonnettes,
# narrow windows in two tiers in their double frames, perspective portals, the zakomara gables with their archivolts
# and iron barrels, the apses; five drums with their windows, colonnettes, arched friezes and cornices under the gilded
# centre onion and the four blue onions strewn with raised gilt stars, every onion ribbed and crossed. The baroque bell
# tower in five turquoise tiers: paired white columns on pedestals at every corner, entablatures and cornices, the
# balustraded terraces with their urns, framed windows and a doorway in the first tier, open bell arches with their
# archivolts, keystones and bells above, the round drum with its oculi and the gilded chalice cupola with its crown.
# The little white Trinity Cathedral: keel-arched zakomaras, its carved belt, portals and slit windows, a tier of
# kokoshniks round the drum and its gilded helmet; St Nikon's chapel beside it. The Refectory on its arcaded podium with
# the balustraded gallery and stair, its walls faceted all over in raised diamond rustication in four colours, tall
# windows in carved frames under shell hoods, paired columns and the cornice; the Church of St Sergius at its end under
# its gilded onion. The red and white Chapel over the Well, two octagons with columns, pediments and oculi; the obelisk.
# The red Gate Church of St John over the Holy Gates: the deep gateway in its rusticated surround, the icon over it,
# framed windows under broken pediments between columns, the cornice and the tier of shell kokoshniks, five drums with
# a gilded and four green onions. The white fortress walls: the battered plinth, loopholes in two tiers cut in, the
# arched machicolations on stepped corbels, the breastwork with its loopholes and merlons, the covered wall walk under
# its iron roof in courses with standing seams, deep arched niches on the inner side; round and octagonal towers and
# square ones, each with its loopholes, corbelled fighting gallery and a coursed tent with hip ribs and dormers, some
# with a look-out lantern, the Duck Tower with its spire and gilt duck. Inside: paths between kerbed lawns, flowerbeds
# and grouped trees; outside: the paved town square and the town's houses with their windows cut in; people.
# Run: blender -b --factory-startup -P sergiev-posad.py -- sergiev-posad-1024.png 1024 sergiev-posad.blend [samples]
import itertools, math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import window_outline
from parts import *
from scenery import *
from mathutils.geometry import tessellate_polygon

setup(top='lawn')
S = 0.018
PL = Plan(S)
K = Kit(PL)
UID = itertools.count()
rng = random.Random(1337)
CAMV = (-math.sin(math.radians(32.0)), -math.cos(math.radians(32.0)))     # towards the camera, in plan
CAM = math.atan2(CAMV[1], CAMV[0])
PERP = (-CAMV[1], CAMV[0])                                                  # across the camera's view
PERP_A = math.atan2(PERP[1], PERP[0])


def nm(prefix):
    return f'{prefix}{next(UID)}'


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def faces_cam(a, lim=0.0):
    return math.cos(a - CAM) > lim


# ------------------------------------------------------------------ materials
def plaster(name, colour, vary, rough=0.8):
    return cavity(material(name, colour, rough, vary=vary, vary_scale=1.0 / (2.0 * S), bump=0.05, bump_scale=1.0 / (0.12 * S)), 0.012, 0.55)


def sheet(name, colour, vary):
    return cavity(material(name, colour, 0.5, vary=vary, vary_scale=1.0 / (3.0 * S), metallic=0.2), 0.012, 0.6)


WHITE = plaster('lvWhite', '#eeeae1', '#e4dfd4')
TRIM = plaster('lvTrim', '#faf8f2', '#f2efe7', 0.7)
TURQ = plaster('lvTurq', '#56ab9d', '#4ea093')
RED = plaster('lvRed', '#ad4a36', '#a1432f')
JOINT = plaster('lvJoint', '#e9e2d2', '#ded6c4')
CH_R = plaster('lvChR', '#bd4a3b', '#b04236', 0.6)
CH_Y = plaster('lvChY', '#deae49', '#d3a33f', 0.6)
CH_G = plaster('lvChG', '#4e8c63', '#46815a', 0.6)
CH_B = plaster('lvChB', '#3f6aa8', '#39609c', 0.6)
GREEN = sheet('lvGreen', '#4e8068', '#46775f')
SEAM = material('lvSeam', '#3d6a54', 0.5, metallic=0.25)
GREY = sheet('lvGreyIron', '#6c7a86', '#63707b')
BLUE = material('lvBlue', '#2a56a8', 0.34, vary='#244d9a', vary_scale=1.0 / (2.0 * S), metallic=0.25, coat=0.2)
GOLD = material('lvGold', '#e0b34b', 0.24, vary='#cf9f38', vary_scale=1.0 / (1.5 * S), metallic=0.9)
BELL = material('lvBell', '#9a7a3e', 0.38, vary='#876a33', vary_scale=1.0 / S, metallic=0.85)
GLASS = material('lvGlass', '#3a4a5b', 0.35, vary='#46596c', vary_scale=1.0 / (1.5 * S))
SHADE = material('lvShade', '#2e2b28', 0.95)
DOOR = material('lvDoor', '#5c3b26', 0.7, vary='#4a2f1e', vary_scale=1.0 / (0.4 * S))
ICON = material('lvIcon', '#2c4f88', 0.5)
PAVE = cavity(rubble('lvSetts', '#b9ab93', '#93866f', 0.8, 0.8, S, rough=0.86, vary='#c3b59d', joint=0.06), 0.01, 0.6)
FLAGS = cavity(ashlar('lvFlags', '#d9d1c0', '#b0a797', '#cfc6b3', 1.5, 1.0, S), 0.01, 0.6)
KERB = plaster('lvKerb', '#d2cdc2', '#c7c2b6')
LAWN = material('lvLawn', '#5ea63c', 0.85, vary='#559a37', vary_scale=1.0 / (4.0 * S), bump=0.15, bump_scale=1.0 / (0.25 * S))
HEDGE = material('lvHedge', '#356f37', 0.85, vary='#2e6431', vary_scale=1.0 / (1.0 * S), bump=0.3, bump_scale=1.0 / (0.2 * S))
SOIL = material('lvSoil', '#5b4433', 0.95)
HOUSES = [plaster('lvHouse0', '#e6cc8a', '#dcc17f'), plaster('lvHouse1', '#c4d6b3', '#b9cca8'),
          plaster('lvHouse2', '#c0d0dc', '#b5c6d3'), plaster('lvHouse3', '#ece2cb', '#e2d7be')]
LAMP = material('lvLampGlass', '#f3e7c2', 0.4)
ROLES = {'white': WHITE, 'trim': TRIM, 'turq': TURQ, 'red': RED, 'joint': JOINT, 'chR': CH_R, 'chY': CH_Y, 'chG': CH_G, 'chB': CH_B,
         'green': GREEN, 'seam': SEAM, 'grey': GREY, 'blue': BLUE, 'gold': GOLD, 'glass': GLASS, 'shade': SHADE, 'door': DOOR,
         'icon': ICON, 'iron': M['iron'], 'flags': FLAGS, 'kerb': KERB, 'lawn': LAWN, 'hedge': HEDGE, 'soil': SOIL, 'lampGlass': LAMP,
         'fR': M['red'], 'fY': M['yellow'], 'fW': M['white'], 'fB': M['blue'], 'h0': HOUSES[0], 'h1': HOUSES[1], 'h2': HOUSES[2],
         'h3': HOUSES[3], 'wood': M['trunk']}
CHQ = ('chR', 'chY', 'chG', 'chB')

turf = bpy.data.objects['turf']                     # the town's setts run out over the base's edge in one piece
turf.data.materials[0] = PAVE


# ------------------------------------------------------------------ shapes
def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def put(pts, u, z):
    return [(u + a, z + b) for a, b in pts]


def band(wo, ho, wi, hi, shape='round'):
    return Kit.arch_band(wo, ho, wi, hi, shape)


def ngon(cx, cy, r, n, rot=0.0):
    return [(cx + r * math.cos(rot + 2 * math.pi * k / n), cy + r * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


def circle(uc, zc, r, n=16):
    return [(uc + r * math.cos(2 * math.pi * k / n), zc + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def keel(w, h, n=8):
    """A keel arch's outline (a kokoshnik, a keel zakomara), its foot from -w/2 to w/2 at 0, its point at h."""
    right = [(w / 2 * (1.0 - (k / n) ** 1.7), h * math.sin(math.pi / 2 * k / n) ** 0.75) for k in range(n)]
    return [(-w / 2, 0.0)] + right + [(0.0, h)] + [(-u, z) for u, z in reversed(right[1:])]


def keel_band(wo, ho, wi, hi, n=8):
    """A keel arch's band: the outer keel over the inner one, open at the foot."""
    o, i = keel(wo, ho, n), keel(wi, hi, n)
    return o[1:] + [o[0]] + list(reversed(i[1:] + [i[0]]))


def dense(prof, per=4):
    """A profile of (r, z) points made smooth (Catmull-Rom), per points to each span."""
    out = []
    n = len(prof)
    for i in range(n - 1):
        p0, p1, p2, p3 = prof[max(i - 1, 0)], prof[i], prof[i + 1], prof[min(i + 2, n - 1)]
        for s in range(per):
            t = s / per
            q = [0.5 * (2 * p1[c] + (p2[c] - p0[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t * t + (3 * p1[c] - p0[c] - 3 * p2[c] + p3[c]) * t ** 3)
                 for c in range(2)]
            out.append((max(0.0, q[0]), q[1]))
    out.append(prof[-1])
    return out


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

    def __init__(self, ax, ay, bx, by, full=None):
        self.ax, self.ay = ax, ay
        self.L = math.hypot(bx - ax, by - ay)
        self.full = full if full is not None else self.L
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
        bm = K.bm(role)
        add_prism(bm, [bm.verts.new(PL.p(*self.F(u, z, d1))) for u, z in pts], [bm.verts.new(PL.p(*self.F(u, z, d0))) for u, z in pts])

    def run(self, role, prof, u0, u1):
        """An outline of (d, z) points run along the face from u0 to u1 (a plinth, a coping, a roof)."""
        bm = K.bm(role)
        add_prism(bm, [bm.verts.new(PL.p(*self.F(u0, z, d))) for d, z in prof], [bm.verts.new(PL.p(*self.F(u1, z, d))) for d, z in prof])

    def build(self, role, outline, t):
        plate(K.bm(role), self.F, outline, self.holes, -t, 0.0)

    def facet(self, role, u, z, s, top=0.34, hgt=0.24):
        """A facet of diamond rustication: a square stud s wide, its sides sloping up to a small flat top hgt proud."""
        bm = K.bm(role)
        lo = [bm.verts.new(PL.p(*self.F(u + a * s / 2, z + b * s / 2, -0.02))) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        hi = [bm.verts.new(PL.p(*self.F(u + a * s * top / 2, z + b * s * top / 2, hgt))) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        bm.faces.new(list(reversed(lo)))
        bm.faces.new(hi)
        for k in range(4):
            j = (k + 1) % 4
            bm.faces.new((lo[k], lo[j], hi[j], hi[k]))


def clean(pts):
    out = [pts[0]]
    for q in pts[1:]:
        if math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > 1e-4:
            out.append(q)
    if math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) < 1e-4:
        out.pop()
    return out


def shell(pts, z0, z1, role, t, dress=None, outline=None, lim=-0.3, mitre=False):
    """A building's walls as plates round a polygon (counter-clockwise), each its own plate t thick with its openings cut
    (dress(f, k) on the faces the camera sees); a square's corner taken by the next face, or (mitre, for gables whose
    tops differ at the corner) each plate running to a hair short of it, the two overlapping inside."""
    n = len(pts)
    trim = t if (n == 4 and not mitre) else 0.0
    out = []
    for k in range(n):
        (ax, ay), (bx, by) = pts[k], pts[(k + 1) % n]
        L = math.hypot(bx - ax, by - ay)
        f = Face(ax, ay, ax + (bx - ax) * (L - trim) / L, ay + (by - ay) * (L - trim) / L, full=L)
        if dress and f.seen(lim):
            dress(f, k)
        ol = outline(f, k) if outline else quad(0.0, z0, f.L, z1)
        if mitre:
            ol = clean([(min(max(u, 0.02), L - 0.02), z) for u, z in ol])
        f.build(role, ol, t)
        out.append(f)
    return out


def rect_pts(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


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


def kcol(role, x, y, z0, h, r, segs=12):
    """A column with its base and capital (into the kit)."""
    bm = K.bm(role)
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r * S, radius2=r * 0.88 * S, depth=h * 0.88 * S,
                          matrix=Matrix.Translation(PL.p(x, y, z0 + h * 0.5)))
    for zc, w, hh in ((z0 + h * 0.035, 2.7 * r, h * 0.07), (z0 + h * 0.1, 2.25 * r, h * 0.045), (z0 + h * 0.965, 2.9 * r, h * 0.07),
                      (z0 + h * 0.905, 2.1 * r, h * 0.06)):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(PL.p(x, y, zc)) @ Matrix.Diagonal((w * S, w * S, hh * S, 1.0)))


def corner_box(role, x, y, sx, sy, z0, z1, w=1.0, out=0.3):
    """A quoin or corner pilaster wrapping a building's corner at (x, y), standing `out` proud of both faces."""
    xa, xb = sorted((x - sx * w, x + sx * out))
    ya, yb = sorted((y - sy * w, y + sy * out))
    K.box(role, xa, ya, xb, yb, z0, z1)


def cap(pts, z, out=0.3, h=0.4, role='trim'):
    """A slab over a body's top standing out beyond its walls, a moulding under it."""
    K.solid(role, offset_outline(pts, out), z - h * 0.5, z + h * 0.5)
    K.band(role, pts, z - h * 0.5 - 0.35, z - h * 0.5 + 0.02, out * 0.5)


# ------------------------------------------------------------------ openings, all cut into their walls
def window(f, u, z, w, h, shape='round', frame='trim', glass='glass', dep=0.45, fw=0.26, fd=0.18, sill=True, hood=None, bars=True, outer=0.0):
    """A window cut into its wall: the glass set back `dep`, glazing bars before it, a frame standing proud round the
    hole (and a second, outer one), a sill under it and a hood: 'cornice', 'pediment', 'broken', 'keel' or 'shell'."""
    out = window_outline(w, h, shape)
    f.holes.append(put(out, u, z))
    f.prism(glass, put(offset_outline(out, 0.08), u, z), -dep - 0.12, -dep)
    if bars:
        f.prism(frame, quad(u - 0.06, z - 0.04, u + 0.06, z + h + 0.04), -dep - 0.03, -dep + 0.08)
        spring = h - (w / 2 if shape == 'round' else (0.62 * w if shape == 'pointed' else 0.0))
        zb = z + spring * (0.62 if shape == 'rect' else 0.8)
        f.prism(frame, quad(u - w / 2 - 0.04, zb - 0.06, u + w / 2 + 0.04, zb + 0.06), -dep - 0.03, -dep + 0.08)
    if fw:
        f.prism(frame, put(band(w + 2 * fw, h + fw, w + 0.02, h + 0.01, shape), u, z), -0.06, fd)
    if outer:
        f.prism(frame, put(band(w + 2 * fw + 2 * outer, h + fw + outer, w + 2 * fw + 0.01, h + fw, shape), u, z), -0.06, fd * 0.55)
    if sill:
        f.prism(frame, quad(u - w / 2 - fw - outer - 0.14, z - 0.26, u + w / 2 + fw + outer + 0.14, z - 0.02), -0.1, fd + 0.12)
    top = z + h + fw + outer
    hw = w / 2 + fw + outer + 0.22
    if hood == 'cornice':
        f.prism(frame, quad(u - hw, top + 0.04, u + hw, top + 0.3), -0.08, fd + 0.14)
    elif hood == 'pediment':
        f.prism(frame, [(u - hw, top + 0.04), (u + hw, top + 0.04), (u + hw, top + 0.22), (u, top + 0.22 + hw * 0.5), (u - hw, top + 0.22)], -0.08, fd + 0.14)
    elif hood == 'broken':
        for s in (-1, 1):
            f.prism(frame, [(u + s * hw, top + 0.04), (u + s * hw, top + 0.26), (u + s * 0.32, top + 0.26 + (hw - 0.32) * 0.55), (u + s * 0.32, top + 0.04)],
                    -0.08, fd + 0.14)
        f.prism(frame, quad(u - hw, top + 0.04, u + hw, top + 0.22), -0.08, fd + 0.16)
        f.prism(frame, quad(u - 0.16, top + 0.22, u + 0.16, top + 0.62), -0.08, fd + 0.1)
        K.blob(frame, *f.xy(u, fd + 0.05), top + 0.78, 0.2)
    elif hood == 'keel':
        f.prism(frame, put(band(w + 2 * fw + 0.6, h + fw + 0.75, w + 2 * fw + 0.06, h + fw + 0.42, 'pointed'), u, z), -0.06, fd + 0.06)
    elif hood == 'shell':
        r = w / 2 + fw + 0.25
        half = [(r * math.cos(math.pi * k / 10), r * math.sin(math.pi * k / 10)) for k in range(11)]
        f.prism(frame, put(half, u, top + 0.1), -0.08, fd + 0.08)
        for k in range(1, 6):
            a = math.pi * k / 6
            ca, sa = math.cos(a), math.sin(a)
            f.prism(frame, [(u + ca * 0.25 - sa * 0.08, top + 0.1 + sa * 0.25 + ca * 0.08), (u + ca * (r - 0.12) - sa * 0.1, top + 0.1 + sa * (r - 0.12) + ca * 0.1),
                            (u + ca * (r - 0.12) + sa * 0.1, top + 0.1 + sa * (r - 0.12) - ca * 0.1), (u + ca * 0.25 + sa * 0.08, top + 0.1 + sa * 0.25 - ca * 0.08)],
                    fd + 0.05, fd + 0.24)
        f.prism(frame, quad(u - r - 0.1, top - 0.02, u + r + 0.1, top + 0.16), -0.08, fd + 0.2)


def slit(f, u, z, w=0.45, h=1.2, dep=0.6, lintel='trim'):
    """A loophole cut into a wall, dark at its back, a dressed lintel over it."""
    out = quad(-w / 2, 0, w / 2, h)
    f.holes.append(put(out, u, z))
    f.prism('shade', put(offset_outline(out, 0.07), u, z), -dep - 0.12, -dep)
    if lintel:
        f.prism(lintel, quad(u - w / 2 - 0.2, z + h + 0.02, u + w / 2 + 0.2, z + h + 0.26), -0.06, 0.14)
        f.prism(lintel, quad(u - w / 2 - 0.14, z - 0.2, u + w / 2 + 0.14, z - 0.02), -0.06, 0.12)


def niche(f, role, u, z, w, h, shape='round', dep=0.35):
    """A blind niche cut into the wall, its back the wall's own."""
    out = window_outline(w, h, shape)
    f.holes.append(put(out, u, z))
    f.prism(role, put(offset_outline(out, 0.07), u, z), -dep - 0.12, -dep)


def opening(f, u, z, w, h, shape='round', dep=0.6, back='shade'):
    """An opening cut through a wall onto the dark behind it (a bell arch, an arcade, a lantern's arch)."""
    out = window_outline(w, h, shape)
    f.holes.append(put(out, u, z))
    if back:
        f.prism(back, put(offset_outline(out, 0.08), u, z), -dep - 0.15, -dep)


def oculus(f, u, zc, r, frame='trim', glass='glass', dep=0.35, fw=0.2, fd=0.16):
    """A round window cut in, its glass set back, a ring of a frame standing proud."""
    f.holes.append(circle(u, zc, r))
    f.prism(glass, circle(u, zc, r + 0.08), -dep - 0.12, -dep)
    ring_ = circle(u, zc, r + fw, 20)
    plate(K.bm(frame), f.F, ring_, [circle(u, zc, r + 0.01, 20)], -0.06, fd)


def doorway(f, u, z, w, h, shape='round', frame='trim', dep=0.55, orders=3, step=True, hood=None):
    """A doorway cut into its wall: the leaf set back with its iron straps, the surround in orders stepping out, a step."""
    out = window_outline(w, h, shape)
    f.holes.append(put(out, u, z))
    f.prism('door', put(offset_outline(out, 0.08), u, z), -dep - 0.12, -dep)
    f.prism('iron', quad(u - 0.04, z, u + 0.04, z + h - 0.15), -dep - 0.03, -dep + 0.05)
    for zz in (0.55, h * 0.55):
        f.prism('iron', quad(u - w / 2, z + zz, u + w / 2, z + zz + 0.08), -dep - 0.03, -dep + 0.05)
    for k in range(orders):
        wi, hi = w + 0.5 * k + 0.02, h + 0.28 * k + 0.01
        f.prism(frame, put(band(wi + 0.5, hi + 0.28, wi, hi, shape), u, z), -0.06, 0.14 + 0.12 * (orders - k))
    if hood == 'keel':
        wo, ho = w + 0.5 * orders + 0.5, h + 0.28 * orders + 0.3
        f.prism(frame, put(band(wo + 0.5, ho + 1.0, wo, ho + 0.55, 'pointed'), u, z), -0.06, 0.2)
    if step:
        f.prism(frame, quad(u - w / 2 - 0.5 * orders - 0.4, z - 0.45, u + w / 2 + 0.5 * orders + 0.4, z - 0.03), -0.2, 0.7)


def kokoshnik(f, u, z, w, h, field='white', frame='trim', d0=-0.7, d1=0.28, shell_rays=False, win=False):
    """A kokoshnik standing on a face: its keel-arched frame standing proud, the field set back inside it (rays of a
    shell or a little window in it)."""
    outer = put(keel(w, h), u, z)
    inner = put(keel(w - 0.7, h - 0.45), u, z + 0.12)
    plate(K.bm(frame), f.F, outer, [inner], d0, d1)
    f.prism(field, inner, d0, d1 - 0.3)
    if shell_rays:
        for k in range(1, 6):
            a = math.pi * k / 6
            ca, sa = math.cos(a), math.sin(a)
            rr = (w - 0.9) / 2
            f.prism(frame, [(u + ca * 0.2, z + 0.25 + sa * 0.2), (u + ca * rr, z + 0.25 + sa * rr * (h - 0.6) / rr * 0.75), (u + ca * rr + sa * 0.16, z + 0.25 + sa * rr * (h - 0.6) / rr * 0.75 - ca * 0.16),
                            (u + ca * 0.2 + sa * 0.08, z + 0.25 + sa * 0.2 - ca * 0.08)], d1 - 0.32, d1 - 0.12)
    if win:
        f.prism('shade', put(window_outline(0.5, 0.9, 'round'), u, z + 0.35), d1 - 0.36, d1 - 0.26)


# ------------------------------------------------------------------ domes, crosses, roofs
ONION = [(0.86, 0.0), (1.05, 0.17), (1.21, 0.45), (1.25, 0.75), (1.13, 1.05), (0.9, 1.35), (0.6, 1.63), (0.34, 1.89), (0.17, 2.12), (0.07, 2.34), (0.0, 2.5)]
HELMET = [(1.0, 0.0), (1.07, 0.22), (1.06, 0.55), (0.93, 0.9), (0.66, 1.22), (0.36, 1.48), (0.15, 1.66), (0.05, 1.78), (0.0, 1.84)]


def star_outline(r, inner=0.45):
    return [((r if k % 2 == 0 else r * inner) * math.cos(math.pi / 2 + k * math.pi / 5),
             (r if k % 2 == 0 else r * inner) * math.sin(math.pi / 2 + k * math.pi / 5)) for k in range(10)]


def cross(x, y, z, h, role='gold'):
    """A gilt Orthodox cross on its ball, turned to the camera: its top bar, the arms and the slanted foot."""
    w = max(0.09, h * 0.04)
    K.blob(role, x, y, z + w * 2.0, w * 2.6)
    K.box(role, x - w, y - w, x + w, y + w, z + w * 2.0, z + h)
    for zz, hw in ((0.84, 0.16), (0.64, 0.33)):
        K.turned_box(role, x, y, 2 * hw * h, 2 * w, z + h * zz, z + h * zz + 2.2 * w, PERP_A)
    px, py = PERP
    beam(role, (x - px * 0.19 * h, y - py * 0.19 * h, z + h * 0.27), (x + px * 0.19 * h, y + py * 0.19 * h, z + h * 0.4), 2 * w)


def dome_stars(x, y, z, prof, size, gap):
    """Gilt five-pointed stars standing out of an onion, strewn in staggered rows on the camera's side."""
    bm = K.bm('gold')
    seg = [math.hypot(r1 - r0, z1 - z0) for (r0, z0), (r1, z1) in zip(prof, prof[1:])]
    total = sum(seg)
    shape = star_outline(size)
    s, row = gap * 0.75, 0
    while s < total - gap * 1.0:
        acc, i = 0.0, 0
        while acc + seg[i] < s:
            acc += seg[i]
            i += 1
        t = (s - acc) / seg[i]
        (r0, z0), (r1, z1) = prof[i], prof[i + 1]
        r, zz = r0 + (r1 - r0) * t, z0 + (z1 - z0) * t
        dr, dz = (r1 - r0) / seg[i], (z1 - z0) / seg[i]
        n = max(3, int(2 * math.pi * r / gap))
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (row % 2)) / n
            if not faces_cam(a, -0.1):
                continue
            ca, sa = math.cos(a), math.sin(a)
            eu, ev, en = Vector((-sa, ca, 0.0)), Vector((dr * ca, dr * sa, dz)), Vector((dz * ca, dz * sa, -dr))
            c = Vector((x + r * ca, y + r * sa, z + zz))
            front = [bm.verts.new(PL.p(*(c + en * 0.11 + eu * su + ev * sv))) for su, sv in shape]
            back = [bm.verts.new(PL.p(*(c - en * 0.06 + eu * su + ev * sv))) for su, sv in shape]
            add_prism(bm, front, back)
        s += gap
        row += 1


def onion(x, y, z, R, mat, rib_role, ribs=12, stars=False, cross_h=None, prof=ONION, segs=40):
    """An onion (or helmet) dome on its neck: ribs standing out along it, gilt stars on a blue one, the cross."""
    dp = dense([(R * a, R * b) for a, b in prof], 4)
    rev(nm('lvDome'), mat, [(dp[0][0] * 0.9, -0.5)] + dp, x, y, z, segs=segs, smooth=True)
    for k in range(ribs):
        a = 2 * math.pi * k / ribs
        if not faces_cam(a, -0.45):
            continue
        ca, sa = math.cos(a), math.sin(a)
        pts = [(x + (r + 0.03) * ca, y + (r + 0.03) * sa, z + zz) for r, zz in dp[1:-3]]
        for A, B in zip(pts[::2], pts[2::2]):
            beam(rib_role, A, B, max(0.13, R * 0.045))
    if stars:
        dome_stars(x, y, z, dp[:-4], max(0.32, R * 0.13), max(1.05, R * 0.42))
    top = z + dp[-1][1]
    K.blob('gold', x, y, top + 0.15, max(0.22, R * 0.08))
    cross(x, y, top + 0.1, cross_h or max(1.8, R * 0.8))


def tent(x, y, z, R, h, n=0, rot=0.0, course=1.25, lip=0.14, upto=1.0, mat=None, seams=24, dormers=()):
    """A tent roof of sheet iron in courses (each lower edge a lip), ribs up its hips (n sides) or standing seams up it
    (round), on the camera's side; dormers (bearing, t up it, width, height) standing out of it."""
    mat = mat or GREEN
    segs = n or 48
    m = max(4, round(math.hypot(R, h) * upto / course))
    rad = lambda t: R * (1.0 - t)
    prof, flags = [(0.0, 0.0), (R, 0.0)], [False]
    for c in range(m):
        t0, t1 = upto * c / m, upto * (c + 1) / m
        prof += [(rad(t0), h * t0 + lip), (rad(t1), h * t1)]
        flags += [False, not n]
    rev(nm('lvTent'), mat, prof, x, y, z, segs=segs, smooth=flags, rot=rot)
    tt = upto * (0.97 if upto >= 1.0 else 1.0)
    if n:
        corners = [rot + 2 * math.pi * k / n for k in range(n)]
        for k, a in enumerate(corners):
            b = corners[(k + 1) % n]
            if not (faces_cam(a, -0.4) or faces_cam(b, -0.4)):
                continue
            beam('seam', (x + (R + 0.04) * math.cos(a), y + (R + 0.04) * math.sin(a), z + lip), (x + (rad(tt) + 0.04) * math.cos(a), y + (rad(tt) + 0.04) * math.sin(a), z + h * tt), 0.24)
            mid = (a + b) / 2 + (math.pi if b < a else 0.0)
            if not faces_cam(mid, -0.3):
                continue
            fn = (math.cos(mid), math.sin(mid))
            per = max(1, int(2 * R * math.sin(math.pi / n) / 1.6))
            for j in range(1, per + 1):
                f_ = j / (per + 1)
                px, py = math.cos(a) + (math.cos(b) - math.cos(a)) * f_, math.sin(a) + (math.sin(b) - math.sin(a)) * f_
                beam('seam', (x + R * px + 0.06 * fn[0], y + R * py + 0.06 * fn[1], z + lip), (x + rad(tt) * px + 0.06 * fn[0], y + rad(tt) * py + 0.06 * fn[1], z + h * tt), 0.12)
    else:
        for k in range(seams):
            a = rot + 2 * math.pi * k / seams
            if not faces_cam(a, -0.4):
                continue
            ca, sa = math.cos(a), math.sin(a)
            beam('seam', (x + (R + 0.06) * ca, y + (R + 0.06) * sa, z + lip), (x + (rad(tt) + 0.06) * ca, y + (rad(tt) + 0.06) * sa, z + h * tt), 0.13)
    for a, t, w, hd in dormers:
        tent_dormer(x, y, z, R, h, n, a, t, w, hd)


def tent_dormer(x, y, z, R, h, n, a, t, w, hd):
    """A little gabled dormer standing out of a tent at bearing a, t up it: its front cut with a round-headed opening,
    dark behind, framed in white, under its own gable."""
    k_ = math.cos(math.pi / n) if n else 1.0
    rr = R * (1.0 - t) * k_
    zb = z + h * t
    slope = R * k_ / h
    nx, ny = math.cos(a), math.sin(a)
    cx, cy = x + nx * (rr + 0.3), y + ny * (rr + 0.3)
    f = Face(cx + ny * w / 2, cy - nx * w / 2, cx - ny * w / 2, cy + nx * w / 2)
    ge = zb + hd
    ap = ge + w * 0.5
    depth = 0.3 + (ap + 0.3 - zb) * slope + 0.6
    hw, hh = w * 0.46, hd * 0.8
    out = window_outline(hw, hh, 'round')
    f.holes.append(put(out, w / 2, zb + 0.2))
    f.prism('shade', put(offset_outline(out, 0.06), w / 2, zb + 0.2), -0.4, -0.28)
    f.prism('trim', put(band(hw + 0.3, hh + 0.15, hw + 0.02, hh + 0.01), w / 2, zb + 0.2), -0.05, 0.12)
    f.build('white', [(0.0, zb - 1.2), (w, zb - 1.2), (w, ge), (w / 2, ap), (0.0, ge)], depth)
    f.prism('green', [(-0.14, ge - 0.16), (w / 2, ap - 0.09), (w + 0.14, ge - 0.16), (w + 0.14, ge + 0.1), (w / 2, ap + 0.22), (-0.14, ge + 0.1)], -depth, 0.14)
    K.blob('gold', *f.xy(w / 2, 0.0), ap + 0.35, 0.15)


def hip_courses(role, x0, y0, x1, y1, z, rise, over=0.5, courses=6, lip=0.09, seam_step=1.4):
    """A hipped roof of sheet iron in courses (each a frustum stepping in, its lower edge standing proud), standing seams
    down the slopes turned to the camera."""
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    hx, hy = (xb - xa) / 2, (yb - ya) / 2
    m = min(hx, hy)
    bm = K.bm(role)
    for c in range(courses):
        t0, t1 = c / courses, (c + 1) / courses
        a0, a1 = m * t0, m * t1 - 0.001
        lo = [(xa + a0, ya + a0), (xb - a0, ya + a0), (xb - a0, yb - a0), (xa + a0, yb - a0)]
        hi = [(xa + a1, ya + a1), (xb - a1, ya + a1), (xb - a1, yb - a1), (xa + a1, yb - a1)]
        za, zb = z + rise * t0, z + rise * t1
        r_lo = [bm.verts.new(PL.p(px, py, za - lip * 0.4)) for px, py in lo]
        r_lip = [bm.verts.new(PL.p(px, py, za + lip)) for px, py in lo]
        r_hi = [bm.verts.new(PL.p(px, py, zb)) for px, py in hi]
        for k in range(4):
            j = (k + 1) % 4
            bm.faces.new((r_lo[k], r_lo[j], r_lip[j], r_lip[k]))
            bm.faces.new((r_lip[k], r_lip[j], r_hi[j], r_hi[k]))
        bm.faces.new(list(reversed(r_lo)))
        bm.faces.new(r_hi)
    zr = lambda s: z + rise * s / m + 0.07
    for side, (sx, sy) in enumerate(((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0))):
        if sx * CAMV[0] + sy * CAMV[1] < -0.2:
            continue
        if sy:
            n_ = int((xb - xa) / seam_step)
            yy = ya if sy < 0 else yb
            for k in range(1, n_):
                xs = xa + (xb - xa) * k / n_
                s1 = min(xs - xa, xb - xs, m) - 0.05
                beam('seam', (xs, yy - sy * 0.05, zr(0.05)), (xs, yy - sy * s1, zr(s1)), 0.11)
        else:
            n_ = int((yb - ya) / seam_step)
            xx = xa if sx < 0 else xb
            for k in range(1, n_):
                ys = ya + (yb - ya) * k / n_
                s1 = min(ys - ya, yb - ys, m) - 0.05
                beam('seam', (xx - sx * 0.05, ys, zr(0.05)), (xx - sx * s1, ys, zr(s1)), 0.11)


def finial(x, y, z, vane=True):
    """A tower's iron spike with gilt balls and a little flag of a vane turned to the camera."""
    K.box('iron', x - 0.07, y - 0.07, x + 0.07, y + 0.07, z - 0.3, z + 2.6)
    K.blob('gold', x, y, z + 0.35, 0.36)
    K.blob('gold', x, y, z + 2.7, 0.15)
    if vane:
        K.relief('gold', x, y, CAMV[0], CAMV[1], -0.03, 0.03, [(0.06, z + 1.3), (1.05, z + 1.4), (0.8, z + 1.65), (1.05, z + 1.9), (0.06, z + 2.0)])


def bell(f, u, d, ztop, r):
    """A bell hanging in an opening, on its iron hanger from a beam across."""
    x, y = f.xy(u, d)
    h = 1.34 * r
    rev(nm('lvBell'), BELL, [(a * r, b * r) for a, b in ((0.0, 0.0), (1.0, 0.0), (1.0, 0.1), (0.86, 0.3), (0.66, 0.7), (0.6, 1.0), (0.55, 1.18), (0.35, 1.3), (0.0, 1.34))],
        x, y, ztop - h - 0.25, segs=20, smooth=True)
    K.box('iron', x - 0.1, y - 0.1, x + 0.1, y + 0.1, ztop - 0.35, ztop + 0.3)
    f.prism('wood', quad(u - r * 1.6, ztop + 0.2, u + r * 1.6, ztop + 0.6), d - 0.2, d + 0.2)


# ------------------------------------------------------------------ the fortress walls
WALL = [(-57.0, -43.0), (36.0, -50.0), (64.0, -8.0), (48.0, 40.0), (-8.0, 60.0), (-60.0, 30.0)]
WT, ZW, ZP, ZM = 4.0, 9.6, 11.2, 12.85          # the wall's thickness, the walk's floor, the breastwork's top, the merlons' top
GX, GY = 10.0, -48.0                             # the gate church over the Holy Gates
GW, GD = 14.0, 10.0


def seg_point(i, t):
    (ax, ay), (bx, by) = WALL[i], WALL[(i + 1) % len(WALL)]
    return ax + (bx - ax) * t, ay + (by - ay) * t


def seg_angle(i):
    (ax, ay), (bx, by) = WALL[i], WALL[(i + 1) % len(WALL)]
    return math.atan2(by - ay, bx - ax)


TOWERS = [  # (x, y, kind, corner radius, height, sides, rot)
    (*WALL[0], 'round', 6.0, 17.0, 16, 0.0),
    (*WALL[1], 'duck', 5.6, 18.5, 8, math.pi / 8),
    (*WALL[2], 'lantern', 5.4, 17.5, 8, math.pi / 8),
    (*WALL[3], 'round', 5.8, 16.5, 16, 0.0),
    (*WALL[4], 'oct', 5.6, 17.0, 8, math.pi / 8),
    (*WALL[5], 'lantern', 6.0, 17.5, 16, 0.0),
    (*seg_point(0, 0.33), 'square', 4.6 * math.sqrt(2.0), 16.5, 4, seg_angle(0) + math.pi / 4),
    (*seg_point(5, 0.5), 'square', 4.4 * math.sqrt(2.0), 16.0, 4, seg_angle(5) + math.pi / 4),
]


def scalloped(u0, u1, pitch, cw, z0, z1, rise):
    """The machicolated breastwork's face as (u, z) points: its foot in little round arches between the corbels."""
    n = max(1, round((u1 - u0) / pitch))
    p = (u1 - u0) / n
    pts = [(u0, z0)]
    for j in range(n):
        a, b = u0 + p * j + (cw / 2 if j else 0.0), u0 + p * (j + 1) - (cw / 2 if j < n - 1 else 0.0)
        c, hw = (a + b) / 2, (b - a) / 2
        pts += [(a, z0)] + [(c - hw * math.cos(math.pi * k / 8), z0 + rise * math.sin(math.pi * k / 8)) for k in range(1, 8)] + [(b, z0)]
        if j < n - 1:
            pts.append((b + cw, z0))
    pts += [(u1, z0), (u1, z1), (u0, z1)]
    clean = [pts[0]]
    for q in pts[1:]:
        if math.hypot(q[0] - clean[-1][0], q[1] - clean[-1][1]) > 1e-4:
            clean.append(q)
    return clean, [u0 + p * j for j in range(1, n)]


def wall_piece(ax, ay, bx, by):
    """The wall on its centre line from a to b: the outer plate with its loopholes cut in two tiers, the inner with deep
    arched niches; the battered plinth, a string course, the machicolations' stepped corbels under the breastwork's
    little arches, the breastwork with its loopholes and merlons, the covered walk behind under its coursed iron roof."""
    f = Face(ax + (by - ay) / math.hypot(bx - ax, by - ay) * WT / 2, ay - (bx - ax) / math.hypot(bx - ax, by - ay) * WT / 2,
             bx + (by - ay) / math.hypot(bx - ax, by - ay) * WT / 2, by - (bx - ax) / math.hypot(bx - ax, by - ay) * WT / 2)
    nx, ny = f.nx, f.ny
    g = Face(bx - nx * WT / 2, by - ny * WT / 2, ax - nx * WT / 2, ay - ny * WT / 2)
    L = f.L
    so, si = f.seen(-0.35), g.seen(-0.35)
    if so:
        u, k = 3.2, 0
        while u < L - 2.6:
            slit(f, u, 1.7, 0.55, 0.95, dep=0.75)
            if u + 3.1 < L - 2.4:
                slit(f, u + 3.1, 4.7, 0.45, 1.45, dep=0.75)
            u += 6.2
    f.build('white', quad(0.0, -0.5, L, ZW), WT / 2 + 0.05)
    if si:
        nn = int((L - 1.5) / 5.0)
        for j in range(nn):
            niche(g, 'white', (L - nn * 5.0) / 2 + 5.0 * (j + 0.5), -0.3, 3.2, 4.4, 'round', dep=0.95)
    g.build('white', quad(0.0, -0.5, g.L, ZW), WT / 2 + 0.05)
    f.run('white', [(-0.3, -0.5), (0.85, -0.5), (0.85, 0.3), (0.0, 2.3), (-0.3, 2.3)], 0.0, L)
    g.run('white', [(-0.3, -0.5), (0.4, -0.5), (0.4, 0.5), (-0.3, 0.5)], 0.0, g.L)
    f.run('trim', [(-0.1, 7.25), (0.24, 7.25), (0.24, 7.58), (-0.1, 7.58)], 0.0, L)
    f.run('white', [(0.06, ZW - 0.25), (0.06, ZW + 0.12), (-WT - 0.06, ZW + 0.12), (-WT - 0.06, ZW - 0.25)], 0.0, L)     # the walk's floor
    # the machicolations: corbels under the breastwork's arched foot
    face, corbels = scalloped(0.0, L, 1.75, 0.55, 8.5, ZP, 0.62)
    f.prism('white', face, 0.12, 0.88)
    if so:
        for c in corbels:
            f.run('white', [(-0.1, 7.7), (0.28, 7.7), (0.28, 8.05), (0.58, 8.05), (0.58, 8.3), (0.88, 8.3), (0.88, 8.56), (-0.1, 8.56)], c - 0.27, c + 0.27)
        nb = max(1, int(L / 3.5))
        for j in range(nb):                                                 # the upper loopholes in the breastwork, dark behind
            c = L * (j + 0.5) / nb
            f.prism('shade', quad(c - 0.17, 9.55, c + 0.17, 10.55), 0.85, 0.9)
            f.prism('trim', quad(c - 0.34, 10.55, c + 0.34, 10.72), 0.82, 0.96)
    f.run('trim', [(0.0, ZP - 0.05), (1.02, ZP - 0.05), (1.02, ZP + 0.16), (0.0, ZP + 0.16)], 0.0, L)
    # the merlons on it, the walk's dark depth between them, the inner breastwork and its piers
    nm_ = max(1, round(L / 2.45))
    p = L / nm_
    for j in range(nm_):
        c = p * (j + 0.5)
        f.prism('white', quad(c - 0.72, ZP + 0.1, c + 0.72, ZM), 0.14, 0.86)
    f.run('shade', [(-WT / 2 + 0.12, ZW), (-WT / 2 + 0.12, ZM), (-WT / 2 - 0.12, ZM), (-WT / 2 - 0.12, ZW)], 0.05, L - 0.05)
    g.run('white', [(-0.75, ZW - 0.1), (0.05, ZW - 0.1), (0.05, 10.5), (-0.75, 10.5)], 0.0, g.L)
    for j in range(nm_):
        c = p * (j + 0.5)
        g.prism('white', quad(c - 0.72, 10.4, c + 0.72, ZM), -0.75, 0.05)
    # the roof over the walk: two slopes of iron in courses, standing seams down the one the camera sees
    eo, ei, ridge = 1.5, -WT - 0.9, -WT / 2
    prof = coursed_profile(eo, ei, ZM - 0.12, ridge, ZM + 1.85, 2, lip=0.09)
    f.run('green', prof, -0.15, L + 0.15)
    side = so if so else si
    if so or si:
        sgn = 1.0 if so else -1.0
        e_ = eo if so else ei
        n_ = int(L / 1.45)
        for j in range(1, n_):
            u = L * j / n_
            A = f.F(u, ZM - 0.12 + 0.1, e_ - sgn * 0.05)
            B = f.F(u, ZM + 1.85 - 0.02, ridge + sgn * 0.15)
            beam('seam', A, B, 0.1)
    return side


def tower_cuts(i):
    """Where the towers and the gate church stand on wall i, as intervals of metres along its centre line."""
    (ax, ay), (bx, by) = WALL[i], WALL[(i + 1) % len(WALL)]
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    cuts = []
    for tx, ty, kind, rc, *_ in TOWERS:
        u = (tx - ax) * ux + (ty - ay) * uy
        d = abs((tx - ax) * uy - (ty - ay) * ux)
        if d < 1.0 and -1.0 < u < L + 1.0:
            r_in = rc * (0.7 if kind != 'square' else 0.5)
            cuts.append((u - r_in, u + r_in))
    if i == 0:
        ug0 = ((GX - GW / 2 + 0.5) - ax) * ux + (GY - ay) * uy
        ug1 = ((GX + GW / 2 - 0.5) - ax) * ux + (GY - ay) * uy
        cuts.append((ug0, ug1))
    return L, ux, uy, sorted(cuts)


for i in range(len(WALL)):
    L, ux, uy, cuts = tower_cuts(i)
    ax, ay = WALL[i]
    u = 0.0
    spans = []
    for c0, c1 in cuts:
        if c0 > u + 1.0:
            spans.append((u, c0))
        u = max(u, c1)
    if u < L - 1.0:
        spans.append((u, L))
    for s0, s1 in spans:
        wall_piece(ax + ux * s0, ay + uy * s0, ax + ux * s1, ay + uy * s1)


# ------------------------------------------------------------------ the towers
def tower(x, y, kind, rc, H, n, rot):
    """A tower of n sides (16 for a round one): its battered foot, the body with loopholes and windows cut in, a string
    course, stepped corbels under the corbelled fighting gallery with its openings dark behind, its cornice, and the
    coursed tent with its hip ribs and dormers; a look-out lantern and a second tent, or the Duck Tower's lantern, spire
    and gilt duck."""
    pts = ngon(x, y, rc, n, rot)
    rev(nm('lvFoot'), WHITE, [(0.0, -0.5), (rc + 1.1, -0.5), (rc + 1.1, 0.25), (rc + 0.06, 2.6), (0.0, 2.6)], x, y, 0.0, segs=n, rot=rot)

    def body(f, k):
        L = f.full
        if L > 3.4:
            for j, (zz, w, h) in enumerate(((3.3, 0.55, 1.0), (6.9, 0.45, 1.45), (H - 6.4, 0.5, 1.3))):
                for uu in ((L * 0.3, L * 0.7) if j != 1 else (L * 0.5,)):
                    slit(f, uu, zz, w, h, dep=0.8)
            if L > 6.0:
                window(f, L * 0.5, H - 7.0, 0.85, 1.7, 'round', dep=0.55, fw=0.2, bars=False, sill=True)
        else:
            zz, w, h = ((3.3, 0.55, 1.0), (6.9, 0.45, 1.45), (H - 6.4, 0.5, 1.3))[k % 3]
            slit(f, L * 0.5, zz, w, h, dep=0.8)
            if k % 3 == 1:
                slit(f, L * 0.5, H - 6.4, 0.5, 1.3, dep=0.8)
    faces = shell(pts, -0.5, H - 0.7, 'white', 1.4, body)
    K.band('trim', pts, 9.25, 9.6, 0.24)
    for f in faces:
        if not f.seen(-0.35):
            continue
        m_ = max(2, int(f.full / 1.6))
        for j in range(m_):
            c = f.full * (j + 0.5) / m_
            f.run('white', [(-0.2, H - 2.7), (0.26, H - 2.7), (0.26, H - 2.25), (0.56, H - 2.25), (0.56, H - 1.75), (0.86, H - 1.75), (0.86, H - 0.85),
                            (-0.2, H - 0.85)], c - 0.27, c + 0.27)
    gp = offset_outline(pts, 0.86)
    K.solid('white', gp, H - 0.95, H - 0.55)
    K.solid('shade', ngon(x, y, rc - 0.4, n, rot), H - 0.6, H + 2.25)

    def gallery(f, k):
        L = f.full
        for uu in ((L * 0.3, L * 0.7) if L > 3.6 else (L * 0.5,)):
            opening(f, uu, H - 0.1, 0.62, 1.45, 'rect', dep=0.55, back=None)
            f.prism('trim', quad(uu - 0.48, H + 1.37, uu + 0.48, H + 1.57), -0.05, 0.14)
    shell(gp, H - 0.6, H + 2.2, 'white', 0.5, gallery)
    cap(gp, H + 2.3, out=0.32, h=0.36)
    zt = H + 2.45
    R = rc + 0.86 + 0.95
    dz = [(CAM + 0.42, 0.3, 1.0, 1.3), (CAM - 0.42, 0.3, 1.0, 1.3)] if kind in ('round', 'lantern', 'oct', 'square') else []
    if n == 8 or n == 4:
        dz = [(rot + math.pi / n + 2 * math.pi * j / n, 0.3, 1.1, 1.3) for j in range(n)
              if faces_cam(rot + math.pi / n + 2 * math.pi * j / n, 0.25)] if kind != 'duck' else []
    if kind in ('round', 'oct', 'square'):
        h = rc * (2.5 if n != 4 else 2.2)
        tent(x, y, zt, R, h, n if n != 16 else 0, rot, dormers=dz[:2])
        finial(x, y, zt + h - 0.1)
        return
    if kind == 'lantern':
        th = 0.55
        h = rc * 2.4
        tent(x, y, zt, R, h, n if n != 16 else 0, rot, upto=th, dormers=dz[:2])
        z1 = zt + h * th
        r2 = 2.1
        lp = ngon(x, y, r2, 8, math.pi / 8)
        K.solid('white', offset_outline(lp, 0.15), z1 - 0.4, z1 + 0.05)
        shell(lp, z1, z1 + 2.6, 'white', 0.35, lambda f, k: opening(f, f.full / 2, z1 + 0.45, 0.62, 1.5, 'round', dep=0.35, back=None))
        K.solid('shade', ngon(x, y, r2 * 0.5, 8, math.pi / 8), z1, z1 + 2.6)
        cap(lp, z1 + 2.7, out=0.25, h=0.3)
        tent(x, y, z1 + 2.82, r2 + 0.55, 4.6, 8, math.pi / 8, course=0.8)
        finial(x, y, z1 + 2.82 + 4.5)
        return
    # the Duck Tower: a short tent, the open lantern, the spire and the duck
    th = 0.42
    h = rc * 2.3
    tent(x, y, zt, R, h, n, rot, upto=th)
    z1 = zt + h * th
    r2 = 2.5
    lp = ngon(x, y, r2, 8, math.pi / 8)
    K.solid('white', offset_outline(lp, 0.2), z1 - 0.5, z1 + 0.05)

    def lantern(f, k):
        opening(f, f.full / 2, z1 + 0.5, 0.95, 2.3, 'round', dep=0.35, back=None)
        f.prism('trim', put(band(1.35, 2.5, 0.97, 2.31), f.full / 2, z1 + 0.5), -0.05, 0.14)
    shell(lp, z1, z1 + 3.4, 'white', 0.38, lantern)
    K.solid('shade', ngon(x, y, r2 * 0.5, 8, math.pi / 8), z1, z1 + 3.4)
    for k, (px, py) in enumerate(lp):
        a = math.pi / 8 + 2 * math.pi * k / 8
        if faces_cam(a, -0.3):
            kcol('trim', x + (r2 + 0.12) * math.cos(a), y + (r2 + 0.12) * math.sin(a), z1 + 0.05, 3.25, 0.18, segs=8)
    cap(lp, z1 + 3.55, out=0.3, h=0.34)
    zs = z1 + 3.7
    tent(x, y, zs, r2 + 0.45, 9.5, 8, math.pi / 8, course=0.85, lip=0.1)
    top = zs + 9.4
    K.box('iron', x - 0.08, y - 0.08, x + 0.08, y + 0.08, top - 0.4, top + 1.4)
    K.blob('gold', x, y, top + 0.35, 0.42)
    dx, dy = PERP
    zd = top + 1.55
    K.blob('gold', x, y, zd + 0.3, 0.6, 0.62)                                     # the duck: body, tail, neck, head, beak
    K.blob('gold', x - dx * 0.55, y - dy * 0.55, zd + 0.45, 0.32, 0.8)
    K.blob('gold', x + dx * 0.45, y + dy * 0.45, zd + 0.62, 0.24, 1.3)
    K.blob('gold', x + dx * 0.55, y + dy * 0.55, zd + 0.98, 0.3)
    beam('gold', (x + dx * 0.75, y + dy * 0.75, zd + 0.95), (x + dx * 1.15, y + dy * 1.15, zd + 0.9), 0.14, 0.09)


for t_ in TOWERS:
    tower(*t_)


# ------------------------------------------------------------------ the Assumption Cathedral
AX0, AX1, AY0, AY1 = -13.0, 17.0, -2.0, 22.0
ACX, ACY = (AX0 + AX1) / 2, (AY0 + AY1) / 2
ZC = 17.0
APTS = rect_pts(AX0, AY0, AX1, AY1)
NB = (4, 3, 4, 3)                                     # bays on the south, east, north and west fronts


def zak_outline(f, k):
    """A front's plate up to its zakomara gables, one half round over each bay."""
    nb = NB[k]
    bw = f.full / nb
    pts = [(0.0, -0.5), (f.L, -0.5)]
    for j in reversed(range(nb)):
        c = bw * (j + 0.5)
        for s in range(9):
            a = math.pi * s / 8
            u = c + bw / 2 * math.cos(a)
            if u <= f.L + 1e-6:
                pts.append((u, ZC + bw / 2 * math.sin(a)))
            elif s == 0 or (pts and pts[-1][0] < f.L - 1e-6):
                pts.append((f.L, ZC))
    pts.append((0.0, ZC))
    clean = [pts[0]]
    for q in pts[1:]:
        if math.hypot(q[0] - clean[-1][0], q[1] - clean[-1][1]) > 1e-4:
            clean.append(q)
    return clean


def cathedral_front(f, k):
    nb = NB[k]
    bw = f.full / nb
    for j in range(nb):
        c = bw * (j + 0.5)
        door = (k == 0 and j == 1) or (k == 3 and j == 1)
        if door:
            doorway(f, c, 0.3, 2.2, 4.0, 'round', dep=0.7, orders=3, hood='keel')
        else:
            window(f, c, 4.0, 1.15, 3.5, 'round', dep=0.55, fw=0.3, fd=0.22, outer=0.22, bars=False)
        window(f, c, 11.8, 1.15, 3.5, 'round', dep=0.55, fw=0.3, fd=0.22, outer=0.22, bars=False)
        ni = 5
        pitch = (bw - 1.5) / ni
        for i in range(ni):
            uu = c - (bw - 1.5) / 2 + pitch * (i + 0.5)
            niche(f, 'white', uu, 8.85, pitch - 0.34, 1.35, 'round', dep=0.3)
            f.prism('trim', put(band(pitch - 0.12, 1.47, pitch - 0.32, 1.36), uu, 8.85), -0.05, 0.14)
        for i in range(ni + 1):
            uu = c - (bw - 1.5) / 2 + pitch * i
            f.prism('trim', quad(uu - 0.1, 8.75, uu + 0.1, 9.85), -0.05, 0.2)
        R = bw / 2
        niche(f, 'white', c, ZC + 0.25, 2 * R - 2.0, R - 0.75, 'round', dep=0.4)
        f.prism('trim', put(band(2 * R + 0.25, R + 0.13, 2 * R - 0.3, R - 0.15), c, ZC), -0.05, 0.3)
        f.prism('trim', put(band(2 * R - 1.7, R - 0.6, 2 * R - 2.02, R - 0.76), c, ZC + 0.25), -0.05, 0.14)
    for j in range(1, nb):
        uu = bw * j
        for z0, z1 in ((1.1, 8.45), (10.25, ZC - 0.1)):
            f.prism('trim', quad(uu - 0.6, z0, uu + 0.6, z1), -0.1, 0.32)
    for zz in (8.6, 10.1):
        f.prism('trim', quad(0.4, zz - 0.17, f.full - 0.4, zz + 0.17), -0.1, 0.28)
    f.prism('trim', quad(0.4, ZC - 0.25, f.full - 0.4, ZC + 0.05), -0.1, 0.22)


faces = shell(APTS, -0.5, ZC, 'white', 1.3, cathedral_front, outline=zak_outline, mitre=True)
K.plinth('trim', APTS, h=1.1, out=0.4)
for (x, y), (sx, sy) in zip(APTS, ((-1, -1), (1, -1), (1, 1), (-1, 1))):
    corner_box('trim', x, y, sx, sy, 0.9, ZC - 0.1, w=1.0, out=0.36)
for k, f in enumerate(faces):                       # the zakomaras' iron barrels
    nb = NB[k]
    bw = f.full / nb
    for j in range(nb):
        c = bw * (j + 0.5)
        R = bw / 2
        f.prism('green', put(band(2 * R + 0.9, R + 0.45, 2 * R + 0.3, R + 0.15), c, ZC), -4.0, 0.4)
hip_courses('green', AX0 + 3.6, AY0 + 3.6, AX1 - 3.6, AY1 - 3.6, ZC + 2.4, 3.6, over=0.4, courses=4, lip=0.1)
for j, yy in enumerate((0.4, 5.2, 10.0, 14.8, 19.6)):                      # the apses at the east end
    rev(nm('lvApse'), WHITE, [(0.0, -0.5), (2.35, -0.5), (2.35, 12.4), (0.0, 12.4)], AX1, yy, 0.0, segs=24)
    rev(nm('lvApseCornice'), TRIM, [(2.2, 11.9), (2.65, 11.9), (2.65, 12.4), (2.2, 12.4)], AX1, yy, 0.0, segs=24, ring=True)
    tent(AX1, yy, 12.4, 2.75, 2.0, 0, course=0.9, lip=0.1, seams=12)


def drum(x, y, r, n, z0, z1, win, every=1, role='white', t=0.8):
    """A dome's drum of n faces about (x, y), r to its faces: windows cut into it between colonnettes, a frieze of
    little arches under its cornice, a base moulding."""
    rc = r / math.cos(math.pi / n)
    pts = ngon(x, y, rc, n, 0.0)
    ww, wh, wz = win

    def dress(f, k):
        if k % every == 0:
            window(f, f.full / 2, wz, ww, wh, 'round', dep=0.4, fw=0.17, fd=0.14, bars=False, sill=True)
        f.prism('trim', put(band(f.full - 0.12, 0.85, f.full - 0.42, 0.7), f.full / 2, z1 - 1.75), -0.05, 0.14)
        f.prism('trim', quad(-0.13, z0 + 0.6, 0.13, z1 - 1.8), -0.08, 0.2)
    faces_ = shell(pts, z0, z1, role, t, dress, lim=-0.45)
    K.band('trim', pts, z0 + 0.1, z0 + 0.6, 0.3)
    cap(pts, z1 + 0.1, out=0.55, h=0.45)
    return faces_


for (dx, dy, R, gold) in ((ACX, ACY, 4.3, True), (ACX - 9.0, ACY - 6.4, 2.6, False), (ACX + 9.0, ACY - 6.4, 2.6, False),
                          (ACX - 9.0, ACY + 6.4, 2.6, False), (ACX + 9.0, ACY + 6.4, 2.6, False)):
    if gold:
        drum(dx, dy, 4.3, 16, ZC + 2.0, ZC + 11.4, (0.85, 3.2, ZC + 4.1), every=2)
        onion(dx, dy, ZC + 11.75, 4.3, GOLD, 'gold', ribs=16, cross_h=4.2)
    else:
        drum(dx, dy, 2.6, 12, ZC + 2.0, ZC + 9.2, (0.68, 2.5, ZC + 3.9), every=2, t=0.6)
        onion(dx, dy, ZC + 9.55, 2.6, BLUE, 'blue', ribs=12, stars=True, cross_h=2.9)


# ------------------------------------------------------------------ the bell tower, tier on tier to its gilded crown
BX, BY = -34.0, -2.0
TIERS = [(7.4, -0.5, 16.0), (6.2, 16.0, 26.6), (5.3, 26.6, 35.8), (4.5, 35.8, 43.8), (3.7, 43.8, 50.6)]
for ti, (hw, z0, z1) in enumerate(TIERS):
    pts = rect_pts(BX - hw, BY - hw, BX + hw, BY + hw)
    E = 2.0 if ti == 0 else 1.5
    zf = z0 + (0.0 if ti == 0 else 0.25)
    t = 1.4 if ti == 0 else 1.2
    wo = 2 * hw * 0.42

    def dress(f, k, ti=ti, hw=hw, z0=z0, z1=z1, E=E, wo=wo, zf=zf, t=t):
        L = f.full
        c = L / 2
        if ti == 0:
            if k == 0:
                doorway(f, c, 0.2, 2.4, 4.2, 'round', dep=0.7, orders=2)
                f.prism('trim', quad(c - 1.9, 4.9, c + 1.9, 5.25), -0.08, 0.5)
            else:
                window(f, c, 2.0, 1.5, 2.6, 'rect', dep=0.55, fw=0.26, hood='cornice')
            for uu in (c - 3.6, c + 3.6):
                window(f, uu, 2.0, 1.3, 2.6, 'rect', dep=0.55, fw=0.26, hood='cornice')
            window(f, c, 7.6, 2.1, 5.0, 'round', dep=0.6, fw=0.32, outer=0.2, hood='keel', bars=True)
            for uu in (c - 3.6, c + 3.6):
                window(f, uu, 8.2, 1.4, 3.6, 'round', dep=0.55, fw=0.26, hood='pediment')
        else:
            ho = (z1 - E) - (zf + 1.3) - 1.0
            zo = zf + 1.3
            opening(f, c, zo, wo, ho, 'round', dep=t + 1.8)
            f.prism('trim', put(band(wo + 0.9, ho + 0.45, wo + 0.02, ho + 0.01), c, zo), -0.06, 0.32)
            f.prism('trim', quad(c - wo / 2 - 0.5, zo + ho - wo / 2 - 0.35, c + wo / 2 + 0.5, zo + ho - wo / 2), -0.08, 0.42)
            f.prism('trim', [(c - 0.38, zo + ho - 0.25), (c + 0.38, zo + ho - 0.25), (c + 0.5, zo + ho + 0.55), (c - 0.5, zo + ho + 0.55)], -0.08, 0.5)
            f.prism('trim', quad(c - wo / 2 - 0.35, zo - 0.3, c + wo / 2 + 0.35, zo + 0.02), -0.12, 0.45)
            K.parapet([f.xy(c - wo / 2 + 0.1, -0.35), f.xy(c + wo / 2 - 0.1, -0.35)], zo, closed=False, h=0.95, spacing=0.42, role='trim')
            if f.seen(0.0):
                bell(f, c, -t - 0.95, zo + ho - wo / 2 - 0.3, min(1.25, wo * 0.24))
        for s in (-1, 1):                                                   # paired columns on their pedestals at the corners
            for uu in ((0.85, 2.0) if s < 0 else (L - 0.85, L - 2.0)):
                px, py = f.xy(uu, 0.28)
                kcol('trim', px, py, zf + 1.05, (z1 - E) - (zf + 1.05), 0.36 if ti == 0 else 0.32)
            ua, ub = (0.25, 2.6) if s < 0 else (L - 2.6, L - 0.25)
            f.prism('trim', quad(ua, zf, ub, zf + 1.05), -0.1, 0.72)
            f.prism('trim', quad(ua, zf + 1.0, ub, zf + 1.12), -0.1, 0.8)
    shell(pts, zf - 0.3, z1 - E + 0.05, 'turq', t, dress)
    K.band('trim', pts, z1 - E, z1 - E + 0.45, 0.5)                     # the architrave, the frieze, the cornice
    K.band('turq', pts, z1 - E + 0.44, z1 - 0.55, 0.32)
    K.cornice('trim', pts, z1 - 0.05, out=1.05, h=0.6)
    K.solid('trim', offset_outline(pts, 0.4), z1 - 0.3, z1 + 0.05)
    if ti > 0:
        K.solid('shade', rect_pts(BX - hw + t + 1.9, BY - hw + t + 1.9, BX + hw - t - 1.9, BY + hw - t - 1.9), zf, z1 - E)
        K.solid('shade', rect_pts(BX - hw + t - 0.05, BY - hw + t - 0.05, BX + hw - t + 0.05, BY + hw - t + 0.05), zf - 0.05, zf + 1.28)
    if ti == 0:
        K.plinth('trim', pts, h=1.0, out=0.45)
    if ti < len(TIERS) - 1:                                             # the terrace's balustrade and urns round the next tier
        hb = hw + 0.35
        bp = rect_pts(BX - hb, BY - hb, BX + hb, BY + hb)
        K.parapet(bp, z1 + 0.05, closed=True, h=1.0, spacing=0.5, role='trim')
        for px, py in bp:
            K.box('trim', px - 0.3, py - 0.3, px + 0.3, py + 0.3, z1, z1 + 1.15)
            rev(nm('lvUrn'), TRIM, [(0.0, 0.0), (0.3, 0.0), (0.3, 0.15), (0.16, 0.26), (0.36, 0.55), (0.38, 0.8), (0.22, 1.0), (0.1, 1.05), (0.17, 1.2), (0.0, 1.32)],
                px, py, z1 + 1.15, segs=12, smooth=True)
ZT = TIERS[-1][2]


def bdrum(f, k):
    if k % 2 == 0:
        oculus(f, f.full / 2, ZT + 2.1, 0.55, dep=0.3, fw=0.18)


bp = ngon(BX, BY, 2.85 / math.cos(math.pi / 16), 16, 0.0)
shell(bp, ZT - 0.2, ZT + 3.6, 'turq', 0.6, bdrum)
for k, (px, py) in enumerate(bp):
    a = 2 * math.pi * k / 16
    if faces_cam(a, -0.3) and k % 2 == 1:
        K.relief('trim', px, py, math.cos(a), math.sin(a), -0.1, 0.18, quad(-0.16, ZT + 0.2, 0.16, ZT + 3.4))
cap(bp, ZT + 3.75, out=0.4, h=0.4)
CUP = [(2.85, 0.0), (3.15, 0.55), (3.05, 1.5), (2.5, 2.5), (1.6, 3.2), (1.3, 3.7), (1.6, 4.3), (2.2, 4.8), (2.1, 5.3), (1.3, 5.75), (0.72, 6.25), (0.0, 6.45)]
cp = dense(CUP, 3)
zc_ = ZT + 3.9
rev(nm('lvCupola'), GOLD, cp, BX, BY, zc_, segs=40, smooth=True)
for k in range(16):
    a = 2 * math.pi * k / 16
    if faces_cam(a, -0.4):
        ca, sa = math.cos(a), math.sin(a)
        pts_ = [(BX + (r + 0.03) * ca, BY + (r + 0.03) * sa, zc_ + zz) for r, zz in cp[1:-3]]
        for A, B in zip(pts_[::2], pts_[2::2]):
            beam('gold', A, B, 0.15)
zcr = zc_ + 6.3                                                           # the crown
rev(nm('lvCrownBand'), GOLD, [(0.0, 0.0), (1.05, 0.0), (1.05, 0.55), (0.0, 0.55)], BX, BY, zcr, segs=24)
for j in range(8):
    a = 2 * math.pi * j / 8
    beam('gold', (BX + 0.95 * math.cos(a), BY + 0.95 * math.sin(a), zcr + 0.5), (BX + 0.55 * math.cos(a), BY + 0.55 * math.sin(a), zcr + 2.0), 0.2)
    K.blob('gold', BX + 0.55 * math.cos(a), BY + 0.55 * math.sin(a), zcr + 2.05, 0.16)
K.blob('gold', BX, BY, zcr + 2.2, 0.55)
cross(BX, BY, zcr + 2.5, 3.2)


# ------------------------------------------------------------------ the Trinity Cathedral and St Nikon's chapel
TX0, TX1, TY0, TY1 = 13.75, 26.25, -23.75, -12.25
TCX, TCY = (TX0 + TX1) / 2, (TY0 + TY1) / 2
ZTC = 10.2
TPTS = rect_pts(TX0, TY0, TX1, TY1)


def keel_outline(f, k, nb, zc, z0=-0.5, ratio=1.15):
    """A front's plate up to its keel-arched zakomaras."""
    bw = f.full / nb
    pts = [(0.0, z0), (f.L, z0)]
    for j in reversed(range(nb)):
        c = bw * (j + 0.5)
        for u, z in reversed(keel(bw, bw / 2 * ratio, 6)[1:]):
            uu = c + u
            pts.append((min(uu, f.L), zc + (z if uu <= f.L + 1e-6 else 0.0)))
    pts.append((0.0, zc))
    clean = [pts[0]]
    for q in pts[1:]:
        if math.hypot(q[0] - clean[-1][0], q[1] - clean[-1][1]) > 1e-4:
            clean.append(q)
    return clean


def trinity_front(f, k):
    bw = f.full / 3
    for j in range(3):
        c = bw * (j + 0.5)
        if j == 1 and k in (0, 3):
            doorway(f, c, 0.3, 1.7, 3.2, 'round', dep=0.6, orders=3, hood='keel')
        window(f, c, 6.6, 0.62, 2.2, 'round', dep=0.45, fw=0.2, fd=0.16, outer=0.14, bars=False)
        R = bw / 2
        niche(f, 'white', c, ZTC + 0.3, 2 * R - 1.6, R * 1.15 - 0.95, 'pointed', dep=0.35)
        f.prism('trim', put(keel_band(2 * R + 0.08, R * 1.15 + 0.06, 2 * R - 0.4, R * 1.15 - 0.26), c, ZTC), -0.05, 0.24)
    for j in range(1, 3):
        f.prism('trim', quad(bw * j - 0.45, 1.0, bw * j + 0.45, ZTC - 0.1), -0.1, 0.3)
    f.prism('trim', quad(0.3, 5.3, f.full - 0.3, 5.62), -0.1, 0.3)       # the carved belt: a course, a row of little studs, a course
    f.prism('trim', quad(0.3, 6.12, f.full - 0.3, 6.38), -0.1, 0.26)
    n_ = int((f.full - 0.8) / 0.42)
    for i in range(n_):
        f.facet('trim', 0.4 + (f.full - 0.8) * (i + 0.5) / n_, 5.87, 0.3, top=0.3, hgt=0.2)


faces = shell(TPTS, -0.5, ZTC, 'white', 1.0, trinity_front, outline=lambda f, k: keel_outline(f, k, 3, ZTC), mitre=True)
K.plinth('trim', TPTS, h=0.9, out=0.32)
for (x, y), (sx, sy) in zip(TPTS, ((-1, -1), (1, -1), (1, 1), (-1, 1))):
    corner_box('trim', x, y, sx, sy, 0.8, ZTC - 0.1, w=0.85, out=0.32)
for k, f in enumerate(faces):
    bw = f.full / 3
    for j in range(3):
        c = bw * (j + 0.5)
        R = bw / 2
        f.prism('green', put(keel_band(2 * R + 0.7, R * 1.15 + 0.42, 2 * R - 0.04, R * 1.15 - 0.06), c, ZTC), -2.6 - 0.05 * (j % 2), 0.32 + 0.04 * (j % 2))
K.solid('green', offset_outline(TPTS, -0.9), ZTC - 1.0, ZTC + 0.35)                # the roof under the barrels
hip_courses('green', TX0 + 2.4, TY0 + 2.4, TX1 - 2.4, TY1 - 2.4, ZTC + 1.6, 2.4, over=0.3, courses=3, lip=0.08)
PP = rect_pts(TCX - 3.4, TCY - 3.4, TCX + 3.4, TCY + 3.4)                # the drum's pedestal with its kokoshniks


def pedestal(f, k):
    for uu in (f.full * 0.25, f.full * 0.75):
        kokoshnik(f, uu, ZTC + 2.2, 3.0, 2.3, win=True)


shell(PP, ZTC + 1.0, ZTC + 2.4, 'white', 0.8, pedestal, lim=-0.6)
for f in [Face(*a, *b) for a, b in zip(PP, PP[1:] + PP[:1])]:
    if not f.seen(-0.6):
        for uu in (f.full * 0.25, f.full * 0.75):
            f.prism('white', put(keel(3.0, 2.3), uu, ZTC + 2.2), -0.6, 0.2)
K.solid('green', PP, ZTC + 2.3, ZTC + 3.9)
drum(TCX, TCY, 2.35, 12, ZTC + 3.0, ZTC + 8.0, (0.55, 2.1, ZTC + 4.3), every=2, t=0.6)
onion(TCX, TCY, ZTC + 8.35, 2.5, GOLD, 'gold', ribs=12, prof=HELMET, cross_h=2.6)
for yy in (TY0 + 2.6, TCY, TY1 - 2.6):                                   # the apses at the east end
    rev(nm('lvTApse'), WHITE, [(0.0, -0.5), (1.9, -0.5), (1.9, 7.6), (0.0, 7.6)], TX1, yy, 0.0, segs=20)
    tent(TX1, yy, 7.6, 2.2, 1.5, 0, course=0.8, lip=0.1, seams=10)
NX0, NX1, NY0, NY1 = 20.8, 26.0, -28.4, -23.6                          # St Nikon's chapel on its south side
NPTS = rect_pts(NX0, NY0, NX1, NY1)


def nikon(f, k):
    window(f, f.full / 2, 3.2, 0.6, 2.0, 'round', dep=0.4, fw=0.18, fd=0.15, outer=0.12, bars=False)
    R = f.full / 2
    niche(f, 'white', f.full / 2, 7.2, 2 * R - 1.4, R * 1.1 - 0.85, 'pointed', dep=0.3)
    f.prism('trim', put(keel_band(2 * R + 0.06, R * 1.1 + 0.06, 2 * R - 0.4, R * 1.1 - 0.24), f.full / 2, 6.9), -0.05, 0.22)


faces = shell(NPTS, -0.5, 6.9, 'white', 0.8, nikon, outline=lambda f, k: keel_outline(f, k, 1, 6.9, ratio=1.1), mitre=True)
K.plinth('trim', NPTS, h=0.8, out=0.28)
for f in faces:
    f.prism('green', put(keel_band(f.full + 0.55, f.full / 2 * 1.1 + 0.38, f.full - 0.04, f.full / 2 * 1.1 - 0.06), f.full / 2, 6.9), -2.0, 0.3)
NCX, NCY = (NX0 + NX1) / 2, (NY0 + NY1) / 2
K.solid('green', offset_outline(NPTS, -0.7), 6.2, 7.25)
drum(NCX, NCY, 1.15, 8, 8.4, 11.0, (0.4, 1.3, 9.2), every=2, t=0.4)
onion(NCX, NCY, 11.25, 1.3, GOLD, 'gold', ribs=8, prof=HELMET, cross_h=1.6)


# ------------------------------------------------------------------ the Chapel over the Well, and the obelisk
WX, WY = -21.0, -15.0
W1 = ngon(WX, WY, 3.8 / math.cos(math.pi / 8), 8, math.pi / 8)


def well_lower(f, k):
    c = f.full / 2
    n = (f.nx, f.ny)
    if n[0] * CAMV[0] + n[1] * CAMV[1] > 0.9:
        doorway(f, c, 0.3, 1.3, 2.7, 'round', dep=0.45, orders=2)
        window(f, c, 4.6, 0.8, 1.4, 'round', dep=0.4, fw=0.18, hood='broken', bars=False)
    else:
        window(f, c, 2.0, 1.2, 3.0, 'round', dep=0.45, fw=0.24, outer=0.12, hood='broken')


shell(W1, -0.5, 7.4, 'red', 0.7, well_lower, lim=-0.45)
K.plinth('trim', W1, h=0.6, out=0.25)
for k, (px, py) in enumerate(W1):
    a = math.pi / 8 + 2 * math.pi * k / 8
    if faces_cam(a, -0.5):
        kcol('trim', WX + (3.8 / math.cos(math.pi / 8) + 0.1) * math.cos(a), WY + (3.8 / math.cos(math.pi / 8) + 0.1) * math.sin(a), 0.6, 6.6, 0.27)
K.band('trim', W1, 6.9, 7.3, 0.35)
cap(W1, 7.6, out=0.75, h=0.45)
W2 = ngon(WX, WY, 2.5 / math.cos(math.pi / 8), 8, math.pi / 8)


def well_upper(f, k):
    oculus(f, f.full / 2, 9.6, 0.42, dep=0.3, fw=0.16)
    f.prism('trim', quad(-0.12, 8.0, 0.12, 10.9), -0.08, 0.18)


tent(WX, WY, 7.8, 4.2 / math.cos(math.pi / 8), 1.2, 8, math.pi / 8, course=0.7, lip=0.1, upto=0.62)
shell(W2, 7.7, 10.9, 'red', 0.5, well_upper, lim=-0.45)
cap(W2, 11.05, out=0.45, h=0.35)
tent(WX, WY, 11.2, 3.0 / math.cos(math.pi / 8), 1.7, 8, math.pi / 8, course=0.7, lip=0.1, upto=0.7)
drum(WX, WY, 0.95, 8, 12.1, 14.0, (0.3, 0.95, 12.6), every=2, role='red', t=0.35)
onion(WX, WY, 14.3, 1.05, GOLD, 'gold', ribs=8, cross_h=1.6)
OX, OY = 0.0, -16.0
OPTS = rect_pts(OX - 1.4, OY - 1.4, OX + 1.4, OY + 1.4)


def obelisk_base(f, k):
    niche(f, 'shade', f.full / 2, 0.8, 1.6, 1.6, 'rect', dep=0.12)


shell(OPTS, -0.5, 3.2, 'white', 0.5, obelisk_base)
K.plinth('trim', OPTS, h=0.6, out=0.25)
cap(OPTS, 3.4, out=0.25, h=0.35)
lathe(nm('lvObelisk'), TRIM, [(0.95 * S * math.sqrt(2.0), 0.0), (0.5 * S * math.sqrt(2.0), 10.0 * S), (0.0, 10.9 * S)], PL.p(OX, OY, 3.55), segs=4,
      matrix=None)
K.blob('gold', OX, OY, 14.7, 0.3)


# ------------------------------------------------------------------ the Refectory on its podium, and the Church of St Sergius
RX0, RX1, RY0, RY1 = 33.0, 44.0, 0.0, 30.0
SY0 = -11.5
ZR = 4.2                                               # the gallery's floor
PX0, PX1, PY0, PY1 = 30.0, 47.0, -14.5, 33.0
STAIR = (12.0, 19.0)                                   # the stair up the podium's west side (y from, to)


def podium(f, k):
    L = f.full
    n_ = int((L - 1.0) / 3.5)
    for j in range(n_):
        u = (L - n_ * 3.5) / 2 + 3.5 * (j + 0.5)
        if k == 3:
            y_here = PY1 - u
            if STAIR[0] - 2.0 < y_here < STAIR[1] + 2.0:
                continue
        opening(f, u, 0.45, 2.1, 2.6, 'round', dep=1.4)
        f.prism('trim', put(band(2.55, 2.85, 2.12, 2.61), u, 0.45), -0.05, 0.16)
        f.prism('trim', quad(u - 1.45, 1.8, u - 1.05, 2.05), -0.06, 0.2)
        f.prism('trim', quad(u + 1.05, 1.8, u + 1.45, 2.05), -0.06, 0.2)


PPTS = rect_pts(PX0, PY0, PX1, PY1)
shell(PPTS, -0.5, ZR - 0.1, 'joint', 0.8, podium)
K.solid('shade', rect_pts(PX0 + 2.0, PY0 + 2.0, PX1 - 2.0, PY1 - 2.0), -0.5, ZR - 0.25)
K.plinth('trim', PPTS, h=0.5, out=0.25)
K.band('trim', PPTS, ZR - 0.6, ZR - 0.15, 0.25)
K.solid('flags', offset_outline(PPTS, 0.12), ZR - 0.2, ZR)
bal = rect_pts(PX0 + 0.3, PY0 + 0.3, PX1 - 0.3, PY1 - 0.3)
K.parapet([bal[3], (bal[3][0], STAIR[1] + 0.2)], ZR, closed=False, h=1.0, spacing=0.5, role='trim')
K.parapet([(bal[0][0], STAIR[0] + 2.6), bal[0], bal[1], bal[2], bal[3]], ZR, closed=False, h=1.0, spacing=0.5, role='trim')
for i in range(15):                                                      # the stair: its steps, its balustraded side wall
    y0 = STAIR[0] + (STAIR[1] - STAIR[0]) * i / 15
    K.box('flags', PX0 - 2.8, y0, PX0 + 0.1, STAIR[1] + 0.3, -0.5, ZR * (i + 1) / 15)
K.prism_y('trim', STAIR[0] - 0.4, STAIR[1] + 0.3, [(PX0 - 3.2, -0.5), (PX0 - 2.75, -0.5), (PX0 - 2.75, 1.0), (PX0 - 3.2, 1.0)])
bmw = K.bm('trim')
side_ = [(STAIR[0] - 0.4, 0.0), (STAIR[0] - 0.4, 1.1), (STAIR[1] + 0.3, ZR + 1.1), (STAIR[1] + 0.3, ZR)]
add_prism(bmw, [bmw.verts.new(PL.p(PX0 - 3.2, y, z)) for y, z in side_], [bmw.verts.new(PL.p(PX0 - 2.75, y, z)) for y, z in side_])


def rusticate(f, u0, u1, z0, z1, keep_out, pitch=1.15):
    """The wall between u0 and u1, z0 and z1 faceted all over in raised diamond rustication, four colours in diagonals,
    each facet whole; none where keep_out (u, z, half width, half height) boxes stand."""
    nu, nz = int((u1 - u0) / pitch), int((z1 - z0) / pitch)
    pu, pz = (u1 - u0) / nu, (z1 - z0) / nz
    for i in range(nu):
        for j in range(nz):
            u, z = u0 + pu * (i + 0.5), z0 + pz * (j + 0.5)
            s_ = min(pu, pz) - 0.04
            if any(abs(u - cu) < hu + s_ * 0.5 and abs(z - cz) < hz + s_ * 0.5 for cu, cz, hu, hz in keep_out):
                continue
            f.facet(CHQ[(i + 2 * j) % 4], u, z, s_, top=0.5, hgt=0.15)


def refectory_wall(f, k, zt, wins, cols, upper=()):
    L = f.full
    keep = []
    for u, z, w, h in wins:
        window(f, u, z, w, h, 'round', dep=0.6, fw=0.36, fd=0.42, outer=0.18, hood='shell', bars=True)
        keep.append((u, z + h / 2, w / 2 + 0.03, h / 2 + 0.03))
    for u, z, w, h in upper:
        window(f, u, z, w, h, 'round', dep=0.5, fw=0.26, fd=0.24, hood='pediment', bars=False)
        keep.append((u, z + h / 2, w / 2 + 0.03, h / 2 + 0.03))
    for u in cols:
        px, py = f.xy(u, 0.24)
        kcol('trim', px, py, ZR + 0.4, zt - 1.6 - ZR - 0.4, 0.3)
        f.prism('trim', quad(u - 0.5, ZR - 0.05, u + 0.5, ZR + 0.45), -0.1, 0.6)
    rusticate(f, 0.3, L - 0.3, ZR + 0.55, zt - 1.7, keep)


def hall(f, k):
    if k != 3:
        return
    wins = [(3.75 + 7.5 * j, 7.0, 1.9, 4.6) for j in range(4)]
    cols = [7.5 * j for j in range(1, 4)]
    refectory_wall(f, k, 15.6, wins, cols)


def church_s(f, k):
    if k == 2:
        return
    L = f.full
    wins = [(L * 0.5, 7.0, 2.0, 4.6)]
    upper = [(L * 0.5, 14.3, 1.2, 1.5)]
    refectory_wall(f, k, 18.2, wins, [L * 0.17, L * 0.83], upper)


HPTS = rect_pts(RX0, RY0, RX1, RY1)
shell(HPTS, ZR - 0.3, 15.6, 'joint', 1.0, hall)
SPTS = rect_pts(RX0, SY0, RX1, RY0)
shell(SPTS, ZR - 0.3, 18.2, 'joint', 1.0, church_s)
for pts_, zt in ((HPTS, 15.6), (SPTS, 18.2)):
    for (x, y), (sx, sy) in zip(pts_, ((-1, -1), (1, -1), (1, 1), (-1, 1))):
        if pts_ is HPTS and y == RY0:
            continue
        corner_box('trim', x, y, sx, sy, ZR - 0.1, zt - 1.4, w=0.7, out=0.3)
    K.band('trim', pts_, zt - 1.6, zt - 1.15, 0.3)
    K.band('joint', pts_, zt - 1.16, zt - 0.62, 0.12)
    K.cornice('trim', pts_, zt, out=0.95, h=0.66)
    K.band('trim', pts_, ZR - 0.3, ZR + 0.45, 0.22)
hip_courses('green', RX0, RY0 + 0.2, RX1, RY1, 15.55, 4.6, over=0.85, courses=5, lip=0.1)
hip_courses('green', RX0, SY0, RX1, RY0, 18.15, 2.6, over=0.85, courses=3, lip=0.1)
SCX, SCY = (RX0 + RX1) / 2, (SY0 + RY0) / 2
drum(SCX, SCY, 2.45, 12, 19.6, 24.6, (0.62, 2.3, 20.9), every=2, t=0.6)
onion(SCX, SCY, 24.95, 2.6, GOLD, 'gold', ribs=12, cross_h=2.8)


# ------------------------------------------------------------------ the Gate Church of St John over the Holy Gates
GX0, GX1, GY0, GY1 = GX - GW / 2, GX + GW / 2, GY - GD / 2, GY + GD / 2
GPTS = rect_pts(GX0, GY0, GX1, GY1)
ZG1, ZG2 = 7.0, 13.8                                   # the gate storey's top, the church storey's cornice


def gate_front(f, k):
    L = f.full
    c = L / 2
    if k == 0:                                                         # the gateway in its rusticated surround, the icon over it
        opening(f, c, -0.3, 4.2, 6.0, 'round', dep=3.5)
        for j in range(11):
            a0, a1 = math.pi * j / 11, math.pi * (j + 1) / 11
            r0, r1 = 2.12, 2.95 if j % 2 == 0 else 2.7
            pts = [(c + r0 * math.cos(a0), 3.7 + r0 * math.sin(a0)), (c + r1 * math.cos(a0), 3.7 + r1 * math.sin(a0)),
                   (c + r1 * math.cos(a1), 3.7 + r1 * math.sin(a1)), (c + r0 * math.cos(a1), 3.7 + r0 * math.sin(a1))]
            f.prism('trim', [(u + (c - u) * 0.02, z) for u, z in pts], -0.06, 0.32)
        for s in (-1, 1):
            for j in range(5):
                f.prism('trim', quad(c + s * 2.12, -0.3 + 0.8 * j + 0.06, c + s * (2.9 if j % 2 == 0 else 2.65), -0.3 + 0.8 * (j + 1) - 0.06), -0.06, 0.32)
        niche(f, 'icon', c, 6.85 - 0.25, 1.2, 1.0 - 0.6, 'rect', dep=0.15)
    else:
        window(f, c, 2.4, 1.1, 2.0, 'round', dep=0.45, fw=0.22, hood='cornice', bars=False)
    us = (c - 3.6, c, c + 3.6) if L > 12 else (c - 2.4, c + 2.4)
    for u in us:
        window(f, u, ZG1 + 2.0, 1.25, 2.6, 'round', dep=0.45, fw=0.24, fd=0.2, hood='broken', bars=True)
        f.prism('trim', quad(u - 1.12, ZG1 + 1.95, u - 0.86, ZG1 + 4.9), -0.06, 0.3)
        f.prism('trim', quad(u + 0.86, ZG1 + 1.95, u + 1.12, ZG1 + 4.9), -0.06, 0.3)
    cols = [c - 5.4, c - 1.8, c + 1.8, c + 5.4] if L > 12 else [c - 3.9, c - 0.9, c + 0.9, c + 3.9]
    for u in cols:
        px, py = f.xy(u, 0.22)
        kcol('trim', px, py, ZG1 + 0.4, ZG2 - 0.6 - ZG1 - 0.4, 0.28)
    for uu in (0.8, L * 0.5 - 2.6, L * 0.5 + 2.6, L - 0.8) if k == 0 else ():
        for j in range(4):
            f.prism('trim', quad(uu - 0.42, 0.2 + 1.65 * j, uu + 0.42, 0.2 + 1.65 * j + 1.3), -0.06, 0.24)
    f.prism('trim', quad(0.2, ZG1 - 0.15, L - 0.2, ZG1 + 0.4), -0.1, 0.36)
    for u in ((L * 0.17, L * 0.5, L * 0.83) if L > 12 else (L * 0.27, L * 0.73)):
        kokoshnik(f, u, ZG2 + 1.15, 3.9 if L > 12 else 3.6, 2.6, field='red', shell_rays=True)


shell(GPTS, -0.5, ZG2, 'red', 1.0, gate_front)
K.plinth('trim', GPTS, h=0.6, out=0.3)
for (x, y), (sx, sy) in zip(GPTS, ((-1, -1), (1, -1), (1, 1), (-1, 1))):
    corner_box('trim', x, y, sx, sy, 0.5, ZG2 - 0.6, w=0.75, out=0.32)
K.solid('shade', rect_pts(GX - 2.6, GY0 + 3.9, GX + 2.6, GY1 - 1.0), -0.5, 6.5)
K.cornice('trim', GPTS, ZG2 + 0.6, out=0.8, h=0.75)
K.solid('red', offset_outline(GPTS, -0.2), ZG2 + 0.4, ZG2 + 1.25)
for f in [Face(*a, *b) for a, b in zip(GPTS, GPTS[1:] + GPTS[:1])]:
    if not f.seen(-0.3):
        for u in ((f.full * 0.17, f.full * 0.5, f.full * 0.83) if f.full > 12 else (f.full * 0.27, f.full * 0.73)):
            f.prism('red', put(keel(3.9 if f.full > 12 else 3.6, 2.6), u, ZG2 + 1.15), -0.7, 0.28)
hip_courses('green', GX0 + 0.9, GY0 + 0.9, GX1 - 0.9, GY1 - 0.9, ZG2 + 1.2, 2.6, over=0.2, courses=3, lip=0.08)
drum(GX, GY, 1.8, 12, ZG2 + 2.2, ZG2 + 6.8, (0.48, 1.8, ZG2 + 3.6), every=2, role='red', t=0.5)
onion(GX, GY, ZG2 + 7.15, 1.95, GOLD, 'gold', ribs=12, cross_h=2.3)
for sx in (-1, 1):
    for sy in (-1, 1):
        dx_, dy_ = GX + sx * 4.6, GY + sy * 2.7
        drum(dx_, dy_, 1.0, 8, ZG2 + 1.6, ZG2 + 4.9, (0.34, 1.2, ZG2 + 2.6), every=2, role='red', t=0.35)
        onion(dx_, dy_, ZG2 + 5.2, 1.15, GREEN, 'green', ribs=8, cross_h=1.5)


# ------------------------------------------------------------------ the town's houses round the walls
def townhouse(x0, y0, x1, y1, h, role, roof='green'):
    """A merchant's house: plinth, windows cut in with frames, sills and hoods, a doorway, quoins, its cornice and a
    hipped roof of iron in courses."""
    pts = rect_pts(x0, y0, x1, y1)

    def dress(f, k):
        L = f.full
        n_ = max(1, int(L / 2.9))
        for fl in range(2):
            for j in range(n_):
                u = L * (j + 0.5) / n_
                if fl == 0 and j == n_ // 2 and f.seen(0.5):
                    doorway(f, u, 0.2, 1.3, 2.5, 'rect', dep=0.4, orders=1, step=True)
                    continue
                window(f, u, 1.3 + fl * 3.6, 1.0, 1.75, 'rect', dep=0.4, fw=0.18, fd=0.14, hood='cornice' if fl else None)
    shell(pts, -0.5, h, role, 0.7, dress)
    K.plinth('trim', pts, h=0.6, out=0.2)
    K.band('trim', pts, 3.75, 4.0, 0.18)
    for (x, y), (sx, sy) in zip(pts, ((-1, -1), (1, -1), (1, 1), (-1, 1))):
        corner_box('trim', x, y, sx, sy, 0.6, h - 0.5, w=0.5, out=0.16)
    K.cornice('trim', pts, h, out=0.55, h=0.5)
    hip_courses(roof, x0, y0, x1, y1, h - 0.05, min(x1 - x0, y1 - y0) * 0.32, over=0.55, courses=3, lip=0.07, seam_step=1.2)
    K.chimney(x0 + (x1 - x0) * 0.3, y0 + (y1 - y0) * 0.6, h + 1.0, 1.9, w=0.7, role='white', cap='trim')


HOUSE_SPOTS = [(66.0, -30.0, 74.0, -18.0, 8.2, 'h0', 'green'), (65.5, 6.0, 73.5, 17.0, 7.8, 'h3', 'grey'),
               (-78.0, -11.0, -69.0, 2.0, 8.0, 'h1', 'grey'), (-76.0, 8.0, -68.0, 19.0, 7.6, 'h2', 'green'),
               (30.0, -69.0, 40.0, -60.0, 8.0, 'h0', 'grey'), (42.0, -61.5, 51.0, -54.5, 7.6, 'h1', 'green'),
               (-52.0, -62.0, -44.0, -55.0, 7.8, 'h3', 'grey'), (54.0, -50.0, 61.0, -43.0, 7.4, 'h2', 'green'),
               (61.0, 25.0, 69.0, 34.0, 7.8, 'h1', 'grey')]
for spot in HOUSE_SPOTS:
    townhouse(*spot)


# ------------------------------------------------------------------ the trading rows on the square, their stalls
TR = (-40.0, -66.0, -14.0, -58.0)
ZTR = 8.2


def rows_front(f, k):
    L = f.full
    n_ = max(1, int(L / 3.25))
    for j in range(n_):
        u = L * (j + 0.5) / n_
        window(f, u, 0.0, 2.1, 3.5, 'round', dep=1.2, fw=0.22, fd=0.16, sill=False)
        window(f, u, 4.9, 1.0, 1.6, 'rect', dep=0.4, fw=0.18, fd=0.14, hood='cornice')
    for j in range(1, n_):
        f.prism('trim', quad(L * j / n_ - 0.3, 0.0, L * j / n_ + 0.3, ZTR - 0.6), -0.1, 0.22)


TRP = rect_pts(*TR)
shell(TRP, -0.5, ZTR, 'h0', 0.8, rows_front)
for (x, y), (sx, sy) in zip(TRP, ((-1, -1), (1, -1), (1, 1), (-1, 1))):
    corner_box('trim', x, y, sx, sy, -0.3, ZTR - 0.5, w=0.6, out=0.2)
K.band('trim', TRP, 4.05, 4.35, 0.2)
K.cornice('trim', TRP, ZTR, out=0.6, h=0.5)
hip_courses('grey', TR[0], TR[1], TR[2], TR[3], ZTR - 0.05, 2.6, over=0.55, courses=3, lip=0.08, seam_step=1.2)
for cx_ in (TR[0] + 6.0, TR[2] - 6.0):
    K.chimney(cx_, TR[1] + 5.5, ZTR + 1.2, 2.0, w=0.7, role='white', cap='trim')
STALLS = [(-32.5, 'chY'), (-27.5, 'h2'), (-22.5, 'chG'), (-17.5, 'h3')]
GOODS = ('fR', 'fY', 'chG', 'fW')
for si, (sx, aw) in enumerate(STALLS):
    x0, x1, y0, y1 = sx - 1.6, sx + 1.6, -72.0, -69.4
    for px in (x0 + 0.12, x1 - 0.12):
        for py in (y0 + 0.12, y1 - 0.12):
            K.box('wood', px - 0.08, py - 0.08, px + 0.08, py + 0.08, 0.0, 2.45)
    K.box('wood', x0 + 0.05, y0 + 0.05, x1 - 0.05, y0 + 0.85, 0.0, 1.0)
    ym = (y0 + y1) / 2
    K.prism_x(aw, x0 - 0.25, x1 + 0.25, [(y0 - 0.5, 2.35), (ym, 3.1), (y1 + 0.5, 2.35), (y1 + 0.5, 2.47), (ym, 3.24), (y0 - 0.5, 2.47)])
    for g in range(4):
        K.blob(GOODS[(g + si) % 4], x0 + 0.55 + 0.7 * g, y0 + 0.45, 1.12, 0.24)


# ------------------------------------------------------------------ the town's gardens: kerbed lawns between the streets
def in_wall(x, y):
    inside = False
    for i in range(len(WALL)):
        (x0, y0), (x1, y1) = WALL[i], WALL[(i + 1) % len(WALL)]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            inside = not inside
    return inside


def seg_d(px, py, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - a[0] - t * dx, py - a[1] - t * dy)


def clear_of_walls(x, y):
    if in_wall(x, y) or min(seg_d(x, y, WALL[i], WALL[(i + 1) % len(WALL)]) for i in range(len(WALL))) < WT / 2 + 3.6:
        return False
    return not any(math.hypot(x - tx, y - ty) < rc + 4.0 for tx, ty, kind, rc, *_ in TOWERS)


RO = 80.0                                              # the gardens' outer edge, a street round the rim beyond it


def inner_r(a):
    r = 30.0
    while r < RO and not clear_of_walls(r * math.cos(a), r * math.sin(a)):
        r += 0.25
    return r


GARDENS = [(-56.0, -11.0), (-5.0, 13.6), (19.4, 34.0), (40.0, 82.0), (88.0, 125.0), (131.0, 157.0), (163.0, 191.0), (197.0, 226.0)]
for a0, a1 in GARDENS:
    n_ = max(3, int((a1 - a0) / 1.5))
    angs = [math.radians(a0 + (a1 - a0) * k / n_) for k in range(n_ + 1)]
    ri = [inner_r(a) for a in angs]
    ri = [max(ri[max(0, k - 1):k + 2]) for k in range(len(ri))]
    runs, cur = [], []
    for a, r in zip(angs, ri):
        if r <= RO - 3.5:
            cur.append((a, r))
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    for run in runs:
        if len(run) < 2:
            continue
        gp = [(RO * math.cos(a), RO * math.sin(a)) for a, r in run] + [(r * math.cos(a), r * math.sin(a)) for a, r in reversed(run)]
        K.solid('lawn', gp, -0.3, 0.14)
        K.band('kerb', gp, -0.3, 0.24, 0.28)
ISLAND = (4.0, -75.0, 24.0, -66.0)                     # the garden in the middle of the square before the Holy Gates
K.solid('lawn', rect_pts(*ISLAND), -0.3, 0.14)
K.band('kerb', rect_pts(*ISLAND), -0.3, 0.24, 0.28)


# ------------------------------------------------------------------ the grounds: kerbed lawns, flowerbeds, lamps
LAWNS = [(-50.0, -38.0, -28.0, -24.0), (-12.0, -40.0, 2.0, -31.0), (18.0, -40.0, 28.5, -32.0), (-13.0, -22.0, -3.0, -8.0), (3.0, -22.0, 11.0, -7.0), (-50.0, 10.0, -20.0, 31.0),
         (-16.0, 27.0, 26.0, 44.0), (48.5, -6.0, 53.0, 30.0)]
for x0, y0, x1, y1 in LAWNS:
    p = rect_pts(x0, y0, x1, y1)
    K.solid('lawn', p, -0.3, 0.14)
    K.band('kerb', p, -0.3, 0.24, 0.28)
BEDS = [(-8.0, -18.0, 2.2), (7.0, -17.0, 2.0), (-8.0, -10.0, 1.6), (-30.0, -21.0, 2.4), (-36.0, 18.0, 3.2), (-26.0, 26.0, 2.0),
        (68.0, -36.0, 2.0), (-71.0, -24.0, 2.2), (66.0, 40.0, 2.0), (-52.0, 52.0, 2.4), (74.0, 20.0, 1.6), (-63.0, 36.0, 1.8), (60.0, -30.0, 1.6), (14.0, -70.5, 2.4)]
FLOWER = ('fR', 'fY', 'fW', 'fB')
for bi, (bx, by, br) in enumerate(BEDS):
    rev(nm('lvBedRim'), HEDGE, [(br, 0.0), (br + 0.45, 0.0), (br + 0.45, 0.55), (br, 0.55)], bx, by, 0.1, segs=32, ring=True, smooth=True)
    rev(nm('lvBedSoil'), SOIL, [(0.0, 0.0), (br + 0.05, 0.0), (br + 0.05, 0.32), (0.0, 0.32)], bx, by, 0.0, segs=32)
    lr = random.Random(77 + bi)
    for ring_ in range(int(br / 0.55)):
        rr = br - 0.35 - ring_ * 0.55
        n_ = max(1, int(2 * math.pi * rr / 0.5)) if rr > 0.2 else 1
        for j in range(n_):
            a = 2 * math.pi * j / n_ + ring_ * 0.4
            K.blob(FLOWER[(ring_ + bi) % 4], bx + rr * math.cos(a), by + rr * math.sin(a), 0.42 + lr.uniform(0.0, 0.1), 0.3, 0.8)
LAMPS = [(-10.0, -62.0), (0.0, -60.0), (20.0, -58.0), (-28.0, -55.0), (34.0, -56.0), (-8.0, -13.0), (8.0, -10.0), (4.6, -66.6), (23.4, -66.6),
         (4.6, -74.4), (23.4, -74.4)]
for g0, g1 in ((-11.0, -5.0), (13.6, 19.4), (34.0, 40.0), (157.0, 163.0), (191.0, 197.0), (226.0, 232.0)):    # a lamp at each street's mouth
    for a_ in (math.radians(g0 + 0.9), math.radians(g1 - 0.9)):
        LAMPS.append((77.5 * math.cos(a_), 77.5 * math.sin(a_)))
for lx, ly in LAMPS:
    K.lamp(lx, ly, h=4.2, role='iron')
    K.box('iron', lx - 0.22, ly - 0.22, lx + 0.22, ly + 0.22, -0.2, 0.5)

K.build(ROLES, 'lv')


# ------------------------------------------------------------------ trees in groups, and people
FOOT = [(AX0 - 2.0, AY0 - 2.0, AX1 + 4.0, AY1 + 2.0), (BX - 9.5, BY - 9.5, BX + 9.5, BY + 9.5), (TX0 - 1.5, NY0 - 1.5, TX1 + 3.0, TY1 + 1.5),
        (PX0 - 4.0, PY0 - 1.5, PX1 + 1.0, PY1 + 1.0), (GX0 - 1.0, GY0 - 2.0, GX1 + 1.0, GY1 + 2.0), (WX - 6.0, WY - 6.0, WX + 6.0, WY + 6.0)]
FOOT += [(x0 - 1.5, y0 - 1.5, x1 + 1.5, y1 + 1.5) for x0, y0, x1, y1, *_ in HOUSE_SPOTS]
FOOT += [(TR[0] - 1.5, -75.0, TR[2] + 1.5, TR[3] + 1.5)] + [(bx - br - 1.0, by - br - 1.0, bx + br + 1.0, by + br + 1.0) for bx, by, br in BEDS]


def blocked(x, y, r):
    if any(x0 - r < x < x1 + r and y0 - r < y < y1 + r for x0, y0, x1, y1 in FOOT):
        return True
    if min(seg_d(x, y, WALL[i], WALL[(i + 1) % len(WALL)]) for i in range(len(WALL))) < WT / 2 + 2.5 + r:
        return True
    return any(math.hypot(x - tx, y - ty) < rc + 3.5 + r for tx, ty, kind, rc, *_ in TOWERS)


def avoid(x, y, r):
    return blocked(x / S, y / S, r / S)


GROVES = [(7.5, -70.5, 2.6, 2), (20.5, -70.5, 2.6, 2), (70.0, 21.0, 3.0, 2), (61.0, -37.0, 3.0, 2), (40.0, 63.0, 4.0, 3), (-60.0, 46.0, 3.5, 3), (-66.0, -14.0, 3.0, 2), (-40.0, -31.0, 5.5, 6), (-2.0, -37.0, 4.0, 3), (31.0, -36.0, 3.5, 2), (-68.0, -30.0, 4.0, 3), (-44.0, 24.0, 6.0, 7), (-8.0, 38.0, 6.0, 7), (16.0, 38.0, 6.0, 6), (50.5, 14.0, 3.0, 3),
          (-56.0, 40.0, 6.0, 5), (56.0, 51.0, 4.0, 3), (17.0, 68.0, 5.0, 4), (-21.0, 67.0, 5.0, 4), (-60.0, -56.0, 4.0, 3),
          (55.0, -40.0, 4.5, 3), (73.0, -4.0, 3.5, 2)]
for k, (x, y, r, cap_) in enumerate(GROVES):
    tx, ty = PL.xy(x, y)
    wood(None, (tx, ty, r * S), kind='broadleaf', size=0.058, density=1.7, cap=cap_, seed=11 + 5 * k, edge=0.1, gaps=0.0,
         colours=('#4a8a34', '#56973b', '#3f7a2e'), avoid=avoid)
SPOTS = [(6.0, -56.0), (12.0, -58.0), (9.0, -62.0), (-4.0, -55.0), (18.0, -54.5), (24.0, -62.0), (-12.0, -64.0), (1.5, -68.0), (-20.0, -74.5), (16.0, -63.5), (10.5, -64.5), (-6.0, -70.0), (27.0, -75.0), (2.0, -78.0), (-1.0, -73.0), (-29.0, -75.0), (-25.5, -74.0), (-35.5, -70.5),
         (9.5, -41.0), (11.5, -36.0), (8.5, -30.0), (12.0, -24.0), (7.0, -14.0), (-2.0, -10.0), (-14.0, -6.0), (-27.0, -9.0),
         (-15.0, -21.0), (2.0, -24.0), (24.0, -8.0), (-16.0, 6.0), (28.0, 18.0), (-8.0, 25.5), (-28.0, 9.0)]
SPOTS += [(rr * math.cos(math.radians(aa)), rr * math.sin(math.radians(aa))) for rr, aa in
          ((70.0, -8.0), (75.0, -7.5), (72.0, 16.5), (71.0, 37.0), (70.0, 194.0), (76.0, 193.5), (72.0, 160.0), (74.0, 229.0),
           (80.6, -20.0), (80.6, 4.0), (80.6, 28.0), (80.6, 180.0), (80.6, 210.0), (80.6, 140.0), (80.6, -50.0))]
K2 = Kit(PL)
K2.people(SPOTS, PL.people_scale(1.5), seed=13371)

render('sergiev-posad')
