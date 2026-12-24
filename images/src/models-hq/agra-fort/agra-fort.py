# Agra Fort in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres with the Amar Singh Gate to
# the front: Akbar's fort of red sandstone, its round sweep drawn small enough to close inside the tile. The high
# curtain wall of coursed red sandstone, battered, its parapet carried out on stepped corbels over machicolations,
# kangura merlons along it each pierced with a loophole, a string course under it; round bastions with their own
# string courses, corbelled parapets, kanguras and chhatris; the lower outer curtain wall before it with its round
# towers; the berm, the dry moat with its stone scarp and grassy outer bank. The bent entry: the stone bridge on its
# arches over the moat, the ramp climbing along the outer wall's face, the landing, the outer gate in its arched
# frame between two turrets with chhatris; behind it the Amar Singh Gate, its deep pointed arch in a rectangular frame
# outlined in white marble, roundels in its spandrels, the frieze of glazed tiles, the gallery of little arches, the
# chhajja on brackets, the kanguras and three chhatris on columns along its top; the two octagonal towers either side
# with their blind arches, string courses and panels of blue and white tiles set in as raised inlay, each crowned with
# a great chhatri. Inside: the white Diwan-i-Am with its colonnade of cusped arches; the Anguri Bagh's lawns; on the
# river wall at the back the terrace with its cusped arcade, the white marble Khas Mahal between the two golden
# pavilions under their gilded bangla roofs, the octagonal Musamman Burj with its cusped arcade and gilded dome; the
# dry river bank behind with groups of trees; people on the bridge, the ramp and the terraces.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P agra-fort.py -- agra-fort-1024.png 1024 agra-fort.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery

setup(base=False)
S = 0.0247
PL = Plan(S, origin=(0.0, 0.0))
ROT = math.radians(-18.0)                           # the gate turned a little to the viewer
K = Kit(PL)

# ------------------------------------------------------------------ the plan, in metres, about the fort's middle
RH, RO, RB = 32.0, 43.0, 49.0                       # the high wall's face, the outer wall's, the scarp's
RS0, RS1 = 52.5, 57.0                               # the moat's outer bank, from its foot to its top
BE = 53.4                                           # the bridge's outer end, the causeway on from it
YB = 20.0                                           # the river wall's face at the back
ZI, ZF = 1.5, -2.5                                  # the floor within the high wall; the moat's and the river bank's
WH, OH = 20.0, 10.0                                 # the high wall's walk, the outer wall's
TZ = ZI + 5.0                                       # the palaces' terrace on the river wall
TB = -121.0                                         # the bridge's bearing (degrees)
RAMP = (-117.5, -104.0, 2.0)                        # the ramp from its foot to the landing, and the landing's height


def to_plan(x, y):
    """The plan's metres at the tile's (x, y), undoing the fort's turn."""
    c, s_ = math.cos(ROT), math.sin(ROT)
    return (c * x + s_ * y) / S, (c * y - s_ * x) / S


def to_tile(xm, ym):
    c, s_ = math.cos(ROT), math.sin(ROT)
    return (c * xm - s_ * ym) * S, (s_ * xm + c * ym) * S


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def axis(xm, ym):
    """Along and across the approach's bearing."""
    a = math.radians(TB)
    return xm * math.cos(a) + ym * math.sin(a), abs(-xm * math.sin(a) + ym * math.cos(a))


def level(xm, ym):
    """The ground's height in metres: the land round about, the moat and the river bank sunk, the fort's floor raised;
    the earth causeway from the bridge's end across the moat's outer bank."""
    r = math.hypot(xm, ym)
    if r > RS1:
        return 0.0
    if r > RS0:
        z = ZF * (1.0 - smooth((r - RS0) / (RS1 - RS0)))
        along, across = axis(xm, ym)
        if along < 0.0:
            return z
        top = 0.3 * (1.0 - smooth((r - BE + 0.5) / (RS1 - BE + 0.5)))
        return z + (top - z) * smooth((r - BE + 0.5) / 0.4) * smooth((5.0 - across) / 2.4)
    if ym > YB - 0.5 or r > RB - 0.5:
        return ZF
    if r < RH - 3.0:
        return ZI
    return 0.0


def base(x, y):
    xm, ym = to_plan(x, y)
    return level(xm, ym) * S + 0.0005 * scenery._nz(x * 3.0, y * 3.0, 2.1)


def bagh(xm, ym):
    """The Anguri Bagh's four lawns, between its paths."""
    return 1.0 < xm < 21.0 and -1.0 < ym < 9.0 and abs(xm - 11.0) > 1.0 and abs(ym - 4.0) > 1.0


def lane(xm, ym, x, y):
    """The paved causeway and the apron before the bridge, fading out on the grass."""
    along, across = axis(xm, ym)
    return along > 0.0 and across < 2.7 + 0.25 * math.sin(along) and along < RS1 + 2.5 + 1.2 * scenery._nz(x, y, 4.4)


def soften(mat):
    """Coursed stone that reads smooth at the map's size: the blocks' alternate tint near the first, the joints shallow."""
    for node in mat.node_tree.nodes:
        if node.bl_idname == 'ShaderNodeTexBrick':
            node.inputs['Color2'].default_value = (0.95, 0.95, 0.95, 1.0)
        elif node.bl_idname == 'ShaderNodeBump':
            node.inputs['Strength'].default_value = 0.22
    return mat


class Site:
    """The fort's grounds: flags within the walls, sand on the river bank, the paved apron before the bridge; grass in
    the moat and on its bank, kept clear of drifts."""
    order = 0

    def __init__(self, land_):
        self.court = land_.mat(soften(ashlar('afCourt', '#cdb491', '#e2d8cc', '#c3a986', 1.4, 1.0, S)))
        self.sand = land_.mat(material('afSand', '#d8c295', 0.95, vary='#cbb282', vary_scale=40.0, bump=0.2, bump_scale=500.0))
        self.lane = land_.mat(soften(ashlar('afLane', '#c4a283', '#e0d6cc', '#b99677', 1.0, 0.7, S)))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        xm, ym = to_plan(x, y)
        r = math.hypot(xm, ym)
        if r > BE - 0.5 and lane(xm, ym, x, y):
            return self.lane
        if r > RS1 - 0.4:
            return None
        if ym > YB - 0.5 + 1.2 * scenery._nz(x * 4.0, y * 4.0, 1.7) and r < RS0 + 1.0:
            return self.sand
        if r < RH - 3.0 and not bagh(xm, ym):
            return self.court
        return None

    def clear(self, x, y, r):
        xm, ym = to_plan(x, y)
        rr, rm = math.hypot(xm, ym), r / S
        bank = ym > YB + 2.0 + rm and rr < RS0 - rm
        beyond = rr > RS1 + 0.5 + rm and not lane(xm, ym, x, y)
        return bank or beyond

    def dress(self):
        """Nothing to lay."""


land = Land(base=base, grass=('#6c9a42', '#77a54a'))
land.add(Site(land))
land.build()
BEFORE = set(bpy.data.objects)

ROLES = {'red': cavity(soften(ashlar('afRed', '#b85a40', '#e3d3c8', '#ad543b', 1.1, 0.45, S)), 0.02, 0.5),
         'marble': cavity(material('afMarble', '#f2eee6', 0.35, vary='#e8e2d6', vary_scale=40, bump=0.05, bump_scale=300), 0.02, 0.6),
         'plaster': cavity(material('afPlaster', '#eee6d6', 0.6, vary='#e5dccb', vary_scale=24), 0.02, 0.6),
         'pave': soften(ashlar('afPave', '#c4a081', '#e0d6cc', '#b99576', 1.0, 0.6, S)),
         'tileBlue': material('afTileBlue', '#2d5fa6', 0.3, vary='#285797', vary_scale=200),
         'tileWhite': material('afTileWhite', '#efe9db', 0.3),
         'gold': material('afGold', '#d6a94a', 0.28, metallic=0.9),
         'shade': material('afShade', '#3b2a24', 0.9), 'door': M['door'], 'iron': M['iron']}
DOMES = {}
ROUND = bmesh.new()                                 # the bastions' round bodies, smooth


# ------------------------------------------------------------------ outlines and arches
def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ring(x, y, r, n, rot=0.0):
    return [(x + r * math.cos(rot + 2 * math.pi * k / n), y + r * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


def octagon(x, y, r):
    """An octagon with a face to each of the four quarters."""
    return ring(x, y, r, 8, math.pi / 8)


def arc_chain(r, a0, a1, n):
    return [(r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def pointed(uc, w, zs, n=6):
    """A pointed arch's curve w wide from its left springing at zs over the apex to its right springing."""
    rho, top = 0.8 * w, math.acos(-0.375)
    left = [(uc + 0.3 * w + rho * math.cos(math.pi + (top - math.pi) * k / n), zs + rho * math.sin(math.pi + (top - math.pi) * k / n))
            for k in range(n + 1)]
    return left + [(2 * uc - u, z) for u, z in reversed(left[:-1])]


def cusped(uc, w, zs, n=30, lobes=5):
    """A cusped pointed arch's curve: its lobes between little cusps pointing in, the middle lobe under the apex."""
    pts = pointed(uc, w, zs, n // 2)
    out = []
    for i, (u, z) in enumerate(pts):
        t = i / (len(pts) - 1)
        b = 0.1 * w * (1.0 - abs(math.sin(math.pi * lobes * t))) ** 3 * math.sin(math.pi * t) ** 0.5
        du, dz = uc - u, zs + 0.2 * w - z
        m = math.hypot(du, dz)
        out.append((u + du / m * b, z + dz / m * b))
    return out


def semi(uc, w, zs, n=12):
    return [(uc - w / 2 * math.cos(math.pi * k / n), zs + w / 2 * math.sin(math.pi * k / n)) for k in range(n + 1)]


def arch_frame(curve, z0, left, right, ztop):
    """The face round an arched opening (u, z) from left to right and z0 to ztop: up the jambs from z0, round the arch
    (`curve`, springing to springing), to the top."""
    return [(left, z0), (curve[0][0], z0)] + curve + [(curve[-1][0], z0), (right, z0), (right, ztop), (left, ztop)]


def spandrel(curve, left, right, ztop):
    """The wall over an arch that springs from columns: from its springing up to ztop."""
    zs = curve[0][1]
    return [(left, zs)] + curve + [(right, zs), (right, ztop), (left, ztop)]


def edges(outline):
    """Each edge of a polygon with its outward normal and length."""
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(outline, outline[1:] + outline[:1]))
    pts = outline if area > 0 else list(reversed(outline))
    out = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        length = math.hypot(bx - ax, by - ay)
        out.append((ax, ay, bx, by, (by - ay) / length, -(bx - ax) / length, length))
    return out


def face(ax, ay, bx, by, nx, ny):
    """The end of a wall's face from which a relief's u runs towards the other end: (x, y, length)."""
    length = math.hypot(bx - ax, by - ay)
    if (-ny * (bx - ax) + nx * (by - ay)) > 0:
        return ax, ay, length
    return bx, by, length


# ------------------------------------------------------------------ the parts
def merlon(role, x, y, nx, ny, z, w, h, d0, d1):
    """A kangura merlon standing at (x, y) on a parapet: its pointed cap, a loophole slit right through it."""
    cap = [(-w / 2, z + h), (-0.42 * w, z + h + 0.18 * w), (-0.26 * w, z + h + 0.34 * w), (-0.1 * w, z + h + 0.44 * w), (0.0, z + h + 0.48 * w)]
    s, a, b = 0.09, z + 0.25 * h, z + 0.85 * h
    left = [(-w / 2, z), (0.0, z), (0.0, a), (-s, a), (-s, b), (0.0, b)] + list(reversed(cap))
    K.relief(role, x, y, nx, ny, d0, d1, left)
    K.relief(role, x, y, nx, ny, d0, d1, [(-u, v) for u, v in left])


def corbel(x, y, nx, ny, f, zt, w=0.45):
    """A corbel stepping out in three courses from the wall's face (at f) under a parapet whose foot is at zt."""
    K.side_prism('red', x, y, nx, ny, w, [(f - 0.2, zt - 1.25), (f + 0.35, zt - 1.25), (f + 0.35, zt - 0.85), (f + 0.7, zt - 0.85), (f + 0.7, zt - 0.45),
                                          (f + 1.0, zt - 0.45), (f + 1.0, zt), (f - 0.2, zt)])


def bracket(role, x, y, nx, ny, z, out, w=0.3):
    """A carved bracket under an eave: its foot on the wall, curving out to carry the chhajja at z."""
    K.side_prism(role, x, y, nx, ny, w, [(-0.1, z - out * 1.1), (0.12, z - out * 1.1), (0.3 * out, z - out * 0.72), (0.6 * out, z - out * 0.42),
                                         (0.85 * out, z - out * 0.22), (0.9 * out, z), (-0.1, z)])


def chajja(role, outline, z, out=1.2, drop=0.45, t=0.28, step=1.4):
    """The chhajja: a thin stone eave sloping out round a building, on brackets."""
    bm = K.bm(role)
    outer = offset_outline(outline, out)
    n = len(outline)
    for k in range(n):
        j = (k + 1) % n
        loop = ((outline[k], z), (outer[k], z - drop), (outer[j], z - drop), (outline[j], z))
        add_prism(bm, [bm.verts.new(PL.p(px, py, zz)) for (px, py), zz in loop], [bm.verts.new(PL.p(px, py, zz + t)) for (px, py), zz in loop])
    for ax, ay, bx, by, nx, ny, length in edges(outline):
        m = max(1, int(length / step))
        for i in range(m):
            f = (i + 0.5) / m
            bracket(role, ax + (bx - ax) * f, ay + (by - ay) * f, nx, ny, z - 0.02, min(out * 0.8, 0.9), min(0.3, out * 0.3))


def column(role, x, y, z0, z1, r):
    """A column: its moulded base, the octagonal shaft, the capital."""
    hb, hc = min(0.3, 0.12 * (z1 - z0)), min(0.4, 0.15 * (z1 - z0))
    K.solid(role, octagon(x, y, r * 1.6), z0, z0 + hb)
    K.solid(role, octagon(x, y, r), z0 + hb - 0.02, z1 - hc + 0.02)
    K.solid(role, octagon(x, y, r * 1.3), z1 - hc, z1 - 0.45 * hc)
    K.solid(role, octagon(x, y, r * 1.75), z1 - 0.47 * hc, z1)


def revolve(bm, x, y, z, prof, segs):
    rings = []
    for r, zz in prof:
        if r < 1e-6:
            rings.append([bm.verts.new(PL.p(x, y, z + zz))])
        else:
            rings.append([bm.verts.new(PL.p(x + r * math.cos(2 * math.pi * k / segs), y + r * math.sin(2 * math.pi * k / segs), z + zz)) for k in range(segs)])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1:
            for k in range(segs):
                bm.faces.new((a[0], b[(k + 1) % segs], b[k]))
        elif len(b) == 1:
            for k in range(segs):
                bm.faces.new((a[k], a[(k + 1) % segs], b[0]))
        else:
            for k in range(segs):
                bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))


def dome(role, x, y, z, r):
    """A Mughal dome swelling from its neck to a lotus-bud point, with its kalash finial."""
    prof = [(0.0, 0.0), (0.84, 0.0), (0.97, 0.16), (1.02, 0.4), (0.95, 0.68), (0.75, 0.96), (0.47, 1.2), (0.2, 1.4), (0.06, 1.53), (0.0, 1.57)]
    revolve(DOMES.setdefault(role, bmesh.new()), x, y, z, [(a * r, b * r) for a, b in prof], 24)
    K.blob('gold', x, y, z + 1.6 * r + 0.2, max(0.16, 0.11 * r), 1.3)
    K.blob('gold', x, y, z + 1.6 * r + 0.62, max(0.12, 0.075 * r), 1.1)
    K.box('gold', x - 0.05, y - 0.05, x + 0.05, y + 0.05, z + 1.5 * r, z + 1.6 * r + 0.6 + 0.25 * r)


def chhatri(x, y, z, r, h, dome_role='marble', post='red'):
    """A chhatri: its octagonal plinth, eight columns, brackets under the chhajja, the drum and the dome."""
    K.solid(post, octagon(x, y, r * 1.12), z - 0.4, z + 0.05)
    cr = max(0.12, 0.085 * r)
    for k in range(8):
        a = math.pi / 8 + 2 * math.pi * k / 8
        c, s_ = math.cos(a), math.sin(a)
        column(post, x + 0.86 * r * c, y + 0.86 * r * s_, z + 0.05, z + h, cr)
        bracket(post, x + (0.86 * r + cr) * c, y + (0.86 * r + cr) * s_, c, s_, z + h + 0.3, 0.3 * r, 0.16)
    K.solid(post, octagon(x, y, r * 0.98), z + h, z + h + 0.32)
    bm = K.bm(post)
    lo = [bm.verts.new(PL.p(px, py, z + h + 0.05)) for px, py in octagon(x, y, r * 1.38)]
    hi = [bm.verts.new(PL.p(px, py, z + h + 0.42)) for px, py in octagon(x, y, r * 0.95)]
    add_prism(bm, lo, hi)
    K.solid(post, octagon(x, y, r * 0.84), z + h + 0.3, z + h + 0.8)
    dome(dome_role, x, y, z + h + 0.8, 0.8 * r)


def tile_panel(x, y, nx, ny, d, u0, u1, z0, z1):
    """A panel of glazed tiles set into the stone as raised inlay: its blue ground in a white border, white lozenges along it."""
    K.relief('tileBlue', x, y, nx, ny, d - 0.1, d + 0.1, quad(u0, z0, u1, z1))
    b = 0.13
    for q in (quad(u0, z0, u1, z0 + b), quad(u0, z1 - b, u1, z1), quad(u0, z0, u0 + b, z1), quad(u1 - b, z0, u1, z1)):
        K.relief('tileWhite', x, y, nx, ny, d, d + 0.15, q)
    n = max(1, int((u1 - u0 - 0.3) / 0.75))
    w = (u1 - u0 - 0.3) / n
    zc, hh = (z0 + z1) / 2, (z1 - z0) / 2 - 0.24
    for k in range(n):
        uc = u0 + 0.15 + (k + 0.5) * w
        K.relief('tileWhite', x, y, nx, ny, d, d + 0.16, [(uc, zc - hh), (uc + 0.34 * w, zc), (uc, zc + hh), (uc - 0.34 * w, zc)])


def arcade_band(role, ax, ay, bx, by, nx, ny, n, z0, zs, ztop, d0, d1, p, kind=pointed):
    """A band of n arches on a wall's face (outward normal nx, ny) from a to b: piers and the wall over the arches
    standing from d0 to d1, each arch's field left at the face behind."""
    x, y, length = face(ax, ay, bx, by, nx, ny)
    w = length / n
    for k in range(n):
        uc = (k + 0.5) * w
        K.relief(role, x, y, nx, ny, d0, d1, arch_frame(kind(uc, w - 2 * p, zs), z0, k * w, (k + 1) * w, ztop))


def niche(role, x, y, nx, ny, d, w, z0, h, deep=0.35, dark=False):
    """A blind arch on a face at (x, y): its frame standing out `deep`, a band of moulding round it, the field set
    back; with `dark` a window's dark at its heart."""
    zs = z0 + h - 0.74 * w
    K.relief(role, x, y, nx, ny, d - 0.1, d + deep, arch_frame(pointed(0.0, w, zs), z0, -w / 2 - 0.45, w / 2 + 0.45, z0 + h + 0.45))
    K.relief(role, x, y, nx, ny, d - 0.1, d + deep * 0.5, arch_frame(pointed(0.0, w - 0.36, zs), z0, -w / 2, w / 2, z0 + h))
    if dark:
        K.relief('shade', x, y, nx, ny, d - 0.1, d + 0.04, [(-w * 0.28, z0 + 0.3)] + pointed(0.0, w * 0.56, zs + 0.1)[:-1] + [(w * 0.28, z0 + 0.3)])


def mitres(V):
    """For a chain of points on a circle about the middle, each stretch's mitres at its two ends: the radial direction,
    stretched so that a course set out from the face keeps its distance, and the stretches meet without overlapping."""
    c = math.cos(math.asin(math.dist(V[0], V[1]) / (2.0 * math.hypot(*V[0]))))
    unit = [(x / math.hypot(x, y) / c, y / math.hypot(x, y) / c) for x, y in V]
    return list(zip(unit, unit[1:]))


def wall_run(ax, ay, bx, by, nx, ny, sec, ma=None, mb=None):
    """A stretch of wall from a to b, its face on the line, its section (u in from the face, z) carried along; its ends
    cut along the mitres ma and mb (square when none)."""
    (pa, qa), (pb, qb) = ma or (nx, ny), mb or (nx, ny)
    bm = K.bm('red')
    add_prism(bm, [bm.verts.new(PL.p(ax - pa * u, ay - qa * u, z)) for u, z in sec], [bm.verts.new(PL.p(bx - pb * u, by - qb * u, z)) for u, z in sec])


def arc_band(role, r0, r1, a0, a1, za, zb, n):
    """Masonry between radii r0 and r1 from bearing a0 to a1 (degrees), its foot and top (za at the start, zb at the end)
    rising evenly along it."""
    bm = K.bm(role)
    for k in range(n):
        loops = []
        for t in (k / n, (k + 1) / n):
            a = math.radians(a0 + (a1 - a0) * t)
            lo, hi = za[0] + (zb[0] - za[0]) * t, za[1] + (zb[1] - za[1]) * t
            loops.append([bm.verts.new(PL.p(r * math.cos(a), r * math.sin(a), z)) for r, z in ((r0, lo), (r1, lo), (r1, hi), (r0, hi))])
        add_prism(bm, *loops)


def crown(ax, ay, bx, by, nx, ny, top, batter, machicolated, mw, mh, step, ma=None, mb=None):
    """The top of a stretch of wall: the string course, the parapet (carried out on corbels over machicolations on the
    high wall), and the kangura merlons each with its loophole; the courses' ends cut along the wall's mitres."""
    x, y, length = face(ax, ay, bx, by, nx, ny)
    ux, uy = -ny, nx
    (pa, qa), (pb, qb) = ma or (nx, ny), mb or (nx, ny)

    def at(u):
        return x + ux * u, y + uy * u

    def course(d0, d1, z0, z1):
        K.solid('red', [(ax + pa * d0, ay + qa * d0), (ax + pa * d1, ay + qa * d1), (bx + pb * d1, by + qb * d1), (bx + pb * d0, by + qb * d0)], z0, z1)

    zc = top - (3.1 if machicolated else 2.2)
    fs = -batter * (zc - ZF + 0.5) / (top - ZF + 0.5)
    course(fs - 0.25, fs + 0.32, zc - 0.22, zc + 0.22)
    if machicolated:
        m = max(1, int(length / 1.6))
        for i in range(m):
            corbel(*at((i + 0.5) * length / m), nx, ny, -batter, top - 0.85)
        course(-0.5, 0.0, top - 0.85, top - 0.4)
        course(-batter - 0.1, 0.0, top - 0.4, top + 0.6)
        zm, dm = top + 0.6, (-0.6, 0.0)
    else:
        course(-batter - 0.1, -batter + 0.45, top - 0.3, top + 0.5)
        zm, dm = top + 0.5, (-batter - 0.05, -batter + 0.4)
    m = max(1, int(length / step))
    for i in range(m):
        merlon('red', *at((i + 0.5) * length / m), nx, ny, zm, mw, mh, *dm)


def round_tower(cx, cy, r, top, machicolated, kiosk):
    """A round bastion: its battered body, string courses, the parapet ring (on corbels when machicolated), kanguras
    pierced with loopholes, a chhatri on top."""
    rb = r + 0.6 * (top - ZF) / 24.5
    revolve(ROUND, cx, cy, ZF - 0.5, [(0.0, 0.0), (rb, 0.0), (r, top + 0.4 - ZF + 0.5), (0.0, top + 0.4 - ZF + 0.5)], 40)
    courses = [6.0, top - 3.1] if machicolated else [top - 2.2]
    for z in courses:
        rz = rb - (rb - r) * (z - ZF + 0.5) / (top + 0.4 - ZF + 0.5)
        revolve(ROUND, cx, cy, z - 0.22, [(0.0, 0.0), (rz + 0.32, 0.0), (rz + 0.32, 0.44), (0.0, 0.44)], 40)
    if machicolated:
        m = int(2 * math.pi * r / 1.6)
        for j in range(m):
            a = 2 * math.pi * (j + 0.5) / m
            corbel(cx + r * math.cos(a), cy + r * math.sin(a), math.cos(a), math.sin(a), 0.0, top - 0.85)
        K.band('red', ring(cx, cy, r + 0.5, 40), top - 0.85, top - 0.4, 0.5)
        K.band('red', ring(cx, cy, r - 0.1, 40), top - 0.4, top + 0.6, 1.1)
        rm, zm, mw, mh, md, step = r + 1.0, top + 0.6, 1.2, 1.15, -0.6, 2.0
    else:
        K.band('red', ring(cx, cy, r - 0.1, 32), top + 0.1, top + 0.9, 0.55)
        rm, zm, mw, mh, md, step = r + 0.45, top + 0.9, 1.0, 0.9, -0.45, 1.8
    m = int(2 * math.pi * rm / step)
    for j in range(m):
        a = 2 * math.pi * (j + 0.5) / m
        merlon('red', cx + rm * math.cos(a), cy + rm * math.sin(a), math.cos(a), math.sin(a), zm, mw, mh, md, 0.0)
    if kiosk:
        chhatri(cx, cy, top + 0.4, kiosk, kiosk * 1.25)


def bangla(cx, cy, z0, length, width, rise, droop, ribs=9, t=0.22):
    """A gilded bangla roof: a vault curving down to its long eaves, its ridge drooping to the ends, ribs over it,
    and a marble infill under each end."""
    bm = DOMES.setdefault('gold', bmesh.new())
    nu, nv = 8 * ribs, 12

    def zt(u, v):
        return z0 + rise * (1.0 - v * v) - droop * u * u + 0.07 * max(0.0, math.cos(math.pi * ribs * u)) ** 12

    us = [-1.0 + 2.0 * i / nu for i in range(nu + 1)]
    vs = [-1.0 + 2.0 * j / nv for j in range(nv + 1)]
    top = [[bm.verts.new(PL.p(cx + length / 2 * u, cy + width / 2 * v, zt(u, v))) for v in vs] for u in us]
    bot = [[bm.verts.new(PL.p(cx + length / 2 * u, cy + width / 2 * v, zt(u, v) - t)) for v in vs] for u in us]
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]))
            bm.faces.new((bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j], bot[i][j]))
    rim = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]
    for (i0, j0), (i1, j1) in zip(rim, rim[1:] + rim[:1]):
        bm.faces.new((top[i0][j0], bot[i0][j0], bot[i1][j1], top[i1][j1]))
    for s_ in (-1.0, 1.0):
        K.prism_x('marble', cx + s_ * (length / 2 - 0.9) - 0.15, cx + s_ * (length / 2 - 0.9) + 0.15,
                  [(cy + width / 2 * v * 0.8, z0 - 0.05) for v in (-1.0, 1.0)]
                  + [(cy + width / 2 * v, zt(s_ * (1.0 - 1.8 / length), v) - t) for v in vs[::-1] if abs(v) < 0.8])


def pavilion(role, x0, y0, x1, y1, z0, h, bays, roof='flat', corners=(), deep=2.0):
    """A pavilion of the palaces facing -y: its plinth, the colonnade of cusped arches across its verandah, the hall
    behind with its cusped doorways, the chhajja on brackets, then a balustrade and chhatris, or a gilded bangla roof."""
    hc = h * 0.6
    K.box(role, x0 - 0.4, y0 - 0.4, x1 + 0.4, y1 + 0.4, z0 - 0.6, z0)
    K.box(role, x0 + 0.3, y0 + deep, x1 - 0.3, y1, z0, z0 + h)
    K.box(role, x0, y0, x1, y1, z0 + h - 0.05, z0 + h + 0.35)
    w = (x1 - x0) / bays
    for k in range(bays + 1):
        column(role, x0 + min(max(k * w, 0.35), x1 - x0 - 0.35), y0 + 0.35, z0, z0 + hc, 0.26)
    for k in range(bays):
        uc = (k + 0.5) * w
        K.relief(role, x0, y0, 0.0, -1.0, -0.7, 0.0, spandrel(cusped(uc, w - 0.75, z0 + hc), k * w, (k + 1) * w, z0 + h))
        K.relief('shade', x0, y0 + deep, 0.0, -1.0, -0.05, 0.05, [(uc - 0.55, z0)] + cusped(uc, 1.1, z0 + hc * 0.75)[1:-1] + [(uc + 0.55, z0)])
    K.relief(role, x0, 0.0, -1.0, 0.0, -0.7, 0.0, spandrel(cusped(-y0 - deep / 2, deep - 0.75, z0 + hc), -y0 - deep, -y0, z0 + h))
    column(role, x0 + 0.35, y0 + deep - 0.35, z0, z0 + hc, 0.26)
    m = max(1, int((y1 - y0 - deep) / 2.6))
    span = (y1 - y0 - deep) / m
    for k in range(m):
        niche(role, x0 + 0.3, y0 + deep + (k + 0.5) * span, -1.0, 0.0, 0.0, min(1.4, span - 1.0), z0 + 0.4, hc + 0.6, 0.25)
    if roof == 'bangla':
        bangla((x0 + x1) / 2, (y0 + y1) / 2, z0 + h + 0.35, x1 - x0 + 1.4, y1 - y0 + 1.6, 2.4, 0.8)
        return
    chajja(role, rect(x0, y0, x1, y1), z0 + h + 0.3, 1.0, 0.4, 0.22, 1.6)
    K.parapet([(x0 + 0.2, y0 + 0.2), (x1 - 0.2, y0 + 0.2), (x1 - 0.2, y1 - 0.2), (x0 + 0.2, y1 - 0.2)], z0 + h + 0.35, closed=True, h=0.8, spacing=0.55,
              role=role)
    for cx, cy in corners:
        chhatri(cx, cy, z0 + h + 0.35, 1.3, 1.9, 'marble', role)


# ------------------------------------------------------------------ the high curtain wall, its bastions
A0 = math.degrees(math.asin(YB / RH))
HV = arc_chain(RH, A0, A0 - 360.0 + 2 * (90.0 - A0), 18)       # round the front from the back corner on the right to the one on the left
HSEC = [(0.0, ZF - 0.5), (6.5, ZF - 0.5), (6.5, WH), (1.0, WH)]
MH = mitres(HV)
for k in range(18):
    (ax, ay), (bx, by) = HV[k], HV[k + 1]
    mx, my = (ax + bx) / 2, (ay + by) / 2
    nx, ny = mx / math.hypot(mx, my), my / math.hypot(mx, my)
    wall_run(ax, ay, bx, by, nx, ny, HSEC, *MH[k])
    if k not in (7, 8, 9, 10):                                   # behind the gate and its towers
        crown(ax, ay, bx, by, nx, ny, WH, 1.0, True, 1.25, 1.2, 2.0, *MH[k])
for k in (0, 3, 6, 12, 15, 18):
    vx, vy = HV[k]
    rr = math.hypot(vx, vy)
    round_tower(vx + vx / rr * 1.5, vy + vy / rr * 1.5, 5.5, WH, True, 2.3)

# ------------------------------------------------------------------ the river wall at the back, under the palaces' terrace
K.box('red', -25.0, YB - 6.5, 25.0, YB, ZF - 0.5, TZ)
for x0, x1 in ((-24.0, -8.0), (22.0, 24.5)):
    crown(x0, YB, x1, YB, 0.0, 1.0, TZ, 0.0, False, 1.0, 0.9, 1.8)

# ------------------------------------------------------------------ the outer curtain wall, its towers, the berm and the moat
B0 = math.degrees(math.asin(YB / RO))
OV = arc_chain(RO, B0, B0 - 360.0 + 2 * (90.0 - B0), 24)
OSEC = [(0.0, ZF - 0.5), (3.0, ZF - 0.5), (3.0, OH), (0.35, OH)]
MO = mitres(OV)
for k in range(24):
    (ax, ay), (bx, by) = OV[k], OV[k + 1]
    mx, my = (ax + bx) / 2, (ay + by) / 2
    nx, ny = mx / math.hypot(mx, my), my / math.hypot(mx, my)
    wall_run(ax, ay, bx, by, nx, ny, OSEC, *MO[k])
    if k not in (11, 12):                                        # behind the outer gate
        crown(ax, ay, bx, by, nx, ny, OH, 0.35, False, 1.1, 0.95, 1.9, *MO[k])
for s_ in (-1.0, 1.0):                                           # the outer wall closing on the river bank, on its retaining wall
    wall_run(s_ * 26.0, YB, s_ * OV[0][0], YB, 0.0, 1.0, OSEC)
    crown(s_ * 26.0, YB, s_ * OV[0][0], YB, 0.0, 1.0, OH, 0.35, False, 1.1, 0.95, 1.9)
    lo, hi = sorted((s_ * 25.5, s_ * math.sqrt(RB * RB - YB * YB)))
    K.box('red', lo, YB - 1.0, hi, YB, ZF - 0.5, 0.3)
for k in (0, 3, 6, 9, 18, 21, 24):
    vx, vy = OV[k]
    rr = math.hypot(vx, vy)
    round_tower(vx + vx / rr, vy + vy / rr, 3.0, OH, False, 0.0)
C0 = math.degrees(math.asin(YB / RB))
SV = arc_chain(RB, C0, C0 - 360.0 + 2 * (90.0 - C0), 64)
for (ax, ay), (bx, by) in zip(SV, SV[1:]):                       # the scarp, the moat's inner side, with its coping
    ra, rb_ = math.hypot(ax, ay), math.hypot(bx, by)
    for r0, r1, z0, z1 in ((RB - 1.0, RB, ZF - 0.5, 0.0), (RB - 1.15, RB + 0.2, 0.0, 0.3)):
        K.solid('red', [(ax * r0 / ra, ay * r0 / ra), (ax * r1 / ra, ay * r1 / ra), (bx * r1 / rb_, by * r1 / rb_), (bx * r0 / rb_, by * r0 / rb_)], z0, z1)

# ------------------------------------------------------------------ the bent entry: the bridge on its arches, the ramp along the wall, the landing
bx_, by_ = math.cos(math.radians(TB)), math.sin(math.radians(TB))
BX0, BY0 = (RB - 1.1) * bx_, (RB - 1.1) * by_
BL = BE - RB + 1.1
ZA = -0.95                                                       # the arches' springing
for u0, u1 in ((0.0, 1.0), (2.7, 3.5), (5.2, BL)):              # the abutment against the scarp, the pier, the one in the bank
    K.relief('red', BX0, BY0, by_, -bx_, -2.75, 2.75, quad(u0, ZF - 0.5, u1, ZA))
for uc, left, right in ((1.85, 0.0, 3.1), (4.35, 3.1, BL)):       # the two arches, the walling over them, their roll mouldings
    K.relief('red', BX0, BY0, by_, -bx_, -2.75, 2.75, spandrel(semi(uc, 1.7, ZA), left, right, 0.3))
    for s_ in (-1.0, 1.0):
        K.relief('red', BX0, BY0, by_, -bx_, s_ * 2.75, s_ * 2.95, semi(uc, 2.3, ZA) + semi(uc, 1.7, ZA)[::-1])
K.relief('pave', BX0, BY0, by_, -bx_, -2.4, 2.4, quad(-0.3, 0.2, BL + 0.3, 0.32))
for s_ in (-1.0, 1.0):
    K.relief('red', BX0, BY0, by_, -bx_, s_ * 2.35, s_ * 2.8, quad(0.0, 0.3, BL, 1.25))
    K.relief('red', BX0, BY0, by_, -bx_, s_ * 2.3, s_ * 2.85, quad(-0.1, 1.25, BL + 0.1, 1.4))
GZ = RAMP[2]
STEPS = 24
arc_band('red', 43.2, 47.85, RAMP[0], RAMP[1], (-0.6, -0.1), (-0.6, GZ - 0.1), STEPS)          # the ramp, its paving ribbed across, its parapet
arc_band('pave', 43.3, 47.4, RAMP[0], RAMP[1], (-0.12, 0.0), (GZ - 0.12, GZ), STEPS)
arc_band('red', 47.4, 47.9, RAMP[0], RAMP[1], (-0.2, 1.0), (GZ - 0.2, GZ + 1.0), STEPS)
for k in range(STEPS):
    am = math.radians(RAMP[0] + (RAMP[1] - RAMP[0]) * (k + 0.5) / STEPS)
    zm = GZ * (k + 0.5) / STEPS
    K.relief('pave', 43.3 * math.cos(am), 43.3 * math.sin(am), math.sin(am), -math.cos(am), -0.07, 0.07, quad(0.0, zm - 0.05, 4.1, zm + 0.08))
arc_band('red', 42.6, 47.85, RAMP[1] - 0.5, -78.0, (-0.6, GZ - 0.1), (-0.6, GZ - 0.1), 12)      # the landing along the wall to the gate
arc_band('pave', 42.6, 47.4, RAMP[1] - 0.5, -78.0, (GZ - 0.12, GZ), (GZ - 0.12, GZ), 12)
arc_band('red', 47.4, 47.9, RAMP[1] - 0.5, -78.0, (GZ - 0.2, GZ + 1.0), (GZ - 0.2, GZ + 1.0), 12)
arc_band('red', 42.6, 47.9, -78.6, -78.0, (GZ - 0.1, GZ + 1.0), (GZ - 0.1, GZ + 1.0), 1)

# ------------------------------------------------------------------ the outer gate: its arch in a rectangular frame between two turrets
K.box('red', -6.5, -44.5, 6.5, -38.0, ZF - 0.5, 13.2)
K.relief('red', 0.0, -44.5, 0.0, -1.0, -0.1, 1.0, arch_frame(pointed(0.0, 4.8, GZ + 4.0), GZ, -4.4, 4.4, GZ + 9.4))
K.relief('red', 0.0, -44.5, 0.0, -1.0, -0.1, 0.5, arch_frame(pointed(0.0, 4.0, GZ + 4.0), GZ, -2.4, 2.4, GZ + 7.8))
K.opening('door', 0.0, -44.5, GZ, 2.8, 5.4, 0.0, -1.0, 'pointed', 0.1)
for q in (quad(-4.25, GZ + 9.1, 4.25, GZ + 9.25), quad(-4.25, GZ, -4.1, GZ + 9.25), quad(4.1, GZ, 4.25, GZ + 9.25)):
    K.relief('marble', 0.0, -44.5, 0.0, -1.0, 0.9, 1.05, q)
for s_ in (-1.0, 1.0):
    K.relief('marble', 0.0, -44.5, 0.0, -1.0, 0.9, 1.06, ring(s_ * 3.3, GZ + 8.1, 0.38, 10))
K.relief('red', 0.0, -44.5, 0.0, -1.0, -0.1, 1.15, quad(-6.6, GZ + 9.4, 6.6, GZ + 9.8))
chajja('red', rect(-6.5, -44.5, 6.5, -38.0), 12.8, 1.0, 0.4, 0.25, 1.3)
for k in range(6):
    merlon('red', -5.4 + 2.16 * k, -44.3, 0.0, -1.0, 13.2, 1.1, 0.95, -0.5, 0.0)
for s_ in (-1.0, 1.0):
    tx, ty = s_ * 7.4, -43.3
    K.solid('red', octagon(tx, ty, 2.4), ZF - 0.5, 15.4)
    for z in (6.0, 11.0):
        K.band('red', octagon(tx, ty, 2.4), z, z + 0.35, 0.25)
    for a in (-135.0, -90.0, -45.0):
        c, s2 = math.cos(math.radians(a)), math.sin(math.radians(a))
        niche('red', tx + 2.22 * c, ty + 2.22 * s2, c, s2, 0.0, 0.9, GZ + 0.9, 3.0, 0.25)
        niche('red', tx + 2.22 * c, ty + 2.22 * s2, c, s2, 0.0, 0.8, 11.7, 2.2, 0.22, True)
    chajja('red', octagon(tx, ty, 2.4), 15.2, 0.8, 0.35, 0.22, 1.0)
    chhatri(tx, ty, 15.4, 1.5, 2.1)

# ------------------------------------------------------------------ the Amar Singh Gate between its octagonal towers
GF, GB, GH = -34.0, -22.0, 24.0
K.box('red', -9.0, GF, 9.0, GB, ZF - 0.5, GH)
K.relief('red', 0.0, GF, 0.0, -1.0, -0.1, 1.6, arch_frame(pointed(0.0, 7.6, 9.0), 0.0, -6.2, 6.2, 19.5))     # the pishtaq round its deep arch
K.relief('red', 0.0, GF, 0.0, -1.0, -0.1, 0.8, arch_frame(pointed(0.0, 6.6, 9.0), 0.0, -3.8, 3.8, 15.2))
K.opening('door', 0.0, GF, 0.0, 4.2, 7.6, 0.0, -1.0, 'pointed', 0.1)
niche('red', 0.0, GF, 0.0, -1.0, 0.0, 2.2, 8.6, 4.4, 0.3, True)
for q in (quad(-6.0, 19.15, 6.0, 19.35), quad(-6.0, 0.0, -5.8, 19.35), quad(5.8, 0.0, 6.0, 19.35)):
    K.relief('marble', 0.0, GF, 0.0, -1.0, 1.5, 1.66, q)
K.relief('marble', 0.0, GF, 0.0, -1.0, 1.5, 1.66, pointed(0.0, 8.1, 9.0) + pointed(0.0, 7.75, 9.0)[::-1])
for s_ in (-1.0, 1.0):
    K.relief('marble', 0.0, GF, 0.0, -1.0, 1.5, 1.68, ring(s_ * 4.9, 16.6, 0.62, 12))
    K.relief('tileBlue', 0.0, GF, 0.0, -1.0, 1.6, 1.74, ring(s_ * 4.9, 16.6, 0.36, 12))
tile_panel(0.0, GF, 0.0, -1.0, 0.0, -8.6, 8.6, 19.9, 21.5)
arcade_band('red', -9.0, GF, 9.0, GF, 0.0, -1.0, 7, 21.7, 22.4, 23.3, -0.1, 0.45, 0.32)
chajja('red', rect(-9.0, GF, 9.0, GB), 23.6, 1.3, 0.45, 0.28, 1.4)
for k in range(8):
    merlon('red', -7.9 + 2.257 * k, GF + 0.3, 0.0, -1.0, GH, 1.25, 1.15, -0.6, 0.0)
for x in (-5.0, 0.0, 5.0):
    chhatri(x, GF + 5.5, GH, 1.6, 2.4)
for s_ in (-1.0, 1.0):
    tx, ty = s_ * 14.0, -30.5
    K.solid('red', octagon(tx, ty, 6.0), ZF - 0.5, 27.0)
    for z in (8.0, 13.2, 22.0):
        K.band('red', octagon(tx, ty, 6.0), z, z + 0.45, 0.32)
    ap = 6.0 * math.cos(math.pi / 8)
    half = 6.0 * math.sin(math.pi / 8) - 0.3
    for a in ((180.0, -135.0, -90.0, -45.0) if s_ < 0 else (-135.0, -90.0, -45.0, 0.0)):
        c, s2 = math.cos(math.radians(a)), math.sin(math.radians(a))
        fx, fy = tx + ap * c, ty + ap * s2
        niche('red', fx, fy, c, s2, 0.0, 2.3, 1.2, 5.6, 0.35)
        tile_panel(fx, fy, c, s2, 0.0, -half, half, 9.2, 11.6)
        tile_panel(fx, fy, c, s2, 0.0, -half, half, 14.6, 17.0)
        niche('red', fx, fy, c, s2, 0.0, 1.6, 17.8, 3.4, 0.3, True)
    K.band('red', octagon(tx, ty, 6.0), 26.4, 27.0, 0.6)
    chajja('red', octagon(tx, ty, 6.0), 26.3, 1.1, 0.45, 0.26, 1.4)
    for j in range(8):
        c, s2 = math.cos(math.pi * j / 4), math.sin(math.pi * j / 4)
        for f in (-1.05, 1.05):
            merlon('red', tx + (ap + 0.6) * c - s2 * f, ty + (ap + 0.6) * s2 + c * f, c, s2, 27.0, 1.1, 1.0, -0.5, 0.0)
    chhatri(tx, ty, 27.0, 3.0, 3.4)

# ------------------------------------------------------------------ the Diwan-i-Am, the Anguri Bagh
pavilion('plaster', -22.0, -4.0, -6.0, 6.0, ZI + 0.6, 8.5, 7, 'flat', ((-21.0, -3.0), (-7.0, -3.0), (-21.0, 5.0), (-7.0, 5.0)), deep=3.0)
K.band('marble', rect(1.0, -1.0, 21.0, 9.0), ZI - 0.2, ZI + 0.25, 0.3)
K.solid('marble', octagon(11.0, 4.0, 2.0), ZI - 0.2, ZI + 0.45)
K.solid('marble', octagon(11.0, 4.0, 1.2), ZI + 0.45, ZI + 0.7)

# ------------------------------------------------------------------ the palaces on the river wall: the terrace, the Khas Mahal, the golden pavilions
K.box('marble', -8.0, 12.0, 22.0, YB - 0.5, ZI - 0.3, TZ)
arcade_band('marble', -8.0, 12.0, 22.0, 12.0, 0.0, -1.0, 11, ZI, TZ - 2.0, TZ - 0.45, -0.1, 0.45, 0.32, cusped)
arcade_band('marble', -8.0, 12.0, -8.0, YB - 0.5, -1.0, 0.0, 3, ZI, TZ - 2.0, TZ - 0.45, -0.1, 0.45, 0.32, cusped)
K.band('marble', rect(-8.0, 12.0, 22.0, YB - 0.5), TZ - 0.45, TZ, 0.55)
K.parapet([(22.0, 12.3), (-7.7, 12.3), (-7.7, YB - 0.8)], TZ, h=0.8, spacing=0.55, role='marble')
pavilion('marble', -1.0, 13.6, 13.0, YB - 0.6, TZ, 6.5, 5, 'flat', ((-0.2, 14.4), (12.2, 14.4)))
for x0 in (-7.0, 15.0):
    pavilion('marble', x0, 14.2, x0 + 6.0, YB - 0.6, TZ, 4.4, 3, 'bangla')

# ------------------------------------------------------------------ the Musamman Burj: its tower, its pavilion of cusped arches, the gilded dome
MX, MY, MR = -14.5, 21.0, 5.2
K.solid('red', octagon(MX, MY, MR), ZF - 0.5, TZ)
K.band('red', octagon(MX, MY, MR), TZ - 2.6, TZ - 2.2, 0.3)
K.solid('marble', octagon(MX, MY, MR + 0.3), TZ - 0.3, TZ + 0.2)
K.solid('marble', octagon(MX, MY, 2.9), TZ + 0.2, TZ + 5.2)
mv = octagon(MX, MY, 4.6)
for j in range(8):
    (ax, ay), (bx, by) = mv[j], mv[(j + 1) % 8]
    a = math.atan2((ay + by) / 2 - MY, (ax + bx) / 2 - MX)
    nx, ny = math.cos(a), math.sin(a)
    x, y, length = face(ax, ay, bx, by, nx, ny)
    K.relief('marble', x, y, nx, ny, -0.35, 0.15, spandrel(cusped(length / 2, length - 0.9, TZ + 3.4), 0.0, length, TZ + 5.2))
    tx, ty = -ny, nx
    for f in (0.3, length - 0.3):
        column('marble', x + tx * f - nx * 0.1, y + ty * f - ny * 0.1, TZ + 0.2, TZ + 3.4, 0.18)
    K.relief('shade', MX + 2.68 * nx, MY + 2.68 * ny, nx, ny, -0.05, 0.05, [(-0.5, TZ + 0.2)] + cusped(0.0, 1.0, TZ + 2.0)[1:-1] + [(0.5, TZ + 0.2)])
K.solid('marble', octagon(MX, MY, MR), TZ + 5.1, TZ + 5.5)
chajja('marble', octagon(MX, MY, MR), TZ + 5.4, 0.9, 0.35, 0.22, 1.3)
K.band('marble', octagon(MX, MY, MR - 0.35), TZ + 5.5, TZ + 6.2, 0.3)
K.solid('marble', octagon(MX, MY, 3.1), TZ + 5.5, TZ + 6.8)
dome('gold', MX, MY, TZ + 6.8, 3.0)

# ------------------------------------------------------------------ build, then turn the fort on its tile
K.build(ROLES, 'af')
finish('afRound', ROUND, ROLES['red'], smooth_sides=True)
for role, bm in DOMES.items():
    finish(f'afDome{role}', bm, ROLES[role], smooth_all=True)
R = Matrix.Rotation(ROT, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world

# ------------------------------------------------------------------ people on the bridge, the ramp, the landing, the berm and the terraces; trees on the bank
P0 = set(bpy.data.objects)
SPOTS = []
for r, off in ((49.6, 0.9), (52.0, -1.0), (54.6, 0.4)):
    a = math.radians(TB)
    xm, ym = r * math.cos(a) - off * math.sin(a), r * math.sin(a) + off * math.cos(a)
    SPOTS.append((xm, ym, level(xm, ym) if r > BE else 0.32))
for deg in (-115.5, -111.5, -107.5):
    t = (deg - RAMP[0]) / (RAMP[1] - RAMP[0])
    SPOTS.append((45.3 * math.cos(math.radians(deg)), 45.3 * math.sin(math.radians(deg)), RAMP[2] * t))
for r, deg, z in ((45.2, -100.0, GZ), (45.8, -133.0, 0.0), (45.8, -58.0, 0.0)):
    SPOTS.append((r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg)), z))
SPOTS += [(-2.5, -46.4, GZ), (2.8, -45.9, GZ), (2.5, 12.8, TZ), (8.5, 12.8, TZ), (11.0, 1.5, ZI),
          (6.0, 4.0, ZI), (11.0, 7.0, ZI), (-12.0, -6.0, ZI), (-17.0, -7.5, ZI), (-3.0, -16.0, ZI), (3.0, -19.0, ZI)]
K.people(SPOTS, PL.people_scale(1.5), seed=1565)
for ob in set(bpy.data.objects) - P0:
    ob.matrix_world = R @ ob.matrix_world


def avoid(x, y, r):
    return to_plan(x, y)[1] < YB + 3.0


for k, (x, y, r, cap) in enumerate(((-34.0, 32.0, 6.0, 6), (-20.0, 41.0, 5.0, 5), (34.0, 32.0, 6.0, 6), (17.0, 43.0, 5.0, 5), (0.0, 45.0, 4.0, 4),
                                   (-42.0, 27.0, 5.0, 5), (42.0, 27.0, 5.0, 5))):
    wood(land, (*to_tile(x, y), r * S), kind='broadleaf', size=0.06, density=1.4, cap=cap, seed=11 + 3 * k, edge=0.1, gaps=0.1, avoid=avoid)
grass_drifts(land, None, size=0.014, density=1.0, cap=300, seed=23)

render('agra-fort')
