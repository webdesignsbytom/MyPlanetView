# Westminster Abbey in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and seen
# from the north-west, drawn alone and big for its outline: Hawksmoor's two west towers with their clasping
# buttresses turning into octagonal corner turrets, crocketed spirelets, battlements and belfry windows,
# the clock on the north tower; the west front between them with its deep portal, the row of niches with
# their statues and the great west window under a crocketed gable; the long nave, its aisle windows and
# clerestory in tracery, its tall buttress piers with pinnacles and double flying buttresses; the north
# transept front with its gabled porch of three portals, the gallery, the great rose window in its square
# frame and the turrets either side; the low lantern over the crossing; the chevet with its ambulatory and
# chapels; Henry VII's Lady Chapel with its ranks of octagonal turrets panelled all over under ogee caps,
# its canted bay windows, flying buttresses and clerestory. Walls of Portland stone ashlar with greyer
# Reigate-like buttresses; every frame, mullion, panel, niche, string course and parapet stands proud or
# is set back in real depth; lead roofs with their rolls and drips. The lawns of the precinct round it,
# stone paths fading into the grass, groups of trees and shrubs, visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P westminster-abbey.py -- westminster-abbey-1024.png 1024 westminster-abbey.blend [samples]
import itertools, math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import window_outline
from parts import *
from scenery import *
import scenery

setup(base=False)
OXO = -5.0                                        # the plan's point at the tile's middle, so the long church sits centred
OYO = 3.0                                         # and drawn a little forward, to give less lawn in front
PL = Plan(0.0168, origin=(OXO, OYO))
S = PL.S
UID = itertools.count()


def nm(prefix):
    return f'{prefix}{next(UID)}'


# ------------------------------------------------------------------ the plan, in metres (x east, y south: the north side faces the camera)
EAVE, RIDGE, AISLE = 33.0, 41.5, 15.5              # the high vessels' eaves and ridge, the aisles' parapets
RECTS = [(-83.4, -18.6, -69.8, 18.6), (-70.5, -18.0, -8.5, 14.0), (-18.0, -35.6, 11.6, -6.5), (-8.5, 6.5, 4.5, 28.0),
         (4.5, -14.5, 16.0, 14.0), (29.5, -14.0, 60.0, 14.0)]
CIRCLES = [(16.0, 0.0, 15.4), (60.0, 0.0, 14.2), (20.33, -13.31, 3.8)]
PATHS = [([(-84.0, 0.0), (-96.0, 0.0)], 6.0), ([(-88.0, -21.5), (-18.5, -21.5)], 1.3), ([(-2.0, -35.6), (-2.0, -47.0)], 2.2),
         ([(-2.0, -47.0), (-28.0, -86.0)], 1.4), ([(-2.0, -47.0), (26.0, -86.0)], 1.4)]


def base(x, y):
    """The precinct's flat ground, the least swell in it (tile units in and out)."""
    return 0.0015 * scenery._nz(x * 2.0, y * 2.0, 1.3)


def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def near_church(xm, ym, m):
    return (any(x0 - m < xm < x1 + m and y0 - m < ym < y1 + m for x0, y0, x1, y1 in RECTS)
            or any(math.hypot(xm - cx, ym - cy) < r + m for cx, cy, r in CIRCLES))


def path_d(xm, ym):
    """How far a spot lies outside the nearest path (below 0 on it)."""
    return min(seg_d(xm, ym, *a, *b) - hw for p, hw in PATHS for a, b in zip(p, p[1:]))


class Site:
    """The abbey's ground: a margin of stone flags at its foot and the paths of flags across the lawns, fading into the
    grass short of the rim; nothing grows there."""
    order = 0

    def __init__(self, land_):
        self.flags = land_.mat(ashlar('waFlags', '#cbc4b1', '#9c9483', '#bfb7a3', 1.3, 0.9, S))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        xm, ym = x / S + OXO, y / S + OYO
        if near_church(xm, ym, 1.2):
            return self.flags
        if path_d(xm, ym) < 0.12 * math.sin(0.5 * xm + 0.8 * ym) and math.hypot(x, y) / S < PL.reach - 7.0 + 2.5 * scenery._nz(x * 0.5, y * 0.5, 6.6):
            return self.flags
        return None

    def clear(self, x, y, r):
        xm, ym, rr = x / S + OXO, y / S + OYO, r / S
        return not near_church(xm, ym, rr + 3.0) and path_d(xm, ym) > rr + 1.5

    def dress(self):
        """Nothing to lay: the flags are their colour."""


land = Land(base=base, grass=('#557f37', '#628c3e'))
land.add(Site(land))
land.build()


def gz(x, y):
    """The ground's height in metres at plan (x, y)."""
    tx, ty = PL.xy(x, y)
    return land.z(tx, ty) / S


SAMPLES = [(x0 + (x1 - x0) * i / 4, y0 + (y1 - y0) * j / 4) for x0, y0, x1, y1 in RECTS for i in range(5) for j in range(5)]
SAMPLES += [(cx + r * math.cos(a * math.pi / 4), cy + r * math.sin(a * math.pi / 4)) for cx, cy, r in CIRCLES for a in range(8)]
FLOOR = max(gz(x, y) for x, y in SAMPLES) + 0.05
CB = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ materials
WALL = cavity(ashlar('waAshlar', '#cfc3a6', '#9d9174', '#c1b597', 1.4, 0.62, S), 0.015, 0.42)
PIER = cavity(ashlar('waReigate', '#c2b89c', '#958b70', '#b4aa8e', 1.2, 0.55, S), 0.015, 0.42)
TRIM = cavity(material('waTrim', '#ddd3ba', 0.72, vary='#d0c6ac', vary_scale=1.0 / S, bump=0.2, bump_scale=1.0 / (0.1 * S)), 0.015, 0.55)
REVEAL = material('waReveal', '#8c8270', 0.85, vary='#7f7664', vary_scale=1.0 / S)
LEAD = cavity(banded(material('waLead', '#6e777f', 0.5, vary='#616a71', vary_scale=1.0 / (2.0 * S), metallic=0.35), 'X', 52.0, strength=0.25), 0.015, 0.6)
LEADY = cavity(banded(material('waLeadY', '#6e777f', 0.5, vary='#616a71', vary_scale=1.0 / (2.0 * S), metallic=0.35), 'Y', 52.0, strength=0.25), 0.015, 0.6)
LEAD2 = cavity(material('waLead2', '#6c757d', 0.5, vary='#5f686f', vary_scale=1.0 / (2.0 * S), metallic=0.35, bump=0.3, bump_scale=1.0 / (0.4 * S)), 0.015, 0.6)
SHADE = material('waShade', '#34322e', 0.95)
GLASS = material('waGlass', '#2b313b', 0.3)
DOOR = material('waDoor', '#4b3527', 0.7, vary='#3e2b20', vary_scale=1.0 / (0.3 * S))
DIAL = material('waDial', '#22345a', 0.4)
GILT = material('waGilt', '#b8954a', 0.4, metallic=0.6)
ROLES = {'wall': WALL, 'pier': PIER, 'trim': TRIM, 'reveal': REVEAL, 'recess': REVEAL, 'shade': SHADE, 'dark': SHADE, 'glass': GLASS,
         'door': DOOR, 'lead': LEAD, 'leadY': LEADY, 'lead2': LEAD2}
FIN = []                                           # the gilt balls on the spirelets and the clock's marks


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


def tracery(x, y, z, w, h, nx, ny, lights=2, transoms=(), glass='glass'):
    """A Gothic window in real depth: its hood mould and frame standing proud, the shadowed jamb stepping in, the
    glass set back behind them all, mullions and tracery standing out from the glass: two lights under their own
    arches with a ring over them (lights=2), or Perpendicular mullions running up into the head, crossed by
    transoms (lights above 2)."""
    arch('trim', x, y, z, nx, ny, w + 1.1, h + 0.75, w + 0.75, h + 0.5, 0.62)
    arch('trim', x, y, z, nx, ny, w + 0.75, h + 0.5, w + 0.35, h + 0.22, 0.46)
    arch('reveal', x, y, z, nx, ny, w + 0.35, h + 0.22, w, h, 0.26)
    K.relief('trim', x, y, nx, ny, -0.15, 0.55, quad(-(w + 0.9) / 2, z - 0.32, (w + 0.9) / 2, z + 0.02))
    K.opening(glass, x, y, z, w, h, nx, ny, 'pointed', 0.1)
    spring = h - 0.62 * w
    if lights == 2:
        K.relief('trim', x, y, nx, ny, -0.15, 0.32, quad(-0.11, z, 0.11, z + spring + 0.2))
        for cx in (-w / 4, w / 4):
            arch('trim', x, y, z, nx, ny, w / 2, h - 0.31 * w, w / 2 - 0.26, h - 0.31 * w - 0.16, 0.3, cx=cx)
        ring(x, y, z + h - 0.2 * w, 0.15 * w, 0.15 * w - 0.17, nx, ny, 0.32)
    elif lights > 2:
        for k in range(1, lights):
            u = -w / 2 + w * k / lights
            K.relief('trim', x, y, nx, ny, -0.15, 0.32, quad(u - 0.1, z, u + 0.1, z + head(w, h, u) - 0.04))
        for t in transoms + (spring / h,):
            K.relief('trim', x, y, nx, ny, -0.15, 0.32, quad(-w / 2, z + h * t - 0.09, w / 2, z + h * t + 0.09))


def louvres(x, y, z, w, h, nx, ny):
    """The belfry's louvre boards across a window, standing out of its dark opening."""
    for k in range(int((h - 0.62 * w) / 0.7)):
        K.relief('reveal', x, y, nx, ny, -0.15, 0.16, quad(-w / 2, z + 0.4 + 0.7 * k, w / 2, z + 0.52 + 0.7 * k))


def panel(x, y, z, w, h, nx, ny, d=0.24, shape='pointed'):
    """A blind panel in real depth: its frame standing proud of the wall, the field set back inside it."""
    K.relief('trim', x, y, nx, ny, -0.1, d, [(u, z + v) for u, v in K.arch_band(w + 0.34, h + 0.22, w, h, shape)])
    K.relief('trim', x, y, nx, ny, -0.1, d, quad(-(w + 0.34) / 2, z - 0.17, (w + 0.34) / 2, z + 0.01))
    K.relief('reveal', x, y, nx, ny, -0.1, 0.05, [(u, z + v) for u, v in window_outline(w, h, shape)])


def parapet(ax, ay, bx, by, z0, z1, spacing=1.5):
    """A parapet standing out from a wall's head along (ax, ay)-(bx, by), its face to the right of that line: a row of
    sunk roundels along it, a coping over it."""
    length = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / length, -(bx - ax) / length
    def strip(out):
        return [(ax - nx * 0.1, ay - ny * 0.1), (bx - nx * 0.1, by - ny * 0.1), (bx + nx * out, by + ny * out), (ax + nx * out, ay + ny * out)]
    K.solid('trim', strip(0.75), z0, z1)
    K.solid('trim', strip(0.95), z1 - 0.01, z1 + 0.2)
    n = max(1, int(length / spacing))
    for k in range(n):
        t = (k + 0.5) / n
        panel(ax + (bx - ax) * t + nx * 0.75, ay + (by - ay) * t + ny * 0.75, z0 + (z1 - z0) * 0.2, 0.5, min(0.62, (z1 - z0) * 0.55), nx, ny,
              d=0.18, shape='round')


def coursed_lean(y0, z0, y1, z1, courses, lip, t):
    """A lean-to roof's end profile as (across, z) points, from its eaves at (y0, z0) up to the wall at (y1, z1),
    stepped in courses (the lead's drips), t thick."""
    pts = [(y0, z0 - t), (y0, z0)]
    for i in range(courses):
        t0, t1 = i / courses, (i + 1) / courses
        pts.append((y0 + (y1 - y0) * t0, z0 + (z1 - z0) * t0 + lip))
        pts.append((y0 + (y1 - y0) * t1, z0 + (z1 - z0) * t1))
    return pts + [(y1, z1 - t)]


def gable(axis, f0, f1, c0, c1, z0, apex):
    """A parapeted gable on an end wall from f0 to f1 (x when it faces along x, y when along y), across from c0 to c1:
    its wall up to `apex`, a coping standing proud along its rakes, crockets up them and a finial."""
    cm = (c0 + c1) / 2
    s = (apex - z0) / (cm - c0)
    tri = [(c0, z0 - 0.05), (c1, z0 - 0.05), (cm, apex)]
    cop = [(c0 - 0.4, z0 - 0.05), (cm, apex + 0.4 * s), (c1 + 0.4, z0 - 0.05), (c1 + 0.3, z0 - 0.05), (cm, apex - 0.3 * s), (c0 - 0.3, z0 - 0.05)]
    prism = K.prism_x if axis == 'x' else K.prism_y
    prism('wall', f0, f1, tri)
    prism('trim', f0 - 0.3, f1 + 0.1, cop)
    for i in range(1, 6):
        t = i / 6
        for cc in (c0 + (cm - c0) * t, c1 + (cm - c1) * t):
            zz = z0 + (apex - z0) * t + 0.55 + 0.4 * s
            if axis == 'x':
                K.blob('trim', f0 - 0.1, cc, zz, 0.34)
            else:
                K.blob('trim', cc, f0 - 0.1, zz, 0.34)
    if axis == 'x':
        K.blob('trim', f0 + 0.5, cm, apex + 0.4 * s + 0.8, 0.55, 1.7)
    else:
        K.blob('trim', cm, f0 + 0.5, apex + 0.4 * s + 0.8, 0.55, 1.7)


def turret(x, y, r, z0, z1, rings=(), tiers=(), cap='spire', cap_h=6.0):
    """An octagonal turret, its faces square to the walls: string courses round it, tiers of blind panels in real
    depth on its faces, and a crocketed spirelet or an ogee cap with crockets up its ribs, a gilt ball on top."""
    m = Matrix.Rotation(math.pi / 8, 4, 'Z')
    lathe(nm('waTurret'), PIER, [(r * S, 0.0), (r * S, (z1 - z0) * S)], (0.0, 0.0, 0.0), segs=8, matrix=Matrix.Translation(PL.p(x, y, z0)) @ m)
    for zr in rings:
        lathe(nm('waRing'), TRIM, [((r + 0.28) * S, 0.0), ((r + 0.28) * S, 0.45 * S)], (0.0, 0.0, 0.0), segs=8,
              matrix=Matrix.Translation(PL.p(x, y, zr - 0.3)) @ m)
    rf, pw = r * math.cos(math.pi / 8), 0.765 * r - 0.42
    for tz, th in tiers:
        for k in range(8):
            c, s_ = math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)
            panel(x + rf * c, y + rf * s_, tz, pw, th, c, s_, d=0.2)
    if cap == 'spire':
        prof = [(r + 0.12, 0.0), (r + 0.12, 0.4), (0.0, cap_h)]
        knots = [((r + 0.12) * (1.0 - t), cap_h * t) for t in (0.25, 0.45, 0.65, 0.83)]
    else:
        prof = [(1.12 * r, 0.0), (1.12 * r, 0.07 * cap_h), (r, 0.12 * cap_h), (1.06 * r, 0.3 * cap_h), (0.86 * r, 0.5 * cap_h), (0.5 * r, 0.66 * cap_h),
                (0.28 * r, 0.79 * cap_h), (0.15 * r, 0.9 * cap_h), (0.0, cap_h)]
        knots = [(1.06 * r, 0.3 * cap_h), (0.68 * r, 0.58 * cap_h), (0.28 * r, 0.79 * cap_h)]
    lathe(nm('waCap'), TRIM, [(a * S, b * S) for a, b in prof], (0.0, 0.0, 0.0), segs=8, matrix=Matrix.Translation(PL.p(x, y, z1)) @ m)
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        for rr, zz in knots:
            K.blob('trim', x + rr * math.cos(a), y + rr * math.sin(a), z1 + zz, max(0.18, r * 0.13))
    FIN.append((PL.p(x, y, z1 + cap_h + 0.3), max(0.22, r * 0.17) * S, 1.3))


def clock(x, y, z, r, nx, ny):
    """The clock: a blue dial standing out of its square stone surround, a gilt rim, gilt hands and hour marks."""
    rot = Matrix.Rotation(math.atan2(ny, nx) + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
    K.relief('trim', x, y, nx, ny, -0.1, 0.3, quad(-r - 0.6, z - r - 0.6, r + 0.6, z + r + 0.6))
    cylinder(nm('waDial'), DIAL, r * S, 0.45 * S, (0.0, 0.0, 0.0), segs=40, matrix=Matrix.Translation(PL.p(x, y, z)) @ rot)
    annulus(nm('waDialRim'), GILT, (r + 0.22) * S, (r - 0.08) * S, 0.0, 0.58 * S, segs=40, matrix=Matrix.Translation(PL.p(x, y, z)) @ rot)
    c = PL.p(x + nx * 0.55, y + ny * 0.55, z)
    tan, up = Vector((-ny, nx, 0.0)), Vector((0.0, 0.0, 1.0))
    for a, length in ((math.radians(35.0), 0.55), (math.radians(125.0), 0.82)):
        bar(nm('waHand'), GILT, c, c + (tan * math.cos(a) + up * math.sin(a)) * length * r * S, 0.18 * S)
    for k in range(12):
        a = 2 * math.pi * k / 12
        FIN.append((c + (tan * math.cos(a) + up * math.sin(a)) * 0.82 * r * S, 0.13 * S, 1.0))


def pier(x, y, nx, ny, top=23.0):
    """A buttress pier against an aisle wall, stepping in twice, a crocketed pinnacle on its head."""
    K.side_prism('pier', x, y, nx, ny, 1.5, [(-0.3, -0.8), (3.9, -0.8), (3.9, 1.0), (3.6, 1.4), (3.6, 13.0), (3.0, 14.2), (3.0, top), (-0.3, top)])
    K.side_prism('trim', x, y, nx, ny, 1.7, [(3.0, top - 0.05), (3.3, top - 0.05), (3.3, top + 0.35), (-0.3, top + 0.35), (-0.3, top - 0.05)])
    K.pinnacle(x + nx * 1.6, y + ny * 1.6, top + 0.35, 8.0, 1.3, shaft='pier', top='trim', crockets='trim')


def flyers(x, y, nx, ny, wall):
    """The double flying buttresses from a pier's head over the aisle roof to the clerestory wall, `wall` metres in."""
    ax, ay, bx, by = x + nx * 1.0, y + ny * 1.0, x - nx * (wall - 0.05), y - ny * (wall - 0.05)
    K.flying_buttress(ax, ay, 21.6, bx, by, 30.6, w=0.75, thick=0.95, drop=3.2, role='pier')
    K.flying_buttress(x + nx * 0.2, y + ny * 0.2, 17.0, bx, by, 24.5, w=0.75, thick=0.8, drop=2.4, role='pier')
    K.relief('pier', bx + nx * 0.05, by + ny * 0.05, nx, ny, -0.1, 0.45, quad(-0.6, 20.3, 0.6, 32.2))


# ------------------------------------------------------------------ the west towers
TX0, TX1 = -82.0, -70.5
for y0, y1 in ((-17.0, -5.5), (5.5, 17.0)):
    north = y0 < 0
    ol = [(TX0, y0), (TX1, y0), (TX1, y1), (TX0, y1)]
    K.box('wall', TX0, y0, TX1, y1, -0.8, 56.0)
    K.plinth('trim', ol, h=1.2, out=0.35)
    for zz in (15.0, 33.0, 40.0):
        K.string_course('trim', ol, zz, out=0.3, h=0.5)
    K.band('trim', ol, 55.6, 58.4, 0.4)
    K.merlons(offset_outline(ol, 0.15), 58.4, closed=True, w=0.9, h=1.2, step=1.9, depth=0.6, role='trim')
    cy = (y0 + y1) / 2
    yo = y0 if north else y1                       # the tower's outer side
    corners = [(TX0, yo, -1.0, -1.0 if north else 1.0), (TX0, y1 if north else y0, -1.0, 1.0 if north else -1.0), (TX1, yo, 1.0, -1.0 if north else 1.0),
               (TX1, y1 if north else y0, 1.0, 1.0 if north else -1.0)]
    for k, (cx, cyy, sx, sy) in enumerate(corners):
        px, py = cx + 0.5 * sx, cyy + 0.5 * sy
        if k < 3:                                  # clasping buttresses up the lower stages, the inner east corner is in the nave
            sq = [(px - 1.6, py - 1.6), (px + 1.6, py - 1.6), (px + 1.6, py + 1.6), (px - 1.6, py + 1.6)]
            K.box('pier', px - 1.6, py - 1.6, px + 1.6, py + 1.6, -0.8, 33.0)
            K.plinth('trim', sq, h=1.2, out=0.3)
            K.string_course('trim', sq, 15.0, out=0.25, h=0.45)
            for zp in (3.0, 19.0):
                for fx, fy in ((-1.0, 0.0), (0.0, -1.0) if north else (0.0, 1.0)):
                    panel(px + fx * 1.6, py + fy * 1.6, zp, 1.3, 9.0 if zp < 10 else 11.5, fx, fy)
        turret(px, py, 1.7, 33.0, 60.8, rings=(40.0, 46.6, 55.6, 60.8), tiers=((34.0, 5.0), (41.2, 4.6), (47.4, 7.2), (56.4, 3.4)), cap_h=8.6)
    faces = [(TX0, cy, -1.0, 0.0, 0.0)]            # (x, y, normal, the lowest height it shows from)
    faces.append(((TX0 + TX1) / 2, y0, 0.0, -1.0, 0.0 if north else 35.5))
    for fx, fy, nx, ny, low in faces:
        if low < 1.0:
            tracery(fx, fy, 4.5, 2.4, 7.0, nx, ny)
            tracery(fx, fy, 18.6, 3.0, 11.0, nx, ny)
        if north and ny < 0:
            clock(fx, fy, 36.6, 2.1, nx, ny)
        else:
            for u in (-2.4, 0.0, 2.4):
                panel(fx - ny * u, fy + nx * u, 34.2, 1.5, 4.6, nx, ny)
        tracery(fx, fy, 41.6, 3.8, 12.4, nx, ny, glass='shade')
        louvres(fx, fy, 41.6, 3.8, 12.4, nx, ny)
        for u in (-3.4, -1.7, 0.0, 1.7, 3.4):
            panel(fx - ny * u + nx * 0.4, fy + nx * u + ny * 0.4, 56.1, 1.0, 1.8, nx, ny, d=0.2)
        K.pinnacle(fx - nx * 0.3, fy - ny * 0.3, 58.4, 5.5, 0.9, shaft='pier', top='trim', crockets='trim')

# ------------------------------------------------------------------ the west front between the towers
K.portal(TX0, 0.0, 0.0, 3.4, 7.0, -1.0, 0.0, orders=3, shape='pointed', frame='trim', inner='reveal', door='door')
for k in range(8):                                  # the niches over the door with their statues
    u = -2.8 + 0.8 * k
    panel(TX0, u, 10.3, 0.62, 2.9, -1.0, 0.0, d=0.3)
    K.box('trim', TX0 - 0.45, u - 0.17, TX0 - 0.05, u + 0.17, 10.35, 12.2)
    K.blob('trim', TX0 - 0.25, u, 12.45, 0.2)
K.relief('trim', TX0, 0.0, -1.0, 0.0, -0.1, 0.5, quad(-3.4, 13.7, 3.4, 14.1))
tracery(TX0, 0.0, 15.2, 5.0, 15.4, -1.0, 0.0, lights=4, transoms=(0.36, 0.62))
gable('x', TX0, TX0 + 1.7, -5.5, 5.5, EAVE, 42.4)
ring(TX0, 0.0, 37.0, 1.5, 1.2, -1.0, 0.0, 0.4)
K.opening('glass', TX0, 0.0, 35.6, 2.4, 2.8, -1.0, 0.0, 'round', 0.1)

# ------------------------------------------------------------------ the nave, its aisles, piers and flying buttresses
NX0, NX1 = TX1, -8.5
BAY = (NX1 - NX0) / 12
K.box('wall', TX0, -6.5, NX1, 6.5, -0.8, EAVE)
K.prism_x('lead', TX0 + 1.4, NX1, coursed_profile(-7.2, 7.2, 32.9, 0.0, RIDGE, 4, lip=0.1))
parapet(NX0, -6.5, NX1 - 0.4, -6.5, 32.2, 34.0)
K.box('trim', NX0, -6.85, NX1, -6.5, 20.2, 20.6)
for sy in (-1.0, 1.0):
    ya, yb = sorted((sy * 6.5, sy * 14.0))
    K.box('wall', NX0, ya, NX1, yb, -0.8, AISLE - 0.6)
    K.prism_x('lead', NX0, NX1, coursed_lean(sy * 14.4, 15.3, sy * 6.5, 20.1, 3, 0.08, 0.4))
K.plinth('trim', [(NX0, -14.0), (-14.5, -14.0), (-14.5, -6.6), (NX0, -6.6)], h=1.0, out=0.3)
K.box('trim', NX0, -14.3, -14.5, -14.0, 3.55, 3.95)
parapet(NX0, -14.0, -14.5, -14.0, AISLE - 0.9, AISLE + 0.7)
for k in range(12):
    xb = NX0 + BAY * (k + 0.5)
    tracery(xb, -6.5, 21.6, 2.6, 9.4, 0.0, -1.0)
    if k < 11:
        tracery(xb, -14.0, 4.4, 2.3, 7.6, 0.0, -1.0)
for k in range(1, 11):
    x = NX0 + BAY * k
    pier(x, -14.0, 0.0, -1.0)
    flyers(x, -14.0, 0.0, -1.0, 7.5)
    K.pinnacle(x, -6.95, 34.0, 4.8, 0.9, shaft='pier', top='trim', crockets='trim')

# ------------------------------------------------------------------ the north transept: its front, aisles, piers and flyers
XA, XB, XC = -8.5, 4.5, -2.0
K.box('wall', XA, -32.0, XB, -6.5, -0.8, EAVE)
K.prism_y('leadY', -30.6, -6.5, coursed_profile(XA - 0.7, XB + 0.7, 32.9, XC, RIDGE, 4, lip=0.1))
parapet(XA, -6.9, XA, -30.3, 32.2, 34.0)
for edge, inner in ((-14.5, XA), (10.5, XB)):       # the aisles either side, each end a half gable over the porch
    out = math.copysign(0.4, edge - inner)
    K.box('wall', min(edge, inner), -32.0, max(edge, inner), -14.0, -0.8, AISLE - 0.6)
    K.prism_y('leadY', -30.8, -14.0, coursed_lean(edge + out, 15.3, inner, 20.1, 3, 0.08, 0.4))
    K.prism_y('wall', -32.0, -30.8, [(edge, AISLE - 0.65), (inner, AISLE - 0.65), (inner, 20.3)])
    K.prism_y('trim', -32.25, -30.6, [(edge + out, AISLE - 0.75), (inner, 20.4), (inner, 21.0), (edge + out, AISLE - 0.15)])
    tracery((edge + inner) / 2, -32.0, 12.4, 1.9, 2.6, 0.0, -1.0, lights=1)
K.plinth('trim', [(-14.5, -32.0), (-14.5, -14.0), (XA, -14.0), (XA, -32.0)], h=1.0, out=0.3)
parapet(-14.5, -14.0, -14.5, -32.0, AISLE - 0.9, AISLE + 0.7)
for y in (-17.0, -23.0, -29.0):
    tracery(XA, y, 21.8, 2.7, 9.2, -1.0, 0.0)
    tracery(-14.5, y, 4.4, 2.4, 7.4, -1.0, 0.0)
for y in (-20.0, -26.0):
    pier(-14.5, y, -1.0, 0.0)
    flyers(-14.5, y, -1.0, 0.0, 6.0)
    K.pinnacle(XA - 0.45, y, 34.0, 4.8, 0.9, shaft='pier', top='trim', crockets='trim')
# the porch of three portals under their gables
K.box('wall', -15.1, -35.2, 11.1, -32.0, -0.8, 10.6)
K.plinth('trim', [(-15.1, -35.2), (11.1, -35.2), (11.1, -32.0), (-15.1, -32.0)], h=1.0, out=0.3)
parapet(-15.1, -35.2, 11.1, -35.2, 10.3, 12.0)
K.portal(XC, -35.2, 0.0, 4.0, 7.2, 0.0, -1.0, orders=4, shape='pointed', frame='trim', inner='reveal', door='door', gable=5.5, crockets='trim')
K.relief('trim', XC, -35.2, 0.0, -1.0, -0.1, 0.5, quad(-0.25, 0.0, 0.25, 5.4))
for xp in (-10.8, 6.8):
    K.portal(xp, -35.2, 0.0, 2.8, 6.0, 0.0, -1.0, orders=3, shape='pointed', frame='trim', inner='reveal', door='door', gable=4.0, crockets='trim')
for xp in (-15.1, -7.0, 3.0, 11.1):
    K.side_prism('pier', xp, -35.2, 0.0, -1.0, 1.1, [(-0.3, -0.8), (1.0, -0.8), (1.0, 8.5), (0.6, 9.4), (0.6, 10.6), (-0.3, 10.6)])
    K.pinnacle(xp, -35.6, 12.2, 5.0, 0.9, shaft='pier', top='trim', crockets='trim')
# the front above it: the gallery, the rose in its square frame, the gable, the turrets
for k in range(5):
    tracery(XC - 4.0 + 2.0 * k, -32.0, 13.0, 1.1, 5.2, 0.0, -1.0, lights=1)
K.relief('reveal', XC, -32.0, 0.0, -1.0, -0.1, 0.06, quad(-5.3, 20.5, 5.3, 31.5))
for u0, z0, u1, z1 in ((-5.6, 20.1, 5.6, 20.55), (-5.6, 31.45, 5.6, 31.9), (-5.6, 20.1, -5.15, 31.9), (5.15, 20.1, 5.6, 31.9)):
    K.relief('trim', XC, -32.0, 0.0, -1.0, -0.1, 0.42, quad(u0, z0, u1, z1))
K.rose(XC, -32.0, 26.0, 4.4, 0.0, -1.0, TRIM, GLASS, spokes=16, name='waRose')
rot = Matrix.Translation(PL.p(XC, -32.3, 26.0)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
annulus('waRoseMid', TRIM, 4.4 * 0.72 * S, 4.4 * 0.64 * S, 0.0, 0.5 * S, segs=40, matrix=rot)
for k in range(16):
    a = 2 * math.pi * (k + 0.5) / 16
    K.blob('trim', XC + 3.75 * math.cos(a), -32.55, 26.0 + 3.75 * math.sin(a), 0.32)
gable('y', -32.0, -30.3, XA, XB, EAVE, 42.6)
ring(XC, -32.0, 36.6, 1.5, 1.2, 0.0, -1.0, 0.4)
K.opening('glass', XC, -32.0, 35.2, 2.4, 2.8, 0.0, -1.0, 'round', 0.1)
for xt in (XA - 0.5, XB + 0.5):
    turret(xt, -32.6, 1.6, -0.8, 44.6, rings=(1.0, 11.0, 20.0, 33.0, 39.0, 44.6), tiers=((2.0, 7.2), (12.2, 6.6), (21.4, 10.0), (34.0, 4.0), (39.8, 4.0)),
           cap_h=8.6)
for xc in (-15.2, 11.2):                             # the aisle ends' corner buttresses
    K.box('pier', xc - 1.1, -33.4, xc + 1.1, -31.2, -0.8, 21.4)
    K.string_course('trim', [(xc - 1.1, -33.4), (xc + 1.1, -33.4), (xc + 1.1, -31.2), (xc - 1.1, -31.2)], 21.4, out=0.25, h=0.45)
    K.pinnacle(xc, -32.3, 21.6, 7.5, 1.5, shaft='pier', top='trim', crockets='trim')

# ------------------------------------------------------------------ the south transept (behind)
K.box('wall', XA, 6.5, XB, 28.0, -0.8, EAVE)
K.prism_y('leadY', 6.5, 26.6, coursed_profile(XA - 0.7, XB + 0.7, 32.9, XC, RIDGE, 4, lip=0.1))
gable('y', 26.3, 28.0, XA, XB, EAVE, 42.6)

# ------------------------------------------------------------------ the lantern over the crossing
LO = [(-8.9, -6.9), (4.9, -6.9), (4.9, 6.9), (-8.9, 6.9)]
K.box('wall', -8.9, -6.9, 4.9, 6.9, 30.0, 48.4)
K.string_course('trim', LO, 41.8, out=0.3, h=0.45)
K.band('trim', LO, 47.6, 48.6, 0.35)
K.merlons(offset_outline(LO, 0.12), 48.6, closed=True, w=0.85, h=1.0, step=1.8, depth=0.55, role='trim')
K.polygon_roof('lead2', offset_outline(LO, -0.3), (XC, 0.0, 51.0), 48.4)
for u in (-3.2, 3.2):
    tracery(XC + u, -6.9, 42.4, 2.3, 4.4, 0.0, -1.0)
    tracery(-8.9, u, 42.4, 2.3, 4.4, -1.0, 0.0)
for cx, cy in LO:
    turret(cx + math.copysign(0.2, cx - XC), cy + math.copysign(0.2, cy), 1.15, 36.0, 50.2, rings=(41.8, 47.6, 50.2), tiers=((42.6, 4.4),), cap_h=5.6)

# ------------------------------------------------------------------ the choir, its chevet, ambulatory and chapel
K.box('wall', XB, -6.5, 16.0, 6.5, -0.8, EAVE)
K.prism_x('lead', XB, 16.0, coursed_profile(-7.2, 7.2, 32.9, 0.0, RIDGE, 4, lip=0.1))
parapet(XB + 0.4, -6.5, 16.0, -6.5, 32.2, 34.0)
for sy in (-1.0, 1.0):
    ya, yb = sorted((sy * 6.5, sy * 14.0))
    K.box('wall', XB, ya, 16.0, yb, -0.8, AISLE - 0.6)
    K.prism_x('lead', XB, 16.0, coursed_lean(sy * 14.4, 15.3, sy * 6.5, 20.1, 3, 0.08, 0.4))
parapet(10.5, -14.0, 16.0, -14.0, AISLE - 0.9, AISLE + 0.7)
for x in (7.6, 12.9):
    tracery(x, -6.5, 21.6, 2.6, 9.4, 0.0, -1.0)
tracery(13.3, -14.0, 4.4, 2.3, 7.6, 0.0, -1.0)
K.apse(16.0, 0.0, 6.5, EAVE, RIDGE - EAVE, 0.0, wall='wall', roof='lead2', trim='trim', recess='reveal', sides=5, plinth=0)
K.apse(16.0, 0.0, 14.0, AISLE - 0.4, 4.6, 0.0, wall='wall', roof='lead2', trim='trim', recess='reveal', sides=5, plinth=1.0)
for d in (-72.0, -36.0):
    a = math.radians(d)
    tracery(16.0 + 6.5 * math.cos(a), 6.5 * math.sin(a), 21.6, 2.4, 9.4, math.cos(a), math.sin(a))
    tracery(16.0 + 14.0 * math.cos(a), 14.0 * math.sin(a), 4.2, 2.4, 7.4, math.cos(a), math.sin(a))
a = math.radians(-54.0)
K.turned_box('pier', 16.0 + 15.0 * math.cos(a), 15.0 * math.sin(a), 2.4, 1.5, -0.8, 23.0, a)
K.pinnacle(16.0 + 15.2 * math.cos(a), 15.2 * math.sin(a), 23.0, 8.0, 1.3, shaft='pier', top='trim', crockets='trim')
K.flying_buttress(16.0 + 14.6 * math.cos(a), 14.6 * math.sin(a), 21.6, 16.0 + 6.95 * math.cos(a), 6.95 * math.sin(a), 30.6, w=0.75, thick=0.95, drop=3.2,
                  role='pier')
CX, CY = 16.0 + 14.0 * math.cos(math.radians(-72.0)), 14.0 * math.sin(math.radians(-72.0))
K.apse(CX, CY, 3.4, 13.2, 3.6, -72.0, wall='wall', roof='lead2', trim='trim', recess='reveal', sides=3, plinth=1.0)
for d in (-132.0, -72.0, -12.0):
    a = math.radians(d)
    tracery(CX + 3.4 * math.cos(a), CY + 3.4 * math.sin(a), 3.6, 1.5, 6.6, math.cos(a), math.sin(a))

# ------------------------------------------------------------------ Henry VII's Lady Chapel
LX0, LX1, LW, LA = 29.5, 60.0, 6.2, 11.5
TURRETS = (30.5, 38.0, 45.5, 53.0, 60.0)
K.box('wall', LX0, -LW, LX1, LW, -0.8, 25.4)
K.prism_x('lead', LX0 + 1.2, LX1, coursed_profile(-LW - 0.5, LW + 0.5, 25.3, 0.0, 29.2, 3, lip=0.08))
gable('x', LX0, LX0 + 1.4, -LW, LW, 25.4, 30.2)
tracery(LX0, 0.0, 16.4, 5.2, 7.6, -1.0, 0.0, lights=4, transoms=(0.45,))
parapet(LX0, -LW, LX1, -LW, 24.9, 26.5)
for sy in (-1.0, 1.0):
    ya, yb = sorted((sy * LW, sy * LA))
    K.box('wall', LX0, ya, LX1, yb, -0.8, 13.9)
    K.prism_x('lead', LX0, LX1, coursed_lean(sy * (LA + 0.3), 13.8, sy * LW, 16.8, 2, 0.08, 0.35))
parapet(LX0, -LA, LX1, -LA, 13.7, 15.1)
for k, xt in enumerate(TURRETS):
    turret(xt, -12.4, 1.45, -0.8, 20.5, rings=(0.2, 3.8, 8.6, 13.6, 17.4, 20.5), tiers=((0.9, 2.4), (4.4, 3.6), (9.2, 3.8), (14.2, 2.6), (18.0, 1.9)),
           cap='ogee', cap_h=4.6)
    turret(xt, -6.65, 0.92, 13.9, 26.6, rings=(20.0, 23.6, 26.6), cap='ogee', cap_h=3.2)
    K.flying_buttress(xt, -11.2, 17.6, xt, -7.45, 22.6, w=0.55, thick=0.75, drop=1.8, role='pier')
    if k < 4:
        xc = xt + 3.75
        bay = [(xc - 2.2, -LA + 0.05), (xc - 1.5, -13.0), (xc + 1.5, -13.0), (xc + 2.2, -LA + 0.05)]     # a canted bay window
        K.solid('wall', bay, -0.8, 13.4)
        K.band('trim', bay, 13.3, 14.3, 0.25)
        K.band('trim', bay, -0.8, 0.9, 0.25)
        tracery(xc, -13.0, 1.6, 1.9, 10.6, 0.0, -1.0, lights=3, transoms=(0.3, 0.58))
        ln = math.hypot(0.7, 1.55)
        for s_ in (-1.0, 1.0):
            tracery(xc + s_ * 1.85, -12.225, 1.6, 0.6, 10.4, s_ * 1.55 / ln, -0.7 / ln, lights=0)
        tracery(xc, -LW, 17.2, 4.3, 6.8, 0.0, -1.0, lights=4, transoms=(0.45,))
# the east end: the chapels' ring under the turrets, the apse over them
K.apse(LX1, 0.0, LA, 13.9, 2.8, 0.0, wall='wall', roof='lead2', trim='trim', recess='reveal', sides=5, plinth=0.9)
K.apse(LX1, 0.0, LW, 25.4, 3.8, 0.0, wall='wall', roof='lead2', trim='trim', recess='reveal', sides=5, plinth=0)
for d in (-72.0, -36.0, 0.0):
    a = math.radians(d)
    tracery(LX1 + LA * math.cos(a), LA * math.sin(a), 1.8, 3.6, 9.8, math.cos(a), math.sin(a), lights=4, transoms=(0.3, 0.58))
    tracery(LX1 + LW * math.cos(a), LW * math.sin(a), 15.8, 1.4, 7.6, math.cos(a), math.sin(a), lights=1)
for d in (-54.0, -18.0, 18.0, 54.0):
    a = math.radians(d)
    turret(LX1 + (LA / math.cos(math.pi / 10) + 0.6) * math.cos(a), (LA / math.cos(math.pi / 10) + 0.6) * math.sin(a), 1.35, -0.8, 19.6,
           rings=(0.2, 3.8, 8.6, 13.6, 17.0, 19.6), tiers=((0.9, 2.4), (4.4, 3.6), (9.2, 3.8), (14.2, 2.2)), cap='ogee', cap_h=4.3)
    turret(LX1 + (LW / math.cos(math.pi / 10) + 0.3) * math.cos(a), (LW / math.cos(math.pi / 10) + 0.3) * math.sin(a), 0.85, 13.9, 26.6,
           rings=(20.0, 23.6, 26.6), cap='ogee', cap_h=3.0)

K.build(ROLES, 'wa')
blob_cloud('waFinials', GILT, FIN, subdivisions=2)
M_ = Matrix.Translation(Vector((0.0, 0.0, FLOOR * S)))         # the whole abbey set on its floor
for ob in set(bpy.data.objects) - CB:
    ob.matrix_world = M_ @ ob.matrix_world


# ------------------------------------------------------------------ the precinct's trees in groups, shrubs, grass, visitors
def avoid(x, y, r):
    return not land.clear(x, y, r)


for k, (x, y, r, cap) in enumerate(((-52.0, -66.0, 15.0, 14), (22.0, -80.0, 11.0, 8), (58.0, -56.0, 14.0, 12), (-64.0, 50.0, 16.0, 14),
                                    (55.0, 50.0, 14.0, 10), (-84.0, 30.0, 8.0, 5), (-18.0, -82.0, 9.0, 6))):
    tx, ty = PL.xy(x, y)
    wood(land, (tx, ty, r * S), kind='broadleaf', size=0.055, density=1.6, cap=cap, seed=5 + 3 * k, edge=0.1, gaps=0.15, avoid=avoid)
wood(land, None, kind='broadleaf', size=0.024, density=0.6, cap=44, seed=41, edge=0.3, gaps=0.7, colours=('#4f7a34', '#5d8a3c', '#46702f'), avoid=avoid)
grass_drifts(land, None, size=0.03, density=1.6, cap=700, seed=23, avoid=avoid)
SPOTS = [(-86.0, -3.0), (-87.5, 3.5), (-85.0, 8.0), (-50.0, -21.5), (-33.0, -22.0), (-2.0, -38.5), (-4.5, -42.0), (1.0, -44.5),
         (-12.0, -58.0), (10.0, -60.0), (-20.0, -69.5)]
K.people([(x, y, gz(x, y)) for x, y in SPOTS], PL.people_scale(1.5), seed=6200301)

render('westminster-abbey')
