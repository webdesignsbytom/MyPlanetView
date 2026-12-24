# Gelati Monastery in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: David the Builder's
# Cathedral of the Virgin, founded in 1106, built of coursed blocks of warm golden sandstone on its stepped plinth;
# its cross of gabled arms rising over the corners' lean-to roofs, deep blind arcades down every face, the arches on
# colonnettes in stepped jambs with a roll carved round each, the windows set deep in carved frames; the five-sided
# apse at the east in its own arcade under a half-tented roof; the porch at the south with its door in three orders
# of arches, the narthex at the west; the high twelve-sided drum with its tall windows set in deep arches under a
# tented cone; St George's church with its apse and drum; St Nicholas's church raised on its arcade, open right
# through; the bell tower over the gate, its passage open on four sides and its belfry open with the bells hanging
# in it; every roof laid in courses of tiles with rolls along its ridges and hips; the precinct's wall of rubble
# stone with its gate piers, the paved yard and the path in through the gate, groups of trees, shrubs and grass, and
# people. Every arcade, colonnette, frame, roll, cornice and opening stands proud or is set back in real depth.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P gelati.py -- gelati-1024.png 1024 gelati.blend [samples]
import itertools, math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery

setup(base=False)
OX, OY = 3.0, 0.0
PL = Plan(0.05, origin=(OX, OY))
S = PL.S
ROT = math.radians(12.0)                           # the whole monastery turned a little on its tile
UID = itertools.count()


def nm(prefix):
    return f'{prefix}{next(UID)}'


# ------------------------------------------------------------------ the plan, in metres
X0, X1, HW, LOW, ARM, HIGH = -8.0, 10.0, 6.5, 10.0, 3.6, 13.5   # the cathedral: its east and west walls, half-width, the corners' eaves, the arms
CX, AR, AZ = 0.0, 3.4, 10.4                        # the crossing, the apse's radius and its eaves
PX0, PX1, PY0 = -3.2, 3.2, -10.0                   # the south porch
NX1 = X1 + 4.0                                     # the west narthex
GX0, GX1, GY0, GY1 = 17.0, 25.0, 4.0, 10.0         # St George's church
NX, NY = -16.0, 11.0                               # St Nicholas's church
BX, BY, BH = 14.0, -14.0, 2.2                      # the bell tower over the gate
WY0, WY1 = -19.8, -19.0                            # the precinct's wall
RECTS = [(X0 - AR - 0.2, -HW, NX1, HW), (PX0, PY0, PX1, -HW), (GX0 - 2.4, GY0, GX1, GY1), (NX - 3.0, NY - 3.0, NX + 3.0, NY + 3.0),
         (BX - BH, BY - BH, BX + BH, BY + BH), (-12.0, WY0, 9.2, WY1), (19.0, WY0 - 0.2, 20.2, WY1 + 0.2)]
YARD = (-3.0, WY1, 17.0, PY0)
PATH = ((14.0, -34.0), (14.0, WY0), 2.0)


def to_plan(x, y):
    """The plan's metres at the tile's (x, y), undoing the monastery's turn."""
    c, s_ = math.cos(ROT), math.sin(ROT)
    return (c * x + s_ * y) / S + OX, (c * y - s_ * x) / S + OY


def to_tile(xm, ym):
    """The tile's (x, y) of the plan's metres, the monastery turned."""
    tx, ty = PL.xy(xm, ym)
    c, s_ = math.cos(ROT), math.sin(ROT)
    return c * tx - s_ * ty, s_ * tx + c * ty


def base(x, y):
    """The hilltop's level ground, the least swell in it (tile units in and out)."""
    return 0.0015 * scenery._nz(x * 2.0, y * 2.0, 1.3)


def near(xm, ym, m):
    return any(x0 - m < xm < x1 + m and y0 - m < ym < y1 + m for x0, y0, x1, y1 in RECTS)


def path_d(xm, ym):
    """How far a spot lies outside the path (below 0 on it)."""
    (ax, ay), (bx, by), hw = PATH
    t = max(0.0, min(1.0, ((xm - ax) * (bx - ax) + (ym - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
    return math.hypot(xm - ax - t * (bx - ax), ym - ay - t * (by - ay)) - hw


def paved(xm, ym, x, y):
    """Whether flags pave plan (xm, ym), tile (x, y): a margin at the buildings' feet, the yard and the path in through
    the gate, fading into the grass short of the rim."""
    if near(xm, ym, 1.0) or (YARD[0] < xm < YARD[2] and YARD[1] < ym < YARD[3]):
        return True
    return path_d(xm, ym) < 0.15 * math.sin(0.7 * xm + 0.9 * ym) and math.hypot(x, y) / S < PL.reach - 3.5 + 1.5 * scenery._nz(x, y, 6.6)


class Site:
    """The monastery's flags: round the buildings, the yard before the porch and the path; nothing grows there."""
    order = 0

    def __init__(self, land_):
        self.flags = land_.mat(ashlar('glFlags', '#cbbd9c', '#a2967b', '#c1b393', 0.9, 0.7, S))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        xm, ym = to_plan(x, y)
        if paved(xm, ym, x, y):
            return self.flags
        return None

    def clear(self, x, y, r):
        xm, ym = to_plan(x, y)
        return not near(xm, ym, r / S + 2.0) and not paved(xm, ym, x, y) and path_d(xm, ym) > r / S + 1.0

    def dress(self):
        """Nothing to lay: the flags are their colour."""


land = Land(base=base, grass=('#5c8a3a', '#689643'))
land.add(Site(land))
land.build()


def gz(xm, ym):
    """The ground's height in metres at plan (xm, ym)."""
    return land.z(*to_tile(xm, ym)) / S


FLOOR = max(gz(x, y) for x0, y0, x1, y1 in RECTS for x in (x0, x1) for y in (y0, y1)) + 0.05
CB = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ materials
ROLES = {'stone': cavity(ashlar('glAshlar', '#d4b784', '#c9ad7c', '#cdaf7b', 1.6, 0.7, S, rough=0.8), 0.02, 0.45),
         'trim': cavity(material('glCarved', '#dfc48c', 0.72, vary='#d5b981', vary_scale=1.0 / S, bump=0.15, bump_scale=1.0 / (0.08 * S)), 0.02, 0.5),
         'tiles': cavity(material('glTiles', '#b45c3b', 0.72, vary='#a35034', vary_scale=1.0 / (1.2 * S), bump=0.1, bump_scale=1.0 / (0.12 * S)),
                         0.02, 0.5),
         'ridge': material('glRidge', '#9b4a30', 0.7, vary='#8c4229', vary_scale=1.0 / (0.5 * S)),
         'wall': cavity(rubble('glRubble', '#b6a686', '#7f745e', 3.5, 2.0, S, vary='#9e8e70', joint=0.07), 0.02, 0.5),   # stones about 0.7 x 0.4 m
         'beam': material('glBeam', '#5a4030', 0.75), 'bronze': material('glBronze', '#b2873f', 0.35, metallic=0.4),
         'dark': M['shadow'], 'shade': M['shadow'], 'door': M['door'], 'iron': M['iron']}


# ------------------------------------------------------------------ the parts
def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def ring4(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def polygon(cx, cy, r, n, a0=0.0, a1=360.0):
    """n + 1 points round (cx, cy) from a0 to a1 degrees, anticlockwise (n sides; a whole ring when a1 - a0 is 360,
    its last point dropped)."""
    pts = [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    return pts[:-1] if a1 - a0 == 360.0 else pts


def semi(uc, r, z, n=12):
    """A semicircle's points from (uc - r, z) over the top to (uc + r, z)."""
    return [(uc - r * math.cos(math.pi * k / n), z + r * math.sin(math.pi * k / n)) for k in range(n + 1)]


def ring_band(uc, r0, r1, z):
    """The band between two semicircles about (uc, z), as (u, z) points."""
    return semi(uc, r1, z) + list(reversed(semi(uc, r0, z)))


def colonnette(x, y, z0, z1, r=0.12):
    """A colonnette: its moulded base, the slender shaft and the cushion capital (both shallower on a short one)."""
    hb, hc = min(0.22, 0.2 * (z1 - z0)), min(0.3, 0.25 * (z1 - z0))
    K.solid('trim', polygon(x, y, r * 1.6, 8), z0, z0 + hb)
    K.solid('trim', polygon(x, y, r, 8), z0 + hb - 0.02, z1 - hc + 0.02)
    K.solid('trim', polygon(x, y, r * 1.7, 8), z1 - hc, z1)


def carved_window(x, y, z, w, h, nx, ny, f=1.0):
    """A window set deep in a carved frame: the broad frame standing out with a roll round it, the reveal stepping in,
    the dark of the opening set back, a sill under it. The frame's breadth goes with the window's width, its depth
    with f."""
    m = w / 0.5
    for a0, b0, a1, b1, d, role in ((0.0, 0.0, 0.12, 0.06, 0.1, 'stone'), (0.12, 0.06, 0.4, 0.2, 0.24, 'trim'), (0.4, 0.2, 0.55, 0.28, 0.32, 'trim')):
        K.relief(role, x, y, nx, ny, -0.1, d * f, [(u, z + v) for u, v in K.arch_band(w + a1 * m, h + b1 * m, w + a0 * m, h + b0 * m, 'round')])
    K.opening('dark', x, y, z, w, h, nx, ny, 'round', 0.06)
    K.relief('trim', x, y, nx, ny, -0.1, 0.36 * f, quad(-(w + 0.55 * m) / 2, z - 0.2 * m, (w + 0.55 * m) / 2, z))


def arcade(x0, y0, x1, y1, n, z0, zs, ztop, d=0.45, p=0.3, windows=(), win=(0.6, 2.2, 3.6), ext=(0.0, 0.0)):
    """A deep blind arcade on a wall from (x0, y0) to (x1, y1), its outward normal to the right: the wall built out d
    metres in piers between n round arches and in the wall over them up to ztop, so each arch's field lies d deep;
    the jambs and the arch stepping in a second order, a colonnette in each jamb, imposts, a roll carved round each
    arch, and a window (w, h, z) set deep in the fields listed in `windows`. ext carries the ends on past the wall's
    ends, round a corner."""
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = uy, -ux
    w = length / n
    r = w / 2 - p
    jw, cr = min(0.2, 0.3 * r), min(0.11, 0.16 * r)                     # the jambs' second order, the colonnettes
    for k in range(n + 1):
        u0 = k * w - p if k else -ext[0]
        u1 = k * w + p if k < n else length + ext[1]
        K.relief('stone', x0, y0, nx, ny, -0.1, d, quad(u0, z0, u1, zs))
        K.relief('trim', x0, y0, nx, ny, -0.1, d + 0.08, quad(u0 - jw - 0.04, zs - 0.2, u1 + jw + 0.04, zs))
    for k in range(n):
        uc = (k + 0.5) * w
        left = uc - w / 2 if k else -ext[0]
        right = uc + w / 2 if k < n - 1 else length + ext[1]
        K.relief('stone', x0, y0, nx, ny, -0.1, d, [(left, zs)] + semi(uc, r, zs) + [(right, zs), (right, ztop), (left, ztop)])
        K.relief('stone', x0, y0, nx, ny, -0.1, d - 0.16, ring_band(uc, r - jw, r, zs))
        K.relief('stone', x0, y0, nx, ny, -0.1, d - 0.16, quad(uc - r, z0, uc - r + jw, zs))
        K.relief('stone', x0, y0, nx, ny, -0.1, d - 0.16, quad(uc + r - jw, z0, uc + r, zs))
        K.relief('trim', x0, y0, nx, ny, d - 0.05, d + 0.12, ring_band(uc, r, r + jw, zs))
        for side in (-1.0, 1.0):
            u = uc + side * (r - jw / 2)
            colonnette(x0 + ux * u + nx * (d - 0.12), y0 + uy * u + ny * (d - 0.12), z0, zs - 0.2, cr)
        if k in windows:
            carved_window(x0 + ux * uc, y0 + uy * uc, win[2], win[0], win[1], nx, ny, min(1.0, d / 0.45))


def open_arcade(x0, y0, x1, y1, n, z0, zs, ztop, t, p):
    """An open arcade along a wall t thick from (x0, y0) to (x1, y1), its outward normal to the right: piers between n
    round arches open right through, the wall over them up to ztop, imposts, a roll carved round each arch and a
    colonnette in each jamb."""
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = uy, -ux
    w = length / n
    r = w / 2 - p
    for k in range(n + 1):
        u0, u1 = max(0.0, k * w - p), min(length, k * w + p)
        K.relief('stone', x0, y0, nx, ny, -t, 0.0, quad(u0, z0, u1, zs))
        K.relief('trim', x0, y0, nx, ny, -t - 0.05, 0.1, quad(u0 - 0.2 if k else -0.1, zs - 0.2, u1 + 0.2 if k < n else length + 0.1, zs))
    for k in range(n):
        uc = (k + 0.5) * w
        K.relief('stone', x0, y0, nx, ny, -t, 0.0, [(uc - w / 2, zs)] + semi(uc, r, zs) + [(uc + w / 2, zs), (uc + w / 2, ztop), (uc - w / 2, ztop)])
        K.relief('trim', x0, y0, nx, ny, -0.05, 0.14, ring_band(uc, r, r + 0.2, zs))
        for side in (-1.0, 1.0):
            u = uc + side * (r - 0.06)
            colonnette(x0 + ux * u + nx * 0.05, y0 + uy * u + ny * 0.05, z0, zs - 0.2, 0.11)


def plinth(ol, d=0.45):
    """A stepped plinth round a building, its upper step under the arcades' piers."""
    K.band('trim', ol, -0.2, 0.45, d + 0.4)
    K.band('trim', ol, 0.44, 0.8, d + 0.15)


def coursed_lean(y0, z0, y1, z1, courses, lip, t):
    """A lean-to roof's end profile as (across, z) points, from its eaves at (y0, z0) up to the wall at (y1, z1),
    laid in courses of tiles, t thick."""
    pts = [(y0, z0 - t), (y0, z0)]
    for i in range(courses):
        t0, t1 = i / courses, (i + 1) / courses
        pts.append((y0 + (y1 - y0) * t0, z0 + (z1 - z0) * t0 + lip))
        pts.append((y0 + (y1 - y0) * t1, z0 + (z1 - z0) * t1))
    return pts + [(y1, z1 - t)]


def tile_gable(x0, y0, x1, y1, z, rise, along_x, courses, over, verge):
    """A gable roof on the walls (x0, y0)-(x1, y1) from their eaves at z, its ridge along x or along y: the gables under
    its ends in the walls' ashlar, its slopes laid in courses of tiles as a shell overhanging the walls `over` metres
    and the gables `verge` metres, a roll of ridge tiles along its top."""
    b0, b1, l0, l1 = (y0, y1, x0, x1) if along_x else (x0, x1, y0, y1)
    prism = K.prism_x if along_x else K.prism_y
    mid = (b0 + b1) / 2
    ze = z - over * rise / (mid - b0)
    prism('stone', l0, l1, [(b0, z - 0.05), (b1, z - 0.05), (mid, z + rise - 0.42)])
    prism('tiles', l0 - verge, l1 + verge, coursed_profile(b0 - over, b1 + over, ze, mid, z + rise, courses, lip=0.1)
          + [(b1 + over, ze - 0.3), (mid, z + rise - 0.38), (b0 - over, ze - 0.3)])
    prism('ridge', l0 - verge, l1 + verge, [(mid - 0.2, z + rise - 0.08), (mid + 0.2, z + rise - 0.08), (mid + 0.14, z + rise + 0.2),
                                            (mid - 0.14, z + rise + 0.2)])


def roll(a, b, w=0.24):
    """A roll of ridge tiles w across from a to b (plan points with heights)."""
    bm = K.bm('ridge')
    pa, pb = PL.p(*a), PL.p(*b)
    d = (pb - pa).normalized()
    side = d.cross(Vector((0.0, 0.0, 1.0))).normalized() * (w * S / 2)
    up = side.cross(d).normalized() * (w * S / 2)
    corners = [up + side, up - side, -up - side, -up + side]
    add_prism(bm, [bm.verts.new(pa + c) for c in corners], [bm.verts.new(pb + c) for c in corners])


def tent(pts, cx, cy, z0, rise, courses, hips):
    """A tented roof over the outline `pts` up to a point over (cx, cy): its faces laid in courses of tiles, each
    course's foot standing out over the one below, rolls of ridge tiles up the hips from the points `hips`."""
    bm = K.bm('tiles')
    top = 0.95
    for k in range(courses):
        t0, t1 = top * k / courses, top * (k + 1) / courses
        low = offset_outline([(cx + (x - cx) * (1.0 - t0), cy + (y - cy) * (1.0 - t0)) for x, y in pts], 0.1)
        high = [(cx + (x - cx) * (1.0 - t1), cy + (y - cy) * (1.0 - t1)) for x, y in pts]
        add_prism(bm, [bm.verts.new(PL.p(x, y, z0 + rise * t0)) for x, y in low], [bm.verts.new(PL.p(x, y, z0 + rise * t1)) for x, y in high])
    for x, y in hips:
        roll((x, y, z0 + 0.08), (cx, cy, z0 + rise * top + 0.1))


def cross(x, y, z, s, nx, ny):
    """A cross carved standing out of a gable, its arms flaring to their ends, s metres tall."""
    a, b, arm, zc = 0.08 * s, 0.16 * s, 0.4 * s, 0.62 * s
    pts = [(-b, 0.0), (b, 0.0), (a, zc - a), (arm, zc - b), (arm, zc + b), (a, zc + a), (b, s), (-b, s), (-a, zc + a), (-arm, zc + b),
           (-arm, zc - b), (-a, zc - a)]
    K.relief('trim', x, y, nx, ny, -0.1, 0.18, [(u, z + v) for u, v in pts])


def drum(cx, cy, r, n, z0, z1, rise, win, name):
    """A drum of n faces, each in a deep blind arch on colonnettes, a tall window set in every other one, its cornice,
    and a tented cone of tiles with its cross."""
    pts = polygon(cx, cy, r, n, 180.0 / n, 180.0 / n + 360.0)
    K.solid('stone', pts, z0, z1)
    K.band('trim', pts, z0, z0 + 0.6, 0.45)
    ext = 0.3 * math.tan(math.pi / n)
    for k in range(n):
        arcade(*pts[k], *pts[(k + 1) % n], 1, z0 + 0.6, z1 - 1.7 * win[1] / 2.6, z1 - 0.5, d=0.3, p=0.22, windows=(0,) if k % 2 == 0 else (),
               win=(win[0], win[1], z0 + 0.6 + 0.45 * win[1]), ext=(ext, ext))
    K.cornice('trim', pts, z1, out=0.6, h=0.6)
    roof = offset_outline(pts, 0.6)
    tent(roof, cx, cy, z1 - 0.05, rise, 9 if n > 8 else 6, roof)
    K.spire(cx, cy, z1 + rise * 0.95 - 0.25, 0.25, 0.8, M['iron'], sides=8, finial='cross', finial_mat=M['iron'], name=f'{name}Cross')


def apse(cx, cy, r, az, rise, z0, zs, win, d=0.4):
    """A five-sided apse on the wall at x = cx, facing east (-x): its stepped plinth, a deep blind arch on each face
    with windows set in the middle three, its cornice and its half-tented roof of tiles."""
    pts = polygon(cx, cy, r, 5, 90.0, 270.0)
    full = pts + [(cx + 0.4, cy - r), (cx + 0.4, cy + r)]
    K.solid('stone', full, -0.2, az)
    plinth(full, d)
    e = d * math.tan(math.radians(18.0))
    for k in range(5):
        arcade(*pts[k], *pts[k + 1], 1, 0.8, zs, az - 0.3, d=d, p=0.25 * r / AR, windows=(0,) if 0 < k < 4 else (),
               win=(win[0] * (1.0 if k == 2 else 0.85), win[1] * (1.0 if k == 2 else 0.8), z0), ext=(e if k else 0.0, e if k < 4 else 0.0))
    K.cornice('trim', full, az, out=0.6, h=0.5)
    roof = offset_outline(full, 0.4)
    tent(roof, cx, cy, az - 0.05, rise, 7, roof[1:5])


# ------------------------------------------------------------------ the Cathedral of the Virgin
MAIN = ring4(X0, -HW, X1, HW)
K.box('stone', X0, -HW, X1, HW, -0.2, LOW)
K.box('stone', X0, -ARM, X1, ARM, LOW - 0.5, HIGH)                       # the cross's arms rise over the corners
K.box('stone', CX - ARM, -HW, CX + ARM, HW, LOW - 0.5, HIGH)
plinth(MAIN)
K.cornice('trim', MAIN, LOW, out=0.75, h=0.6)
for ol in (ring4(X0, -ARM, X1, ARM), ring4(CX - ARM, -HW, CX + ARM, HW)):
    K.cornice('trim', ol, HIGH, out=0.7, h=0.6)
tile_gable(X0, -ARM, X1, ARM, HIGH, 3.4, True, 9, 0.6, 0.45)
tile_gable(CX - ARM, -HW, CX + ARM, HW, HIGH, 3.4, False, 9, 0.6, 0.45)
for xa, xb in ((X0, CX - ARM), (CX + ARM, X1)):                         # the corners' lean-to roofs
    for sy in (-1.0, 1.0):
        K.prism_x('tiles', xa - 0.4, xb + 0.4, coursed_lean(sy * (HW + 0.6), LOW - 0.2, sy * ARM, LOW + 1.6, 6, 0.1, 0.28))
# the south side: the corners' arcades with their windows, the arm's over the porch, a little arcade over the lean-tos
arcade(X0, -HW, CX - ARM, -HW, 2, 0.8, 7.4, LOW - 0.3, windows=(0, 1), win=(0.45, 2.2, 3.6), ext=(0.45, 0.0))
arcade(CX + ARM, -HW, X1, -HW, 3, 0.8, 7.4, LOW - 0.3, windows=(1,), win=(0.45, 2.2, 3.6))
arcade(CX - ARM, -HW, CX + ARM, -HW, 3, LOW + 0.1, 12.0, HIGH - 0.3, windows=(1,), win=(0.5, 1.3, 10.5), ext=(0.25, 0.25))
arcade(X0, -ARM, CX - ARM, -ARM, 4, LOW + 1.7, HIGH - 1.15, HIGH - 0.55, d=0.25, p=0.18, ext=(0.25, 0.0))
arcade(CX + ARM, -ARM, X1, -ARM, 6, LOW + 1.7, HIGH - 1.15, HIGH - 0.55, d=0.25, p=0.18, ext=(0.0, 0.25))
arcade(CX - ARM, -ARM, CX - ARM, -HW, 3, LOW + 1.7, HIGH - 1.15, HIGH - 0.55, d=0.25, p=0.18, ext=(0.0, 0.25))
# the east side: the corners' arcades beside the apse, the window in the gable over it
arcade(X0, -ARM, X0, -HW, 1, 0.8, 7.4, LOW - 0.3, windows=(0,), win=(0.6, 2.2, 3.6), ext=(0.0, 0.45))
arcade(X0, HW, X0, ARM, 1, 0.8, 7.4, LOW - 0.3, windows=(0,), win=(0.6, 2.2, 3.6), ext=(0.45, 0.0))
for x, y, nx, ny in ((X0, 0.0, -1.0, 0.0), (CX, -HW, 0.0, -1.0)):
    carved_window(x, y, HIGH + 0.25, 0.55, 1.4, nx, ny)
apse(X0, 0.0, AR, AZ, 2.8, 3.0, 6.6, (0.45, 2.6))
K.box('stone', CX - 3.6, -3.6, CX + 3.6, 3.6, HIGH, HIGH + 3.6)          # the drum's square foot among the roofs
K.cornice('trim', ring4(CX - 3.6, -3.6, CX + 3.6, 3.6), HIGH + 3.6, out=0.45, h=0.5)
drum(CX, 0.0, 3.35, 12, HIGH + 3.5, HIGH + 11.5, 3.6, (0.32, 2.6), 'dome')
# the south porch: its door in three orders on its steps, an arch on its side, the cross in its gable
PORCH = ring4(PX0, PY0, PX1, -HW)
K.box('stone', PX0, PY0, PX1, -HW, -0.2, 7.0)
plinth(PORCH)
K.cornice('trim', PORCH, 7.0, out=0.6, h=0.5)
tile_gable(PX0, PY0, PX1, -HW, 7.0, 2.3, False, 6, 0.5, 0.4)
K.side_prism('trim', CX, PY0, 0.0, -1.0, 4.4, [(-0.1, -0.3), (1.7, -0.3), (1.7, 0.4), (-0.1, 0.4)])
K.side_prism('trim', CX, PY0, 0.0, -1.0, 3.6, [(-0.1, 0.4), (1.1, 0.4), (1.1, 0.8), (-0.1, 0.8)])
K.portal(CX, PY0, 0.8, 1.9, 3.3, 0.0, -1.0, orders=3, shape='round', frame='trim', inner='stone', door='door', step=0.38)
arcade(PX0, -HW, PX0, PY0, 1, 0.8, 3.6, 6.7, d=0.4, p=0.4, windows=(0,), win=(0.45, 1.4, 1.7), ext=(0.0, 0.45))
cross(CX, PY0, 7.25, 1.1, 0.0, -1.0)
# the west narthex under its lean-to roof
NAR = ring4(X1, -HW, NX1, HW)
K.box('stone', X1, -HW, NX1, HW, -0.2, 8.0)
plinth(NAR)
K.cornice('trim', NAR, 8.0, out=0.6, h=0.5)
K.prism_y('tiles', -HW - 0.5, HW + 0.5, coursed_lean(NX1 + 0.6, 7.75, X1 - 0.3, 9.6, 6, 0.1, 0.28))
arcade(X1, -HW, NX1, -HW, 2, 0.8, 5.0, 7.7, d=0.4, windows=(0, 1), win=(0.36, 1.8, 2.2), ext=(0.0, 0.45))

# ------------------------------------------------------------------ St George's church: its arcade, apse and drum
GEO = ring4(GX0, GY0, GX1, GY1)
K.box('stone', GX0, GY0, GX1, GY1, -0.2, 7.0)
plinth(GEO, 0.4)
K.cornice('trim', GEO, 7.0, out=0.6, h=0.5)
tile_gable(GX0, GY0, GX1, GY1, 7.0, 2.4, True, 6, 0.5, 0.4)
arcade(GX0, GY0, GX1, GY0, 4, 0.8, 4.6, 6.7, d=0.4, windows=(1, 2), win=(0.36, 1.8, 2.0), ext=(0.4, 0.0))
apse(GX0, (GY0 + GY1) / 2, 2.2, 5.8, 1.6, 1.8, 4.0, (0.26, 1.5), d=0.3)
cross(GX0, (GY0 + GY1) / 2, 7.55, 0.8, -1.0, 0.0)
K.box('stone', 19.4, 5.4, 22.6, 8.6, 8.2, 9.8)
K.cornice('trim', ring4(19.4, 5.4, 22.6, 8.6), 9.8, out=0.35, h=0.4)
drum(21.0, 7.0, 1.6, 8, 9.6, 13.4, 1.9, (0.2, 1.4), 'george')

# ------------------------------------------------------------------ St Nicholas's church raised on its open arcade
NB = ring4(NX - 3.0, NY - 3.0, NX + 3.0, NY + 3.0)
for k in range(4):
    open_arcade(*NB[k], *NB[(k + 1) % 4], 2, -0.2, 2.3, 4.2, 0.8, 0.5)
K.box('stone', NX - 0.5, NY - 0.5, NX + 0.5, NY + 0.5, -0.2, 4.0)
K.box('stone', NX - 2.3, NY - 2.3, NX + 2.3, NY + 2.3, 3.8, 4.2)
K.cornice('trim', NB, 4.2, out=0.5, h=0.4)
K.box('stone', NX - 2.0, NY - 2.0, NX + 2.0, NY + 2.0, 4.1, 8.0)
K.cornice('trim', ring4(NX - 2.0, NY - 2.0, NX + 2.0, NY + 2.0), 8.0, out=0.5, h=0.45)
tile_gable(NX - 2.0, NY - 2.0, NX + 2.0, NY + 2.0, 8.0, 1.6, True, 4, 0.4, 0.35)
tile_gable(NX - 2.0, NY - 2.0, NX + 2.0, NY + 2.0, 8.0, 1.6, False, 4, 0.4, 0.35)
arcade(NX - 2.0, NY - 2.0, NX + 2.0, NY - 2.0, 3, 4.6, 6.5, 7.6, d=0.3, p=0.2, windows=(1,), win=(0.24, 1.2, 5.0), ext=(0.3, 0.0))
arcade(NX - 2.0, NY + 2.0, NX - 2.0, NY - 2.0, 3, 4.6, 6.5, 7.6, d=0.3, p=0.2, windows=(1,), win=(0.24, 1.2, 5.0), ext=(0.0, 0.3))
K.spire(NX, NY, 9.5, 0.05, 1.3, M['iron'], sides=4, finial='cross', finial_mat=M['iron'], name='nicholasCross')

# ------------------------------------------------------------------ the bell tower over the gate: its passage, the belfry and its bells
TB = ring4(BX - BH, BY - BH, BX + BH, BY + BH)
for k in range(4):
    open_arcade(*TB[k], *TB[(k + 1) % 4], 1, -0.2, 2.3, 4.3, 0.8, 0.7)
    open_arcade(*TB[k], *TB[(k + 1) % 4], 2, 5.6, 7.2, 8.7, 0.5, 0.3)
K.box('stone', BX - BH, BY - BH, BX + BH, BY + BH, 4.3, 5.6)
K.string_course('trim', TB, 4.45, out=0.3, h=0.3)
K.band('trim', TB, 5.35, 5.65, 0.35)
K.box('stone', BX - BH, BY - BH, BX + BH, BY + BH, 8.7, 9.0)
K.cornice('trim', TB, 9.0, out=0.5, h=0.45)
TROOF = offset_outline(TB, 0.5)
tent(TROOF, BX, BY, 8.95, 3.2, 7, TROOF)
K.spire(BX, BY, 8.95 + 3.2 * 0.95 - 0.25, 0.2, 0.7, M['iron'], sides=8, finial='cross', finial_mat=M['iron'], name='bellCross')
BELL = [(0.0, 0.0), (0.44, 0.0), (0.46, 0.06), (0.37, 0.22), (0.31, 0.45), (0.29, 0.68), (0.21, 0.8), (0.08, 0.85), (0.0, 0.86)]
for x in (BX - 1.1, BX + 1.1):                                         # a bell hung in each south arch from a beam, a clapper in its mouth
    K.box('beam', x - 0.85, BY - 2.04, x + 0.85, BY - 1.86, 7.08, 7.26)
    lathe(nm('glBell'), ROLES['bronze'], [(1.1 * r * S, 1.1 * z * S) for r, z in BELL], PL.p(x, BY - 1.95, 6.14), segs=24, smooth=True)
    K.blob('iron', x, BY - 1.95, 6.1, 0.1)

# ------------------------------------------------------------------ the precinct's wall of rubble stone and the gate's piers
K.box('wall', -12.0, WY0, 8.0, WY1, -0.2, 2.4)
K.prism_x('trim', -12.05, 8.05, [(WY0 - 0.12, 2.38), (WY1 + 0.12, 2.38), (WY1 + 0.12, 2.52), ((WY0 + WY1) / 2, 2.75), (WY0 - 0.12, 2.52)])
for x in (8.6, 19.6):
    K.box('stone', x - 0.6, WY0 - 0.2, x + 0.6, WY1 + 0.2, -0.2, 3.2)
    K.box('trim', x - 0.75, WY0 - 0.35, x + 0.75, WY1 + 0.35, 3.2, 3.45)
    K.hip('trim', x - 0.7, WY0 - 0.3, x + 0.7, WY1 + 0.3, 3.45, 0.55, over=0.0)

K.build(ROLES, 'gl')
R = Matrix.Rotation(ROT, 4, 'Z')
M_ = R @ Matrix.Translation(Vector((0.0, 0.0, FLOOR * S)))       # the monastery set on its floor and turned on its tile
for ob in set(bpy.data.objects) - CB:
    ob.matrix_world = M_ @ ob.matrix_world

# ------------------------------------------------------------------ people on the path and in the yard, then the trees in groups, shrubs, grass
P0 = set(bpy.data.objects)
SPOTS = [(13.0, -24.5), (15.0, -22.0), (12.8, -21.0), (9.5, -17.5), (18.0, -17.5), (5.0, -13.0), (1.5, -14.5), (-1.5, -12.5), (8.0, -11.5),
         (-6.0, -15.0)]
K.people([(x, y, gz(x, y)) for x, y in SPOTS], PL.people_scale(), seed=439)
for ob in set(bpy.data.objects) - P0:
    ob.matrix_world = R @ ob.matrix_world


def avoid(x, y, r):
    return not land.clear(x, y, r)


for k, (x, y, r, cap) in enumerate(((-4.0, 20.0, 5.0, 7), (8.0, 21.0, 4.0, 5), (24.0, -4.0, 3.0, 3), (-21.0, 0.0, 3.5, 4), (16.0, 19.0, 4.0, 5),
                                    (-19.0, -8.0, 3.0, 3))):
    wood(land, (*to_tile(x, y), r * S), kind='broadleaf', size=0.11, density=1.4, cap=cap, seed=7 + 3 * k, edge=0.1, gaps=0.1, avoid=avoid)
for k, (x, y, r) in enumerate(((-9.0, -15.0, 3.0), (2.0, -22.0, 2.5), (22.0, -12.0, 2.5), (-18.0, 4.0, 3.0))):    # shrubs in clumps
    wood(land, (*to_tile(x, y), r * S), kind='broadleaf', size=0.045, density=1.6, cap=9, seed=41 + 5 * k, edge=0.2, gaps=0.1,
         colours=('#4f7a34', '#5d8a3c', '#46702f'), avoid=avoid)
grass_drifts(land, None, size=0.028, density=1.5, cap=600, seed=23, avoid=avoid)

render('gelati')
