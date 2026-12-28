# Tower Bridge, London, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and running nearly
# side-on across the tile over the Thames. The two Gothic towers of pale Portland stone on their granite piers with
# pointed cutwaters: the road passing through each under a pointed arch of three orders, storeys of real recessed
# windows (two-light windows with mullions and tracery, lancets) between string courses, the cornice and pierced
# parapet, the four octagonal corner turrets with slit windows and slated spirelets in courses with crockets and gilt
# finials, the hipped slate roof in courses with dormers, a flèche and finials. Between them the two high walkways:
# blue chords and posts with white lattice, glazing set back behind it, and the curved brackets at their ends. The
# lowered bascules on their deep blue girders, the road with its white dashes, footways and railings, a red
# Routemaster on the central span. The side spans hanging from the blue-and-white lattice chains that swoop down from
# the towers to the shore towers (smaller, turreted, the road through them), and the approaches down to the banks.
# The embankments are low, the Thames matte and level with the turf at the rim; tour boats; trees on the banks.
# Run: blender -b --factory-startup -P tower-bridge.py -- tower-bridge-1024.png 1024 tower-bridge.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *

setup(top='water')
S = 0.019
PL = Plan(S)
K = Kit(PL)
TH = math.radians(-16.0)                  # the bridge's line on the tile: 16 degrees off the screen's level, north bank on the left
CT, ST = math.cos(TH), math.sin(TH)
D = 10.0                                  # the bridge's line moved this far towards us, so the water in front is the shallower band
rng = random.Random(1894)


def to_tile(u, v):
    """A point in the bridge's frame (metres: u along it from the north bank to the south, v across it) on the tile."""
    v -= D
    return ((u * CT - v * ST) * S, (u * ST + v * CT) * S)


def to_local(x, y):
    return ((x * CT + y * ST) / S, (-x * ST + y * CT) / S + D)


# ------------------------------------------------------------------ materials
THAMES = material('tbThames', '#5e7b78', 0.6, vary='#678481', vary_scale=5, bump=0.03, bump_scale=70)
turf = bpy.data.objects['turf']
for i in range(len(turf.data.materials)):
    turf.data.materials[i] = THAMES                       # the river is the base's own top: matte, level with the rim
STONE = cavity(ashlar('tbStone', '#d3d0c6', '#c0bcb1', '#cbc8be', 1.3, 0.6, S), 0.02, 0.45)
GRANITE = cavity(ashlar('tbGranite', '#a19d94', '#8a867e', '#99958c', 1.7, 0.8, S), 0.02, 0.45)
TRIM = cavity(material('tbTrim', '#e4e1d8', 0.8, vary='#d8d5cc', vary_scale=1.0 / (0.6 * S), bump=0.25, bump_scale=1.0 / (0.08 * S)), 0.02, 0.5)
SLATE = cavity(rubble('tbSlate', '#5a636e', '#3f464e', 0.8, 0.42, S, vary='#525b66', joint=0.1), 0.02, 0.5)
GLASS = material('tbGlass', '#4b5c69', 0.35, vary='#536470', vary_scale=1.0 / (2.0 * S))
SKYGLASS = material('tbSkyGlass', '#7590a1', 0.3, vary='#6d889a', vary_scale=1.0 / (3.0 * S))
DOOR = cavity(material('tbDoor', '#5a4130', 0.75, vary='#4c3727', vary_scale=1.0 / (0.3 * S)), 0.02, 0.5)
IRON = material('tbIron', '#4a4c50', 0.45, metallic=0.5)
BLUE = material('tbBlue', '#7db3d8', 0.42, vary='#74a9ce', vary_scale=1.0 / (4.0 * S), metallic=0.25)
WHITE = material('tbWhite', '#f0f1ee', 0.45, metallic=0.15)
ASPHALT = material('tbAsphalt', '#6b6c6f', 0.9, vary='#636467', vary_scale=1.0 / (1.5 * S), bump=0.1, bump_scale=1.0 / (0.05 * S))
FOOTWAY = material('tbFootway', '#b5b0a6', 0.85, vary='#aca79d', vary_scale=1.0 / (1.0 * S))
PAINT = material('tbPaint', '#f3f3ef', 0.6)
LEAD = material('tbLead', '#8b939c', 0.5, metallic=0.3)
GILT = material('tbGilt', '#cda54f', 0.35, metallic=0.7)
BUSRED = material('tbBusRed', '#c0292b', 0.42)
CREAM = material('tbCream', '#ebe2c8', 0.6)
TYRE = material('tbTyre', '#4c4c4e', 0.8)
PAVING = material('tbPaving', '#aeaaa2', 0.85, vary='#a49f97', vary_scale=1.0 / (3.0 * S), bump=0.15, bump_scale=1.0 / (0.1 * S))
EMBANK = ashlar('tbEmbank', '#928c80', '#6f6a61', '#898377', 1.6, 0.7, S)
LAWN = material('tbLawn', '#6c9a45', 0.9, vary='#77a54d', vary_scale=6, bump=0.12, bump_scale=420)
HULL = material('tbHull', '#f1eee6', 0.5)
CABIN = material('tbCabin', '#2f4b63', 0.5)
ROLES = {'stone': STONE, 'granite': GRANITE, 'trim': TRIM, 'slate': SLATE, 'glass': GLASS, 'skyglass': SKYGLASS, 'door': DOOR,
         'iron': IRON, 'blue': BLUE, 'white': WHITE, 'asphalt': ASPHALT, 'footway': FOOTWAY, 'paint': PAINT, 'gilt': GILT, 'lead': LEAD,
         'busRed': BUSRED, 'cream': CREAM, 'tyre': TYRE, 'hull': HULL, 'cabin': CABIN}

# ------------------------------------------------------------------ the plan (metres); u from the north bank (-) to the south (+)
BANKM = 0.0108 / S                        # the banks' top above the water (a hair under the rim's most)
UB = 56.0                                 # the banks' edges
UC = 22.5                                 # the towers' inner faces (half the central span)
TU0, TU1 = 22.5, 39.0                     # the main towers along u
TUC, HU, HV = (TU0 + TU1) / 2, (TU1 - TU0) / 2, 12.5
SU0, SU1 = 64.5, 70.5                     # the shore towers along u
SUC, SHU, SHV = (SU0 + SU1) / 2, (SU1 - SU0) / 2, 11.0
RAMP_END = 75.5                           # where the approaches meet the banks
PIER_TOP = 2.8
ZD, ZSH = 6.0, 2.2                        # the road on the bascules and through the towers; through the shore towers
WK = 8.5                                  # the walkways' and the chains' planes
WZ0, WZ1 = 40.0, 45.8                     # the walkways' bottom and top chords' feet and heads
TW = 47.5                                 # the main towers' walls' head, under the cornice
DECKW, ROADW, FOOTW = 8.9, 4.5, 7.9       # the deck's half width, the carriageway's, the footways' outer edge
OTB = BANKM - 0.35


def deck(u):
    """The road's height: level over the bascules and through the towers, down the side spans to the shore towers, then
    down the approaches to the banks."""
    a = abs(u)
    if a <= TU1:
        return ZD
    if a <= SU0:
        return ZD - (ZD - ZSH) * (a - TU1) / (SU0 - TU1)
    if a <= SU1:
        return ZSH
    t = min(1.0, (a - SU1) / (RAMP_END - SU1))
    return ZSH + (BANKM - ZSH) * (t * t * (3 - 2 * t) * 0.35 + t * 0.65)


# ------------------------------------------------------------------ the ground: the river is the base's top, the banks low slabs
def local_poly(pts):
    return [to_tile(u, v) for u, v in pts]


BIG = 400.0
for name, sg in (('north', -1.0), ('south', 1.0)):
    e0, e1 = sorted((sg * UB, sg * BIG))
    slab(f'{name}Embankment', EMBANK, local_poly([(e0, -BIG), (e1, -BIG), (e1, BIG), (e0, BIG)]), G - 0.004, G + BANKM * S - 0.002, margin=0.006)
    p0, p1 = sorted((sg * (UB + 0.8), sg * BIG))
    slab(f'{name}Walk', PAVING, local_poly([(p0, -BIG), (p1, -BIG), (p1, BIG), (p0, BIG)]), G + BANKM * S - 0.0035, G + BANKM * S, margin=0.006)
    l0, l1 = sorted((sg * (UB + 10.0), sg * BIG))
    for v0, v1 in ((-BIG, -DECKW - 3.0), (DECKW + 3.0, BIG)):
        slab(f'{name}Lawn{v0 > 0}', LAWN, local_poly([(l0, v0), (l1, v0), (l1, v1), (l0, v1)]), G + BANKM * S - 0.003, G + BANKM * S + 0.0002,
             margin=0.006)
TB = set(bpy.data.objects)


# ------------------------------------------------------------------ helpers: outlines, carving, openings
def outline(w, h, shape='pointed', n=8):
    """An opening's outline as (u, z) points from its foot: the foot's corners, up the right side, over the head and
    down the left. 'pointed' is two arcs of radius 0.9 w."""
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
    """Each carved wall built and its openings cut into it (a boolean difference), so every window, door and arch is a
    real recess with its reveals in the wall's own stone."""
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


def ring(x, y, nx, ny, d0, d1, zc, r_out, r_in, n=10):
    for a0 in (0.0, math.pi):
        pts = [(r_out * math.cos(a0 + math.pi * k / n), zc + r_out * math.sin(a0 + math.pi * k / n)) for k in range(n + 1)]
        pts += [(r_in * math.cos(a0 + math.pi * k / n), zc + r_in * math.sin(a0 + math.pi * k / n)) for k in range(n, -1, -1)]
        K.relief('trim', x, y, nx, ny, d0, d1, pts)


def opening(wall, x, y, nx, ny, u, z, w, h, shape='pointed', depth=0.8, kind='glass', lights=1, frame=0.32, hood=True, sill=True):
    """A real opening cut `depth` metres into a carved wall at (x, y) (its face, normal (nx, ny)), u metres along it: the
    glass (or a door) set back at the recess's foot, mullions and tracery standing in the recess, a moulded frame
    standing proud round it, a hood mould over its head, a sill."""
    cx, cy = x - ny * u, y + nx * u
    hole(wall, cx, cy, nx, ny, z, outline(w, h, shape), depth)
    if kind in ('glass', 'door'):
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


def string(outline_xy, z, out=0.42, h=0.48):
    K.band('trim', outline_xy, z - h / 2, z + h / 2, out)


def rect(cx, cy, hw, hd):
    return [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx + hw, cy + hd), (cx - hw, cy + hd)]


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


def arch_orders(name, cx, cy, hw, w, h, foot, orders=((0.45, 0.24), (0.9, 0.44), (1.35, 0.64))):
    """A passage cut through a block along u, and its arch in orders standing on both its faces."""
    hole(name, cx - hw, cy, -1.0, 0.0, foot - 0.3, outline(w, h + 0.3, 'pointed'), 2 * hw + 1.2)
    for sx in (-1.0, 1.0):
        fx = cx + sx * hw
        for kk, (st, d1) in enumerate(orders):
            K.relief('trim' if kk != 1 else 'stone', fx, cy, sx, 0.0, -0.15, d1,
                     band(w + 2 * st, h + st, w + 2 * (st - 0.45) - (0.06 if kk == 0 else 0.0), h + st - 0.45 - (0.03 if kk == 0 else 0.0), 'pointed',
                          foot - 0.2))


# ------------------------------------------------------------------ roofs of slates in courses, spires, turrets, parapets
def courses_roof(role, cx, cy, hw, hd, z0, z1, n=16, lip=0.16, sides=4, a0=math.pi / 4):
    """A steep roof of slates in courses, each course's foot standing out over the one above it: a hipped roof (sides=4,
    hw x hd at its eaves, its ridge along the longer side) or an octagonal spire (sides=8, hw its radius)."""
    bm = K.bm(role)
    rx, ry = max(0.0, hw - hd), max(0.0, hd - hw)

    def ring_at(t, grow, z):
        if sides == 4:
            ww, dd = rx + (hw - rx) * (1 - t) + grow, ry + (hd - ry) * (1 - t) + grow
            return [bm.verts.new(PL.p(cx + sx * ww, cy + sy * dd, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        rr = hw * (1 - t) + grow
        return [bm.verts.new(PL.p(px, py, z)) for px, py in oct_pts(cx, cy, rr / math.cos(math.pi / 8), a0)]

    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        za, zb = z0 + (z1 - z0) * t0, z0 + (z1 - z0) * t1
        if k == n - 1:
            base = ring_at(t0, lip, za)
            if sides == 4 and rx > 0.01:
                ta, tb = bm.verts.new(PL.p(cx - rx, cy, z1)), bm.verts.new(PL.p(cx + rx, cy, z1))
                bm.faces.new((base[0], base[1], tb, ta))
                bm.faces.new((base[1], base[2], tb))
                bm.faces.new((base[2], base[3], ta, tb))
                bm.faces.new((base[3], base[0], ta))
            elif sides == 4 and ry > 0.01:
                ta, tb = bm.verts.new(PL.p(cx, cy - ry, z1)), bm.verts.new(PL.p(cx, cy + ry, z1))
                bm.faces.new((base[0], base[1], ta))
                bm.faces.new((base[1], base[2], tb, ta))
                bm.faces.new((base[2], base[3], tb))
                bm.faces.new((base[3], base[0], ta, tb))
            else:
                tip = bm.verts.new(PL.p(cx, cy, z1))
                for j in range(len(base)):
                    bm.faces.new((base[j], base[(j + 1) % len(base)], tip))
            bm.faces.new(list(reversed(base)))
        else:
            add_prism(bm, ring_at(t0, lip, za), ring_at(t1 + 0.004, 0.0, zb + 0.04))


def hip_crockets(cx, cy, hw, hd, z0, z1, n=5, r=0.28, role='lead'):
    rx, ry = max(0.0, hw - hd), max(0.0, hd - hw)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        for k in range(1, n + 1):
            t = k / (n + 1)
            K.blob(role, cx + sx * (rx + (hw - rx) * (1 - t)), cy + sy * (ry + (hd - ry) * (1 - t)), z0 + (z1 - z0) * t + 0.2, r)


def finial(cx, cy, z, k=1.0):
    K.blob('gilt', cx, cy, z + 0.35 * k, 0.42 * k)
    K.blob('gilt', cx, cy, z + 1.0 * k, 0.24 * k, 1.4)
    bmesh.ops.create_cone(K.bm('gilt'), cap_ends=True, segments=6, radius1=0.1 * k * S, radius2=0.0, depth=2.2 * k * S,
                          matrix=Matrix.Translation(PL.p(cx, cy, z + 2.1 * k)))


def spirelet(cx, cy, z0, r, h, crockets=True, k_finial=0.8):
    """An octagonal spirelet of slates in courses, crockets up its edges and a gilt finial."""
    K.solid('trim', oct_pts(cx, cy, (r + 0.18) / math.cos(math.pi / 8)), z0 - 0.35, z0 + 0.02)
    courses_roof('slate', cx, cy, r, r, z0, z0 + h, n=max(6, int(h / 0.9)), lip=0.1, sides=8)
    if crockets:
        for j in range(8):
            a = j * math.pi / 4
            for t in (0.3, 0.55, 0.78):
                rr = r * (1 - t) / math.cos(math.pi / 8)
                K.blob('lead', cx + rr * math.cos(a + math.pi / 8), cy + rr * math.sin(a + math.pi / 8), z0 + h * t, 0.17)
    finial(cx, cy, z0 + h - 0.2, k_finial)


def turret(name, cx, cy, r, z0, z1, spire_h, rings=(), slits=(), slit_h=1.6):
    """An octagonal corner turret: its carved shaft with slit windows cut into its outward faces, moulded rings at the
    string courses, a corbelled cornice at its head and its slated spirelet."""
    wall_solid(name, STONE, oct_pts(cx, cy, r / math.cos(math.pi / 8)), z0, z1)
    for zr in rings:
        K.solid('trim', oct_pts(cx, cy, (r + 0.22) / math.cos(math.pi / 8)), zr - 0.24, zr + 0.24)
    for k in range(3):
        rr = r + 0.12 + 0.14 * k
        K.solid('trim', oct_pts(cx, cy, rr / math.cos(math.pi / 8)), z1 - 1.0 + 0.3 * k, z1 - 0.65 + 0.3 * k)
    for a, zz in slits:
        nx, ny = math.cos(a), math.sin(a)
        opening(name, cx + nx * r, cy + ny * r, nx, ny, 0.0, zz, 0.5, slit_h, 'pointed', depth=0.45, kind='glass', frame=0.13, hood=False, sill=True)
    spirelet(cx, cy, z1 + 0.25, r + 0.15, spire_h)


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


def parapet(name, cx, cy, hw, hd, z, h=1.4, spacing=1.0):
    """A parapet standing on a wall's head, pierced with little pointed openings, under its coping."""
    ol = rect(cx, cy, hw, hd)
    po, pi = offset_outline(ol, 0.15), offset_outline(ol, -0.45)
    for j in range(4):
        (ax, ay), (bx, by) = po[j], po[(j + 1) % 4]
        (ix, iy), (jx, jy) = pi[j], pi[(j + 1) % 4]
        pname = f'{name}Parapet{j}'
        wall_prism(pname, STONE, [(ax, ay, z), (bx, by, z), (jx, jy, z), (ix, iy, z)], [(ax, ay, z + h), (bx, by, z + h), (jx, jy, z + h), (ix, iy, z + h)])
        ln = math.hypot(bx - ax, by - ay)
        nx, ny = (by - ay) / ln, -(bx - ax) / ln
        mx, my = (ax + bx) / 2, (ay + by) / 2
        if (mx - cx) * nx + (my - cy) * ny < 0:
            nx, ny = -nx, -ny
        span = ln - 6.0
        n = int(span / spacing)
        for k in range(n):
            uu = -span / 2 + span * (k + 0.5) / n
            hole(pname, mx, my, nx, ny, z + 0.25, [(uu + a, b) for a, b in outline(0.55, h - 0.65, 'pointed')], 0.9)
        K.relief('trim', mx, my, nx, ny, -0.6, 0.1, quad(-ln / 2, z + h - 0.06, ln / 2, z + h + 0.2))


# ------------------------------------------------------------------ straight steel members in the bridge's (u, z) planes
def bar(role, v0, v1, p0, p1, w):
    """A straight bar w metres wide from (u, z) p0 to p1, between the planes v0 and v1."""
    (u0, z0), (u1, z1) = p0, p1
    ln = math.hypot(u1 - u0, z1 - z0)
    nu, nz = -(z1 - z0) / ln * w / 2, (u1 - u0) / ln * w / 2
    K.prism_y(role, v0, v1, [(u0 + nu, z0 + nz), (u1 + nu, z1 + nz), (u1 - nu, z1 - nz), (u0 - nu, z0 - nz)])


def strip(role, v0, v1, us, lo, hi):
    """A band following a curve: from lo(u) to hi(u) over the u values `us`, between the planes v0 and v1."""
    K.prism_y(role, v0, v1, [(u, lo(u)) for u in us] + [(u, hi(u)) for u in reversed(us)])


def span_us(a, b, n):
    return [a + (b - a) * k / n for k in range(n + 1)]


# ------------------------------------------------------------------ the piers
for su in (-1.0, 1.0):
    a, b = su * (TU0 - 3.0), su * (TU1 + 3.0)
    hexa = [(a, -15.0), (TUC * su, -21.0), (b, -15.0), (b, 15.0), (TUC * su, 21.0), (a, 15.0)]
    if su < 0:
        hexa = list(reversed(hexa))
    K.solid('granite', hexa, -1.0, PIER_TOP - 0.3)
    K.solid('trim', offset_outline(hexa, 0.25), PIER_TOP - 0.35, PIER_TOP)
    K.band('granite', hexa, 1.4, 1.75, 0.2)

# ------------------------------------------------------------------ the main towers
for n_, su in enumerate((-1.0, 1.0)):
    cx = su * TUC
    name = f'mt{n_}'
    ol = rect(cx, 0.0, HU, HV)
    wall_solid(name, STONE, ol, PIER_TOP, TW + 0.6)
    arch_orders(name, cx, 0.0, HU, 15.0, 15.0, ZD)
    plinth4(cx, 0.0, HU, HV, PIER_TOP, 2.6, 0.4)
    for zz in (19.5, 30.5, 40.0):
        string(ol, zz)
    K.cornice('trim', ol, TW + 0.55, out=0.65, h=1.0)
    # the long fronts, to us and away: storeys of two-light windows between lancets, a row of lancets at the top
    for fy, ny in ((-HV, -1.0), (HV, 1.0)):
        for zz, w, h, sz, sw, sh in ((11.0, 2.3, 6.5, 12.0, 1.1, 5.0), (21.5, 2.4, 6.8, 22.5, 1.1, 5.2), (32.0, 2.4, 6.0, 33.0, 1.1, 4.6)):
            opening(name, cx, fy, 0.0, ny, 0.0, zz, w, h, 'pointed', depth=0.85, kind='glass', lights=2, frame=0.26, hood=True, sill=True)
            for uu in (-3.6, 3.6):
                opening(name, cx, fy, 0.0, ny, uu, sz, sw, sh, 'pointed', depth=0.6, kind='glass', frame=0.2, hood=True, sill=True)
        for uu in (-4.5, -1.5, 1.5, 4.5):
            opening(name, cx, fy, 0.0, ny, uu, 42.0, 0.9, 3.4, 'pointed', depth=0.5, kind='glass', frame=0.15, hood=False, sill=True)
    # the ends, over the arch: a two-light window, a row of lancets, a pair between the walkways
    for fx, nx in ((cx - HU, -1.0), (cx + HU, 1.0)):
        opening(name, fx, 0.0, nx, 0.0, 0.0, 25.5, 2.4, 5.6, 'pointed', depth=0.85, kind='glass', lights=2, frame=0.26, hood=True, sill=True)
        for vv in (-3.0, 0.0, 3.0):
            opening(name, fx, 0.0, nx, 0.0, vv, 33.0, 1.0, 4.4, 'pointed', depth=0.6, kind='glass', frame=0.18, hood=False, sill=True)
        for vv in (-2.5, 2.5):
            opening(name, fx, 0.0, nx, 0.0, vv, 41.5, 0.9, 3.4, 'pointed', depth=0.5, kind='glass', frame=0.15, hood=False, sill=True)
    parapet(name, cx, 0.0, HU, HV, TW + 0.55)
    # the hipped roof of slates in courses, its dormers, crockets, flèche and finials
    rh, rw, rd, rz = 11.0, HU - 0.75, HV - 0.75, TW + 0.7
    courses_roof('slate', cx, 0.0, rw, rd, rz, rz + rh, n=12, lip=0.17)
    hip_crockets(cx, 0.0, rw, rd, rz, rz + rh, n=6, r=0.27)
    ry = rd - rw
    for sy in (-1.0, 1.0):
        finial(cx, sy * ry, rz + rh - 0.25, 0.8)
    spirelet(cx, 0.0, rz + rh - 0.4, 1.0, 6.5, k_finial=1.0)
    t = 0.2
    zd = rz + rh * t
    for uu in (-3.0, 3.0):
        for sy in (-1.0, 1.0):
            dormer(cx + uu, 0.0, 0.0, sy, ry + (rd - ry) * (1 - t) + 0.15, zd + 0.3, w=1.3, h=2.0, name=f'{name}Dormer{uu}{sy}')
    for sx in (-1.0, 1.0):
        dormer(cx, 0.0, sx, 0.0, rw * (1 - t) + 0.15, zd + 0.3, w=1.3, h=2.0, name=f'{name}DormerEnd{sx}')
    # the corner turrets
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        a_out = math.atan2(sy, sx)
        sl = [(a_out + da, zz) for zz in (13.0, 24.0, 35.0, 43.0) for da in (-math.pi / 4, math.pi / 4)]
        turret(f'{name}Turret{sx}{sy}', cx + sx * HU, sy * HV, 2.1, PIER_TOP, 50.0, 9.5, rings=(19.5, 30.5, 40.0), slits=sl)

# ------------------------------------------------------------------ the shore towers
for n_, su in enumerate((-1.0, 1.0)):
    cx = su * SUC
    name = f'st{n_}'
    ol = rect(cx, 0.0, SHU, SHV)
    wall_solid(name, STONE, ol, OTB, 22.6)
    arch_orders(name, cx, 0.0, SHU, 13.0, 8.5, ZSH, orders=((0.4, 0.22), (0.8, 0.4)))
    plinth4(cx, 0.0, SHU, SHV, OTB, 1.4, 0.3, gaps=((1, -1.1, 1.1),))
    for zz in (12.6, 19.0):
        string(ol, zz, out=0.35, h=0.42)
    K.cornice('trim', ol, 22.5, out=0.55, h=0.9)
    opening(name, cx, -SHV, 0.0, -1.0, 0.0, BANKM, 1.4, 2.8, 'pointed', depth=0.7, kind='door', frame=0.22, hood=True, sill=False)
    for fy, ny in ((-SHV, -1.0), (SHV, 1.0)):
        opening(name, cx, fy, 0.0, ny, 0.0, 5.0, 1.6, 3.8, 'pointed', depth=0.7, kind='glass', lights=2, frame=0.22, hood=True, sill=True)
        opening(name, cx, fy, 0.0, ny, 0.0, 14.2, 1.6, 3.6, 'pointed', depth=0.7, kind='glass', lights=2, frame=0.22, hood=True, sill=True)
    for fx, nx in ((cx - SHU, -1.0), (cx + SHU, 1.0)):
        opening(name, fx, 0.0, nx, 0.0, 0.0, 14.0, 1.6, 3.0, 'pointed', depth=0.6, kind='glass', lights=2, frame=0.2, hood=False, sill=True)
    parapet(name, cx, 0.0, SHU, SHV, 22.5, h=1.2)
    rw, rd, rz, rh = SHU - 0.5, SHV - 0.5, 22.7, 6.0
    courses_roof('slate', cx, 0.0, rw, rd, rz, rz + rh, n=8, lip=0.15)
    hip_crockets(cx, 0.0, rw, rd, rz, rz + rh, n=4, r=0.22)
    for sy in (-1.0, 1.0):
        finial(cx, sy * (rd - rw), rz + rh - 0.2, 0.7)
    for sx in (-1.0, 1.0):
        for vv in (-4.5, 4.5):
            dormer(cx, vv, sx, 0.0, rw * 0.78 + 0.15, rz + rh * 0.22 + 0.3, w=1.0, h=1.6, name=f'{name}Dormer{sx}{vv}')
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        a_out = math.atan2(sy, sx)
        sl = [(a_out + da, zz) for zz in (8.0, 15.5) for da in (-math.pi / 4, math.pi / 4)]
        turret(f'{name}Turret{sx}{sy}', cx + sx * SHU, sy * SHV, 1.5, OTB, 24.5, 6.0, rings=(12.6, 19.0), slits=sl, slit_h=1.3)

# ------------------------------------------------------------------ the high-level walkways between the towers
NP = 14
PU = span_us(-UC, UC, NP)
for c in (-WK, WK):
    K.box('skyglass', -UC, c - 1.15, UC, c + 1.15, WZ0 + 0.8, WZ1 - 0.8)            # the glazing, set back behind the lattice
    K.box('blue', -UC, c - 1.5, UC, c + 1.5, WZ0, WZ0 + 0.45)                       # the floor
    K.box('blue', -UC, c - 1.78, UC, c + 1.78, WZ1, WZ1 + 0.28)                     # the roof
    for vp in (c - 1.5, c + 1.5):
        K.box('blue', -UC, vp - 0.24, UC, vp + 0.24, WZ0, WZ0 + 0.8)               # the chords
        K.box('blue', -UC, vp - 0.24, UC, vp + 0.24, WZ1 - 0.8, WZ1)
        K.box('white', -UC, vp - 0.27, UC, vp + 0.27, WZ1 - 0.95, WZ1 - 0.8)       # a white fillet under the top chord
        for u in PU:
            K.box('blue', u - 0.24, vp - 0.2, u + 0.24, vp + 0.2, WZ0 + 0.8, WZ1 - 0.8)   # the posts
        for u0, u1 in zip(PU, PU[1:]):                                              # the lattice, white
            bar('white', vp - 0.13, vp + 0.13, (u0 + 0.2, WZ0 + 0.85), (u1 - 0.2, WZ1 - 0.85), 0.28)
            bar('white', vp - 0.13, vp + 0.13, (u0 + 0.2, WZ1 - 0.85), (u1 - 0.2, WZ0 + 0.85), 0.28)
        # the curved brackets under their ends
        for su in (-1.0, 1.0):
            corner = (su * UC, WZ0)
            arc = [(su * (UC - 6.0 + 6.0 * math.cos(math.pi / 2 * k / 10)), WZ0 - 6.0 + 6.0 * math.sin(math.pi / 2 * k / 10)) for k in range(11)]
            for p0, p1 in zip(arc, arc[1:]):
                K.prism_y('blue', vp - 0.2, vp + 0.2, [corner, p0, p1])
                bar('white', vp - 0.26, vp + 0.26, p0, p1, 0.32)

# ------------------------------------------------------------------ the chains of the side spans, their lattice and hangers
CHAIN_END = 18.0                          # where the chains' top chords run into the shore towers


def chain_top(f):
    return CHAIN_END + (WZ1 - 0.3 - CHAIN_END) * (1.0 - f) ** 1.6


def chain_depth(f):
    return 4.5 - 2.0 * min(1.0, f / 0.5) + 0.5 * max(0.0, (f - 0.85) / 0.15)


for su in (-1.0, 1.0):
    def uf(f):
        return su * (TU1 + f * (SU0 - TU1))

    def fu(u):
        return (abs(u) - TU1) / (SU0 - TU1)
    us = [uf(k / 48) for k in range(49)]
    for c in (-WK, WK):
        strip('blue', c - 0.5, c + 0.5, us, lambda u: chain_top(fu(u)) - 0.9, lambda u: chain_top(fu(u)))
        strip('blue', c - 0.5, c + 0.5, us, lambda u: chain_top(fu(u)) - chain_depth(fu(u)), lambda u: chain_top(fu(u)) - chain_depth(fu(u)) + 0.9)
        strip('white', c - 0.53, c + 0.53, us, lambda u: chain_top(fu(u)) - 1.05, lambda u: chain_top(fu(u)) - 0.9)
        NPc = 8
        pts = [(uf(k / NPc), chain_top(k / NPc), chain_top(k / NPc) - chain_depth(k / NPc)) for k in range(NPc + 1)]
        for k, (u, zt, zb) in enumerate(pts):
            if 0 < k < NPc:
                K.box('blue', u - 0.22, c - 0.34, u + 0.22, c + 0.34, zb + 0.85, zt - 0.85)
        for (u0, t0, b0), (u1, t1, b1) in zip(pts, pts[1:]):
            bar('white', c - 0.3, c + 0.3, (u0, b0 + 0.9), (u1, t1 - 1.0), 0.3)
            bar('white', c - 0.3, c + 0.3, (u0, t0 - 1.0), (u1, b1 + 0.9), 0.3)
        for k in range(1, NPc):
            f = k / NPc
            u = uf(f)
            K.box('blue', u - 0.16, c - 0.16, u + 0.16, c + 0.16, deck(u) + 1.3, chain_top(f) - chain_depth(f) + 0.1)

# ------------------------------------------------------------------ the decks: bascules, side spans, the road, footways, railings
for su in (-1.0, 1.0):
    a, b = sorted((su * 0.07, su * UC))
    us = span_us(a, b, 30)

    def under(u):
        return ZD - 1.3 - 3.2 * (abs(u) / UC) ** 2
    strip('blue', -DECKW, DECKW, us, under, lambda u: ZD - 0.3)
    for sv in (-1.0, 1.0):
        v0, v1 = sorted((sv * (DECKW - 0.05), sv * (DECKW + 0.14)))
        K.box('white', a, v0, b, v1, ZD - 0.75, ZD - 0.3)
        for u in span_us(a + 1.2, b - 1.2, 11):
            K.box('white', u - 0.13, v0, u + 0.13, v1, under(u) + 0.15, ZD - 0.75)
    # the side span's deck hanging from the chains: its girders' white web and blue flanges
    a, b = sorted((su * TU1, su * SU0))
    us = span_us(a, b, 30)
    strip('white', -DECKW, DECKW, us, lambda u: deck(u) - 2.0, lambda u: deck(u) - 0.3)
    for sv in (-1.0, 1.0):
        v0, v1 = sorted((sv * (DECKW - 0.3), sv * (DECKW + 0.14)))
        strip('blue', v0, v1, us, lambda u: deck(u) - 2.15, lambda u: deck(u) - 1.55)
        strip('blue', v0, v1, us, lambda u: deck(u) - 0.75, lambda u: deck(u) - 0.3)

# the road from bank to bank, its footways, its white dashes
ROAD_US = sorted(set([-RAMP_END, RAMP_END, -SU1, SU1, -SU0, SU0, -TU1, TU1] + span_us(-RAMP_END, RAMP_END, 220)))
strip('asphalt', -ROADW, ROADW, ROAD_US, lambda u: deck(u) - 0.35, deck)
for sv in (-1.0, 1.0):
    v0, v1 = sorted((sv * ROADW, sv * FOOTW))
    strip('footway', v0, v1, ROAD_US, lambda u: deck(u) - 0.3, lambda u: deck(u) + 0.18)
for k in range(-18, 19):
    u0 = k * 6.0 - 1.5
    if abs(u0) + 3.0 < RAMP_END - 3.0:
        strip('paint', -0.14, 0.14, span_us(u0, u0 + 3.0, 3), lambda u: deck(u) - 0.05, lambda u: deck(u) + 0.025)
# the railings on the bascules and the side spans: a blue kerb, blue posts, a white rail
for a, b in ((-UC, -0.07), (0.07, UC), (-SU0, -TU1), (TU1, SU0)):
    us = span_us(a, b, 24)
    for sv in (-1.0, 1.0):
        v0, v1 = sorted((sv * FOOTW, sv * DECKW))
        strip('blue', v0, v1, us, lambda u: deck(u) - 0.3, lambda u: deck(u) + 0.6)
        r0, r1 = sorted((sv * (DECKW - 0.6), sv * (DECKW - 0.25)))
        strip('white', r0, r1, us, lambda u: deck(u) + 1.25, lambda u: deck(u) + 1.45)
        for u in span_us(a + 0.6, b - 0.6, max(2, int((b - a) / 1.6))):
            K.box('blue', u - 0.11, r0 + 0.05, u + 0.11, r1 - 0.05, deck(u) + 0.55, deck(u) + 1.3)
# the approaches: stone under the road down to the banks, parapets and their coping, a post at each end
for su in (-1.0, 1.0):
    a, b = sorted((su * SU1 - su * 0.2, su * RAMP_END))
    us = span_us(a, b, 30)
    K.prism_y('stone', -DECKW, DECKW, [(a, OTB)] + [(u, deck(u) - 0.3) for u in us] + [(b, OTB)])
    pu = [u for u in us if abs(u) <= RAMP_END - 3.0]
    for sv in (-1.0, 1.0):
        v0, v1 = sorted((sv * (DECKW - 0.6), sv * DECKW))
        strip('stone', v0, v1, pu, lambda u: deck(u) - 0.35, lambda u: deck(u) + 1.0)
        c0, c1 = sorted((sv * (DECKW - 0.7), sv * (DECKW + 0.1)))
        strip('trim', c0, c1, pu, lambda u: deck(u) + 0.95, lambda u: deck(u) + 1.2)
        ue = max(pu, key=abs)
        K.box('trim', ue, sv * DECKW - 0.5, ue + su * 0.9, sv * DECKW + 0.2, deck(ue) - 0.3, deck(ue) + 1.6)


# ------------------------------------------------------------------ a red Routemaster on the central span
def routemaster(u, v):
    """A Routemaster heading +u: its red panels, its two decks of glazing set back behind red pillars, the cream band
    between the decks, the rounded roof, the wheels."""
    z = deck(u)
    L2, W2 = 4.2, 1.22
    for au in (-2.9, 2.6):
        for sv in (-1.0, 1.0):
            v0, v1 = sorted((v + sv * (W2 - 0.3), v + sv * (W2 + 0.02)))
            K.prism_y('tyre', v0, v1, [(u + au + 0.52 * math.cos(math.pi * k / 4), z + 0.52 + 0.52 * math.sin(math.pi * k / 4)) for k in range(8)])
    K.box('busRed', u - L2, v - W2, u + L2, v + W2, z + 0.4, z + 1.05)
    K.box('glass', u - L2 + 0.12, v - W2 + 0.1, u + L2 - 0.12, v + W2 - 0.1, z + 1.0, z + 2.1)
    K.box('busRed', u - L2, v - W2, u + L2, v + W2, z + 2.05, z + 2.6)
    K.box('cream', u - L2 - 0.02, v - W2 - 0.03, u + L2 + 0.02, v + W2 + 0.03, z + 2.2, z + 2.36)
    K.box('glass', u - L2 + 0.12, v - W2 + 0.1, u + L2 - 0.12, v + W2 - 0.1, z + 2.55, z + 3.55)
    for z0, z1 in ((z + 1.0, z + 2.1), (z + 2.55, z + 3.55)):
        for au in span_us(-L2, L2, 7):
            for sv in (-1.0, 1.0):
                v0, v1 = sorted((v + sv * (W2 - 0.16), v + sv * W2))
                K.box('busRed', u + au - 0.11, v0, u + au + 0.11, v1, z0, z1)
        for vv in (-W2 + 0.08, -0.08, W2 - 0.24):
            K.box('busRed', u + L2 - 0.16, v + vv, u + L2, v + vv + 0.16, z0, z1)
            K.box('busRed', u - L2, v + vv, u - L2 + 0.16, v + vv + 0.16, z0, z1)
    K.prism_x('busRed', u - L2, u + L2, [(v - W2, z + 3.5), (v + W2, z + 3.5), (v + W2, z + 3.95), (v + W2 - 0.3, z + 4.3), (v - W2 + 0.3, z + 4.3),
                                         (v - W2, z + 3.95)])


routemaster(-13.0, -2.3)


# ------------------------------------------------------------------ tour boats on the river
def tour_boat(bx, by, hd, L):
    """A Thames tour boat, its bow pointing `hd`: the hull lofted from a broad stern to a pointed, raked bow with its sheer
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
    obox('hull', a0, a1, -cw, cw, zd - 0.2, zd + 0.8)
    obox('glass', a0 + 0.12, a1 - 0.12, -cw + 0.12, cw - 0.12, zd + 0.7, zd + 2.05)
    n = max(3, int((a1 - a0) / 1.6))
    for k in range(n + 1):
        al = a0 + (a1 - a0) * k / n
        for sc in (-1.0, 1.0):
            c_in, c_out = sc * (cw - 0.14), sc * (cw + 0.06)
            obox('hull', al - 0.1, al + 0.1, min(c_in, c_out), max(c_in, c_out), zd + 0.75, zd + 2.0)
    for c in (-cw, -cw / 3, cw / 3, cw):
        for al in (a0, a1):
            obox('hull', al - 0.08, al + 0.08, c - 0.1, c + 0.1, zd + 0.75, zd + 2.0)
    obox('hull', a0, a1, -cw, cw, zd + 1.95, zd + 2.2)
    obox('cabin', a0 - 0.3, a1 + 0.3, -cw - 0.22, cw + 0.22, zd + 2.2, zd + 2.42)
    w0, w1 = a1 - 2.6, a1 - 0.5
    obox('hull', w0, w1, -0.55 * cw, 0.55 * cw, zd + 2.4, zd + 2.75)
    obox('glass', w0 + 0.1, w1 - 0.1, -0.55 * cw + 0.1, 0.55 * cw - 0.1, zd + 2.7, zd + 3.35)
    for al in (w0, w1):
        for c in (-0.55 * cw, 0.55 * cw):
            obox('hull', al - 0.08, al + 0.08, c - 0.08, c + 0.08, zd + 2.7, zd + 3.35)
    obox('cabin', w0 - 0.2, w1 + 0.2, -0.55 * cw - 0.2, 0.55 * cw + 0.2, zd + 3.35, zd + 3.55)


tour_boat(-20.0, -42.0, math.radians(152.0), 20.0)
tour_boat(35.0, -40.0, math.radians(28.0), 16.0)
tour_boat(-34.0, 34.0, math.radians(-25.0), 18.0)

# ------------------------------------------------------------------ people on the footways and the banks
SPOTS = []
for k in range(34):
    u = -SU0 + 2.0 + (2 * SU0 - 4.0) * (k + rng.random() * 0.6) / 34
    if TU0 - 0.5 < abs(u) < TU1 + 0.5:
        continue
    sv = rng.choice((-1.0, 1.0))
    SPOTS.append((u, sv * rng.uniform(ROADW + 0.6, FOOTW - 0.6), deck(u) + 0.18))
SPOTS += [(-58.0, -18.0, BANKM), (-60.0, 15.0, BANKM), (-66.0, -17.0, BANKM), (58.0, -18.0, BANKM), (60.0, 15.0, BANKM), (66.0, -17.0, BANKM),
          (58.0, -30.0, BANKM)]
K.people(SPOTS, PL.people_scale(1.5), seed=1894)

carve_all()
K.build(ROLES, 'tb')

# everything built in the bridge's frame turned onto the tile
TURN = Matrix.Rotation(TH, 4, 'Z') @ Matrix.Translation((0.0, -D * S, 0.0))
for ob in set(bpy.data.objects) - TB:
    ob.matrix_world = TURN @ ob.matrix_world


# ------------------------------------------------------------------ trees on the banks in groups, clear of the bridge and the shore towers
def clear_of(x, y, r):
    u, v = to_local(x, y)
    m = r / S
    if abs(u) < UB + 2.0 + m:
        return True                                  # the river
    if abs(v) < DECKW + 4.0 + m:
        return True                                  # the approaches
    return abs(v) < SHV + 5.0 + m and abs(u) < SU1 + 4.0 + m


for k, (u, v, r, cap) in enumerate(((-61.0, -27.0, 4.0, 2), (-62.0, 24.0, 6.0, 4), (61.0, -27.0, 4.0, 2), (62.0, 24.0, 6.0, 4))):
    x, y = to_tile(u, v)
    wood(None, (x, y, r * S), kind='broadleaf', size=0.04, density=1.5, cap=cap, seed=21 + 5 * k, edge=0.1, gaps=0.1, avoid=clear_of)

render('tower-bridge')
