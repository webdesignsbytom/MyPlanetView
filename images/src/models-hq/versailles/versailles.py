# The Palace of Versailles in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and seen
# close from its gardens. The garden front of the central block: the Hall of Mirrors' tall arched windows on the
# main floor between Ionic pilasters, the rusticated ground floor's arched doors under their voussoirs and
# keystones, the attic's square windows between short pilasters, every window cut right through its wall with
# the glass set back in a deep reveal, its painted frame, mullions and transoms; the three avant-corps with their
# free-standing Ionic columns on rusticated pedestals, the entablature breaking forward over them and statues
# standing over each column; the cornices and modillions, the balustrade along the whole roofline with its dies
# carrying trophies and flaming urns, the low lead roofs behind it in courses with their seams and chimney stacks,
# the courtyards between the ranges; the north and south wings in the same detail; the old château behind with
# its steep slate roofs in courses, gilded dormers, crestings and tall chimneys; the Royal Chapel rising over the
# north wing: tall arched windows between buttresses with their volutes, statues on its balustrade, its steep
# coursed slate roof and polygonal apse roof with gilded ridge cresting, fleurs-de-lis and ribs.
# The gardens: the terrace; the Water Parterre's two basins with their marble copings and bronze groups
# (the Hl. Nepomuk scan by www.noe-3d.at, CC0, and the Madonnina scan by UBICA.srl, CC BY 4.0, both in
# _sources/, in bronze); the Latona Fountain's oval basin and four marble tiers, its gilded frogs and turtles
# spitting arcs of water, Latona and her children on top (the Madonnina scan in white marble), the horseshoe
# lawns lined with clipped yews; the Latona parterre with its box-edged lawns, flower borders and lizard
# fountains; the Tapis Vert with statues and vases on pedestals; the Parterre du Nord's lawn compartments round
# the Pyramid Fountain and the Parterre du Midi's box broderie in raised scrolls on sand, flower borders and
# topiary; the bosquets: tree groups inside clipped hornbeam hedges, paths crossing them to glades with
# fountains and statues; the Grand Canal starting at the front rim with a rowing boat; visitors.
# Laid out with x along the garden front (north to -x) and y towards the palace, then turned a little.
# Run: blender -b --factory-startup -P versailles.py -- versailles-1024.png 1024 versailles.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood
from hq import window_outline, import_model, stand_sourced
from mathutils.geometry import tessellate_polygon

setup()
BEFORE = set(bpy.data.objects)
PL = Plan(0.0152, origin=(0.0, 4.0))
S = PL.S
K = Kit(PL)
rng = random.Random(1682)


def soften(mat, k):
    for nd in mat.node_tree.nodes:
        if nd.bl_idname == 'ShaderNodeBump' and abs(nd.inputs['Distance'].default_value - 0.0015) < 1e-6:
            nd.inputs['Strength'].default_value = k
    return mat


SEAM = 0.314 / (0.62 * S)        # the lead's standing seams every 0.62 m
ROLES = {
    'stone': cavity(soften(ashlar('vStone', '#e8dcc1', '#d3c5a7', '#eee5d0', 1.5, 0.62, S), 0.22), 0.02, 0.5),
    'trim': cavity(material('vTrim', '#f1e9d7', 0.68, vary='#e8dfca', vary_scale=16, bump=0.08, bump_scale=200), 0.02, 0.45),
    'glass': material('vGlass', '#34404c', 0.3, vary='#3e4b58', vary_scale=40),
    'join': material('vJoin', '#e6e4dd', 0.6, vary='#dcdad2', vary_scale=30),
    'deck': material('vDeck', '#8b959f', 0.5, vary='#848e98', vary_scale=20, metallic=0.3),
    'lead': cavity(banded(material('vLead', '#8a949e', 0.45, vary='#818b95', vary_scale=1.0 / (2.0 * S), metallic=0.35), 'X', SEAM, strength=0.25), 0.015, 0.6),
    'leadY': cavity(banded(material('vLeadY', '#8a949e', 0.45, vary='#818b95', vary_scale=1.0 / (2.0 * S), metallic=0.35), 'Y', SEAM, strength=0.25), 0.015, 0.6),
    'slate': cavity(material('vSlate', '#545e6b', 0.6, vary='#4b5562', vary_scale=14, bump=0.12, bump_scale=1.0 / (0.25 * S)), 0.015, 0.55),
    'gilt': material('vGilt', '#cba24e', 0.3, vary='#b88f3e', vary_scale=30, metallic=0.95),
    'marble': material('vMarble', '#eeeae2', 0.42, vary='#e3ded3', vary_scale=18, bump=0.04, bump_scale=90),
    'grey': material('vGrey', '#c6c3bc', 0.45, vary='#bab7af', vary_scale=18),
    'water': material('vWater', '#3d5c6f', 0.3, vary='#466678', vary_scale=6, bump=0.06, bump_scale=120),
    'jet': material('vJet', '#f2f7f9', 0.3),
    'lawn': material('vLawn', '#68a947', 0.85, vary='#74b250', vary_scale=30, bump=0.15, bump_scale=300),
    'box': material('vBox', '#2e5a2b', 0.85, vary='#386533', vary_scale=60, bump=0.5, bump_scale=700),
    'yew': material('vYew', '#2a4e2d', 0.85, vary='#345a35', vary_scale=40, bump=0.5, bump_scale=500),
    'hedge': material('vHedge', '#3c6931', 0.88, vary='#467338', vary_scale=40, bump=0.45, bump_scale=600),
    'gravel': material('vGravel', '#d3c39f', 0.95, vary='#c8b794', vary_scale=60, bump=0.2, bump_scale=500),
    'sand': material('vSand', '#d9c59d', 0.95, vary='#cfba90', vary_scale=50, bump=0.2, bump_scale=500),
    'flowerY': material('vFlowerY', '#e8c84c', 0.7),
    'flowerL': material('vFlowerL', '#9d93cc', 0.7),
    'flowerW': material('vFlowerW', '#f2efe6', 0.7),
    'hull': material('vHull', '#f1efe9', 0.5),
    'hullBlue': material('vHullBlue', '#2f5b87', 0.5),
    'wood': material('vWood', '#8a6542', 0.7),
}
WHITE = material('vStatue', '#ece7dd', 0.6, vary='#e0dace', vary_scale=20)
BRONZE = material('vBronze', '#55493a', 0.42, vary='#4d5a4b', vary_scale=24, metallic=0.7)
CANAL = material('vCanal', '#3b5a6d', 0.3, vary='#446476', vary_scale=5, bump=0.05, bump_scale=90)


# ------------------------------------------------------------------ small helpers, in metres
def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def put(pts, u, z):
    return [(u + a, z + b) for a, b in pts]


def band(wo, ho, wi, hi, shape):
    return Kit.arch_band(wo, ho, wi, hi, shape)


def rect_m(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def circle(cx, cy, r, n=24, sy=1.0):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + sy * r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def rrect(x0, y0, x1, y1, rc, n=4):
    pts = []
    for cx, cy, a0 in ((x1 - rc, y0 + rc, -math.pi / 2), (x1 - rc, y1 - rc, 0.0), (x0 + rc, y1 - rc, math.pi / 2), (x0 + rc, y0 + rc, math.pi)):
        for k in range(n + 1):
            a = a0 + math.pi / 2 * k / n
            pts.append((cx + rc * math.cos(a), cy + rc * math.sin(a)))
    return pts


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


def clip_m(poly, r=93.5):
    return [to_m(x, y) for x, y in clip_to_plinth([PL.xy(x, y) for x, y in poly], margin=PLINTH_R - r * S)]


def at(x, y, nx, ny, u, d=0.0):
    return x - ny * u + nx * d, y + nx * u + ny * d


def turn(role, x, y, z0, prof, segs=12, sy=1.0, closed=False, a0=0.0, a1=None):
    """A turned solid in a Kit role (a vase, a basin, a column, a tier): prof (r, z) from the foot up. Closed:
    prof is a loop (a ring, a coping). a1 given: only the turn from a0 to a1, its two ends closed."""
    bm = K.bm(role)
    full = a1 is None
    angs = [a0 + 2 * math.pi * k / segs for k in range(segs)] if full else [a0 + (a1 - a0) * k / segs for k in range(segs + 1)]
    rings = [[bm.verts.new(PL.p(x + r * math.cos(a), y + sy * r * math.sin(a), z0 + z)) for a in angs] for r, z in prof]
    m, n = len(rings), len(angs)
    pairs = [(i, i + 1) for i in range(m - 1)] + ([(m - 1, 0)] if closed else [])
    for i, j in pairs:
        A, B = rings[i], rings[j]
        for k in range(n if full else n - 1):
            k2 = (k + 1) % n
            bm.faces.new((A[k], A[k2], B[k2], B[k]))
    if full and not closed:
        bm.faces.new(rings[0])
        bm.faces.new(list(reversed(rings[-1])))
    if not full:
        bm.faces.new([ring[0] for ring in rings])
        bm.faces.new([ring[-1] for ring in reversed(rings)])


def ribbon(role, pts, prof, closed=False, z=0.0):
    """A moulding laid along a line of (x, y) points (a hedge, a box edging, a scroll of box): prof its section
    as (across, up) points."""
    n = len(pts)
    segs = n if closed else n - 1
    nrm = []
    for k in range(segs):
        (ax, ay), (bx, by) = pts[k], pts[(k + 1) % n]
        L = math.hypot(bx - ax, by - ay) or 1e-9
        nrm.append((-(by - ay) / L, (bx - ax) / L))
    bm = K.bm(role)
    rings = []
    for k in range(n):
        if closed:
            a, b = nrm[k - 1], nrm[k % segs]
        else:
            a, b = nrm[max(k - 1, 0)], nrm[min(k, segs - 1)]
        dot = max(-0.7, a[0] * b[0] + a[1] * b[1])
        mx, my = (a[0] + b[0]) / (1 + dot), (a[1] + b[1]) / (1 + dot)
        rings.append([bm.verts.new(PL.p(pts[k][0] + mx * c, pts[k][1] + my * c, z + h)) for c, h in prof])
    m = len(prof)
    for k in range(segs):
        A, B = rings[k], rings[(k + 1) % n]
        for i in range(m):
            j = (i + 1) % m
            bm.faces.new((A[i], A[j], B[j], B[i]))
    if not closed:
        bm.faces.new(rings[0])
        bm.faces.new(list(reversed(rings[-1])))


def tube(role, pts, r, sides=6):
    """A thin tube along (x, y, z) points: a jet of water, a gilded rib."""
    bm = K.bm(role)
    rings = []
    n = len(pts)
    for k in range(n):
        p = Vector(pts[k])
        t = (Vector(pts[min(k + 1, n - 1)]) - Vector(pts[max(k - 1, 0)])).normalized()
        ref = Vector((0.0, 0.0, 1.0)) if abs(t.z) < 0.9 else Vector((1.0, 0.0, 0.0))
        a = t.cross(ref).normalized()
        b = t.cross(a)
        rings.append([bm.verts.new(PL.p(*(p + (a * math.cos(2 * math.pi * j / sides) + b * math.sin(2 * math.pi * j / sides)) * r))) for j in range(sides)])
    for A, B in zip(rings, rings[1:]):
        for j in range(sides):
            bm.faces.new((A[j], A[(j + 1) % sides], B[(j + 1) % sides], B[j]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))


def jet_arc(p0, p1, rise, r=0.13, n=10):
    tube('jet', [(p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, p0[2] + (p1[2] - p0[2]) * t + 4 * rise * t * (1 - t))
                 for t in (k / n for k in range(n + 1))], r)


def spout(x, y, z, h, r=0.15):
    tube('jet', [(x, y, z), (x, y, z + h * 0.5), (x, y, z + h)], r)
    K.blob('jet', x, y, z + h, r * 2.4, 1.4)
    K.blob('jet', x, y, z + 0.05, r * 5.0, 0.25)


def coursed_hip(role, x0, y0, x1, y1, z0, rise, run, courses, lip=0.12):
    """A hipped roof laid in courses (slates, lead sheets), each course's lower edge standing out over the one
    below so every course casts its own line; its top a ridge or a flat lead walk `run` metres in."""
    bm = K.bm(role)
    for k in range(courses):
        t0, t1 = k / courses, (k + 1) / courses
        ia, ib = run * t0 - (lip if k else 0.0), run * t1
        za, zb = z0 + rise * t0, z0 + rise * t1
        add_prism(bm, [bm.verts.new(PL.p(px, py, za)) for px, py in rect_m(x0 + ia, y0 + ia, x1 - ia, y1 - ia)],
                  [bm.verts.new(PL.p(px, py, zb)) for px, py in rect_m(x0 + ib, y0 + ib, x1 - ib, y1 - ib)])


def stack(x, y, w, d, z0, h):
    """A chimney stack, its cap and its pots."""
    K.box('stone', x - w / 2, y - d / 2, x + w / 2, y + d / 2, z0, z0 + h)
    K.box('trim', x - w / 2 - 0.15, y - d / 2 - 0.15, x + w / 2 + 0.15, y + d / 2 + 0.15, z0 + h - 0.35, z0 + h)
    along = max(w, d)
    for k in range(max(1, int(along / 0.7))):
        o = -along / 2 + 0.35 + k * 0.7
        px, py = (x + o, y) if w >= d else (x, y + o)
        K.box('trim', px - 0.15, py - 0.15, px + 0.15, py + 0.15, z0 + h, z0 + h + 0.4)


# ------------------------------------------------------------------ the statues: two scans, in white marble and in bronze
FIG = {}
SID = iter(range(100000))


def figure(key, folder, cut, mat):
    src = import_model(folder, key + 'Src')
    if src is None:
        print('NO SCAN', folder)
        FIG[key] = None
        return
    stand_sourced(src, cut=cut, turn=0.0, height=1.0, z=0.0, mat=mat, report=False)
    if len(src.data.polygons) > 2600:
        mod = src.modifiers.new('decimate', 'DECIMATE')
        mod.ratio = 2600.0 / len(src.data.polygons)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(src.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(src, do_unlink=True)
    me.materials.clear()
    me.materials.append(mat)
    for p in me.polygons:
        p.material_index = 0
        p.use_smooth = True
    FIG[key] = me


def recast(key, src, mat):
    """The same figure cast in another material."""
    if FIG[src] is None:
        FIG[key] = None
        return
    me = FIG[src].copy()
    me.materials.clear()
    me.materials.append(mat)
    FIG[key] = me


figure('mW', 'madonnina', 0.34, WHITE)
figure('nW', 'nepomuk', 0.2, WHITE)
recast('mB', 'mW', BRONZE)
recast('nB', 'nW', BRONZE)


def statue(key, x, y, z, h, facing):
    me = FIG.get(key)
    if me is None:
        return
    ob = bpy.data.objects.new(f'vStatue{next(SID)}', me)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(facing + math.pi / 2, 4, 'Z') @ Matrix.Scale(h * S, 4)


# ------------------------------------------------------------------ a wall's face: u along it, z up, d out; openings cut right through it
class Face:
    def __init__(self, a, b):
        self.ax, self.ay = a
        self.L = math.hypot(b[0] - a[0], b[1] - a[1])
        self.ux, self.uy = (b[0] - a[0]) / self.L, (b[1] - a[1]) / self.L
        self.nx, self.ny = self.uy, -self.ux
        self.facing = math.atan2(self.ny, self.nx)
        self.holes = []

    def xy(self, u, d=0.0):
        return self.ax + self.ux * u + self.nx * d, self.ay + self.uy * u + self.ny * d

    def prism(self, role, pts, d0, d1):
        bm = K.bm(role)
        add_prism(bm, [bm.verts.new(PL.p(*self.xy(u, d1), z)) for u, z in pts], [bm.verts.new(PL.p(*self.xy(u, d0), z)) for u, z in pts])

    def strip(self, role, p, q, t, d0, d1):
        (u0, z0), (u1, z1) = p, q
        L = math.hypot(u1 - u0, z1 - z0)
        pu, pz = -(z1 - z0) / L * t / 2, (u1 - u0) / L * t / 2
        self.prism(role, [(u0 + pu, z0 + pz), (u1 + pu, z1 + pz), (u1 - pu, z1 - pz), (u0 - pu, z0 - pz)], d0, d1)

    def plate(self, role, outline, d0, d1):
        """The wall's face as a slab from d0 to d1, every opening collected so far cut right through it."""
        loops = [outline] + self.holes
        tris = tessellate_polygon([[Vector((u, z, 0.0)) for u, z in lp] for lp in loops])
        bm = K.bm(role)
        fv = [bm.verts.new(PL.p(*self.xy(u, d1), z)) for lp in loops for u, z in lp]
        bv = [bm.verts.new(PL.p(*self.xy(u, d0), z)) for lp in loops for u, z in lp]
        for a, b, c in tris:
            if len({a, b, c}) == 3:
                bm.faces.new((fv[a], fv[b], fv[c]))
                bm.faces.new((bv[c], bv[b], bv[a]))
        off = 0
        for lp in loops:
            for k in range(len(lp)):
                j = (k + 1) % len(lp)
                bm.faces.new((fv[off + j], fv[off + k], bv[off + k], bv[off + j]))
            off += len(lp)
        self.holes = []


D, T = 0.9, 0.96                 # the windows' reveal, and the face's slab (its back in the hollow behind)
ZT = 22.6                        # the walls' top, under the attic cornice
XC, XW, YW, YB = 48.3, 79.8, 20.0, 42.0
OUT = [(-XW, YW), (-XC, YW), (-XC, 0.0), (XC, 0.0), (XC, YW), (XW, YW), (XW, YB), (-XW, YB)]
GW, GZ, GH = 2.1, 0.3, 5.0       # the ground floor's arched doors
MW, MZ, MH = 2.3, 9.1, 6.3       # the main floor's (the Hall of Mirrors') windows
AW, AZ, AH = 1.5, 19.2, 2.0      # the attic's


def sash(f, uc, z, w, h, shape, rows, mullions=1):
    """A window cut right through its wall's face: the glass set back D, its painted frame, mullions and
    transoms standing in the opening, the reveal's sides lit and shaded."""
    out = window_outline(w, h, shape)
    f.holes.append(put(out, uc, z))
    f.prism('glass', put(offset_outline(out, 0.03), uc, z), -D - 0.04, -D + 0.06)
    fw = 0.13
    wi, hi = w - 2 * fw, h - fw
    f.prism('join', put(band(w + 0.03, h + 0.015, wi, hi, shape), uc, z), -D, -D + 0.2)
    f.prism('join', quad(uc - wi / 2, z, uc + wi / 2, z + fw), -D, -D + 0.19)
    sp = hi - (wi / 2 if shape == 'round' else 0.0)
    for m in range(mullions):
        du = -wi / 2 + wi * (m + 1) / (mullions + 1)
        top = sp + (math.sqrt(max(0.0, (wi / 2) ** 2 - du * du)) if shape == 'round' else 0.0)
        f.prism('join', quad(uc + du - 0.075, z + fw, uc + du + 0.075, z + top - 0.01), -D, -D + 0.17)
    for k in range(1, rows + (1 if shape == 'round' else 0)):
        zk = z + fw + (sp - fw) * k / rows
        f.prism('join', quad(uc - wi / 2, zk - 0.06, uc + wi / 2, zk + 0.06), -D, -D + 0.15)
    if shape == 'round':
        zc = z + sp
        for a in (math.pi / 4, 3 * math.pi / 4):
            f.strip('join', (uc, zc), (uc + (wi / 2 - 0.02) * math.cos(a), zc + (wi / 2 - 0.02) * math.sin(a)), 0.11, -D, -D + 0.15)


def ground_bay(f, uc):
    """A ground-floor door: arched, its voussoirs fanning round the arch and a keystone."""
    sash(f, uc, GZ, GW, GH, 'round', 3)
    r0, r1, zs = GW / 2 + 0.01, GW / 2 + 0.41, GZ + GH - GW / 2
    n = 9
    for k in range(n):
        if k == n // 2:
            continue
        a0, a1 = math.pi * k / n + 0.03, math.pi * (k + 1) / n - 0.03
        f.prism('stone', [(uc + r0 * math.cos(a0), zs + r0 * math.sin(a0)), (uc + r1 * math.cos(a0), zs + r1 * math.sin(a0)),
                          (uc + r1 * math.cos(a1), zs + r1 * math.sin(a1)), (uc + r0 * math.cos(a1), zs + r0 * math.sin(a1))], 0.0, 0.2)
    f.prism('trim', [(uc - 0.2, zs + r0 - 0.03), (uc + 0.2, zs + r0 - 0.03), (uc + 0.32, zs + r1 + 0.3), (uc - 0.32, zs + r1 + 0.3)], 0.0, 0.34)


def rustic(f, u0, u1, bays):
    """The ground floor's rusticated courses standing proud, run to the jambs and stopping at the voussoirs."""
    r1, zs = GW / 2 + 0.45, GZ + GH - GW / 2
    z = GZ
    while z + 0.5 < 7.62:
        za, zb = z + 0.07, min(z + 0.75, 7.6)
        cuts = []
        for uc in bays:
            if zb <= zs:
                cuts.append((uc - GW / 2 - 0.01, uc + GW / 2 + 0.01))
            elif za < zs + r1 + 0.32:
                dz = max(0.0, za - zs)
                hw = math.sqrt(max(0.0, r1 * r1 - dz * dz)) + 0.05 if dz < r1 else 0.4
                cuts.append((uc - hw, uc + hw))
        u = u0
        for a, b in sorted(cuts):
            if a > u + 0.05:
                f.prism('stone', quad(u, za, a, zb), 0.0, 0.16)
            u = max(u, b)
        if u1 > u + 0.05:
            f.prism('stone', quad(u, za, u1, zb), 0.0, 0.16)
        z += 0.82


def main_bay(f, uc):
    """A main-floor window of the Hall of Mirrors: tall and arched, in its moulded archivolt, a carved keystone
    and its sill."""
    sash(f, uc, MZ, MW, MH, 'round', 4)
    f.prism('trim', put(band(MW + 0.36, MH + 0.18, MW + 0.02, MH + 0.01, 'round'), uc, MZ), 0.0, 0.16)
    top = MZ + MH
    f.prism('trim', [(uc - 0.22, top - 0.02), (uc + 0.22, top - 0.02), (uc + 0.32, top + 0.55), (uc - 0.32, top + 0.55)], 0.0, 0.3)
    f.prism('trim', quad(uc - MW / 2 - 0.3, MZ - 0.32, uc + MW / 2 + 0.3, MZ + 0.04), 0.0, 0.32)


def attic_bay(f, uc):
    sash(f, uc, AZ, AW, AH, 'rect', 2)
    f.prism('trim', put(band(AW + 0.4, AH + 0.2, AW + 0.02, AH + 0.01, 'rect'), uc, AZ), 0.0, 0.14)
    f.prism('trim', quad(uc - AW / 2 - 0.28, AZ - 0.26, uc + AW / 2 + 0.28, AZ + 0.03), 0.0, 0.22)


def ionic(f, u):
    """An Ionic pilaster between the main floor's windows: its base, shaft, volutes and abacus; and the
    attic's short pilaster over it."""
    f.prism('trim', quad(u - 0.62, 8.3, u + 0.62, 8.85), 0.0, 0.3)
    f.prism('trim', quad(u - 0.46, 8.85, u + 0.46, 15.75), 0.0, 0.22)
    f.prism('trim', quad(u - 0.58, 15.75, u + 0.58, 16.2), 0.0, 0.28)
    for s in (-1, 1):
        K.blob('trim', *f.xy(u + s * 0.52, 0.26), 15.98, 0.21)
    f.prism('trim', quad(u - 0.68, 16.2, u + 0.68, 16.6), 0.0, 0.34)
    f.prism('trim', quad(u - 0.42, 18.6, u + 0.42, 22.15), 0.0, 0.16)
    f.prism('trim', quad(u - 0.52, 22.15, u + 0.52, 22.6), 0.0, 0.22)


COLUMN = [(0.6, 0.0), (0.6, 0.18), (0.52, 0.26), (0.5, 0.4), (0.47, 0.5), (0.46, 3.0), (0.43, 6.95), (0.48, 7.0), (0.48, 7.1),
          (0.43, 7.15), (0.5, 7.33), (0.58, 7.55), (0.05, 7.55)]
STATUE_KEYS = iter(range(100000))


def white_key():
    return 'mW' if next(STATUE_KEYS) % 2 else 'nW'


def avant(f, us):
    """An avant-corps: free-standing Ionic columns on rusticated pedestals, the ledge they stand on, the
    entablature breaking forward over them, and a statue standing over each column."""
    u0, u1 = us[0], us[-1]
    for u in us:
        f.prism('stone', quad(u - 0.55, -0.2, u + 0.55, 7.7), 0.0, 2.0)
        z = GZ
        while z + 0.5 < 7.62:
            f.prism('stone', quad(u - 0.6, z + 0.07, u + 0.6, min(z + 0.75, 7.6)), 1.9, 2.08)
            z += 0.82
        cx, cy = f.xy(u, 1.3)
        K.box('trim', cx - 0.68, cy - 0.68, cx + 0.68, cy + 0.68, 8.35, 8.7)
        turn('trim', cx, cy, 8.7, COLUMN, segs=14)
        K.box('trim', cx - 0.66, cy - 0.66, cx + 0.66, cy + 0.66, 16.25, 16.6)
        for su in (-1, 1):
            for sd in (-1, 1):
                K.blob('trim', *f.xy(u + su * 0.56, 1.3 + sd * 0.4), 16.05, 0.2)
        K.box('trim', cx - 0.45, cy - 0.45, cx + 0.45, cy + 0.45, 18.62, 19.1)
        statue(white_key(), cx, cy, 19.1, 2.6, f.facing)
    f.prism('trim', quad(u0 - 1.0, 7.7, u1 + 1.0, 8.35), 0.0, 2.4)
    for z0, z1, d1, ext in ((16.6, 17.25, 1.95, 0.85), (17.25, 17.95, 1.85, 0.8), (17.95, 18.21, 2.1, 0.95), (18.21, 18.44, 2.4, 1.1),
                            (18.44, 18.62, 2.65, 1.25)):
        f.prism('trim', quad(u0 - ext, z0, u1 + ext, z1), 0.0, d1)
    u = u0 - 1.0
    while u < u1 + 1.05:
        f.prism('trim', quad(u - 0.1, 18.25, u + 0.1, 18.44), 0.0, 2.55)
        u += 0.75


ZB = 23.2


def trophy(f, u):
    """A trophy of arms on a die of the balustrade: a cuirass, a plumed helmet, round shields and standards."""
    x, y = f.xy(u, -0.35)
    K.box('trim', x - 0.36, y - 0.36, x + 0.36, y + 0.36, 24.65, 25.0)
    turn('trim', x, y, 25.0, [(0.3, 0.0), (0.34, 0.45), (0.3, 0.85), (0.18, 1.0), (0.06, 1.08)], segs=8)
    K.blob('trim', x, y, 26.25, 0.26, 1.15)
    K.blob('trim', x, y, 26.62, 0.11, 2.0)
    for s in (-1, 1):
        f.strip('trim', (u + s * 0.15, 25.0), (u + s * 0.85, 26.55), 0.12, -0.45, -0.25)
        f.prism('trim', [(u + s * 0.44 + 0.3 * math.cos(2 * math.pi * k / 12), 25.55 + 0.3 * math.sin(2 * math.pi * k / 12)) for k in range(12)],
                -0.14, 0.02)


def pot(f, u):
    """A flaming urn, a pot-a-feu, on a die."""
    x, y = f.xy(u, -0.35)
    turn('trim', x, y, 24.65, [(0.3, 0.0), (0.3, 0.12), (0.17, 0.2), (0.17, 0.32), (0.4, 0.55), (0.46, 0.8), (0.4, 1.0), (0.44, 1.06),
                               (0.44, 1.14), (0.05, 1.16)], segs=10)
    K.blob('trim', x, y, 26.05, 0.27, 1.5)
    K.blob('trim', x, y, 26.45, 0.15, 1.6)
    K.blob('trim', x, y, 26.72, 0.07, 1.8)


def balustrade(f, u0, u1, posts, ornate):
    u = u0 + 0.3
    while u < u1 - 0.3:
        if all(abs(u - p) > 0.68 for p in posts):
            f.prism('trim', quad(u - 0.11, 23.5, u + 0.11, 24.2), -0.6, -0.14)
        u += 0.55
    for k, p in enumerate(posts):
        f.prism('trim', quad(p - 0.42, ZB, p + 0.42, 24.65), -0.82, 0.12)
        if ornate:
            (trophy if k % 2 else pot)(f, p)


# ------------------------------------------------------------------ the garden front, the wings, their returns
E = [Face(OUT[k], OUT[(k + 1) % len(OUT)]) for k in range(len(OUT))]
CONVEX_START = {0, 2, 3, 5, 6, 7}
FRONTS = {0: (7, 0.8, 1.0, [(2, 4)]), 1: (4, 1.0, 0.8, []), 2: (23, 0.8, 0.8, [(2, 4), (10, 12), (18, 20)]), 4: (7, 1.0, 0.8, [(2, 4)]),
          7: (5, 0.8, 0.8, [])}
RUSTIC = {0: (-0.16, 0.0), 1: (0.16, 0.0), 2: (-0.16, 0.16), 4: (0.16, 0.16), 7: (-0.16, 0.0)}
for k, f in enumerate(E):
    if k in FRONTS:
        n, ma, mb, groups = FRONTS[k]
        ua, ub = ma, f.L - mb
        bw = (ub - ua) / n
        bays = [ua + bw * (i + 0.5) for i in range(n)]
        piers = [ua + bw * i for i in range(n + 1)]
        for uc in bays:
            ground_bay(f, uc)
            main_bay(f, uc)
            attic_bay(f, uc)
        ra, rb = RUSTIC[k]
        rustic(f, ra, f.L + rb, bays)
        for u in piers:
            ionic(f, u)
        for a, b in groups:
            avant(f, piers[a:b + 2])
        u = 0.4
        while u < f.L - 0.4:
            f.prism('trim', quad(u - 0.1, 18.25, u + 0.1, 18.44), 0.0, 0.8)
            u += 0.75
        balustrade(f, 0.0, f.L, piers, True)
    else:
        balustrade(f, 0.0, f.L, [0.8 + 4.2 * i for i in range(int((f.L - 1.6) / 4.2) + 1)], False)
    f.plate('stone', quad(T if k in CONVEX_START else 0.0, -0.2, f.L, ZT), -T, 0.0)

K.band('trim', OUT, -0.2, 0.3, 0.22)
K.cornice('trim', OUT, 8.3, out=0.45, h=0.6)
K.band('trim', OUT, 16.6, 17.25, 0.22)
K.band('stone', OUT, 17.25, 17.95, 0.07)
K.cornice('trim', OUT, 18.6, out=0.85, h=0.65)
K.cornice('trim', OUT, ZB, out=0.6, h=0.6)
K.band('trim', offset_outline(OUT, -0.75), ZT + 0.1, 23.5, 0.8)
K.band('trim', offset_outline(OUT, -0.78), 24.2, 24.5, 0.86)

# the courtyards between the ranges, their far walls seen over the roofs
for s in (-1, 1):
    xa, xb = (22.0, 36.0) if s > 0 else (-36.0, -22.0)
    court = [(xa, 40.0), (xb, 40.0), (xb, 19.0), (xa, 19.0)]
    for k in range(4):
        f = Face(court[k], court[(k + 1) % 4])
        if k < 2:
            n = 4 if k == 0 else 6
            bw = (f.L - 1.8) / n
            for i in range(n):
                uc = 0.9 + bw * (i + 0.5)
                sash(f, uc, 1.0, 1.5, 3.4, 'round', 3)
                f.prism('trim', put(band(1.86, 3.58, 1.52, 3.41, 'round'), uc, 1.0), 0.0, 0.14)
                sash(f, uc, 9.6, 1.6, 4.2, 'rect', 3)
                f.prism('trim', put(band(2.0, 4.4, 1.62, 4.21, 'rect'), uc, 9.6), 0.0, 0.14)
                f.prism('trim', quad(uc - 1.05, 9.32, uc + 1.05, 9.64), 0.0, 0.22)
                f.prism('trim', quad(uc - 1.12, 14.04, uc + 1.12, 14.3), 0.0, 0.3)
                sash(f, uc, 19.2, 1.2, 1.8, 'rect', 2)
                f.prism('trim', put(band(1.52, 1.96, 1.22, 1.81, 'rect'), uc, 19.2), 0.0, 0.12)
        f.plate('stone', quad(0.0, -0.2, f.L, ZT), -T, 0.0)
    K.band('trim', court, -0.2, 0.4, -0.2)
    K.cornice('trim', court, 8.3, out=-0.35, h=0.5)
    K.cornice('trim', court, 18.0, out=-0.5, h=0.6)
    K.cornice('trim', court, 23.1, out=-0.55, h=0.5)
    K.solid('gravel', rect_m(xa, 19.0, xb, 40.0), -0.08, 0.05)

# the flat lead decks between the walls, under the roofs
for x0, y0, x1, y1 in ((-XC, 0.0, XC, 19.0), (-22.0, 19.0, 22.0, YB), (-XC, 19.0, -36.0, YB), (36.0, 19.0, XC, YB), (-36.0, 40.0, -22.0, YB),
                       (22.0, 40.0, 36.0, YB), (-XW, YW, -XC, YB), (XC, YW, XW, YB)):
    K.box('deck', x0, y0, x1, y1, ZT, ZT + 0.1)

# the low lead roofs behind the balustrade, in courses with standing seams, and their chimney stacks
coursed_hip('lead', -45.9, 2.3, 45.9, 16.7, 22.66, 3.0, 5.2, 6, 0.1)
for s in (-1, 1):
    x0, x1 = sorted((s * 46.0, s * 38.3))
    coursed_hip('leadY', x0, 21.3, x1, 39.7, 22.67, 3.0, 3.4, 5, 0.1)
    x0, x1 = sorted((s * 77.5, s * 50.6))
    coursed_hip('lead', x0, 22.3, x1, 39.7, 22.68, 3.2, 5.0, 6, 0.1)
    for x in (40.0, 24.0, 8.0):
        stack(s * x, 9.5, 2.6, 1.2, ZT + 0.1, 6.0)
    for x in (58.0, 70.0):
        stack(s * x, 31.0, 2.6, 1.2, ZT + 0.1, 5.9)
    stack(s * 42.15, 30.5, 1.2, 2.6, ZT + 0.1, 5.8)


# ------------------------------------------------------------------ the old château behind: steep slate roofs, gilded dormers, crestings, chimneys
def dormer(x, y, nx, ny, zb, w=2.1, h=2.8, back=2.6):
    """A dormer standing out of a slate roof: its window cut deep into its stone front between pilasters, an
    entablature, a segmental pediment with gilded ornament, its own slate roof running back into the slope."""
    a, b = at(x, y, nx, ny, -w / 2), at(x, y, nx, ny, w / 2)
    f = Face(a, b)
    if abs(f.nx - nx) + abs(f.ny - ny) > 0.01:
        f = Face(b, a)
    ww, wh = 1.0, 1.9
    sash(f, w / 2, zb + 0.3, ww, wh, 'round', 2)
    f.prism('trim', put(band(ww + 0.3, wh + 0.15, ww + 0.02, wh + 0.01, 'round'), w / 2, zb + 0.3), 0.0, 0.14)
    for su in (0.22, w - 0.22):
        f.prism('trim', quad(su - 0.17, zb - 0.1, su + 0.17, zb + h - 0.4), 0.0, 0.2)
    f.prism('trim', quad(-0.1, zb + h - 0.4, w + 0.1, zb + h), -0.1, 0.3)
    hw = w / 2 + 0.22
    f.prism('trim', [(w / 2 + u_, zb + h + 0.75 * (1 - (u_ / hw) ** 2)) for u_ in [hw * (k / 5 - 1) for k in range(11)]], -0.1, 0.34)
    K.blob('gilt', *f.xy(w / 2, 0.3), zb + h + 0.95, 0.24, 1.3)
    for su in (-0.25, w + 0.25):
        K.blob('gilt', *f.xy(su, 0.25), zb + h + 0.2, 0.18, 1.2)
    f.prism('slate', [(-0.15, zb + h - 0.05), (w + 0.15, zb + h - 0.05), (w / 2, zb + h + 0.85)], -back - 0.2, -0.1)
    f.plate('stone', quad(0.0, zb - 0.4, w, zb + h - 0.4), -back, 0.0)


coursed_hip('slate', -20.4, 19.8, 20.4, 28.6, 22.72, 8.6, 4.35, 10, 0.14)
for x in (-10.0, -5.0, 0.0, 5.0, 10.0):
    dormer(x, 20.8, 0.0, -1.0, 24.7)
for s in (-1, 1):
    x0, x1 = sorted((s * 21.2, s * 12.8))
    coursed_hip('slate', x0, 19.8, x1, 41.6, 22.74, 8.5, 4.15, 10, 0.14)
    for y in (30.0, 34.5, 39.0):
        dormer(x0 + 1.0, y, -1.0, 0.0, 24.66)
    stack(s * 8.0, 24.2, 2.6, 1.2, ZT + 0.1, 11.0)
    for y in (33.5, 39.5):
        stack(s * 17.0, y, 1.2, 2.6, ZT + 0.1, 10.9)
    K.box('gilt', s * 17.0 - 0.12, 23.95, s * 17.0 + 0.12, 37.45, 31.2, 31.62)
    for y in (24.0, 26.7, 29.4, 32.1, 34.8, 37.4):
        K.blob('gilt', s * 17.0, y, 31.85, 0.17, 1.6)
K.box('gilt', -16.05, 24.08, 16.05, 24.32, 31.28, 31.7)
for k in range(17):
    K.blob('gilt', -16.0 + 2.0 * k, 24.2, 31.93, 0.17, 1.6)
for x in (-16.05, 16.05):
    turn('gilt', x, 24.2, 31.28, [(0.25, 0.0), (0.15, 0.4), (0.3, 0.7), (0.1, 1.1), (0.18, 1.4), (0.04, 1.9)], segs=8)


# ------------------------------------------------------------------ the Royal Chapel over the north wing
CHC = (-60.0, 54.0)
CH = [(-60.0, 46.0), (-40.0, 46.0), (-40.0, 62.0)] + [(CHC[0] + 8.0 * math.cos(math.radians(a)), CHC[1] + 8.0 * math.sin(math.radians(a)))
                                                      for a in range(90, 270, 30)]
CHZ = 27.6
CF = [Face(CH[k], CH[(k + 1) % len(CH)]) for k in range(len(CH))]
SEEN = {0, 5, 6, 7, 8}


def chapel_window(f, uc, w):
    sash(f, uc, 15.5, w, 9.8, 'round', 6, mullions=2)
    f.prism('trim', put(band(w + 0.36, 9.98, w + 0.02, 9.81, 'round'), uc, 15.5), 0.0, 0.16)
    f.prism('trim', [(uc - 0.22, 25.28), (uc + 0.22, 25.28), (uc + 0.32, 25.9), (uc - 0.32, 25.9)], 0.0, 0.3)
    f.prism('trim', quad(uc - w / 2 - 0.3, 15.18, uc + w / 2 + 0.3, 15.54), 0.0, 0.3)


for k, f in enumerate(CF):
    if k == 0:
        for uc in (2.0, 6.0, 10.0, 14.0, 18.0):
            chapel_window(f, uc, 2.3)
    elif k in SEEN:
        chapel_window(f, f.L / 2, 2.0)
    if k in SEEN:
        u = 0.9
        while u < f.L - 0.9:
            if all(abs(u - p) > 0.8 for p in ((0.0, 4.0, 8.0, 12.0, 16.0, 20.0) if k == 0 else (0.0, f.L))):
                f.prism('trim', quad(u - 0.11, 29.6, u + 0.11, 30.3), -0.6, -0.14)
            u += 0.55
    f.plate('stone', quad(0.0, -0.2, f.L, CHZ), -T, 0.0)


def chapel_pier(x, y, nx, ny):
    """A buttress between the chapel's windows: its pier, the volute console on its face, its cornice block, and
    a statue standing on it over the balustrade."""
    K.relief('stone', x, y, nx, ny, -T - 0.25, 0.95, quad(-0.64, -0.2, 0.64, 28.75))
    K.relief('trim', x, y, nx, ny, -0.3, 1.1, quad(-0.76, 13.9, 0.76, 14.6))
    K.relief('trim', x, y, nx, ny, -0.3, 1.15, quad(-0.82, 28.75, 0.82, 29.35))
    K.side_prism('trim', x, y, nx, ny, 0.8, [(0.95, 20.5), (1.3, 21.2), (1.3, 25.8), (0.95, 26.6), (0.0, 26.6), (0.0, 20.5)])
    K.blob('trim', *at(x, y, nx, ny, 0.0, 1.2), 26.15, 0.34)
    K.blob('trim', *at(x, y, nx, ny, 0.0, 1.2), 21.0, 0.28)
    sx, sy = at(x, y, nx, ny, 0.0, 0.5)
    K.box('trim', sx - 0.42, sy - 0.42, sx + 0.42, sy + 0.42, 29.35, 29.8)
    statue(white_key(), sx, sy, 29.8, 2.6, math.atan2(ny, nx))


for u in (4.0, 8.0, 12.0, 16.0):
    chapel_pier(*CF[0].xy(u), 0.0, -1.0)
for k in (0, 1, 5, 6, 7, 8):
    a, b = CF[k - 1], CF[k]
    nx, ny = a.nx + b.nx, a.ny + b.ny
    ln = math.hypot(nx, ny)
    chapel_pier(CH[k][0], CH[k][1], nx / ln, ny / ln)
K.band('trim', CH, -0.2, 0.4, 0.25)
K.cornice('trim', CH, 14.6, out=0.5, h=0.6)
K.band('trim', CH, CHZ, 28.2, 0.22)
K.band('stone', CH, 28.2, 28.75, 0.07)
K.cornice('trim', CH, 29.35, out=0.85, h=0.6)
K.solid('deck', CH, CHZ, CHZ + 0.1)
K.band('trim', offset_outline(CH, -0.75), CHZ + 0.1, 29.6, 0.8)
K.band('trim', offset_outline(CH, -0.78), 30.3, 30.6, 0.86)
# the steep slate roof in courses, its polygonal apse roof, the gilded cresting, fleurs-de-lis and ribs
K.prism_x('slate', -60.15, -40.3, coursed_profile(46.8, 61.2, 29.45, 54.0, 44.4, 16, 0.15))
ap = [(7.2, 29.45)]
for k in range(16):
    t0, t1 = k / 16, (k + 1) / 16
    ap += [(7.2 * (1 - t0), 29.45 + 14.95 * t0 + 0.15), (max(0.06, 7.2 * (1 - t1)), 29.45 + 14.95 * t1)]
ap += [(0.03, 44.4), (0.03, 29.45)]
turn('slate', CHC[0], CHC[1], 0.0, ap, segs=6, closed=True, a0=math.pi / 2, a1=3 * math.pi / 2)
K.box('gilt', -60.0, 53.86, -40.3, 54.14, 44.3, 44.95)
x = -59.0
while x < -40.6:
    K.blob('gilt', x, 54.0, 45.25, 0.22, 1.6)
    K.blob('gilt', x, 53.75, 45.05, 0.13, 1.2)
    K.blob('gilt', x, 54.25, 45.05, 0.13, 1.2)
    K.blob('gilt', x, 54.0, 45.65, 0.1, 1.3)
    x += 1.65
turn('gilt', CHC[0], CHC[1], 44.3, [(0.4, 0.0), (0.22, 0.5), (0.45, 0.9), (0.16, 1.45), (0.28, 1.95), (0.05, 2.8)], segs=10)
for a in (120, 150, 180, 210, 240):
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    tube('gilt', [(CHC[0] + 7.25 * c, CHC[1] + 7.25 * s_, 29.7), (CHC[0] + 0.3 * c, CHC[1] + 0.3 * s_, 44.25)], 0.13)
    for t in (0.25, 0.5, 0.75):
        K.blob('gilt', CHC[0] + (7.25 - 6.95 * t) * c, CHC[1] + (7.25 - 6.95 * t) * s_, 29.85 + 14.5 * t, 0.2, 1.2)


# ------------------------------------------------------------------ the gardens' ground, each piece a hair higher than the last
LIFT = iter(range(10000))


def ground(role, poly, z=0.04):
    K.solid(role, poly, -0.08, z + 0.003 * next(LIFT))


BOX = [(-0.24, -0.06), (0.24, -0.06), (0.24, 0.34), (0.12, 0.5), (-0.12, 0.5), (-0.24, 0.34)]
HEDGE = [(-0.55, -0.05), (0.55, -0.05), (0.55, 2.95), (0.42, 3.3), (-0.42, 3.3), (-0.55, 2.95)]
FLOWERS = ('flowerY', 'flowerL', 'flowerW')


def topiary(x, y, h=3.0, r=0.95):
    """A clipped yew: lumpy tiers drawn in to a little ball on top."""
    for k in range(5):
        K.blob('yew', x + rng.uniform(-0.06, 0.06) * r, y + rng.uniform(-0.06, 0.06) * r, h * (0.1 + 0.19 * k), r * (1.0 - 0.17 * k), 0.72)
    K.blob('yew', x, y, h * 1.02, r * 0.26)


def flowers(line, spacing=0.7):
    pts = line + [line[0]]
    acc, k = 0.0, 0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        while acc < L:
            t = acc / L
            K.blob(FLOWERS[(k // 2) % 3], ax + (bx - ax) * t + rng.uniform(-0.1, 0.1), ay + (by - ay) * t + rng.uniform(-0.1, 0.1), 0.22,
                   rng.uniform(0.26, 0.36), 0.7)
            k += 1
            acc += spacing
        acc -= L


def pool(outline, top=0.55, water=0.33, rim=0.6):
    """A basin: its moulded marble coping, a lower step round it, and the water."""
    K.band('marble', outline, -0.08, top, rim)
    K.band('marble', offset_outline(outline, rim), -0.08, top - 0.25, 0.25)
    K.solid('water', outline, -0.08, water)


def notched(cx, cy, hw, hh, r, n=5):
    pts = []
    for px, py, a0, a1 in ((cx + hw, cy - hh, math.pi, math.pi / 2), (cx + hw, cy + hh, -math.pi / 2, -math.pi),
                           (cx - hw, cy + hh, 0.0, -math.pi / 2), (cx - hw, cy - hh, math.pi / 2, 0.0)):
        for k in range(n + 1):
            a = a0 + (a1 - a0) * k / n
            pts.append((px + r * math.cos(a), py + r * math.sin(a)))
    return pts


VASE = [(0.42, 0.0), (0.42, 0.12), (0.26, 0.22), (0.24, 0.4), (0.5, 0.65), (0.62, 0.95), (0.6, 1.2), (0.48, 1.35), (0.56, 1.42),
        (0.56, 1.52), (0.05, 1.54)]


def pedestal(x, y, h=1.4, w=1.1, role='marble'):
    K.box(role, x - w / 2 - 0.12, y - w / 2 - 0.12, x + w / 2 + 0.12, y + w / 2 + 0.12, -0.05, 0.28)
    K.box(role, x - w / 2, y - w / 2, x + w / 2, y + w / 2, 0.0, h)
    K.box(role, x - w / 2 - 0.1, y - w / 2 - 0.1, x + w / 2 + 0.1, y + w / 2 + 0.1, h, h + 0.16)
    return h + 0.16


def garden_statue(x, y, facing, h=2.3):
    statue(white_key(), x, y, pedestal(x, y), h, facing)


def garden_vase(x, y, s=1.0):
    turn('marble', x, y, pedestal(x, y), [(r * s, hh * s) for r, hh in VASE], segs=14)


def bronze_group(x, y, facing):
    """A bronze group on a basin's rim: a figure and a child on their marble plinth."""
    K.turned_box('marble', x, y, 1.0, 1.7, -0.05, 0.85, facing)
    px, py = -math.sin(facing), math.cos(facing)
    statue('nB', x + px * 0.4, y + py * 0.4, 0.85, 2.1, facing + 0.25)
    statue('mB', x - px * 0.45, y - py * 0.45, 0.85, 1.4, facing - 0.35)


# the terrace along the palace
ground('gravel', [(-88.0, 14.0), (-52.0, 14.0), (-52.0, -5.0), (52.0, -5.0), (52.0, 14.0), (88.0, 14.0), (88.0, 21.0), (47.0, 21.0), (47.0, 1.0),
                  (-47.0, 1.0), (-47.0, 21.0), (-88.0, 21.0)])
for s in (-1, 1):
    garden_vase(s * 37.5, -2.6, 1.5)

# the Water Parterre
ground('gravel', rect_m(-39.5, -23.6, 39.5, -4.9))
for s in (-1, 1):
    cx, cy, hw, hh = s * 19.75, -14.0, 15.25, 7.0
    pool(notched(cx, cy, hw, hh, 2.6), 0.55, 0.33, 0.65)
    for fx in (-0.62, -0.2, 0.2, 0.62):
        bronze_group(cx + hw * fx, cy - hh - 0.3, -math.pi / 2)
        bronze_group(cx + hw * fx, cy + hh + 0.3, math.pi / 2)
    bronze_group(cx + hw + 0.3, cy, 0.0)
    bronze_group(cx - hw - 0.3, cy, math.pi)
    x0, x1 = sorted((s * 39.5, s * 51.5))
    ground('lawn', rect_m(x0, -23.6, x1, -5.0))
    ribbon('box', rrect(x0 + 0.35, -23.25, x1 - 0.35, -5.35, 0.7), BOX, True)
    for y in (-9.0, -14.3, -19.6):
        topiary(s * 45.5, y, 3.2, 1.0)

# the Latona Fountain, its gravel round it and the horseshoe lawns lined with yews
ground('gravel', rect_m(-19.5, -48.0, 19.5, -23.4))
for s in (-1, 1):
    x0, x1 = sorted((s * 14.8, s * 19.5))
    ground('lawn', rect_m(x0, -46.8, x1, -25.0))
    ribbon('box', rrect(x0 + 0.3, -46.5, x1 - 0.3, -25.3, 0.7), BOX, True)
    y = -44.6
    while y < -26.0:
        topiary(s * 17.15, y, 3.0, 0.9)
        y += 3.6
    garden_statue(s * 17.15, -24.4, -math.pi / 2)
    garden_statue(s * 17.15, -47.6, -math.pi / 2)
LX, LY, LR, LS = 0.0, -36.0, 12.5, 9.2 / 12.5
pool(circle(LX, LY, LR, 48, LS), 0.6, 0.32, 0.7)
TIERS = [(8.0, 1.25), (6.2, 2.3), (4.5, 3.3), (2.9, 4.25)]
zb = 0.0
for k, (r, z) in enumerate(TIERS):
    turn('marble' if k % 2 == 0 else 'grey', LX, LY, 0.0, [(r - 0.7, zb), (r, zb), (r, z - 0.3), (r + 0.15, z - 0.18), (r + 0.15, z), (r - 0.7, z)],
         segs=40, sy=LS, closed=True)
    turn('water', LX, LY, 0.0, [(r - 0.65, zb), (r - 0.65, z - 0.12)], segs=40, sy=LS)
    zb = z - 0.3
turn('marble', LX, LY, 0.0, [(1.6, 4.0), (1.6, 5.0), (1.3, 5.3), (1.1, 6.0), (1.3, 6.2), (1.3, 6.4), (0.05, 6.4)], segs=16)
statue('mW', LX, LY + 0.15, 6.4, 3.2, -math.pi / 2)
statue('mW', LX - 0.85, LY - 0.25, 6.4, 1.4, -math.pi / 2 - 0.5)
statue('mW', LX + 0.85, LY - 0.25, 6.4, 1.4, -math.pi / 2 + 0.5)
# the gilded frogs and turtles spitting their arcs inwards, on the tiers and the basin's rim
for k, (r, z) in enumerate(TIERS + [(LR + 0.35, 0.6)]):
    inner = (TIERS[k + 1][0] - 0.4, TIERS[k + 1][1] - 0.1) if k < len(TIERS) - 1 else ((1.8, 5.1) if k == len(TIERS) - 1 else (8.6, 0.32))
    cnt = (16, 13, 10, 8, 28)[k]
    rr = r - 0.1 if k < len(TIERS) else r
    for i in range(cnt):
        a = 2 * math.pi * (i + 0.5 * (k % 2)) / cnt
        c, s_ = math.cos(a), LS * math.sin(a)
        K.blob('gilt', LX + rr * c, LY + rr * s_, z + 0.18, 0.28, 0.55)
        K.blob('gilt', LX + (rr - 0.25) * c, LY + (rr - 0.25) * s_, z + 0.32, 0.16, 0.8)
        jet_arc((LX + (rr - 0.38) * c, LY + (rr - 0.38) * s_, z + 0.36), (LX + inner[0] * c, LY + inner[0] * s_, inner[1]), 0.9 if k < 4 else 1.7)

# the Latona parterre: box-edged lawns, flower borders, the lizard fountains
ground('gravel', rect_m(-22.0, -58.0, 22.0, -47.9))
for s in (-1, 1):
    x0, x1 = sorted((s * 3.2, s * 20.5))
    ground('lawn', rect_m(x0, -56.8, x1, -49.2))
    ribbon('box', rrect(x0 + 0.3, -56.5, x1 - 0.3, -49.5, 0.8), BOX, True)
    flowers(rrect(x0 + 0.9, -55.9, x1 - 0.9, -50.1, 0.6, 3))
    for px in (x0 + 1.8, x1 - 1.8):
        for py in (-55.0, -51.0):
            topiary(px, py, 2.4, 0.7)
    pool(circle(s * 11.85, -53.0, 2.2, 24), 0.5, 0.3, 0.45)
    spout(s * 11.85, -53.0, 0.3, 3.4)
    K.blob('gilt', s * 11.85, -53.0, 0.45, 0.32, 0.6)
    garden_statue(s * 21.2, -49.0, -math.pi / 2)
    garden_statue(s * 21.2, -57.0, -math.pi / 2)

# the Tapis Vert, its statues and vases
ground('gravel', rect_m(-14.2, -70.6, 14.2, -57.9))
ground('lawn', rect_m(-8.0, -70.0, 8.0, -58.6))
for s in (-1, 1):
    for k, y in enumerate((-60.6, -64.3, -68.0)):
        if k % 2 == 0:
            garden_statue(s * 8.9, y, math.pi if s > 0 else 0.0)
        else:
            garden_vase(s * 8.9, y)

# the walks and allees between the bosquets, the canal's head and banks
for s in (-1, 1):
    def mx(poly):
        return [(s * x, y) for x, y in poly]
    ground('gravel', clip_m(mx(rect_m(14.0, -62.4, 100.0, -57.6))))
    ground('gravel', clip_m(mx(rect_m(51.4, -100.0, 56.0, -26.0))))
    ground('gravel', mx(rect_m(19.4, -26.6, 52.0, -23.4)))
    ground('gravel', mx(rect_m(19.4, -57.7, 24.0, -23.4)))
    ground('gravel', clip_m(mx(rect_m(17.7, -100.0, 21.6, -73.0))))
ground('gravel', rect_m(-21.6, -73.7, 21.6, -70.4))


# ------------------------------------------------------------------ the parterres before the wings: lawns round the Pyramid Fountain, broderie
def curl(x, y, a, length, k, step=0.035):
    """A scroll of box in a unit square: a line turning ever tighter as it runs."""
    pts = [(x, y)]
    s = 0.0
    while s < length:
        a += k * s * step
        x += math.cos(a) * step
        y += math.sin(a) * step
        s += step
        pts.append((x, y))
    return pts


MOTIFS = [curl(0.1, 0.88, 0.0, 1.05, -7.0), curl(0.88, 0.1, math.pi / 2, 1.05, 7.0), curl(0.4, 0.4, math.pi / 4, 0.62, 9.0),
          curl(0.02, 0.55, -0.3, 0.42, 6.0), curl(0.55, 0.02, math.pi / 2 + 0.3, 0.42, -6.0)]


def compartment(x0, y0, x1, y1, broderie):
    """A parterre's compartment: its lawn, box edging and flower border with clipped yews at the corners, and
    inside either box broderie in raised scrolls on sand or a plain lawn round a flower bed."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ground('lawn', rect_m(x0, y0, x1, y1))
    ribbon('box', rrect(x0 + 0.35, y0 + 0.35, x1 - 0.35, y1 - 0.35, 0.7), BOX, True)
    flowers(rrect(x0 + 1.15, y0 + 1.15, x1 - 1.15, y1 - 1.15, 0.6, 3))
    for px in (x0 + 1.15, x1 - 1.15):
        for py in (y0 + 1.15, y1 - 1.15):
            topiary(px, py, 2.6, 0.72)
    ribbon('box', rrect(x0 + 1.95, y0 + 1.95, x1 - 1.95, y1 - 1.95, 0.7), BOX, True)
    if broderie:
        ground('sand', rrect(x0 + 2.05, y0 + 2.05, x1 - 2.05, y1 - 2.05, 0.6))
        qx, qy = (x1 - x0) / 2 - 2.6, (y1 - y0) / 2 - 2.6
        for pts in MOTIFS:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    ribbon('box', [(cx + sx * qx * u, cy + sy * qy * v) for u, v in pts], BOX)
        ribbon('box', circle(cx, cy, 0.22 * min(qx, qy), 20), BOX, True)
    else:
        flowers(circle(cx, cy, 1.6, 16), 0.6)
        topiary(cx, cy, 3.4, 0.9)


for s in (-1, 1):
    ground('gravel', clip_m([(s * x, y) for x, y in rect_m(52.0, -26.0, 100.0, 14.1)]))
    for xa, xb in ((54.0, 67.5), (73.5, 87.0)):
        for ya, yb in ((-21.0, -8.0), (-2.0, 11.0)):
            x0, x1 = sorted((s * xa, s * xb))
            compartment(x0, ya, x1, yb, s > 0)
    fx, fy = s * 70.5, -5.0
    pool(circle(fx, fy, 3.4, 32), 0.55, 0.32, 0.55)
    if s < 0:
        turn('marble', fx, fy, 0.0, [(0.7, 0.0), (0.7, 1.4), (2.1, 1.6), (2.15, 1.9), (0.55, 1.95), (0.55, 2.6), (1.5, 2.75), (1.55, 3.0),
                                     (0.45, 3.05), (0.45, 3.5), (1.0, 3.65), (1.05, 3.9), (0.35, 3.95), (0.35, 4.3), (0.62, 4.42),
                                     (0.65, 4.6), (0.05, 4.62)], segs=16)
        for r, z in ((1.95, 1.88), (1.38, 2.96), (0.92, 3.86), (0.55, 4.56)):
            turn('water', fx, fy, z, [(r, 0.0), (r, 0.1)], segs=16)
        spout(fx, fy, 4.6, 1.6)
    else:
        turn('marble', fx, fy, 0.0, [(0.6, 0.0), (0.6, 1.0), (1.9, 1.2), (1.95, 1.45), (0.4, 1.5), (0.4, 1.8), (0.05, 1.8)], segs=16)
        turn('water', fx, fy, 1.42, [(1.75, 0.0), (1.75, 0.1)], segs=16)
        spout(fx, fy, 1.8, 3.8)


# ------------------------------------------------------------------ the bosquets: tree groups in clipped hedges, paths across to glades
BOSQ = ('#3e6c33', '#4a7a3b', '#35602f')


def centroid(poly):
    a = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        c = x0 * y1 - x1 * y0
        a += c
        cx += (x0 + x1) * c
        cy += (y0 + y1) * c
    return cx / (3 * a), cy / (3 * a)


def inside_part(ax, ay, bx, by, R=92.3):
    """The part of a segment inside the base's circle (R metres), as (t0, t1), or None."""
    ox, oy = ax - PL.ox, ay - PL.oy
    dx, dy = bx - ax, by - ay
    A, B, C = dx * dx + dy * dy, 2 * (ox * dx + oy * dy), ox * ox + oy * oy - R * R
    disc = B * B - 4 * A * C
    if disc <= 0:
        return None
    t0, t1 = max(0.0, (-B - math.sqrt(disc)) / (2 * A)), min(1.0, (-B + math.sqrt(disc)) / (2 * A))
    return (t0, t1) if t1 - t0 > 0.05 else None


def bosquet(x0, y0, x1, y1, seed, paths=True):
    poly = clip_m(rect_m(x0, y0, x1, y1))
    if len(poly) < 3:
        return
    cx, cy = centroid(poly)
    glade = paths and PL.r(cx, cy) < 84.0
    for (ax, ay), (bx, by) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        part = inside_part(ax, ay, bx, by)
        if part is None:
            continue
        L = math.hypot(bx - ax, by - ay)
        gaps = []
        if paths:
            g = (cx - ax) / (bx - ax) if abs(bx - ax) > 0.1 else (cy - ay) / (by - ay)
            gaps = [(g - 1.8 / L, g + 1.8 / L)]
        t = part[0]
        for g0, g1 in sorted(gaps) + [(part[1], part[1])]:
            e = min(g0, part[1])
            if e - t > 1.0 / L:
                ribbon('hedge', [(ax + (bx - ax) * t, ay + (by - ay) * t), (ax + (bx - ax) * e, ay + (by - ay) * e)], HEDGE)
            t = max(t, g1)
    if paths:
        ground('gravel', clip_m(rect_m(cx - 1.4, y0 + 0.6, cx + 1.4, y1 - 0.6)))
        ground('gravel', clip_m(rect_m(x0 + 0.6, cy - 1.4, x1 - 0.6, cy + 1.4)))
    if glade:
        ground('gravel', circle(cx, cy, 6.2, 28))
        pool(circle(cx, cy, 2.2, 24), 0.5, 0.3, 0.45)
        spout(cx, cy, 0.3, 2.6)
        for a in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4):
            garden_statue(cx + 4.9 * math.cos(a), cy + 4.9 * math.sin(a), a + math.pi)

    def avoid(x, y, r):
        xm, ym = to_m(x, y)
        rm = r / S
        if paths and (abs(xm - cx) < 1.6 + rm * 0.7 or abs(ym - cy) < 1.6 + rm * 0.7):
            return True
        if glade and math.hypot(xm - cx, ym - cy) < 6.6 + rm * 0.7:
            return True
        return min(xm - x0, x1 - xm, ym - y0, y1 - ym) < 1.0 + rm * 0.8
    a = abs(sum(px * qy - qx * py for (px, py), (qx, qy) in zip(poly, poly[1:] + poly[:1]))) / 2
    wood(area=[PL.xy(x, y) for x, y in poly], size=0.05, density=1.2, cap=int(a / 36.0 * 1.3) + 6, seed=seed, colours=BOSQ,
         edge=0.1, gaps=0.12, avoid=avoid)


for s in (-1, 1):
    for k, (x0, y0, x1, y1, paths) in enumerate(((24.0, -57.6, 51.4, -26.6, True), (56.0, -57.6, 100.0, -26.6, True),
                                                 (21.6, -100.0, 51.4, -62.4, True), (15.4, -70.4, 21.6, -62.4, False),
                                                 (56.0, -100.0, 100.0, -62.4, True))):
        xa, xb = sorted((s * x0, s * x1))
        bosquet(xa, y0, xb, y1, 300 + 10 * k + (5 if s > 0 else 0), paths)


# the trees behind the palace and beyond the wings' ends
def back_mask(x, y):
    xm, ym = to_m(x, y)
    return max(min(ym - 66.0, abs(xm) - 42.0), (abs(xm) - 84.0) if ym > 12.0 else -9.0, (abs(xm) - 71.0) if ym > 44.0 else -9.0) / 12.0


def keep_off(x, y, r):
    xm, ym = to_m(x, y)
    rm = r / S
    return (abs(xm) < 81.5 + rm and ym < 43.5 + rm) or (-70.0 - rm < xm < -38.0 + rm and 44.0 - rm < ym < 64.0 + rm)


wood(area=back_mask, size=0.062, density=1.0, cap=150, seed=1661, edge=0.2, gaps=0.2, avoid=keep_off)


# ------------------------------------------------------------------ the Grand Canal from the front rim, its kerbs and a rowing boat
slab('vCanal', CANAL, [PL.xy(-17.0, -73.6), PL.xy(17.0, -73.6), PL.xy(17.0, -130.0), PL.xy(-17.0, -130.0)], G - 0.004, G + 0.0004, margin=0.03)
for s in (-1, 1):
    K.solid('marble', clip_m([(s * x, y) for x, y in rect_m(17.0, -100.0, 17.7, -72.9)], 94.5), -0.08, 0.42)
K.solid('marble', rect_m(-17.7, -73.6, 17.7, -72.9), -0.08, 0.45)


def boat(x, y, a, L=6.0, W=1.8):
    c, s_ = math.cos(a), math.sin(a)

    def hull(o):
        return [(x + c * (L / 2 + o) * math.cos(t) - s_ * (W / 2 + o) * math.sin(t), y + s_ * (L / 2 + o) * math.cos(t) + c * (W / 2 + o) * math.sin(t))
                for t in (2 * math.pi * k / 24 for k in range(24))]
    K.band('hull', hull(-0.14), -0.25, 0.55, 0.14)
    K.band('hullBlue', hull(0.0), -0.25, 0.26, 0.05)
    K.solid('wood', hull(-0.14), -0.2, 0.22)
    for o in (-1.6, 0.0, 1.6):
        K.turned_box('wood', x + c * o, y + s_ * o, 0.32, W - 0.3, 0.4, 0.5, a)
    for sd in (-1, 1):
        K.turned_box('wood', x - s_ * sd * (W / 2 + 0.9), y + c * sd * (W / 2 + 0.9), 0.12, 2.8, 0.3, 0.42, a + sd * 0.35)


boat(4.8, -84.0, math.pi / 2 + 0.2)


# ------------------------------------------------------------------ visitors
K.people([(-30.0, -2.5), (-12.5, -3.0), (6.0, -2.2), (24.0, -3.4), (41.0, -2.0), (1.0, -11.0), (-1.5, -19.5), (-17.0, -25.0), (16.5, -24.8),
          (-14.0, -40.0), (13.5, -31.0), (2.0, -50.5), (-1.8, -56.0), (11.0, -61.5), (-11.2, -66.5), (-6.0, -72.0), (8.5, -71.6),
          (-70.5, -12.5), (-61.0, -5.0), (70.0, -15.5), (79.5, -4.0), (-53.7, -42.0), (53.6, -71.0), (-70.0, 17.0), (64.0, 16.5),
          (4.8, -84.0, 0.22)], PL.people_scale(exaggerate=1.5), seed=1682)

K.build(ROLES, 'v')

# the whole layout turned a little, so the garden front faces the camera and its north returns show
R = Matrix.Rotation(math.radians(-16.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('versailles')
