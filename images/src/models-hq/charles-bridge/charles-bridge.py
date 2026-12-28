# The Charles Bridge, Prague, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and seen from
# downstream: the stone bridge running nearly side-on across the tile over a band of the Vltava on seven segmental
# arches, each ring of voussoirs standing proud of the spandrels, the piers' pointed cutwaters (starlings) climbing to
# sloped hoods, the cornice under the parapets and their coping, the paired Baroque saints on their pedestals over every
# pier (the scanned statues of St John of Nepomuk, noe-3d.at, CC0, and St Cyril, matousekfoto, CC BY 4.0, in _sources/,
# in the bridge's blackened sandstone), the Gothic lamps between them, the cobbled way, people, tour boats. On the Old
# Town bank Parler's Old Town Bridge Tower: the gate passage through it under its arch of three orders, the frieze of
# coats of arms, the sculpture gallery of saints and kings in deep niches under crocketed canopies between blind
# tracery (on its east front and, so the camera sees it, on its north front too), real recessed windows with mullions
# and tracery, string courses, the corbelled gallery with its pierced parapet, the four corner turrets with crocketed
# slate spirelets and the steep slate roof in courses with its dormers, crockets and gilt finial; the street climbing to
# the gate between its parapets. At the far end on Kampa the Lesser Town Bridge Towers: the tall Gothic tower with its
# gallery, turrets and spired roof, the low Romanesque Judith Tower under its hipped roof, and the battlemented gate
# between them. The embankments are low, the river matte and level with the turf at the rim.
# Run: blender -b --factory-startup -P charles-bridge.py -- charles-bridge-1024.png 1024 charles-bridge.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *

setup(top='water')
S = 0.0215
PL = Plan(S)
K = Kit(PL)
TH = math.radians(-16.0)                  # the bridge's line on the tile: 16 degrees off the screen's level, Old Town on the left
CT, ST = math.cos(TH), math.sin(TH)
rng = random.Random(1357)


def to_tile(u, v):
    """A point in the bridge's frame (metres: u along it westwards, v across it, upstream positive) on the tile."""
    return ((u * CT - v * ST) * S, (u * ST + v * CT) * S)


def to_local(x, y):
    return ((x * CT + y * ST) / S, (-x * ST + y * CT) / S)


# ------------------------------------------------------------------ materials
VLTAVA = material('cbVltava', '#4f7e80', 0.55, vary='#5a898a', vary_scale=5, bump=0.03, bump_scale=70)
turf = bpy.data.objects['turf']
for i in range(len(turf.data.materials)):
    turf.data.materials[i] = VLTAVA                       # the river is the base's own top: matte, level with the rim
STONE = cavity(ashlar('cbStone', '#a3977f', '#91866f', '#998d77', 1.25, 0.6, S), 0.02, 0.42)
DARK = cavity(ashlar('cbStoneDark', '#8d8371', '#7b7262', '#857b6a', 1.2, 0.55, S), 0.02, 0.45)
TRIM = cavity(material('cbTrim', '#c6bba4', 0.8, vary='#b9ae97', vary_scale=1.0 / (0.6 * S), bump=0.25, bump_scale=1.0 / (0.08 * S)), 0.02, 0.5)
VOUSS = [cavity(material(f'cbVoussoir{k}', c, 0.85, vary=v, vary_scale=1.0 / (0.5 * S), bump=0.3, bump_scale=1.0 / (0.06 * S)), 0.02, 0.5)
         for k, (c, v) in enumerate((('#8f8471', '#857a68'), ('#b8ad97', '#ada28c')))]
SLATE = cavity(rubble('cbSlate', '#56606b', '#3a4048', 0.8, 0.42, S, vary='#4d5661', joint=0.1), 0.02, 0.5)
GLASS = material('cbGlass', '#3c4955', 0.4, vary='#46545f', vary_scale=1.0 / (2.0 * S))
DOOR = cavity(material('cbDoor', '#5a3d27', 0.75, vary='#4c331f', vary_scale=1.0 / (0.3 * S)), 0.02, 0.5)
IRON = material('cbIron', '#2c2c2e', 0.45, metallic=0.5)
LAMPGLASS = material('cbLampGlass', '#efe0b0', 0.35)
GILT = material('cbGilt', '#c9a24e', 0.35, metallic=0.7)
COBBLES = cavity(masonry('cbCobbles', '#8e877c', '#625d56', scale=1.0 / (0.35 * S), rough=0.88, vary='#827b70'), 0.02, 0.6)
PAVING = material('cbPaving', '#aaa398', 0.85, vary='#a0998d', vary_scale=1.0 / (3.0 * S), bump=0.15, bump_scale=1.0 / (0.1 * S))
EMBANK = ashlar('cbEmbank', '#8f887b', '#6c665d', '#857e72', 1.6, 0.7, S)
LAWN = material('cbLawn', '#6c9a45', 0.9, vary='#77a54d', vary_scale=6, bump=0.12, bump_scale=420)
SHADE = material('cbShade', '#5e574d', 0.9, vary='#544e45', vary_scale=1.0 / (0.5 * S))
SOFFIT = material('cbSoffit', '#d6ccb6', 0.85, vary='#cbc1ab', vary_scale=1.0 / (0.8 * S), bump=0.15, bump_scale=1.0 / (0.1 * S))
CARVED = material('cbCarved', '#d2c8b2', 0.7, vary='#c4baa3', vary_scale=1.0 / (0.3 * S))
SAINT = material('cbSaint', '#57514a', 0.75, vary='#4a453f', vary_scale=1.0 / (0.4 * S), bump=0.2, bump_scale=1.0 / (0.05 * S))
HULL = material('cbHull', '#f1eee6', 0.5)
CABIN = material('cbCabin', '#2f4b63', 0.5)
ROLES = {'stone': STONE, 'dark': DARK, 'trim': TRIM, 'slate': SLATE, 'glass': GLASS, 'door': DOOR, 'iron': IRON, 'lampGlass': LAMPGLASS,
         'gilt': GILT, 'cobbles': COBBLES, 'shade': SHADE, 'v0': VOUSS[0], 'v1': VOUSS[1], 'soffit': SOFFIT, 'hull': HULL, 'cabin': CABIN}

# ------------------------------------------------------------------ the plan (metres)
BANKM = 0.0108 / S                        # the banks' top above the water (a hair under the rim's most)
UE, UW = -42.0, 14.0                      # the Old Town bank's edge, Kampa's
Z0 = 4.0                                  # the way at the bridge's ends and through the gates
DZ = Z0 - 6.0                             # the towers' storeys drawn for a way at 6 m, moved down with it
SPAN, PIER, NARCH = 11.5, 4.7, 6
A0 = UE                                   # the first arch springs from the Old Town bank's edge
AW = A0 + NARCH * SPAN + (NARCH - 1) * PIER   # the west abutment's face, on Kampa
CENTRES = [A0 + SPAN / 2 + k * (SPAN + PIER) for k in range(NARCH)]
PIERS = [A0 + (k + 1) * SPAN + k * PIER + PIER / 2 for k in range(NARCH - 1)]
BODY = 5.2                                # the spandrel walls' faces
WAY = 4.75                                # the cobbled way's half width (to the parapets' inner faces)
ZS = 0.35                                 # the arches spring this high
UT, HT = -51.5, 7.0                       # the Old Town tower's middle and half width
GW, GH = 5.6, 8.6                         # the gate passages
RAMP_END = -68.5                         # where the street up to the Old Town gate meets the bank
GATE_U0, GATE_U1 = AW + 2.0, AW + 8.0     # the Lesser Town gate
RAMP_W = 68.5


def deck(u):
    """The way's height: level through the gates, rising gently to the middle of the bridge."""
    um, hl = (A0 + AW) / 2, (AW - A0) / 2
    t = (u - um) / hl
    return Z0 + 2.4 * max(0.0, 1.0 - t * t)


# ------------------------------------------------------------------ the ground: the river is the base's top, the banks low slabs
def local_poly(pts):
    return [to_tile(u, v) for u, v in pts]


BIG = 400.0
for name, u0, u1, top in (('oldTown', -BIG, UE, PAVING), ('kampa', UW, BIG, LAWN)):
    slab(f'{name}Embankment', EMBANK, local_poly([(u0, -BIG), (u1, -BIG), (u1, BIG), (u0, BIG)]), G - 0.004, G + BANKM * S - 0.002, margin=0.006)
    inset = (u0, u1 - 0.8) if u0 < 0 else (u0 + 0.8, u1)
    slab(f'{name}Bank', top, local_poly([(inset[0], -BIG), (inset[1], -BIG), (inset[1], BIG), (inset[0], BIG)]), G + BANKM * S - 0.0035, G + BANKM * S,
         margin=0.006)
slab('kampaQuay', PAVING, local_poly([(UW + 0.8, -BIG), (UW + 6.0, -BIG), (UW + 6.0, BIG), (UW + 0.8, BIG)]), G + BANKM * S - 0.003, G + BANKM * S + 0.0002,
     margin=0.006)
slab('oldTownSquare', COBBLES, local_poly([(UE - 0.8, -16.0), (-108.0, -16.0), (-108.0, 16.0), (UE - 0.8, 16.0)]), G + BANKM * S - 0.003,
     G + BANKM * S + 0.0002, margin=0.1)
CB = set(bpy.data.objects)


# ------------------------------------------------------------------ helpers: outlines, carving, openings
def outline(w, h, shape='pointed', n=8):
    """An opening's outline as (u, z) points from its foot: the foot's corners, up the right side, over the head and
    down the left (hq's window_outline order). 'pointed' is two arcs of radius 0.9 w."""
    if shape == 'rect':
        return [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, h), (-w / 2, h)]
    if shape == 'round':
        zs = max(0.0, h - w / 2)
        return [(-w / 2, 0.0), (w / 2, 0.0)] + [(w / 2 * math.cos(math.pi * k / n), zs + w / 2 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    R = 0.9 * w
    c = w / 2 - R
    rise = math.sqrt(R * R - c * c)
    zs = max(0.0, h - rise)
    top = math.acos(-c / R)
    right = [(c + R * math.cos(top * k / n), zs + R * math.sin(top * k / n)) for k in range(n + 1)]
    left = [(-u, z) for u, z in reversed(right[:-1])]
    return [(-w / 2, 0.0), (w / 2, 0.0)] + right + left


def spring(w, h, shape):
    if shape == 'rect':
        return h
    if shape == 'round':
        return max(0.0, h - w / 2)
    R = 0.9 * w
    c = w / 2 - R
    return max(0.0, h - math.sqrt(R * R - c * c))


def band(wo, ho, wi, hi, shape, z):
    o, i = outline(wo, ho, shape), outline(wi, hi, shape)
    return [(a, z + b) for a, b in [o[1]] + o[2:] + [o[0], i[0]] + list(reversed(i[2:])) + [i[1]]]


def head(wo, ho, wi, hi, shape, z):
    """Only an arch's head between two outlines (a hood mould)."""
    o, i = outline(wo, ho, shape), outline(wi, hi, shape)
    return [(a, z + b) for a, b in o[2:] + list(reversed(i[2:]))]


def at(z, pts):
    return [(a, z + b) for a, b in pts]


def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


CARVE = {}


def wall_solid(name, mat, outline_xy, z0, z1):
    rec = CARVE.setdefault(name, [bmesh.new(), bmesh.new(), mat])
    PL.solid(rec[0], outline_xy, z0, z1)


def wall_prism(name, mat, front, back):
    """A carved solid from two loops of (x, y, z) metre points."""
    rec = CARVE.setdefault(name, [bmesh.new(), bmesh.new(), mat])
    bm = rec[0]
    add_prism(bm, [bm.verts.new(PL.p(*q)) for q in front], [bm.verts.new(PL.p(*q)) for q in back])


def hole(name, x, y, nx, ny, z, pts, depth, out=0.6):
    """A cutter through a carved wall: the (u, z-from-foot) outline from `out` metres before its face to `depth` into it."""
    bm = CARVE[name][1]
    add_prism(bm, [bm.verts.new(PL.p(x - ny * a + nx * out, y + nx * a + ny * out, z + b)) for a, b in pts],
              [bm.verts.new(PL.p(x - ny * a - nx * depth, y + nx * a - ny * depth, z + b)) for a, b in pts])


def carve_all():
    """Each carved wall built and its openings cut into it (a boolean difference), so every window, door, niche and
    blind panel is a real recess with its reveals in the wall's own stone."""
    for name, (bm, cuts, mat) in CARVE.items():
        ob = finish(name, bm, mat, smooth_sides=False)
        if not cuts.faces:
            cuts.free()
            continue
        bmesh.ops.recalc_face_normals(cuts, faces=cuts.faces)
        me = bpy.data.meshes.new(name + 'Cutter')
        cuts.to_mesh(me)
        cuts.free()
        co = bpy.data.objects.new(name + 'Cutter', me)
        bpy.context.scene.collection.objects.link(co)
        mod = ob.modifiers.new('carve', 'BOOLEAN')
        mod.operation = 'DIFFERENCE'
        mod.solver = 'EXACT'
        mod.object = co
        bpy.context.view_layer.update()
        new = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        ob.modifiers.clear()
        old = ob.data
        ob.data = new
        bpy.data.meshes.remove(old)
        if not ob.data.materials:
            ob.data.materials.append(mat)
        for p in ob.data.polygons:
            p.material_index = 0
            p.use_smooth = False
        bpy.data.objects.remove(co, do_unlink=True)
        bpy.data.meshes.remove(me)


def opening(wall, x, y, nx, ny, u, z, w, h, shape='pointed', depth=0.8, kind='glass', lights=1, frame=0.32, hood=True, sill=True):
    """A real opening cut `depth` metres into a carved wall at (x, y) (its face, normal (nx, ny)), u metres along it: the
    glass (or a door, or the wall itself for a niche or blind tracery) set back at the recess's foot, mullions and
    tracery standing in the recess, a moulded frame standing proud round it, a hood mould over its head, a sill."""
    cx, cy = x - ny * u, y + nx * u
    hole(wall, cx, cy, nx, ny, z, outline(w, h, shape), depth)
    if kind in ('glass', 'door', 'shade'):
        K.relief(kind, cx, cy, nx, ny, -depth - 0.15, -depth + 0.05, at(z - 0.03, outline(w + 0.12, h + 0.06, shape)))
    if kind == 'door':
        for s_ in (-1.0, 1.0):
            K.relief('iron', cx, cy, nx, ny, -depth, -depth + 0.1, quad(s_ * w * 0.3 - 0.04, z + 0.3, s_ * w * 0.3 + 0.04, z + spring(w, h, shape) - 0.1))
        K.relief('iron', cx, cy, nx, ny, -depth, -depth + 0.1, quad(-0.05, z, 0.05, z + h - 0.1))
    if frame:
        K.relief('trim', cx, cy, nx, ny, -0.12, 0.2, band(w + 2 * frame, h + frame, w - 0.06, h - 0.03, shape, z))
    if hood:
        wo, ho = w + 2 * frame, h + frame
        K.relief('trim', cx, cy, nx, ny, -0.12, 0.36, head(wo + 0.45, ho + 0.28, wo + 0.05, ho + 0.05, shape, z))
        zs = z + spring(wo + 0.25, ho + 0.16, shape)
        for s_ in (-1.0, 1.0):
            uu = s_ * (wo / 2 + 0.13)
            K.relief('trim', cx, cy, nx, ny, -0.12, 0.36, quad(uu - 0.16, zs - 0.45, uu + 0.16, zs + 0.03))
    if sill:
        hw = w / 2 + frame + 0.15
        K.relief('trim', cx, cy, nx, ny, -0.12, 0.4, quad(-hw, z - 0.3, hw, z + 0.02))
    zs = spring(w, h, shape)
    back = -depth - 0.05
    if lights >= 2:
        n = lights
        for k in range(1, n):
            uu = -w / 2 + w * k / n
            K.relief('trim', cx, cy, nx, ny, back, -0.1, quad(uu - 0.09, z, uu + 0.09, z + zs + 0.25))
        lw = w / n
        lh = zs + 0.55 * lw
        for k in range(n):
            uu = -w / 2 + lw * (k + 0.5)
            K.relief('trim', cx - ny * uu, cy + nx * uu, nx, ny, back, -0.1, band(lw + 0.02, lh, lw - 0.24, lh - 0.14, 'pointed', z))
        if shape != 'rect' and h - lh > 0.5:
            r = min(0.3 * w, (h - lh) * 0.42)
            zc = z + lh + (h - lh) * 0.42
            ring(cx, cy, nx, ny, back, -0.1, zc, r, r - 0.14)


def ring(x, y, nx, ny, d0, d1, zc, r_out, r_in, n=10):
    for a0 in (0.0, math.pi):
        pts = [(r_out * math.cos(a0 + math.pi * k / n), zc + r_out * math.sin(a0 + math.pi * k / n)) for k in range(n + 1)]
        pts += [(r_in * math.cos(a0 + math.pi * k / n), zc + r_in * math.sin(a0 + math.pi * k / n)) for k in range(n, -1, -1)]
        K.relief('trim', x, y, nx, ny, d0, d1, pts)


def canopy(x, y, nx, ny, u, z, w, rise, d=0.55):
    """A niche's canopy: a crocketed gablet over its head between two little pinnacles."""
    cx, cy = x - ny * u, y + nx * u
    K.relief('trim', cx, cy, nx, ny, -0.12, d, [(-w / 2 - 0.15, z), (w / 2 + 0.15, z), (0.0, z + rise)])
    K.relief('trim', cx, cy, nx, ny, -0.12, d - 0.15, quad(-w / 2 - 0.15, z - 0.25, w / 2 + 0.15, z + 0.02))
    for t in (0.25, 0.5, 0.75):
        for s_ in (-1.0, 1.0):
            uu = s_ * (w / 2 + 0.15) * (1 - t)
            K.blob('trim', cx - ny * uu + nx * (d - 0.1), cy + nx * uu + ny * (d - 0.1), z + rise * t + 0.18, 0.2)
    K.blob('trim', cx + nx * (d - 0.1), cy + ny * (d - 0.1), z + rise + 0.25, 0.26, 1.6)
    for s_ in (-1.0, 1.0):
        uu = s_ * (w / 2 + 0.35)
        px, py = cx - ny * uu + nx * 0.2, cy + nx * uu + ny * 0.2
        K.relief('trim', px, py, nx, ny, -0.12, 0.42, quad(-0.17, z - 3.0, 0.17, z + rise * 0.6))
        K.relief('trim', px, py, nx, ny, -0.12, 0.42, [(-0.2, z + rise * 0.6), (0.2, z + rise * 0.6), (0.0, z + rise * 0.6 + 1.1)])


def shield(x, y, nx, ny, u, z, w=0.9, h=1.15):
    """A coat of arms: a heater shield standing in its sunk square panel."""
    cx, cy = x - ny * u, y + nx * u
    hole_pts = quad(-w / 2 - 0.2, 0.0, w / 2 + 0.2, h + 0.3)
    return cx, cy, hole_pts, [(-w / 2, z + h), (w / 2, z + h), (w / 2, z + h * 0.5), (w * 0.3, z + h * 0.15), (0.0, z), (-w * 0.3, z + h * 0.15),
                              (-w / 2, z + h * 0.5)]


def string(outline_xy, z, out=0.42, h=0.48):
    K.band('trim', outline_xy, z - h / 2, z + h / 2, out)


def oct_pts(cx, cy, r, a0=math.pi / 8):
    return [(cx + r * math.cos(a0 + k * math.pi / 4), cy + r * math.sin(a0 + k * math.pi / 4)) for k in range(8)]


def plinth4(cx, cy, hw, hd, z0, h, out, gaps=None):
    """A tower's plinth, a moulded step round its foot, left open where a door stands (gaps: (face, u0, u1))."""
    for face, (fx, fy, nx, ny, half) in enumerate(((cx - hw, cy, -1.0, 0.0, hd), (cx, cy - hd, 0.0, -1.0, hw), (cx + hw, cy, 1.0, 0.0, hd),
                                                     (cx, cy + hd, 0.0, 1.0, hw))):
        spans = [(-half - out, half + out)]
        for g in (gaps or ()):
            if g[0] == face:
                spans = [s for a, b in spans for s in ((a, min(b, g[1])), (max(a, g[2]), b)) if s[1] - s[0] > 0.05]
        for a, b in spans:
            K.relief('trim', fx, fy, nx, ny, -0.1, out, quad(a, z0 - 0.2, b, z0 + h))
            K.relief('trim', fx, fy, nx, ny, -0.1, out * 0.5, quad(a, z0 + h - 0.01, b, z0 + h + 0.2))


# ------------------------------------------------------------------ roofs of slates in courses, spires, turrets
def courses_roof(role, cx, cy, hw, hd, z0, z1, n=16, lip=0.16, sides=4, a0=math.pi / 4):
    """A steep roof of slates in courses, each course's foot standing out over the one above it: a pyramid or a hipped
    roof (sides=4, hw x hd at its eaves) or an octagonal spire (sides=8, hw its radius). The last course ends in a point."""
    bm = K.bm(role)

    def ring_at(t, grow, z):
        if sides == 4:
            r = max(0.0, hw - hd)
            ww, dd = r + (hw - r) * (1 - t) + grow, hd * (1 - t) + grow
            return [bm.verts.new(PL.p(cx + sx * ww, cy + sy * dd, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        rr = hw * (1 - t) + grow
        return [bm.verts.new(PL.p(px, py, z)) for px, py in oct_pts(cx, cy, rr / math.cos(math.pi / 8), a0)]

    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        za, zb = z0 + (z1 - z0) * t0, z0 + (z1 - z0) * t1
        if k == n - 1:
            base = ring_at(t0, lip, za)
            tip = bm.verts.new(PL.p(cx, cy, z1))
            if sides == 4 and hw - hd > 0.01:
                tip2 = bm.verts.new(PL.p(cx + (hw - hd), cy, z1))
                tip = bm.verts.new(PL.p(cx - (hw - hd), cy, z1))
                bm.faces.new((base[0], base[1], tip2, tip))
                bm.faces.new((base[1], base[2], tip2))
                bm.faces.new((base[2], base[3], tip, tip2))
                bm.faces.new((base[3], base[0], tip))
            else:
                for j in range(len(base)):
                    bm.faces.new((base[j], base[(j + 1) % len(base)], tip))
            bm.faces.new(list(reversed(base)))
        else:
            add_prism(bm, ring_at(t0, lip, za), ring_at(t1 + 0.004, 0.0, zb + 0.04))


def hip_crockets(cx, cy, hw, hd, z0, z1, n=5, r=0.28, role='trim'):
    rr = max(0.0, hw - hd)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        for k in range(1, n + 1):
            t = k / (n + 1)
            K.blob(role, cx + sx * (rr + (hw - rr) * (1 - t)), cy + sy * hd * (1 - t), z0 + (z1 - z0) * t + 0.2, r)


def finial(cx, cy, z, k=1.0):
    K.blob('gilt', cx, cy, z + 0.35 * k, 0.42 * k)
    K.blob('gilt', cx, cy, z + 1.0 * k, 0.24 * k, 1.4)
    bmesh.ops.create_cone(K.bm('gilt'), cap_ends=True, segments=6, radius1=0.1 * k * S, radius2=0.0, depth=2.2 * k * S,
                          matrix=Matrix.Translation(PL.p(cx, cy, z + 2.1 * k)))


def spirelet(cx, cy, z0, r, h, crockets=True):
    """An octagonal spirelet of slates in courses, crockets up its edges and a gilt finial."""
    K.solid('trim', oct_pts(cx, cy, (r + 0.18) / math.cos(math.pi / 8)), z0 - 0.35, z0 + 0.02)
    courses_roof('slate', cx, cy, r, r, z0, z0 + h, n=max(6, int(h / 0.9)), lip=0.1, sides=8)
    if crockets:
        for j in range(8):
            a = j * math.pi / 4
            for t in (0.3, 0.55, 0.78):
                rr = r * (1 - t) / math.cos(math.pi / 8)
                K.blob('trim', cx + rr * math.cos(a + math.pi / 8), cy + rr * math.sin(a + math.pi / 8), z0 + h * t, 0.17)
    finial(cx, cy, z0 + h - 0.2, 0.7)


def turret(name, cx, cy, r, z0, z1, spire_h, corbel=0.0, slits=()):
    """A corner turret: corbelled out from the wall below (when `corbel`), its octagonal shaft with slit windows cut into
    its outward faces, a moulded ring at its head, and its spirelet."""
    if corbel:
        for k in range(4):
            rr = r * (0.35 + 0.65 * (k + 1) / 4)
            K.solid('trim', oct_pts(cx, cy, rr / math.cos(math.pi / 8)), z0 - corbel * (1 - k / 4), z0 - corbel * (1 - (k + 1) / 4) + 0.02)
    wall_solid(name, STONE, oct_pts(cx, cy, r / math.cos(math.pi / 8)), z0, z1)
    for zr in (z0 + 0.15, z1 - 0.1):
        K.solid('trim', oct_pts(cx, cy, (r + 0.2) / math.cos(math.pi / 8)), zr - 0.2, zr + 0.2)
    for a, zz in slits:
        nx, ny = math.cos(a), math.sin(a)
        opening(name, cx + nx * r, cy + ny * r, nx, ny, 0.0, zz, 0.42, 1.4, 'pointed', depth=0.4, kind='glass', frame=0.12, hood=False, sill=False)
    spirelet(cx, cy, z1, r + 0.1, spire_h)


def dormer(cx, cy, nx, ny, d_face, z, w=1.5, h=2.0, name='dormer'):
    """A gabled dormer standing out of a roof: its front wall with a real window cut into it, its slated roof, a finial."""
    tx, ty = -ny, nx
    front, back = d_face, d_face - 3.0
    gable = w * 0.55 + 0.4
    prof = [(-w / 2 - 0.35, z - 0.3), (w / 2 + 0.35, z - 0.3), (w / 2 + 0.35, z + h + 0.2), (0.0, z + h + 0.2 + gable), (-w / 2 - 0.35, z + h + 0.2)]

    def pt(dd, a, zz):
        return (cx + nx * dd + tx * a, cy + ny * dd + ty * a, zz)
    wall_prism(name, STONE, [pt(front, a, zz) for a, zz in prof], [pt(back, a, zz) for a, zz in prof])
    opening(name, cx + nx * front, cy + ny * front, nx, ny, 0.0, z, w, h, 'pointed', depth=0.45, kind='glass', lights=1, frame=0.15, hood=False,
            sill=True)
    hw = w / 2 + 0.65
    rz = z + h + 0.15
    bm = K.bm('slate')
    for s_ in (-1.0, 1.0):
        pts = [pt(front + 0.35, 0.0, rz + gable + 0.25), pt(front + 0.35, s_ * hw, rz - 0.15), pt(back, s_ * hw, rz - 0.15), pt(back, 0.0, rz + gable + 0.25)]
        lo = [bm.verts.new(PL.p(*q)) for q in pts]
        hi = [bm.verts.new(PL.p(q[0], q[1], q[2] - 0.25)) for q in pts]
        add_prism(bm, lo, hi)
    K.blob('trim', *pt(front + 0.3, 0.0, rz + gable + 0.6)[:2], rz + gable + 0.6, 0.25, 1.5)


# ------------------------------------------------------------------ the statues
def statue_mesh(folder, cut, turn, height):
    """A scanned statue and its pedestal, cut from the ground it was scanned on, turned to face -y, stood `height` metres
    tall at the origin and thinned to a light mesh every copy shares."""
    src = import_model(folder, folder + 'Source')
    stand_sourced(src, cut=cut, turn=turn, height=height * S, z=0.0, mat=SAINT, report=False)
    mod = src.modifiers.new('decimate', 'DECIMATE')
    mod.ratio = min(1.0, 40000.0 / len(src.data.polygons))
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(src.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(src, do_unlink=True)
    for p in me.polygons:
        p.use_smooth = True
    return me


SAINTS = [statue_mesh('nepomuk', 0.0, 0.0, 1.0), statue_mesh('st-cyril', 0.05, 180.0, 1.0)]
FIGURES = []


def saint(x, y, z, h, facing, k, flip=False, mat=None):
    """A saint `h` metres tall standing at (x, y, z), turned by `facing` from facing -y; `mat` paints this one alone."""
    ob = bpy.data.objects.new(f'saint{len(FIGURES)}', SAINTS[k % 2])
    bpy.context.scene.collection.objects.link(ob)
    if mat is not None:
        ob.material_slots[0].link = 'OBJECT'
        ob.material_slots[0].material = mat
    m = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(facing, 4, 'Z') @ Matrix.Scale(h, 4)
    if flip:
        m = m @ Matrix.Scale(-1, 4, Vector((1, 0, 0)))
    ob.matrix_world = m
    FIGURES.append(ob)


# ------------------------------------------------------------------ the bridge
def arch_pts(c, zc, n=18, grow=0.0):
    """A segmental arch's soffit over span SPAN centred at c, its crown at zc, springing at ZS (grown out by `grow`)."""
    rise = zc - ZS
    R = ((SPAN / 2) ** 2 + rise ** 2) / (2 * rise)
    zr = zc - R
    a = math.asin((SPAN / 2) / R)
    return [(c + (R + grow) * math.sin(-a + 2 * a * k / n), zr + (R + grow) * math.cos(-a + 2 * a * k / n)) for k in range(n + 1)], R, zr, a


U_START, U_END = UT + HT - 0.3, GATE_U0 + 0.4
prof = [(U_START, -1.0)]
for c in CENTRES:
    pts, *_ = arch_pts(c, deck(c) - 1.75)
    prof += [(c - SPAN / 2, -1.0)] + pts + [(c + SPAN / 2, -1.0)]
prof.append((U_END, -1.0))
tops = [U_END - (U_END - U_START) * k / 80 for k in range(81)]
prof += [(u, deck(u) - 0.1) for u in tops]
K.prism_y('stone', -BODY, BODY, prof)

# the arch rings: voussoirs long and short in turn, standing proud on both faces, a hair inside the soffit
for k, c in enumerate(CENTRES):
    zc = deck(c) - 1.75
    _, R, zr, a = arch_pts(c, zc)
    nv = int(2 * a * R / 0.75)
    for j in range(nv):
        a0 = -a + 2 * a * j / nv + 0.004
        a1 = -a + 2 * a * (j + 1) / nv - 0.004
        ro = R + (1.05 if j % 2 else 0.8)
        quad_pts = [(c + (R - 0.03) * math.sin(a0), zr + (R - 0.03) * math.cos(a0)), (c + (R - 0.03) * math.sin(a1), zr + (R - 0.03) * math.cos(a1)),
                    (c + ro * math.sin(a1), zr + ro * math.cos(a1)), (c + ro * math.sin(a0), zr + ro * math.cos(a0))]
        for sv in (-1.0, 1.0):
            pts = quad_pts if sv < 0 else [(-uu, zz) for uu, zz in quad_pts]
            K.relief('v0' if (j + k) % 2 else 'v1', 0.0, sv * BODY, 0.0, sv, -0.15, 0.14, pts)
    # the keystone, a little taller
    for sv in (-1.0, 1.0):
        pts = [(c - 0.45, zc - 0.05), (c + 0.45, zc - 0.05), (c + 0.55, zc + 1.25), (c - 0.55, zc + 1.25)]
        if sv > 0:
            pts = [(-uu, zz) for uu, zz in pts]
        K.relief('trim', 0.0, sv * BODY, 0.0, sv, -0.15, 0.22, pts)

# the arches' soffits lined in a lighter stone, so the barrels in shadow under the bridge don't go black
for c in CENTRES:
    zc = deck(c) - 1.75
    outer = arch_pts(c, zc, 24, 0.02)[0]
    inner = arch_pts(c, zc, 24, -0.04)[0]
    K.prism_y('soffit', -BODY + 0.16, BODY - 0.16, outer + list(reversed(inner)))


def tri_solid(role, base_a, base_b, apex, z0, z1):
    bm = K.bm(role)
    tri = [base_a, base_b, apex]
    add_prism(bm, [bm.verts.new(PL.p(x, y, z0)) for x, y in tri], [bm.verts.new(PL.p(x, y, z1)) for x, y in tri])


def hood(role, base_a, base_b, apex, z0, z1):
    """A cutwater's sloped hood: from its point at z0 up to its back edge on the bridge's face at z1."""
    bm = K.bm(role)
    A = bm.verts.new(PL.p(*apex, z0))
    B1, B2 = bm.verts.new(PL.p(*base_a, z0)), bm.verts.new(PL.p(*base_b, z0))
    C1, C2 = bm.verts.new(PL.p(*base_a, z1)), bm.verts.new(PL.p(*base_b, z1))
    for f in ((A, B2, B1), (B1, B2, C2, C1), (A, B1, C1), (A, C2, B2), (A, C1, C2)):
        bm.faces.new(f)


# the piers' cutwaters on both faces (in the river): a big pointed starling to a sloped hood, a narrower buttress above
for k, p in enumerate(PIERS):
    land = p + PIER / 2 > UW
    for sv in (-1.0, 1.0):
        if land:
            continue
        hw = PIER / 2 - 0.1
        a, b = (p - hw, sv * (BODY - 0.4)), (p + hw, sv * (BODY - 0.4))
        tri_solid('dark', a, b, (p, sv * (BODY + 3.6)), -1.0, 2.2)
        hood('dark', a, b, (p, sv * (BODY + 3.6)), 2.2, 3.7)
        K.solid('trim', [(p - hw - 0.15, sv * (BODY - 0.4)), (p + hw + 0.15, sv * (BODY - 0.4)), (p, sv * (BODY + 3.95))], 2.0, 2.25)
        ztop = deck(p) - 0.95
        hw2 = PIER / 2 - 0.8
        a2, b2 = (p - hw2, sv * (BODY - 0.3)), (p + hw2, sv * (BODY - 0.3))
        tri_solid('stone', a2, b2, (p, sv * (BODY + 1.4)), 2.0, ztop - 1.0)
        hood('stone', a2, b2, (p, sv * (BODY + 1.4)), ztop - 1.0, ztop)

# the cornice under the parapets, the parapets and their coping, the cobbled way
for sv in (-1.0, 1.0):
    def strip_y(role, v0, v1, lo, hi, u0=U_START + 0.3, u1=U_END - 0.4, n=80):
        us = [u0 + (u1 - u0) * k / n for k in range(n + 1)]
        pts = [(u, deck(u) + lo) for u in us] + [(u, deck(u) + hi) for u in reversed(us)]
        K.prism_y(role, v0, v1, pts)
    strip_y('trim', sv * (BODY - 0.2), sv * (BODY + 0.38), -0.95, -0.62)
    strip_y('trim', sv * (BODY - 0.2), sv * (BODY + 0.24), -1.25, -0.94)
    strip_y('stone', sv * (WAY - 0.05), sv * (BODY + 0.05), -0.25, 1.05)
    strip_y('trim', sv * (WAY - 0.18), sv * (BODY + 0.2), 1.02, 1.3)
K.prism_y('cobbles', -WAY, WAY, [(u, deck(u) - 0.35) for u in tops[::-1]] + [(u, deck(u)) for u in tops])

# the saints on pedestals over every pier, facing each other across the way; the Gothic lamps over the crowns
for k, p in enumerate(PIERS):
    for j, sv in enumerate((-1.0, 1.0)):
        z = deck(p) + 1.28
        K.box('trim', p - 1.25, sv * (BODY - 0.3) - 0.9, p + 1.25, sv * (BODY - 0.3) + 0.9, z - 0.02, z + 0.35)
        K.box('stone', p - 1.0, sv * (BODY - 0.3) - 0.72, p + 1.0, sv * (BODY - 0.3) + 0.72, z + 0.3, z + 1.9)
        K.box('trim', p - 1.2, sv * (BODY - 0.3) - 0.85, p + 1.2, sv * (BODY - 0.3) + 0.85, z + 1.85, z + 2.15)
        saint(p, sv * (BODY - 0.3), z + 2.1, 5.2, 0.0 if sv > 0 else math.pi, k + j, flip=bool((k + j) % 2))


def gothic_lamp(x, y, z):
    """A Gothic lamp: its iron post on a stepped foot, the lantern of glass in its iron frame, a crown and a finial."""
    K.solid('iron', oct_pts(x, y, 0.32), z, z + 0.35)
    K.solid('iron', oct_pts(x, y, 0.13), z + 0.3, z + 3.2)
    K.solid('iron', oct_pts(x, y, 0.22), z + 1.2, z + 1.4)
    K.solid('iron', oct_pts(x, y, 0.32, 0.0), z + 3.15, z + 3.3)
    K.solid('lampGlass', oct_pts(x, y, 0.3, 0.0), z + 3.3, z + 4.2)
    for j in range(8):
        a = j * math.pi / 4
        K.box('iron', x + 0.31 * math.cos(a) - 0.03, y + 0.31 * math.sin(a) - 0.03, x + 0.31 * math.cos(a) + 0.03, y + 0.31 * math.sin(a) + 0.03,
              z + 3.3, z + 4.2)
    K.solid('iron', oct_pts(x, y, 0.42, 0.0), z + 4.2, z + 4.35)
    bmesh.ops.create_cone(K.bm('iron'), cap_ends=True, segments=8, radius1=0.38 * S, radius2=0.0, depth=0.9 * S,
                          matrix=Matrix.Translation(PL.p(x, y, z + 4.8)))
    K.blob('iron', x, y, z + 5.35, 0.12, 1.6)


for c in CENTRES:
    for sv in (-1.0, 1.0):
        gothic_lamp(c, sv * (BODY - 0.25), deck(c) + 1.28)


# ------------------------------------------------------------------ a square Gothic tower with everything a model's tower needs
def tower_core(name, cx, cy, hw, hd, z0, z1, gate=None):
    """A tower's carved shaft, its plinth and the gate passage through it along u (gate=(w, h, foot))."""
    wall_solid(name, STONE, [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx + hw, cy + hd), (cx - hw, cy + hd)], z0, z1)
    if gate:
        w, h, foot = gate
        hole(name, cx - hw, cy, -1.0, 0.0, foot - 0.3, outline(w, h + 0.3, 'pointed'), 2 * hw + 1.2)
        K.box('cobbles', cx - hw + 0.05, cy - w / 2 - 0.05, cx + hw - 0.05, cy + w / 2 + 0.05, foot - 0.5, foot - 0.015)
        for sx in (-1.0, 1.0):
            fx = cx + sx * hw
            for kk, (st, d1) in enumerate(((0.45, 0.24), (0.9, 0.44), (1.35, 0.64))):
                K.relief('trim' if kk != 1 else 'stone', fx, cy, sx, 0.0, -0.15, d1,
                         band(w + 2 * st, h + st, w + 2 * (st - 0.45) - (0.06 if kk == 0 else 0.0), h + st - 0.45 - (0.03 if kk == 0 else 0.0), 'pointed',
                              foot - 0.2))


def gallery(name, cx, cy, hw, hd, z, turret_r=1.25, turret_h=5.2, spire_h=7.0, slits=True):
    """The corbel table, the gallery walk round the roof's foot and its parapet pierced with little pointed openings, and
    a turret at each corner."""
    ol = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx + hw, cy + hd), (cx - hw, cy + hd)]
    for (ax, ay), (bx, by) in zip(ol, ol[1:] + ol[:1]):
        ln = math.hypot(bx - ax, by - ay)
        nx, ny = (by - ay) / ln, -(bx - ax) / ln     # the outline runs anticlockwise: outward is to its right
        n = int(ln / 1.15)
        for k in range(1, n):
            t = k / n
            px, py = ax + (bx - ax) * t, ay + (by - ay) * t
            K.side_prism('trim', px, py, nx, ny, 0.45, [(-0.2, z - 0.85), (0.45, z - 0.85), (0.45, z - 0.45), (0.95, z - 0.45), (0.95, z + 0.02),
                                                        (-0.2, z + 0.02)])
    K.band('trim', ol, z, z + 0.45, 1.15)
    po = offset_outline(ol, 1.15)
    pi = offset_outline(ol, 0.8)
    for j in range(4):
        (ax, ay), (bx, by) = po[j], po[(j + 1) % 4]
        (ix, iy), (jx, jy) = pi[j], pi[(j + 1) % 4]
        pname = f'{name}Parapet{j}'
        wall_prism(pname, STONE, [(ax, ay, z + 0.4), (bx, by, z + 0.4), (jx, jy, z + 0.4), (ix, iy, z + 0.4)],
                   [(ax, ay, z + 1.75), (bx, by, z + 1.75), (jx, jy, z + 1.75), (ix, iy, z + 1.75)])
        ln = math.hypot(bx - ax, by - ay)
        nx, ny = (by - ay) / ln, -(bx - ax) / ln
        mx, my = (ax + bx) / 2, (ay + by) / 2
        if (mx - cx) * nx + (my - cy) * ny < 0:
            nx, ny = -nx, -ny
        n = int((ln - 3.2) / 0.95)
        for k in range(n):
            uu = -(ln - 3.2) / 2 + (ln - 3.2) * (k + 0.5) / n
            hole(pname, mx, my, nx, ny, z + 0.62, [(uu + a, b) for a, b in outline(0.56, 0.9, 'pointed')], 0.9)
        K.relief('trim', mx, my, nx, ny, -0.45, 0.08, quad(-ln / 2, z + 1.7, ln / 2, z + 1.94))
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        tx, ty = cx + sx * (hw + 0.75), cy + sy * (hd + 0.75)
        a_out = math.atan2(sy, sx)
        sl = ((a_out - math.pi / 4, z + 1.9), (a_out + math.pi / 4, z + 1.9)) if slits else ()
        turret(f'{name}Turret{sx}{sy}', tx, ty, turret_r, z - 0.2, z + turret_h, spire_h, corbel=2.4, slits=sl)
    return ol


def main_roof(name, cx, cy, hw, hd, z, rise, dormers=True, k_finial=1.3):
    courses_roof('slate', cx, cy, hw, hd, z, z + rise, n=int(rise / 0.95), lip=0.17)
    hip_crockets(cx, cy, hw, hd, z, z + rise, n=6, r=0.27)
    finial(cx + 0.0, cy, z + rise - 0.3, k_finial)
    if dormers:
        for nx, ny in ((-1.0, 0.0), (0.0, -1.0), (1.0, 0.0), (0.0, 1.0)):
            zd = z + rise * 0.22
            half = hw if nx else hd
            d_face = half * (1 - (zd - z) / rise) + 0.15
            dormer(cx, cy, nx, ny, d_face, zd + 0.3, w=1.3, h=1.9, name=f'{name}Dormer{nx}{ny}')


# ------------------------------------------------------------------ the Old Town Bridge Tower
OTB = BANKM - 0.35
ZW = 38.4 + DZ                                    # its walls' head, where the corbel table carries the gallery
tower_core('otShaft', UT, 0.0, HT, HT, OTB, ZW + 0.5, gate=(GW, GH, Z0))
OT_OL = [(UT - HT, -HT), (UT + HT, -HT), (UT + HT, HT), (UT - HT, HT)]
plinth4(UT, 0.0, HT, HT, OTB, 1.6, 0.35, gaps=((1, -5.0, -2.2),))
SC = [17.1 + DZ, 19.5 + DZ, 27.3 + DZ, 34.1 + DZ]
for zz in SC:
    string(OT_OL, zz)
NICHES1 = [(0.0, 2.3, 5.4), (-3.7, 2.0, 5.0), (3.7, 2.0, 5.0)]
NICHES2 = [(-3.1, 2.0, 4.6), (3.1, 2.0, 4.6)]


def sculpture_front(fx, fy, nx, ny, k0):
    """The tower's sculpture front, its face's middle at (fx, fy) and outward normal (nx, ny): the frieze of arms in sunk
    panels, the lower gallery of three canopied niches between blind tracery, the upper pair of niches about a tall
    window, the blind arcade at its head, and the figures standing in every niche on their corbels."""
    tx, ty = -ny, nx
    facing = math.atan2(nx, -ny)
    for k in range(9):
        cx_, cy_, hp, sh = shield(fx, fy, nx, ny, -5.6 + 1.4 * k, 17.45 + DZ)
        hole('otShaft', cx_, cy_, nx, ny, 17.25 + DZ, hp, 0.3)
        K.relief('trim', cx_, cy_, nx, ny, -0.35, -0.08, sh)
    for row, z in ((NICHES1, 20.0 + DZ), (NICHES2, 27.8 + DZ)):
        for j, (uu, w, h) in enumerate(row):
            opening('otShaft', fx, fy, nx, ny, uu, z, w, h, 'pointed', depth=1.2, kind='shade', frame=0.26, hood=False, sill=False)
            canopy(fx, fy, nx, ny, uu, z + h + 0.15, w + 0.4, 1.0, d=0.75)
            K.relief('trim', fx + tx * uu, fy + ty * uu, nx, ny, -0.5, 0.25, quad(-0.55, z - 0.15, 0.55, z + 0.25))
            saint(fx + tx * uu - nx * 0.65, fy + ty * uu - ny * 0.65, z + 0.25, h * 0.7, facing, k0 + j, mat=CARVED)
    for uu in (-6.05, 6.05):
        opening('otShaft', fx, fy, nx, ny, uu, 20.0 + DZ, 1.0, 5.8, 'pointed', depth=0.3, kind='blind', lights=2, frame=0.12, hood=False, sill=False)
    opening('otShaft', fx, fy, nx, ny, 0.0, 28.0 + DZ, 1.7, 5.2, 'pointed', depth=0.85, kind='glass', lights=2, frame=0.22, hood=True, sill=True)
    for uu in (-5.75, 5.75):
        opening('otShaft', fx, fy, nx, ny, uu, 27.8 + DZ, 1.2, 5.4, 'pointed', depth=0.3, kind='blind', lights=2, frame=0.12, hood=False, sill=False)
    for k in range(7):
        opening('otShaft', fx, fy, nx, ny, -5.4 + 1.8 * k, 34.55 + DZ, 1.15, 2.6, 'pointed', depth=0.35, kind='blind', lights=1, frame=0.12,
                hood=False, sill=False)


# the east front, to the Old Town, and the north front, over the river and turned to us (the kings sit on their thrones
# in the real one; standing figures read the same at this size)
sculpture_front(UT - HT, 0.0, -1.0, 0.0, 0)
sculpture_front(UT, -HT, 0.0, -1.0, 1)
# the north front's little door at the foot and the windows of its lower storey
NN = (0.0, -1.0)
opening('otShaft', UT, -HT, *NN, -3.6, BANKM, 1.3, 2.6, 'pointed', depth=0.7, kind='door', frame=0.22, hood=True, sill=False)
for uu in (-2.8, 2.8):
    opening('otShaft', UT, -HT, *NN, uu, 10.0 + DZ, 0.9, 1.7, 'rect', depth=0.6, kind='glass', frame=0.2, hood=False, sill=True)
# the south and west fronts, away from us: their windows all the same
for zz, h in ((20.3 + DZ, 5.4), (28.0 + DZ, 5.2)):
    opening('otShaft', UT, HT, 0.0, 1.0, 0.0, zz, 2.0, h, 'pointed', depth=0.85, kind='glass', lights=2, frame=0.25)
    opening('otShaft', UT + HT, 0.0, 1.0, 0.0, 0.0, zz + 1.5, 1.8, h - 1.5, 'pointed', depth=0.85, kind='glass', lights=2, frame=0.25)
gallery('ot', UT, 0.0, HT, HT, ZW)
main_roof('otRoof', UT, 0.0, HT + 0.45, HT + 0.45, ZW + 0.47, 16.5)

# ------------------------------------------------------------------ the street up to the Old Town gate between its parapets
RW = 6.2


def ramp_z(u, u0, u1):
    t = min(1.0, max(0.0, (u - u0) / (u1 - u0)))
    return Z0 + (BANKM - Z0) * (t * t * (3 - 2 * t) * 0.35 + t * 0.65)


def ramp(u0, u1, name):
    us = [u0 + (u1 - u0) * k / 40 for k in range(41)]
    sgn = 1.0 if u1 > u0 else -1.0
    K.prism_y('stone', -RW, RW, [(u0 - sgn * 0.3, OTB)] + [(u, ramp_z(u, u0, u1) - 0.3) for u in us] + [(u1, OTB)])
    K.prism_y('cobbles', -RW + 0.5, RW - 0.5, [(u, ramp_z(u, u0, u1) - 0.33) for u in us] + [(u, ramp_z(u, u0, u1)) for u in reversed(us)])
    for sv in (-1.0, 1.0):
        pu = [u for u in us if abs(u - u0) <= abs(u1 - u0) - 3.0]
        K.prism_y('stone', sv * (RW - 0.6), sv * RW, [(u, ramp_z(u, u0, u1) - 0.35) for u in pu] + [(u, ramp_z(u, u0, u1) + 1.0) for u in reversed(pu)])
        K.prism_y('trim', sv * (RW - 0.7), sv * (RW + 0.1), [(u, ramp_z(u, u0, u1) + 0.95) for u in pu] + [(u, ramp_z(u, u0, u1) + 1.2) for u in reversed(pu)])
        ue = pu[-1]
        K.box('trim', min(ue, ue + sgn * 0.9) - 0.0, sv * RW - 0.5, max(ue, ue + sgn * 0.9), sv * RW + 0.2, ramp_z(ue, u0, u1) - 0.3,
              ramp_z(ue, u0, u1) + 1.6)


ramp(UT - HT + 0.2, RAMP_END, 'east')

# ------------------------------------------------------------------ the Lesser Town Bridge Towers and the gate between them
LTC, LTV, LTH = GATE_U0 + 4.8, -12.2, 5.6      # the tall tower's middle (u, v) and half width
JTC, JTV, JTH = GATE_U0 + 3.8, 10.4, 3.9       # the Judith Tower's
LZW = Z0 + 25.5
tower_core('ltShaft', LTC, LTV, LTH, LTH, OTB, LZW + 0.5)
LT_OL = [(LTC - LTH, LTV - LTH), (LTC + LTH, LTV - LTH), (LTC + LTH, LTV + LTH), (LTC - LTH, LTV + LTH)]
plinth4(LTC, LTV, LTH, LTH, OTB, 1.6, 0.3, gaps=((0, -1.4, 1.4), (1, -1.4, 1.4)))
for zz in (Z0 + 5.4, Z0 + 13.2, Z0 + 20.2):
    string(LT_OL, zz)
for face, (fx, fy, nx, ny) in enumerate(((LTC - LTH, LTV, -1.0, 0.0), (LTC, LTV - LTH, 0.0, -1.0))):
    opening('ltShaft', fx, fy, nx, ny, 0.0, BANKM, 1.5, 3.0, 'pointed', depth=0.75, kind='door', frame=0.25, hood=True, sill=False)
    opening('ltShaft', fx, fy, nx, ny, 0.0, Z0 + 6.6, 2.0, 5.2, 'pointed', depth=0.85, kind='glass', lights=2, frame=0.25)
    for uu in (-3.2, 0.0, 3.2):
        if face == 0:
            opening('ltShaft', fx, fy, nx, ny, uu, Z0 + 13.8, 1.4, 5.6, 'pointed', depth=0.3, kind='blind', lights=2, frame=0.14, hood=False, sill=False)
        elif uu == 0.0:
            opening('ltShaft', fx, fy, nx, ny, uu, Z0 + 14.2, 1.1, 3.4, 'pointed', depth=0.6, kind='glass', frame=0.2)
    opening('ltShaft', fx, fy, nx, ny, 0.0, Z0 + 20.8, 1.9, 3.6, 'pointed', depth=0.8, kind='glass', lights=2, frame=0.22)
gallery('lt', LTC, LTV, LTH, LTH, LZW, turret_r=1.0, turret_h=4.2, spire_h=6.0)
main_roof('ltRoof', LTC, LTV, LTH + 0.45, LTH + 0.45, LZW + 0.47, 15.5, k_finial=1.1)

JZW = Z0 + 14.5
tower_core('jtShaft', JTC, JTV, JTH, JTH, OTB, JZW)
JT_OL = [(JTC - JTH, JTV - JTH), (JTC + JTH, JTV - JTH), (JTC + JTH, JTV + JTH), (JTC - JTH, JTV + JTH)]
plinth4(JTC, JTV, JTH, JTH, OTB, 1.2, 0.25)
string(JT_OL, Z0 + 7.0, out=0.25)
K.cornice('trim', JT_OL, JZW + 0.6, out=0.55, h=0.9)
for fx, fy, nx, ny in ((JTC - JTH, JTV, -1.0, 0.0), (JTC, JTV + JTH, 0.0, 1.0)):
    for uu in (-0.75, 0.75):
        opening('jtShaft', fx, fy, nx, ny, uu, Z0 + 8.4, 0.75, 2.0, 'round', depth=0.6, kind='glass', frame=0.12, hood=False, sill=True)
    opening('jtShaft', fx, fy, nx, ny, 0.0, Z0 + 2.4, 0.8, 1.6, 'round', depth=0.6, kind='glass', frame=0.14, hood=False, sill=True)
courses_roof('slate', JTC, JTV, JTH + 0.6, JTH + 0.6, JZW + 0.55, JZW + 6.4, n=7, lip=0.17)
finial(JTC, JTV, JZW + 6.2, 0.8)

# the gate between: its arch in orders on both faces, battlements along its head
GV0, GV1 = LTV + LTH - 0.2, JTV - JTH + 0.2
wall_solid('gateWall', STONE, [(GATE_U0, GV0), (GATE_U1, GV0), (GATE_U1, GV1), (GATE_U0, GV1)], OTB, Z0 + 11.2)
hole('gateWall', GATE_U0, 0.0, -1.0, 0.0, Z0 - 0.3, outline(GW, GH - 0.4, 'pointed'), GATE_U1 - GATE_U0 + 1.2)
K.box('cobbles', GATE_U0 + 0.05, -GW / 2 - 0.05, GATE_U1 - 0.05, GW / 2 + 0.05, Z0 - 0.5, Z0 - 0.015)
for sx, fx in ((-1.0, GATE_U0), (1.0, GATE_U1)):
    for kk, (st, d1) in enumerate(((0.4, 0.22), (0.8, 0.4))):
        K.relief('trim', fx, 0.0, sx, 0.0, -0.15, d1, band(GW + 2 * st, GH - 0.4 + st, GW + 2 * (st - 0.4) - (0.06 if kk == 0 else 0.0),
                                                            GH - 0.4 + st - 0.4 - (0.03 if kk == 0 else 0.0), 'pointed', Z0 - 0.2))
    K.relief('trim', fx, 0.0, sx, 0.0, -0.15, 0.3, quad(-(GV1 - GV0) / 2 + 0.2, Z0 + 10.9, (GV1 - GV0) / 2 - 0.2, Z0 + 11.35))
K.merlons([(GATE_U0 + 0.4, GV0 + 0.2), (GATE_U0 + 0.4, GV1 - 0.2)], Z0 + 11.2, closed=False, w=0.9, h=1.3, step=1.8, depth=0.7, role='stone')
K.merlons([(GATE_U1 - 0.4, GV0 + 0.2), (GATE_U1 - 0.4, GV1 - 0.2)], Z0 + 11.2, closed=False, w=0.9, h=1.3, step=1.8, depth=0.7, role='stone')
ramp(GATE_U1 - 0.2, RAMP_W, 'west')

# ------------------------------------------------------------------ tour boats on the river, people
def tour_boat(bx, by, hd, L):
    """A Vltava tour boat, its bow pointing `hd`: the hull lofted from a broad stern to a pointed, raked bow with its sheer
    rising forward and a blue rubbing strake, the long saloon with its glazing set back behind white posts under an
    overhanging roof, and the little wheelhouse on top."""
    B = L * 0.21
    ca, sa = math.cos(hd), math.sin(hd)

    def P(al, c, z):
        return PL.p(bx + al * ca - c * sa, by + al * sa + c * ca, z)

    def half(s_):
        if s_ < 0.62:
            return B / 2 * (0.86 + 0.14 * math.sin(s_ / 0.62 * math.pi / 2))
        return B / 2 * max(0.04, math.cos((s_ - 0.62) / 0.38 * math.pi / 2) ** 0.85)

    def sheer(s_):
        return 1.15 + 0.75 * max(0.0, (s_ - 0.5) / 0.5) ** 2

    def along(s_, zf):
        """A station's place along the hull; low down the bow is drawn back (the stem's rake)."""
        return s_ * L - L / 2 - 0.1 * L * max(0.0, (s_ - 0.8) / 0.2) * (1.0 - zf)

    def loft(role, section):
        bm = K.bm(role)
        st = [k / 20 for k in range(21)]
        for s0, s1 in zip(st, st[1:]):
            add_prism(bm, [bm.verts.new(P(along(s0, zf), c, z)) for c, z, zf in section(s0)],
                      [bm.verts.new(P(along(s1, zf), c, z)) for c, z, zf in section(s1)])

    def hull_section(s_):
        b, zs = half(s_), sheer(s_)
        return [(-b, zs, 1.0), (-0.96 * b, 0.25, 0.55), (-0.7 * b, -0.4, 0.0), (0.7 * b, -0.4, 0.0), (0.96 * b, 0.25, 0.55), (b, zs, 1.0)]

    def strake_section(s_):
        b, zs = half(s_) + 0.06, sheer(s_)
        return [(-b, zs - 0.42, 0.8), (b, zs - 0.42, 0.8), (b, zs - 0.2, 0.9), (-b, zs - 0.2, 0.9)]
    loft('hull', hull_section)
    loft('cabin', strake_section)

    def obox(role, a0, a1, c0, c1, z0, z1):
        bm = K.bm(role)
        add_prism(bm, [bm.verts.new(P(al, c, z0)) for al, c in ((a0, c0), (a1, c0), (a1, c1), (a0, c1))],
                  [bm.verts.new(P(al, c, z1)) for al, c in ((a0, c0), (a1, c0), (a1, c1), (a0, c1))])
    a0, a1 = -L / 2 + 0.1 * L, -L / 2 + 0.68 * L
    cw = 0.39 * B
    zd = 1.1
    obox('hull', a0, a1, -cw, cw, zd - 0.2, zd + 0.8)                       # the saloon's white skirt
    obox('glass', a0 + 0.12, a1 - 0.12, -cw + 0.12, cw - 0.12, zd + 0.7, zd + 2.05)   # its glazing, set back
    n = max(3, int((a1 - a0) / 1.6))
    for k in range(n + 1):
        al = a0 + (a1 - a0) * k / n
        for sc in (-1.0, 1.0):
            c_in, c_out = sc * (cw - 0.14), sc * (cw + 0.06)
            obox('hull', al - 0.1, al + 0.1, min(c_in, c_out), max(c_in, c_out), zd + 0.75, zd + 2.0)
    for c in (-cw, -cw / 3, cw / 3, cw):
        for al in (a0, a1):
            obox('hull', al - 0.08, al + 0.08, c - 0.1, c + 0.1, zd + 0.75, zd + 2.0)
    obox('hull', a0, a1, -cw, cw, zd + 1.95, zd + 2.2)                     # the fascia over the glazing
    obox('cabin', a0 - 0.3, a1 + 0.3, -cw - 0.22, cw + 0.22, zd + 2.2, zd + 2.42)   # the roof, overhanging
    w0, w1 = a1 - 2.6, a1 - 0.5
    obox('hull', w0, w1, -0.55 * cw, 0.55 * cw, zd + 2.4, zd + 2.75)          # the wheelhouse
    obox('glass', w0 + 0.1, w1 - 0.1, -0.55 * cw + 0.1, 0.55 * cw - 0.1, zd + 2.7, zd + 3.35)
    for al in (w0, w1):
        for c in (-0.55 * cw, 0.55 * cw):
            obox('hull', al - 0.08, al + 0.08, c - 0.08, c + 0.08, zd + 2.7, zd + 3.35)
    obox('cabin', w0 - 0.2, w1 + 0.2, -0.55 * cw - 0.2, 0.55 * cw + 0.2, zd + 3.35, zd + 3.55)


tour_boat(-18.0, -30.0, math.radians(-62.0), 17.0)
tour_boat(-4.0, 28.0, math.radians(112.0), 14.0)
tour_boat(-27.0, -50.0, math.radians(-118.0), 10.0)
SPOTS = []
for k in range(30):
    u = A0 + 2.0 + (AW - A0 - 4.0) * (k + rng.random() * 0.6) / 30
    v = rng.uniform(-WAY + 0.8, WAY - 0.8)
    SPOTS.append((u, v, deck(u)))
for k in range(4):
    u = UT - HT - 1.6 - k * 2.0
    SPOTS.append((u, rng.uniform(-4.5, 4.5), ramp_z(u, UT - HT + 0.2, RAMP_END)))
SPOTS += [(-63.0, -12.0, BANKM), (-65.0, 10.5, BANKM), (-56.0, -12.5, BANKM), (-47.0, -13.0, BANKM), (-48.0, 12.0, BANKM), (20.0, -10.0, BANKM),
          (24.0, 11.5, BANKM), (32.0, -11.0, BANKM), (36.0, 12.5, BANKM), (44.0, -13.5, BANKM)]
K.people(SPOTS, PL.people_scale(1.5), seed=1357)

carve_all()
K.build(ROLES, 'cb')

# everything built in the bridge's frame turned onto the tile
TURN = Matrix.Rotation(TH, 4, 'Z')
for ob in set(bpy.data.objects) - CB:
    ob.matrix_world = TURN @ ob.matrix_world


# ------------------------------------------------------------------ trees on the banks in groups, clear of the bridge and its towers
def clear_of(x, y, r):
    u, v = to_local(x, y)
    m = r / S
    if UE - 2.0 - m < u < UW + 2.0 + m:
        return True                                  # the river
    if abs(v) < 20.0 + m and (u < UT + HT + 4.0 or u > GATE_U0 - 3.0):
        return True                                  # the towers, the streets up to the gates
    return abs(v) < BODY + 6.0 + m


for k, (u, v, r, cap) in enumerate(((-56.0, -24.0, 6.0, 3), (-58.0, 25.0, 6.0, 3), (28.0, -27.0, 9.0, 5), (31.0, 28.0, 10.0, 6),
                                    (47.0, 30.0, 6.0, 3), (44.0, -32.0, 5.0, 3))):
    x, y = to_tile(u, v)
    wood(None, (x, y, r * S), kind='broadleaf', size=0.048, density=1.5, cap=cap, seed=11 + 5 * k, edge=0.1, gaps=0.1, avoid=clear_of)

render('charles-bridge')
