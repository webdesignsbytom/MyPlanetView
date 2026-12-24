# St Barbara's Church, Kutná Hora, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres (the
# Jesuit College drawn shorter): the late Gothic church of the silver miners on its terrace above the Vrchlice
# valley. The five-aisled nave under its three tall slate tent roofs, each flaring at its foot, rows of little
# gabled dormers on its faces, lead rolls up its hips and a needle finial with a gilt ball; the west front between
# its stepped buttresses with crocketed pinnacles, the great window and the side windows in real tracery, the
# portals in their orders of arches under crocketed gables. The choir's high clerestory in tracery under a steep
# roof, its parapet of sunk panels; the ambulatory and the ring of chapels with their tracery windows and little
# pointed roofs; the double flying buttresses on their stepped piers, every pier crowned by a crocketed pinnacle,
# the forest of pinnacles round the choir. Walls of warm sandstone ashlar, every frame, mullion, panel, string
# course and parapet standing proud or set back. The Jesuit College along the street to the west: its plinth,
# string courses, pilasters between the bays, windows in stone surrounds with sills and little cornices, glass set
# back, the middle bay stepping forward under its pediment, the door in its frame, the mansard roof of red tiles
# with its dormers and chimneys. The balustrade above the valley on its retaining wall, real turned balusters
# between pedestals, a saint on each pedestal; the terrace walls on the south and east with their buttresses and
# coping, lawns on the terrace and down the slopes, trees in groups; visitors.
# Run: blender -b --factory-startup -P kutna-hora.py -- kutna-hora-1024.png 1024 kutna-hora.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import window_outline
from parts import *
from scenery import *
import scenery

setup(base=False)
rng = random.Random(1388)
S = 0.0225                                                         # metres to the tile's units
CX0, CY0 = -3.0, 5.0
PL = Plan(S, origin=(CX0, CY0))
RC = PL.reach
TOP = 14.0                                                         # the terrace's height over the valley


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


# ------------------------------------------------------------------ the terrace: the street's balustrade line, the south and east walls
B0 = (-58.0, 6.0)                                                  # a point on the balustrade's line
U = (-0.70711, 0.70711)                                            # along the street, to the north-west
V = (0.70711, 0.70711)                                             # across it, towards the college
SOUTH, EAST = -38.0, 56.0


def d_line(x, y):
    """How far (m) a point is beyond the balustrade, on the valley side."""
    return -((x - B0[0]) * V[0] + (y - B0[1]) * V[1])


def d_box(x, y):
    qx, qy = abs(x - (EAST - 72.0)) - 69.0, abs(y - (SOUTH + 60.0)) - 57.0
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - 3.0


def H0(x, y):
    """The terrace, its edge dropping steeply behind the retaining walls, easing into a grassy bank near the rim
    where the walls stop; the slopes below rolling down to the valley."""
    d = max(d_line(x, y), d_box(x, y))
    if d <= 0.0:
        return TOP
    wd = 1.5 + 11.0 * smoothstep(RC - 17.0, RC - 6.0, rad(x, y))

    def lower(dd):
        return 2.0 + (TOP - 7.0) * smoothstep(22.0 + wd, wd, dd) + 0.6 * smoothstep(wd, wd + 4.5, dd) * scenery._nz(x * 0.06, y * 0.06, 0.7)
    if d < wd:
        return TOP + (lower(wd) - TOP) * smoothstep(0.0, wd, d) if wd > 3.0 else TOP + (lower(wd) - TOP) * d / wd
    return lower(d)


def H(x, y):
    return H0(x, y) * (1.0 - smoothstep(1.28, 1.47, rad(x, y) * S))


CHURCH = [(-24.0, -23.5, 31.0, 23.5)]
APSE_C = (30.0, 0.0, 21.0)


def near_church(x, y, m):
    return any(x0 - m < x < x1 + m and y0 - m < y < y1 + m for x0, y0, x1, y1 in CHURCH) or math.hypot(x - APSE_C[0], y - APSE_C[1]) < APSE_C[2] + m


def in_square(x, y):
    """The square before the west front and the street along the college."""
    return d_line(x, y) < 0.0 and (-9.0 < d_line(x, y) or (-44.0 < x < -22.0 and -24.0 < y < 22.0))


class Site:
    """The terrace's flags: the square before the west front, the street along the college, a margin of flags round
    the church; lawns on the rest of the terrace and down the slopes."""
    order = 0

    def __init__(self, land_):
        self.flags = land_.mat(ashlar('khFlags', '#cfc6b2', '#a89f8c', '#c4bba7', 1.2, 0.85, S))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, xs, ys):
        x, y = xs / S + CX0, ys / S + CY0
        if z / S < TOP - 0.3 or nzv < 0.9:
            return 0                                                 # grass on the banks too, never a cut face
        if in_square(x, y) or near_church(x, y, 2.5):
            return self.flags
        return None

    def clear(self, xs, ys, r):
        x, y, rr = xs / S + CX0, ys / S + CY0, r / S
        return not (near_church(x, y, rr + 4.0) or in_square(x, y) or college_near(x, y, rr + 3.0) or abs(d_line(x, y)) < rr + 3.0
                    or (abs(y - SOUTH) < rr + 3.0 and x < EAST + 3.0) or (abs(x - EAST) < rr + 3.0 and y > SOUTH - 3.0))

    def dress(self):
        """Nothing to lay: the flags are their colour."""


CC = (B0[0] + 15.5 * V[0] - 4.0 * U[0], B0[1] + 15.5 * V[1] - 4.0 * U[1])   # the college's middle
HA, HB, CHT = 13.0, 6.5, 15.0                                       # its half length and width, its height


def W(a, b):
    """College coordinates (along the street, across it) to the plan."""
    return CC[0] + a * U[0] + b * V[0], CC[1] + a * U[1] + b * V[1]


def college_near(x, y, m):
    a = (x - CC[0]) * U[0] + (y - CC[1]) * U[1]
    b = (x - CC[0]) * V[0] + (y - CC[1]) * V[1]
    return abs(a) < HA + m and -HB - 1.0 - m < b < HB + m


BEFORE = set(bpy.data.objects)
land = Land(base=lambda xs, ys: H(xs / S + CX0, ys / S + CY0) * S, grass=('#6f9f45', '#7aa84c'), earth='#8a7656')
land.add(Site(land))
land.build(rings=320, segs=1000)
CB = set(bpy.data.objects)

# ------------------------------------------------------------------ materials
WALL = cavity(ashlar('khAshlar', '#dccfb2', '#c2b597', '#d4c7aa', 1.3, 0.6, S), 0.015, 0.42)
PIER = cavity(ashlar('khPier', '#cfc1a2', '#b6a98b', '#c7b99a', 1.1, 0.55, S), 0.015, 0.42)
TRIM = cavity(material('khTrim', '#e6dcc3', 0.72, vary='#d9cfb6', vary_scale=1.0 / S, bump=0.2, bump_scale=1.0 / (0.1 * S)), 0.015, 0.55)
REVEAL = material('khReveal', '#8d8169', 0.85, vary='#807560', vary_scale=1.0 / S)
SLATE = cavity(banded(material('khSlate', '#4b525c', 0.55, vary='#424851', vary_scale=1.0 / (2.0 * S), bump=0.2, bump_scale=1.0 / (0.2 * S)),
                      'Z', 1.0 / (0.4 * S), strength=0.3), 0.015, 0.6)
LEAD = material('khLead', '#6c737b', 0.45, vary='#636a72', vary_scale=1.0 / S, metallic=0.3)
SHADE = material('khShade', '#2e2c29', 0.95)
GLASS = material('khGlass', '#2b313b', 0.3)
DOOR = material('khDoor', '#4b3527', 0.7, vary='#3e2b20', vary_scale=1.0 / (0.3 * S))
GILT = material('khGilt', '#c29b4a', 0.35, metallic=0.65)
RENDER = cavity(material('khRender', '#ecdcb8', 0.8, vary='#e2d2ad', vary_scale=1.0 / (1.5 * S), bump=0.1, bump_scale=1.0 / (0.08 * S)), 0.015, 0.5)
CTRIM = cavity(material('khCTrim', '#f7f1e4', 0.65, vary='#ede6d7', vary_scale=1.0 / S), 0.015, 0.55)
TILES = cavity(banded(material('khTiles', '#b2553a', 0.72, vary='#a14a31', vary_scale=1.0 / (1.5 * S), bump=0.15, bump_scale=1.0 / (0.2 * S)),
                      'Z', 1.0 / (0.3 * S), strength=0.3), 0.015, 0.6)
CGLASS = material('khCGlass', '#38424e', 0.25)
MASON = cavity(rubble('khMason', '#c9bc9b', '#a39677', 0.9, 0.42, S, vary='#d3c6a6'), 0.02, 0.5)
STATUE = cavity(material('khStatue', '#b4a585', 0.85, vary='#a89878', vary_scale=1.0 / (0.3 * S), bump=0.4, bump_scale=1.0 / (0.05 * S)), 0.03, 0.4)
ROLES = {'wall': WALL, 'pier': PIER, 'trim': TRIM, 'reveal': REVEAL, 'recess': REVEAL, 'shade': SHADE, 'dark': SHADE, 'glass': GLASS,
         'door': DOOR, 'slate': SLATE, 'lead': LEAD, 'render': RENDER, 'ctrim': CTRIM, 'tiles': TILES, 'cglass': CGLASS, 'mason': MASON,
         'statue': STATUE, 'gilt': GILT}
K = Kit(PL)
FIN = []


def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def head(w, h, u):
    """The height of window_outline's pointed head at u from its middle."""
    a = abs(u)
    if a > 0.3 * w:
        return h - 0.62 * w + 2.1 * (0.5 * w - a)
    return h - 0.2 * w + (0.3 * w - a) * 2.0 / 3.0


def arch(role, x, y, z, nx, ny, wo, ho, wi, hi, d1, shape='pointed', cx=0.0):
    """An arched band standing d1 metres proud of a wall, its foot at z, cx metres along the wall from (x, y)."""
    K.relief(role, x - ny * cx, y + nx * cx, nx, ny, -0.15, d1, [(u, z + v) for u, v in K.arch_band(wo, ho, wi, hi, shape)])


def ring(x, y, zc, rr, r, nx, ny, d1):
    """A ring of tracery standing proud, as two half rings."""
    band = K.arch_band(2 * rr, rr + 0.02, 2 * r, r + 0.02, 'round')
    K.relief('trim', x, y, nx, ny, -0.15, d1, [(u, zc + v) for u, v in band])
    K.relief('trim', x, y, nx, ny, -0.15, d1, [(u, zc - v) for u, v in band])


def tracery(x, y, z, w, h, nx, ny, lights=2, transoms=()):
    """A Gothic window in real depth: hood mould and frame standing proud, the shadowed jamb stepping in, the glass
    set back behind them, mullions and tracery standing out from the glass: two lights under their own arches with
    a ring over them (lights=2), or mullions running up into the head crossed by transoms (lights above 2)."""
    arch('trim', x, y, z, nx, ny, w + 1.2, h + 0.8, w + 0.8, h + 0.52, 0.7)
    arch('trim', x, y, z, nx, ny, w + 0.8, h + 0.52, w + 0.38, h + 0.24, 0.52)
    arch('reveal', x, y, z, nx, ny, w + 0.38, h + 0.24, w, h, 0.3)
    K.relief('trim', x, y, nx, ny, -0.15, 0.62, quad(-(w + 1.0) / 2, z - 0.36, (w + 1.0) / 2, z + 0.02))
    K.opening('glass', x, y, z, w, h, nx, ny, 'pointed', 0.1)
    spring = h - 0.62 * w
    if lights == 2:
        K.relief('trim', x, y, nx, ny, -0.15, 0.36, quad(-0.12, z, 0.12, z + spring + 0.2))
        for cx in (-w / 4, w / 4):
            arch('trim', x, y, z, nx, ny, w / 2, h - 0.31 * w, w / 2 - 0.26, h - 0.31 * w - 0.16, 0.34, cx=cx)
        ring(x, y, z + h - 0.2 * w, 0.15 * w, 0.15 * w - 0.17, nx, ny, 0.36)
    else:
        for k in range(1, lights):
            u = -w / 2 + w * k / lights
            K.relief('trim', x, y, nx, ny, -0.15, 0.36, quad(u - 0.11, z, u + 0.11, z + head(w, h, u) - 0.04))
        for t in transoms + (spring / h,):
            K.relief('trim', x, y, nx, ny, -0.15, 0.36, quad(-w / 2, z + h * t - 0.1, w / 2, z + h * t + 0.1))
        ring(x, y, z + h - 0.22 * w, 0.13 * w, 0.13 * w - 0.18, nx, ny, 0.4)


def panel(x, y, z, w, h, nx, ny, d=0.26, shape='pointed'):
    """A blind panel in real depth: its frame standing proud of the wall, the field set back inside it."""
    K.relief('trim', x, y, nx, ny, -0.1, d, [(u, z + v) for u, v in K.arch_band(w + 0.36, h + 0.24, w, h, shape)])
    K.relief('trim', x, y, nx, ny, -0.1, d, quad(-(w + 0.36) / 2, z - 0.18, (w + 0.36) / 2, z + 0.01))
    K.relief('reveal', x, y, nx, ny, -0.1, 0.05, [(u, z + v) for u, v in window_outline(w, h, shape)])


def parapet(ax, ay, bx, by, z0, z1, spacing=1.6):
    """A parapet standing out from a wall's head along (ax, ay)-(bx, by), its face to the right of that line: a row of
    sunk pointed panels along it, a coping over it."""
    length = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / length, -(bx - ax) / length

    def strip(out):
        return [(ax - nx * 0.1, ay - ny * 0.1), (bx - nx * 0.1, by - ny * 0.1), (bx + nx * out, by + ny * out), (ax + nx * out, ay + ny * out)]
    K.solid('trim', strip(0.75), z0, z1)
    K.solid('trim', strip(0.98), z1 - 0.01, z1 + 0.22)
    n = max(1, int(length / spacing))
    for k in range(n):
        t = (k + 0.5) / n
        panel(ax + (bx - ax) * t + nx * 0.75, ay + (by - ay) * t + ny * 0.75, z0 + (z1 - z0) * 0.18, 0.7, (z1 - z0) * 0.6, nx, ny, d=0.2)


def stepped(x, y, nx, ny, w, depth, top, z0=-1.0):
    """A buttress against a wall, three stages each stepping in under a sloped set-off, a string at each set-off."""
    d1, d2, d3 = depth, depth * 0.72, depth * 0.48
    za, zb = z0 + (top - z0) * 0.38, z0 + (top - z0) * 0.7
    K.side_prism('pier', x, y, nx, ny, w, [(-0.3, z0), (d1, z0), (d1, za), (d2, za + 1.0), (d2, zb), (d3, zb + 1.0), (d3, top), (-0.3, top)])
    for zz, dd in ((za, d1), (zb, d2)):
        K.side_prism('trim', x, y, nx, ny, w + 0.24, [(dd - 0.1, zz - 0.3), (dd + 0.18, zz - 0.3), (dd + 0.18, zz), (dd - 0.1, zz)])
    K.side_prism('trim', x, y, nx, ny, w + 0.3, [(-0.3, top - 0.05), (d3 + 0.2, top - 0.05), (d3 + 0.2, top + 0.35), (-0.3, top + 0.35)])
    return d3


def lathe_bm(role, x, y, z, prof, segs=8, rot=0.0):
    """A turned solid (a baluster, a statue's robe, a pinnacle's knop) into a role's mesh: (radius, height) pairs."""
    bm = K.bm(role)
    rings = []
    for r, h in prof:
        if r < 1e-4:
            rings.append([bm.verts.new(PL.p(x, y, z + h))])
        else:
            rings.append([bm.verts.new(PL.p(x + r * math.cos(rot + 2 * math.pi * k / segs), y + r * math.sin(rot + 2 * math.pi * k / segs), z + h))
                          for k in range(segs)])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        for k in range(segs):
            if len(a) == 1:
                bm.faces.new((a[0], b[k], b[(k + 1) % segs]))
            elif len(b) == 1:
                bm.faces.new((a[k], a[(k + 1) % segs], b[0]))
            else:
                bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
    if len(rings[0]) > 1:
        bm.faces.new(list(reversed(rings[0])))
    if len(rings[-1]) > 1:
        bm.faces.new(rings[-1])


# ------------------------------------------------------------------ the tent roofs, with their dormers, hip rolls and finials
def tent(x0, x1, y0, y1, z0, h, over=0.7, dormers=((0, -1), (-1, 0))):
    """A tall tent roof: a steep pyramid flaring at its foot; lead rolls up its hips, gabled dormers in rows on the
    faces turned to `dormers`, a lead needle with a gilt ball and a cross at its tip."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hx, hy = (x1 - x0) / 2 + over, (y1 - y0) / 2 + over
    z1 = z0 + 0.24 * h
    bm = K.bm('slate')
    r0 = [bm.verts.new(PL.p(cx + sx * hx, cy + sy * hy, z0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    r1 = [bm.verts.new(PL.p(cx + sx * hx * 0.52, cy + sy * hy * 0.52, z1)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    apex = bm.verts.new(PL.p(cx, cy, z0 + h))
    bm.faces.new(list(reversed(r0)))
    for k in range(4):
        j = (k + 1) % 4
        bm.faces.new((r0[k], r0[j], r1[j], r1[k]))
        bm.faces.new((r1[k], r1[j], apex))
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):               # the lead rolls up the hips
        a, b, c = PL.p(cx + sx * hx, cy + sy * hy, z0 + 0.1), PL.p(cx + sx * hx * 0.52, cy + sy * hy * 0.52, z1 + 0.1), PL.p(cx, cy, z0 + h - 0.6)
        bar(f'khHip{x0:.0f}{y0:.0f}{sx}{sy}a', LEAD, a, b, 0.42 * S)
        bar(f'khHip{x0:.0f}{y0:.0f}{sx}{sy}b', LEAD, b, c, 0.42 * S)
    K.box('lead', cx - 0.45, cy - 0.45, cx + 0.45, cy + 0.45, z0 + h - 1.6, z0 + h + 0.4)
    cylinder(f'khNeedle{x0:.0f}{y0:.0f}', LEAD, 0.32 * S, 5.4 * S, PL.p(cx, cy, z0 + h + 0.4), segs=8, r2=0.05 * S)
    K.blob('lead', cx, cy, z0 + h + 1.4, 0.55, 0.8)
    FIN.append((PL.p(cx, cy, z0 + h + 4.2), 0.55 * S, 1.0))
    K.box('gilt', cx - 0.07, cy - 0.07, cx + 0.07, cy + 0.07, z0 + h + 4.6, z0 + h + 6.6)
    K.box('gilt', cx - 0.6, cy - 0.07, cx + 0.6, cy + 0.07, z0 + h + 5.8, z0 + h + 6.0)
    # dormers: one row in the flared skirt, two rows up the steep faces
    for nx, ny in dormers:
        half_u = hy if nx else hx                                     # the face's half width at the eaves
        half_d = hx if nx else hy                                     # how far the eaves stand out from the middle
        for zr, n, w, hh in ((z0 + 0.45 * (z1 - z0), 3, 1.3, 1.5), (z1 + 0.16 * (z0 + h - z1), 3, 1.2, 1.7), (z1 + 0.42 * (z0 + h - z1), 1, 1.1, 1.6)):
            if zr < z1:
                f0 = 1.0 - 0.48 * (zr + hh - z0) / (z1 - z0)
                run = 0.48 * half_d * (hh + 0.4) / (z1 - z0)
            else:
                f0 = 0.52 * (1.0 - (zr + hh - z1) / (z0 + h - z1))
                run = 0.52 * half_d * (hh + 0.4) / (z0 + h - z1)
            d = half_d * f0
            for k in range(n):
                u = 0.0 if n == 1 else (-0.5 + k / (n - 1)) * 1.1 * half_u * f0
                px, py = cx + nx * d - ny * u, cy + ny * d + nx * u
                K.dormer(px, py, zr, w, hh, nx, ny, wall='slate', roof='slate', glass='shade', out=run + 0.45)
                K.relief('trim', px + nx * (run + 0.45), py + ny * (run + 0.45), nx, ny, -0.05, 0.12,
                         [(u_, zr + 0.15 + v_) for u_, v_ in K.arch_band(w * 0.55 + 0.24, hh * 0.62 + 0.12, w * 0.55, hh * 0.62, 'round')])


# ------------------------------------------------------------------ the nave: five aisles under the three tents
NX0, NX1 = -20.0, 2.0
NW_, NH = 19.0, 24.0
K.box('wall', NX0, -NW_, NX1, NW_, -1.0, NH - 0.1)
K.plinth('trim', [(NX0, -NW_), (NX1, -NW_), (NX1, NW_), (NX0, NW_)], h=1.2, out=0.35)
K.string_course('trim', [(NX0, -NW_), (NX1, -NW_), (NX1, NW_), (NX0, NW_)], 4.2, out=0.3, h=0.4)
parapet(NX0, NW_, NX0, -NW_, NH - 0.6, NH + 1.1)
parapet(NX0, -NW_, NX1 - 0.4, -NW_, NH - 0.6, NH + 1.1)
tent(NX0, NX1, -6.5, 6.5, NH + 1.1, 30.0)
tent(NX0, NX1, -NW_, -6.5, NH + 1.1, 25.0)
tent(NX0, NX1, 6.5, NW_, NH + 1.1, 25.0, dormers=((-1, 0),))

# the west front: its stepped buttresses with their pinnacles, the great window, the portals, the side windows
for y in (-NW_, -6.5, 6.5, NW_):
    d3 = stepped(NX0, y, -1.0, 0.0, 2.4, 4.0, NH - 2.0)
    K.pinnacle(NX0 - d3 / 2 - 0.1, y, NH - 1.65, 8.5, 1.5, shaft='pier', top='trim', crockets='trim')
tracery(NX0, 0.0, 9.6, 6.4, 13.0, -1.0, 0.0, lights=5, transoms=(0.32, 0.6))
K.portal(NX0, 0.0, 0.0, 3.2, 6.4, -1.0, 0.0, orders=4, shape='pointed', frame='trim', inner='reveal', door='door', gable=5.2, crockets='trim')
for y in (-12.7, 12.7):
    tracery(NX0, y, 9.0, 3.6, 11.0, -1.0, 0.0, lights=3, transoms=(0.45,))
    K.portal(NX0, y, 0.0, 2.0, 4.6, -1.0, 0.0, orders=3, shape='pointed', frame='trim', inner='reveal', door='door', gable=3.4, crockets='trim')
for y in (-NW_ + 0.2, NW_ - 0.2):                                     # the corner pinnacles on the parapet
    K.pinnacle(NX0 - 0.4, y, NH + 1.1, 5.5, 1.1, shaft='pier', top='trim', crockets='trim')
# the nave's south side: tall tracery windows between stepped buttresses, a pinnacle on each
for x in (NX0 + 0.9, -13.3, -6.7, NX1 - 1.0):
    for sy in (-1, 1):
        d3 = stepped(x, sy * NW_, 0.0, float(sy), 2.0, 3.6, NH - 3.0)
        K.pinnacle(x, sy * (NW_ + d3 / 2 + 0.1), NH - 2.65, 8.0, 1.4, shaft='pier', top='trim', crockets='trim')
for x in (-16.65, -10.0, -3.35):
    for sy in (-1, 1):
        tracery(x, sy * NW_, 5.6, 3.2, 13.6, 0.0, float(sy), lights=3, transoms=(0.5,))

# ------------------------------------------------------------------ the choir: clerestory, ambulatory, chapels and the apse
CX1, CA = 30.0, 30.0                                               # the straight bays' end, the apse's centre
CH, CR, AH, KH = 32.0, 44.0, 18.0, 13.0
K.box('wall', NX1 - 0.5, -7.0, CX1, 7.0, -1.0, CH)
APSE = [(CA + 7.0 * math.cos(math.radians(a)), 7.0 * math.sin(math.radians(a))) for a in range(-90, 91, 20)]
K.solid('wall', APSE, -1.0, CH)
for sy in (-1, 1):
    K.box('wall', NX1 - 0.5, sy * 7.0, CX1, sy * 13.0, -1.0, AH)
    K.box('wall', NX1 - 0.5, sy * 13.0, CX1, sy * 19.0, -1.0, KH)
    K.plinth('trim', [(NX1 - 0.5, sy * 19.0), (CX1, sy * 19.0), (CX1, sy * 19.0 + 0.01 * sy), (NX1 - 0.5, sy * 19.0 + 0.01 * sy)][::sy], h=1.2, out=0.35)
AMB = [(CA + 13.0 * math.cos(math.radians(a)), 13.0 * math.sin(math.radians(a))) for a in range(-90, 91, 15)]
K.solid('wall', AMB, -1.0, AH)
for k, a in enumerate((-60.0, -20.0, 20.0, 60.0)):                 # the radiating chapels
    ar = math.radians(a)
    cx, cy = CA + 16.0 * math.cos(ar), 16.0 * math.sin(ar)
    oc = [(cx + 4.2 * math.cos(math.radians(22.5) + 2 * math.pi * j / 8), cy + 4.2 * math.sin(math.radians(22.5) + 2 * math.pi * j / 8)) for j in range(8)]
    K.solid('wall', oc, -1.0, KH)
    K.plinth('trim', oc, h=1.2, out=0.3)
    K.band('trim', oc, KH - 0.6, KH, 0.45)
    lathe(f'khChapelRoof{k}', SLATE, [(4.9 * S, 0.0), (2.2 * S, 3.2 * S), (0.0, 7.5 * S)], PL.p(cx, cy, KH), segs=8)
    K.blob('trim', cx, cy, KH + 7.9, 0.45, 1.4)
    for j in range(8):
        fa = math.radians(22.5) + 2 * math.pi * (j + 0.5) / 8
        if math.cos(fa - ar) > 0.1:
            r_ = 4.2 * math.cos(math.pi / 8)
            tracery(cx + r_ * math.cos(fa), cy + r_ * math.sin(fa), 2.4, 1.5, 7.4, math.cos(fa), math.sin(fa), lights=2)
for sy in (-1, 1):                                                  # the lean-to roofs over the ambulatory and the chapels
    K.prism_x('slate', NX1 - 0.5, CX1, [(sy * 13.5, AH - 0.05), (sy * 7.0, AH + 4.2), (sy * 7.0, AH - 0.05)][::sy])
    K.prism_x('slate', NX1 - 0.5, CX1, [(sy * 19.5, KH - 0.05), (sy * 13.0, KH + 3.6), (sy * 13.0, KH - 0.05)][::sy])
    K.box('trim', NX1 - 0.5, min(sy * 19.0, sy * 19.45), CX1, max(sy * 19.0, sy * 19.45), KH - 0.6, KH)
lathe('khAmbRoof', SLATE, [(13.5 * S, 0.0), (7.0 * S, 4.2 * S)], PL.p(CA, 0.0, AH - 0.05), segs=24)
K.prism_x('slate', NX1 - 0.5, CX1, coursed_profile(-7.4, 7.4, CH + 0.4, 0.0, CR, 6, lip=0.12))
lathe('khApseRoof', SLATE, [(7.4 * S, 0.0), (0.0, (CR - CH - 0.4) * S)], PL.p(CA, 0.0, CH + 0.4), segs=20)
K.prism_x('wall', NX1 - 0.8, NX1 - 0.3, [(-7.3, CH), (7.3, CH), (0.0, CR)])
K.box('lead', NX1 - 0.5, -0.25, CX1, 0.25, CR - 0.3, CR + 0.15)
for sy in (-1, 1):
    parapet(NX1 if sy < 0 else CX1, sy * 7.0, CX1 if sy < 0 else NX1, sy * 7.0, CH - 0.6, CH + 0.9)
for x in (5.0, 9.5, 14.0, 18.5, 23.0, 27.5):                        # clerestory and chapel windows
    for sy in (-1, 1):
        tracery(x, sy * 7.0, AH + 4.6, 2.4, 8.4, 0.0, float(sy), lights=3)
        tracery(x, sy * 19.0, 2.4, 2.6, 8.4, 0.0, float(sy), lights=2)
for a in (-60.0, -30.0, 0.0, 30.0, 60.0):
    ar = math.radians(a)
    tracery(CA + 6.9 * math.cos(ar), 6.9 * math.sin(ar), AH + 4.6, 1.9, 8.4, math.cos(ar), math.sin(ar), lights=2)

# the double flying buttresses on their stepped piers, every pier crowned by a crocketed pinnacle
PIERS = [((x, sy * 19.0), (x, sy * 13.6), (x, sy * 7.3), (0.0, float(sy))) for x in (7.25, 11.75, 16.25, 20.75, 25.25) for sy in (-1, 1)]
for a in (-75.0, -45.0, -15.0, 15.0, 45.0, 75.0):
    ar = math.radians(a)
    PIERS.append(((CA + 19.6 * math.cos(ar), 19.6 * math.sin(ar)), (CA + 13.6 * math.cos(ar), 13.6 * math.sin(ar)),
                  (CA + 7.3 * math.cos(ar), 7.3 * math.sin(ar)), (math.cos(ar), math.sin(ar))))
for (ox, oy), (mx, my), (ix, iy), (nx, ny) in PIERS:
    K.side_prism('pier', ox, oy, nx, ny, 2.0, [(-0.3, -1.0), (3.6, -1.0), (3.6, 7.0), (3.0, 8.2), (3.0, 15.0), (2.3, 16.2), (2.3, 24.0), (-0.3, 24.0)])
    for zz, dd in ((7.0, 3.6), (15.0, 3.0)):
        K.side_prism('trim', ox, oy, nx, ny, 2.24, [(dd - 0.1, zz - 0.3), (dd + 0.18, zz - 0.3), (dd + 0.18, zz), (dd - 0.1, zz)])
    K.side_prism('trim', ox, oy, nx, ny, 2.3, [(-0.3, 23.95), (2.5, 23.95), (2.5, 24.35), (-0.3, 24.35)])
    px, py = ox + nx * 1.0, oy + ny * 1.0
    K.pinnacle(px, py, 24.35, 9.0, 1.5, shaft='pier', top='trim', crockets='trim')
    K.box('pier', mx - 0.75, my - 0.75, mx + 0.75, my + 0.75, KH, 26.0)
    K.box('trim', mx - 0.9, my - 0.9, mx + 0.9, my + 0.9, 25.8, 26.2)
    K.pinnacle(mx, my, 26.2, 6.6, 1.1, shaft='pier', top='trim', crockets='trim')
    K.flying_buttress(px, py, 19.0, mx, my, 22.6, w=0.75, thick=0.9, drop=3.0, role='pier')
    K.flying_buttress(px, py, 22.2, mx, my, 25.0, w=0.75, thick=0.8, drop=2.2, role='pier')
    K.flying_buttress(mx, my, 23.4, ix, iy, 29.2, w=0.7, thick=0.85, drop=2.6, role='pier')
    K.pinnacle(ix + nx * 0.2, iy + ny * 0.2, CH + 0.9, 5.2, 0.9, shaft='pier', top='trim', crockets='trim')

# ------------------------------------------------------------------ the Jesuit College along the street
NSW = (-V[0], -V[1])                                                # its street front's normal
NEND = (-U[0], -U[1])                                               # its end towards the church


def cwin(x, y, z, w, h, nx, ny, hood=None, shape='rect', m=0.28):
    """A window in its stone surround standing 0.32 m proud of the render, ears at its top corners, the glass set
    back behind white glazing bars, a sill, and a little cornice over it when hood='cornice'."""
    K.relief('ctrim', x, y, nx, ny, -0.1, 0.32, [(a, z + b) for a, b in K.arch_band(w + 2 * m, h + m, w + 0.02, h + 0.01, shape)])
    for s in (-1, 1):                                               # the ears at its top corners
        ua, ub = sorted((s * (w / 2 + m - 0.02), s * (w / 2 + m + 0.2)))
        K.relief('ctrim', x, y, nx, ny, -0.1, 0.32, quad(ua, z + h + m - 0.42, ub, z + h + m))
    K.opening('cglass', x, y, z, w, h, nx, ny, shape, 0.12)
    K.relief('ctrim', x, y, nx, ny, -0.05, 0.14, quad(-0.05, z, 0.05, z + h))
    K.relief('ctrim', x, y, nx, ny, -0.05, 0.14, quad(-w / 2, z + h * 0.64 - 0.05, w / 2, z + h * 0.64 + 0.05))
    hw = w / 2 + m + 0.14
    K.relief('ctrim', x, y, nx, ny, -0.1, 0.42, quad(-hw, z - 0.24, hw, z + 0.01))
    if hood == 'cornice':
        hw = w / 2 + m + 0.32
        K.relief('ctrim', x, y, nx, ny, -0.1, 0.36, quad(-hw + 0.12, z + h + m + 0.04, hw - 0.12, z + h + m + 0.2))
        K.relief('ctrim', x, y, nx, ny, -0.1, 0.5, quad(-hw, z + h + m + 0.2, hw, z + h + m + 0.42))


OUTC = [W(-HA, -HB), W(HA, -HB), W(HA, HB), W(-HA, HB)]
K.solid('render', OUTC, -1.2, CHT)
RIS = [W(-4.2, -HB - 0.9), W(4.2, -HB - 0.9), W(4.2, -HB + 0.5), W(-4.2, -HB + 0.5)]
K.solid('render', RIS, -1.2, CHT + 1.4)
K.plinth('ctrim', OUTC, h=1.0, out=0.3)
K.plinth('ctrim', RIS, h=1.0, out=0.3)
for zz in (5.0, 10.0):
    K.string_course('ctrim', OUTC, zz, out=0.25, h=0.35)
    K.string_course('ctrim', RIS, zz, out=0.25, h=0.35)
K.cornice('ctrim', OUTC, CHT, out=0.7, h=0.9)
K.cornice('ctrim', RIS, CHT + 1.4, out=0.7, h=0.9)
K.pediment(*W(4.2, -HB - 0.9), *W(-4.2, -HB - 0.9), CHT + 1.4, 2.6, out=0.6, role='ctrim', fill='render')
BAYS = [-HA + 1.6 + (2 * HA - 3.2) * k / 9 for k in range(10)]
for a in BAYS:
    if abs(a) < 4.6:
        continue
    for z, h, hood in ((1.6, 2.4, None), (6.1, 2.7, 'cornice'), (11.1, 2.5, None)):
        cwin(*W(a, -HB), z, 1.3, h, *NSW, hood=hood)
for a in (-2.5, 0.0, 2.5):
    for z, h, shape in ((6.1, 3.0, 'round'), (11.1, 2.8, 'round')):
        cwin(*W(a, -HB - 0.9), z, 1.35, h, *NSW, shape=shape)
for k in range(len(BAYS) - 1):                                      # the pilasters between the bays
    a = (BAYS[k] + BAYS[k + 1]) / 2
    if abs(a) < 4.6:
        continue
    K.relief('ctrim', *W(a, -HB), *NSW, -0.15, 0.3, quad(-0.42, 1.0, 0.42, CHT - 0.9))
    K.relief('ctrim', *W(a, -HB), *NSW, -0.15, 0.46, quad(-0.56, CHT - 1.5, 0.56, CHT - 0.9))
for a in (-HA + 0.45, HA - 0.45, -4.6, 4.6):
    K.relief('ctrim', *W(a, -HB), *NSW, -0.15, 0.36, quad(-0.45, 1.0, 0.45, CHT - 0.9))
for a in (-3.75, 3.75, -1.25, 1.25):                                # the middle bay's giant pilasters
    K.relief('ctrim', *W(a, -HB - 0.9), *NSW, -0.15, 0.36, quad(-0.4, 1.0, 0.4, CHT + 0.5))
    K.relief('ctrim', *W(a, -HB - 0.9), *NSW, -0.15, 0.52, quad(-0.55, CHT - 0.1, 0.55, CHT + 0.5))
dx, dy = W(0.0, -HB - 0.9)                                          # the door in its frame, steps before it
K.relief('ctrim', dx, dy, *NSW, -0.1, 0.4, [(a, b) for a, b in K.arch_band(3.2, 4.6, 2.3, 4.0, 'round')])
K.opening('door', dx, dy, 0.0, 2.3, 4.0, *NSW, 'round', 0.16)
K.relief('ctrim', dx, dy, *NSW, -0.1, 0.55, [(-0.3, 4.2), (0.3, 4.2), (0.42, 4.9), (-0.42, 4.9)])
for b in (-3.6, -1.2, 1.2, 3.6):                                    # the end towards the church
    for z, h, hood in ((1.6, 2.4, None), (6.1, 2.7, 'cornice'), (11.1, 2.5, None)):
        cwin(*W(-HA, b), z, 1.3, h, *NEND, hood=hood)
for b in (-HB + 0.45, HB - 0.45):
    K.relief('ctrim', *W(-HA, b), *NEND, -0.15, 0.36, quad(-0.45, 1.0, 0.45, CHT - 0.9))
# the mansard of red tiles: the steep lower slope, the low upper one, hipped at the ends; dormers, chimneys
bm = K.bm('tiles')
lo = [bm.verts.new(PL.p(*W(a, b), CHT)) for a, b in ((-HA - 0.45, -HB - 0.45), (HA + 0.45, -HB - 0.45), (HA + 0.45, HB + 0.45), (-HA - 0.45, HB + 0.45))]
mid = [bm.verts.new(PL.p(*W(a, b), CHT + 4.4)) for a, b in ((-HA + 1.0, -HB + 1.0), (HA - 1.0, -HB + 1.0), (HA - 1.0, HB - 1.0), (-HA + 1.0, HB - 1.0))]
tp = [bm.verts.new(PL.p(*W(a, 0.0), CHT + 6.6)) for a in (-HA + HB, HA - HB)]
bm.faces.new(list(reversed(lo)))
for k in range(4):
    j = (k + 1) % 4
    bm.faces.new((lo[k], lo[j], mid[j], mid[k]))
bm.faces.new((mid[0], mid[1], tp[1], tp[0]))
bm.faces.new((mid[2], mid[3], tp[0], tp[1]))
bm.faces.new((mid[1], mid[2], tp[1]))
bm.faces.new((mid[3], mid[0], tp[0]))
for a in (-10.0, -6.8, 6.8, 10.0):
    K.dormer(*W(a, -HB + 1.0), CHT + 0.9, 1.4, 1.9, *NSW, wall='ctrim', roof='tiles', glass='cglass', out=1.45)
for a in (-1.5, 1.5):
    K.dormer(*W(a, -HB + 1.0), CHT + 1.9, 1.3, 1.7, *NSW, wall='ctrim', roof='tiles', glass='cglass', out=1.45)
for a, b in ((-8.5, 1.5), (8.5, 1.5), (0.0, 3.5)):
    x, y = W(a, b)
    K.box('render', x - 0.7, y - 0.45, x + 0.7, y + 0.45, CHT + 3.0, CHT + 8.2)
    K.box('ctrim', x - 0.85, y - 0.6, x + 0.85, y + 0.6, CHT + 8.2, CHT + 8.5)

# ------------------------------------------------------------------ the balustrade above the valley: balusters, pedestals, saints
BALUSTER = [(0.13, 0.0), (0.13, 0.08), (0.09, 0.14), (0.11, 0.3), (0.16, 0.42), (0.11, 0.56), (0.08, 0.66), (0.11, 0.72), (0.11, 0.78)]
t0, t1 = -30.0, (B0[1] - (SOUTH - 1.6)) / 0.70711 - 0.8
PEDS = [t0 + (t1 - t0) * k / 12 for k in range(13)]


def on_line(t, off=0.0):
    return B0[0] - U[0] * t + V[0] * off, B0[1] - U[1] * t + V[1] * off


def inside(t):
    return rad(*on_line(t)) < RC - 4.5


for ta, tb in zip(PEDS, PEDS[1:]):
    if not (inside(ta) and inside(tb)):
        continue
    pa, pb = on_line(ta + 0.6, 0.0), on_line(tb - 0.6, 0.0)
    strip = lambda o0, o1, a=pa, b=pb: [(a[0] + V[0] * o0, a[1] + V[1] * o0), (b[0] + V[0] * o0, b[1] + V[1] * o0),
                                        (b[0] + V[0] * o1, b[1] + V[1] * o1), (a[0] + V[0] * o1, a[1] + V[1] * o1)]
    K.solid('trim', strip(-0.32, 0.32), -0.1, 0.18)
    K.solid('trim', strip(-0.36, 0.36), 0.96, 1.2)
    n = int((tb - ta - 1.2) / 0.36)
    for k in range(n + 1):
        x, y = on_line(ta + 0.6 + 0.18 + (tb - ta - 1.56) * k / n, 0.0)
        lathe_bm('trim', x, y, 0.18, BALUSTER, segs=8)
for k, t in enumerate(PEDS):
    if not inside(t):
        continue
    x, y = on_line(t, 0.0)
    K.box('trim', x - 0.55, y - 0.55, x + 0.55, y + 0.55, -0.1, 1.45)
    K.box('trim', x - 0.68, y - 0.68, x + 0.68, y + 0.68, 1.45, 1.65)
    K.box('trim', x - 0.66, y - 0.66, x + 0.66, y + 0.66, -0.1, 0.25)
    if 0 < k < 12:                                                   # a saint on each pedestal
        lathe_bm('statue', x, y, 1.65, [(0.42, 0.0), (0.4, 0.15), (0.34, 0.9), (0.27, 1.45), (0.22, 1.62), (0.0, 1.7)], segs=10)
        K.blob('statue', x, y, 1.65 + 1.95, 0.2, 1.15)
        K.blob('statue', x - V[0] * 0.25 + U[0] * 0.12, y - V[1] * 0.25 + U[1] * 0.12, 1.65 + 1.25, 0.16, 1.6)
# the retaining wall under it: rubble masonry, a stone coping, buttress strips
for ta, tb in zip(PEDS, PEDS[1:]):
    if not (inside(ta) and inside(tb)):
        continue
    pa, pb = on_line(ta, 0.0), on_line(tb, 0.0)
    foot = [(pa[0] - V[0] * 2.2, pa[1] - V[1] * 2.2), (pb[0] - V[0] * 2.2, pb[1] - V[1] * 2.2), (pb[0] + V[0] * 0.4, pb[1] + V[1] * 0.4),
            (pa[0] + V[0] * 0.4, pa[1] + V[1] * 0.4)]
    K.solid('mason', foot, -9.0, -0.1)
    K.solid('trim', [(pa[0] - V[0] * 2.5, pa[1] - V[1] * 2.5), (pb[0] - V[0] * 2.5, pb[1] - V[1] * 2.5), (pb[0] - V[0] * 1.9, pb[1] - V[1] * 1.9),
                     (pa[0] - V[0] * 1.9, pa[1] - V[1] * 1.9)], -0.6, -0.1)
    x, y = on_line(ta, -2.2)
    K.side_prism('mason', x, y, -V[0], -V[1], 1.4, [(-0.3, -9.0), (1.2, -9.0), (1.2, -4.5), (0.6, -2.5), (0.0, -1.0), (-0.3, -1.0)])

# ------------------------------------------------------------------ the terrace walls on the south and east: buttresses, coping


def terrace_wall(ax, ay, bx, by):
    """A rubble retaining wall from (ax, ay) to (bx, by), its face to the right of that line: a moulded stone coping
    and a string course standing well proud, bold sloped buttresses every 6 m with stone caps on their set-offs."""
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    nx, ny = uy, -ux

    def strip(o0, o1):
        return [(ax + nx * o0, ay + ny * o0), (bx + nx * o0, by + ny * o0), (bx + nx * o1, by + ny * o1), (ax + nx * o1, ay + ny * o1)]
    K.solid('mason', strip(-0.5, 1.6), -8.0, 0.6)
    K.solid('trim', strip(-0.6, 2.05), 0.55, 0.85)
    K.solid('trim', strip(-0.6, 2.2), 0.85, 1.15)
    K.solid('trim', strip(1.0, 1.95), -3.4, -2.9)
    n = int(L / 6.0)
    for k in range(1, n + 1):
        t = k * L / (n + 1)
        x, y = ax + ux * t + nx * 1.6, ay + uy * t + ny * 1.6
        K.side_prism('mason', x, y, nx, ny, 2.0, [(-0.3, -8.0), (2.2, -8.0), (2.2, -5.0), (1.5, -3.6), (1.5, -2.2), (0.5, -0.6), (-0.3, -0.6)])
        K.side_prism('trim', x, y, nx, ny, 2.2, [(1.4, -3.75), (2.4, -5.15), (2.4, -4.85), (1.6, -3.55)])
        K.side_prism('trim', x, y, nx, ny, 2.2, [(0.4, -0.75), (1.6, -2.35), (1.6, -2.05), (0.6, -0.5)])


def clip_wall(ax, ay, bx, by, step=2.0):
    """Lays the wall from a to b only where it stays well inside the base."""
    L = math.hypot(bx - ax, by - ay)
    n = max(1, int(L / step))
    pts = [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n) for k in range(n + 1)]
    run = [p for p in pts if rad(*p) < RC - 6.0]
    if len(run) > 1:
        terrace_wall(*run[0], *run[-1])


clip_wall(B0[0] + B0[1] - (SOUTH - 1.6) + 0.6, SOUTH - 1.6, EAST + 1.6, SOUTH - 1.6)      # the south wall; the east edge eases into a grassy bank

K.build(ROLES, 'kh')
blob_cloud('khGiltBalls', GILT, FIN, subdivisions=2)
MT = Matrix.Translation(Vector((0.0, 0.0, TOP * S)))                # the church and the college on the terrace
for ob in set(bpy.data.objects) - CB:
    ob.matrix_world = MT @ ob.matrix_world


# ------------------------------------------------------------------ trees in groups on the slopes and the terrace's edge, drifts, visitors
def groves(groups):
    pts = [(*PL.xy(x, y), r * S) for x, y, r in groups]

    def mask(xs, ys):
        return max(1.0 - math.hypot(xs - cx, ys - cy) / r for cx, cy, r in pts) + 0.25 * scenery._nz(xs * 2.4, ys * 2.4, 6.6)
    return mask


WEST = [(-64.0, -22.0, 11.0), (-50.0, -40.0, 10.0), (-74.0, 6.0, 8.0)]
SOUTHS = [(-20.0, -52.0, 9.0), (14.0, -54.0, 9.0), (46.0, -46.0, 8.0)]
NORTH = [(-36.0, 46.0, 10.0), (20.0, 46.0, 10.0), (54.0, 30.0, 8.0)]
wood(land, groves(WEST), kind='broadleaf', size=0.05, density=2.0, cap=70, seed=29, colours=('#4d7a36', '#5a873d', '#44702f'), gaps=0.08, edge=0.0)
wood(land, groves(SOUTHS), kind='broadleaf', size=0.05, density=2.0, cap=60, seed=30, colours=('#567f38', '#628c40', '#4a7431'), gaps=0.08, edge=0.0)
wood(land, groves(NORTH), kind='broadleaf', size=0.055, density=2.0, cap=70, seed=31, colours=('#4d7a36', '#5a873d', '#44702f'), gaps=0.08, edge=0.0)
grass_drifts(land, None, size=0.016, density=2.0, cap=800, seed=31, colours=('#62833d', '#71904a', '#5a7a38'))

WHERE = [(rng.uniform(-34.0, -25.5), rng.uniform(-18.0, 2.0)) for _ in range(8)]
for _ in range(7):
    t = rng.uniform(-14.0, 30.0)
    WHERE.append(on_line(t, rng.uniform(1.8, 7.5)))
WHERE += [(rng.uniform(-12.0, 40.0), rng.uniform(-34.0, -26.0)) for _ in range(6)]
WHERE = [p for p in WHERE if not college_near(*p, 1.0)]
K2 = Kit(PL)
K2.people([(x, y, TOP) for x, y in WHERE], PL.people_scale(1.5), seed=1388)
K2.build({'dark': SHADE}, 'khPeople')

R = Matrix.Rotation(math.radians(28.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('kutna-hora')
