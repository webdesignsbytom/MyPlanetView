# Peleș Castle in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and seen from its
# front terrace, a little from the left: the royal castle in the Carpathian forest above Sinaia, its lower
# storeys of rusticated stone with round-headed windows in voussoirs and stone cross windows under their
# cornices, its upper storeys half-timbered in real relief (posts, rails, St Andrew's crosses, curved Mann
# braces and lozenges standing proud of the cream plaster, each storey jettied out over its joist ends),
# every window a real recess in its casing with mullion, transom and leaded panes; the main tower over the
# front with its portal, its oriel, its corbel table, its jettied timber clock stage with three dials and
# four corner oriels under coursed slate caps, and its tall coursed slate spire with lucarnes and a gilt
# finial; the left pavilion's jettied timber gable and the round tower at its corner under a coursed cone;
# the right wing's hipped roof, its oriel and its corner turret; the back range and its spired tower; the
# cross gables, dormers, chimneys and iron cresting on the steep coursed slate roofs. The Italian terrace in
# front: its rusticated retaining wall, balustrades with urns and statues (scanned figures from _sources/:
# the Madonnina, UBICA.srl, CC BY 4.0, and St John of Nepomuk, CC0, in white marble), the grand stair, the
# fountain and the box parterres. The Carpathian forest close round it, spruce in tiered crowns and beech
# in blob crowns, and the wooded mountains rising behind with rock at their crests; visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P peles-castle.py -- peles-castle-1024.png 1024 peles-castle.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import hq
import scenery

setup(base=False)
rng = random.Random(1883)
S = 0.026                    # tile units to the metre
OX, OY = -3.0, 6.0           # the plan's point at the tile's middle
TURN = math.radians(-14.0)   # the castle turned so its front and left side face the camera
CT, ST = math.cos(TURN), math.sin(TURN)
HP = 2.6                     # the plateau the castle and its terrace stand on, metres above the forest floor
RP = (PLINTH_R - 0.006) / S  # the base's radius in metres


class Lifted(Plan):
    """The plan with its z measured from the plateau's top."""
    def p(self, x, y, z=0.0):
        return Plan.p(self, x, y, z + HP)


PL = Lifted(S, origin=(OX, OY))


def to_plan(x, y):
    """A point on the tile (tile units) as a point of the plan (metres), the castle's turn undone."""
    return (x * CT + y * ST) / S + OX, (-x * ST + y * CT) / S + OY


def nz(x, y, z=0.0):
    return scenery._nz(x, y, z)


def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


# ------------------------------------------------------------------ the site: the terrace, the castle's blocks, the path
TF = -22.0                   # the terrace's front edge
TERR = [(-45.0, 3.0), (-45.0, -13.0), (-36.0, TF), (32.0, TF), (39.0, -15.0), (39.0, 3.0)]
RECTS = [(-40.0, -7.0, -27.0, 14.0), (-27.0, 0.0, 21.0, 12.0), (-8.0, -3.0, 2.0, 7.0), (21.0, -3.0, 35.0, 24.0),
         (-36.0, 12.0, -27.0, 22.0), (-33.0, 21.0, 33.0, 33.0), (-27.0, 12.0, 21.0, 21.0)]
CIRCLES = [(-41.5, -7.5, 4.4), (35.4, -3.4, 2.3)]
STAIR = (-7.6, 1.6)          # the grand stair's sides (x), from the terrace's edge down to the forest floor
NST = 7                      # the grand stair's steps
STAIR_FOOT = TF - 1.0 - 0.72 * NST
PATH = [(-3.0, STAIR_FOOT), (-3.0, -58.0)]


def sd_rect(x, y, r):
    x0, y0, x1, y1 = r
    dx, dy = max(x0 - x, 0.0, x - x1), max(y0 - y, 0.0, y - y1)
    if dx == 0.0 and dy == 0.0:
        return -min(x - x0, x1 - x, y - y0, y1 - y)
    return math.hypot(dx, dy)


def sd_poly(x, y, poly):
    inside, best = False, 1e9
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            inside = not inside
        best = min(best, seg_d(x, y, ax, ay, bx, by))
    return -best if inside else best


def sd_site(x, y):
    """How far a plan point lies outside the terrace and the castle (below 0 inside)."""
    d = sd_poly(x, y, TERR)
    for r in RECTS:
        d = min(d, sd_rect(x, y, r))
    for cx, cy, rr in CIRCLES:
        d = min(d, math.hypot(x - cx, y - cy) - rr)
    return d


def hill(xp, yp):
    """The wooded mountains rising behind the castle, in metres: a ridge round the back of the tile, peaks along it,
    brought down again inside the rim."""
    dx, dy = xp - OX, yp - OY
    r = math.hypot(dx, dy)
    if r < 0.45 * RP:
        return 0.0
    al = math.atan2(dx, dy)                                    # 0 straight behind, + to the right
    side = sst(1.95, 1.45, abs(al)) * (0.62 + 0.38 * sst(0.25, 0.85, abs(al)))
    rise = min(1.0, max(0.0, (r - 0.42 * RP) / (0.38 * RP)))
    ridge = rise * (2.0 - rise) * (1.0 - sst(0.8 * RP, 0.985 * RP, r))
    peaks = 1.0 + 0.3 * nz(al * 3.1, 0.3, 4.0) + 0.14 * nz(xp * 0.11, yp * 0.11, 9.0)
    return 15.0 * side * ridge * peaks


def path_d(xp, yp):
    return seg_d(xp, yp, *PATH[0], *PATH[1]) - 2.2


def ground_m(xp, yp):
    """The ground's height in metres above the forest floor's base."""
    low = 0.12 * (1.0 + nz(xp * 0.08, yp * 0.08, 2.0)) + hill(xp, yp)
    d = sd_site(xp, yp) if math.hypot(xp - OX, yp - OY) < 56.0 else 9.0
    if d < 1.0:
        low = max(low, HP * (1.0 - sst(-0.5, 0.1, d)))
    return low


class Site:
    """The ground's dressing: rock on the mountains' crests, the gravel path from the stair, the forest floor."""
    order = 0

    def __init__(self, land_):
        self.rock = land_.mat(scenery_rock('pcRock', '#77736c', scale=0.09, bump=0.6))
        self.gravel = land_.mat(material('pcPath', '#cdc2a9', 0.92, vary='#bfb398', vary_scale=40.0, bump=0.25, bump_scale=420.0))
        self.floor = land_.mat(material('pcFloor', '#5b6a35', 0.95, vary='#66733c', vary_scale=9.0, bump=0.3, bump_scale=300.0))

    def shape(self, x, y, z):
        return z

    def crag(self, xp, yp):
        return hill(xp, yp) > 13.5 + 2.0 * nz(xp * 0.3, yp * 0.3, 7.0)

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > scenery.RIM_IN - 0.01:
            return None
        xp, yp = to_plan(x, y)
        if self.crag(xp, yp) and (nzv < 0.85 or nz(xp * 0.5, yp * 0.5, 3.0) > -0.15):
            return self.rock
        if path_d(xp, yp) < 0.25 * nz(xp * 0.6, yp * 0.6, 5.0) and math.hypot(x, y) < 1.3 - 0.04 * nz(x * 9.0, y * 9.0, 1.0):
            return self.gravel
        if nz(x * 7.0, y * 7.0, 8.0) > 0.12 and sd_site(xp, yp) > 2.0:
            return self.floor
        return None

    def clear(self, x, y, r):
        xp, yp = to_plan(x, y)
        return not self.crag(xp, yp)

    def dress(self):
        """Boulders on the crags, half sunk."""
        blobs = []
        rr = random.Random(5)
        for _ in range(900):
            x, y = rr.uniform(-1.45, 1.45), rr.uniform(-1.45, 1.45)
            if math.hypot(x, y) > 1.36:
                continue
            xp, yp = to_plan(x, y)
            if not self.crag(xp, yp) or rr.random() > 0.35:
                continue
            z = land.z(x, y)
            for k in range(rr.randint(2, 4)):
                a, o = rr.uniform(0, 2 * math.pi), rr.uniform(0.0, 0.025)
                blobs.append(((x + o * math.cos(a), y + o * math.sin(a), G + z - 0.004), rr.uniform(0.012, 0.026), rr.uniform(0.55, 0.85)))
        blob_cloud('pcBoulders', land.mats[self.rock], blobs, subdivisions=2)


land = Land(base=lambda x, y: ground_m(*to_plan(x, y)) * S, grass=('#55803a', '#5f8a40'))
land.add(Site(land))
land.build()

# ------------------------------------------------------------------ materials
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def mat(name, col, rough, vary=None, vs=1.0, bump=0.0, bs=0.1, metallic=0.0):
    return material(name, col, rough, vary=vary, vary_scale=1.0 / (vs * S), bump=bump, bump_scale=1.0 / (bs * S), metallic=metallic)


ROLES = {
    'rust': cavity(mat('pcRust', '#cdbf9f', 0.88, vary='#bfb091', vs=1.2, bump=0.35, bs=0.06), 0.012, 0.45),
    'stone': cavity(ashlar('pcAshlar', '#d8ccb1', '#bfb296', '#cfc2a6', 1.4, 0.6, S), 0.012, 0.45),
    'trim': cavity(mat('pcTrim', '#e8dfca', 0.72, vary='#dcd2bb', vs=1.0, bump=0.15, bs=0.08), 0.012, 0.5),
    'reveal': mat('pcReveal', '#958a76', 0.85, vary='#887e6b', vs=1.0),
    'plaster': cavity(mat('pcPlaster', '#f1e8d4', 0.9, vary='#e9dfc8', vs=1.5, bump=0.12, bs=0.05), 0.012, 0.55),
    'timber': mat('pcTimber', '#55392a', 0.72, vary='#47301f', vs=0.6, bump=0.25, bs=0.04),
    'frame': mat('pcFrame', '#62432f', 0.6, vary='#583b29', vs=0.6),
    'glass': mat('pcGlass', '#4c6074', 0.16, vary='#41536a', vs=2.0),
    'lead': mat('pcLead', '#2f2d2b', 0.5, metallic=0.3),
    'slate': cavity(mat('pcSlate', '#535e5e', 0.55, vary='#475151', vs=3.0, bump=0.2, bs=0.12, metallic=0.08), 0.006, 0.7),
    'ridge': mat('pcRidgeLead', '#747c7f', 0.45, metallic=0.4),
    'iron': mat('pcIron', '#2c2e30', 0.5, metallic=0.5),
    'gilt': mat('pcGilt', '#d0a752', 0.35, metallic=0.75),
    'door': mat('pcDoor', '#4d3526', 0.7, vary='#3f2b1e', vs=0.3),
    'shade': mat('pcShade', '#3d3832', 0.95),
    'marble': mat('pcMarble', '#efebe3', 0.42, vary='#e3ded4', vs=0.6),
    'paving': cavity(ashlar('pcFlags', '#d6cdb9', '#aea492', '#ccc3ae', 1.2, 0.9, S), 0.01, 0.6),
    'gravel': mat('pcGravel', '#d2c7af', 0.95, vary='#c4b9a0', vs=0.3, bump=0.3, bs=0.03),
    'hedge': mat('pcHedge', '#3f6c2f', 0.85, vary='#4a783a', vs=0.5, bump=0.5, bs=0.08),
    'flowerY': mat('pcFlowerY', '#ecc64c', 0.7),
    'flowerW': mat('pcFlowerW', '#f4f2ec', 0.7),
    'flowerL': mat('pcFlowerL', '#9c82c4', 0.7),
    'water': M['water'],
    'dial': mat('pcDial', '#22324f', 0.4),
}


def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def strut(u0, z0, u1, z1, t):
    """A straight timber from (u0, z0) to (u1, z1), t thick, as a wall's (u, z) outline."""
    L = math.hypot(u1 - u0, z1 - z0)
    pu, pz = -(z1 - z0) / L * t / 2, (u1 - u0) / L * t / 2
    return [(u0 + pu, z0 + pz), (u1 + pu, z1 + pz), (u1 - pu, z1 - pz), (u0 - pu, z0 - pz)]


def curve(p0, c, p1, t, n=7):
    """A curved brace along the quadratic from p0 through the pull of c to p1, t thick."""
    pts = [((1 - s) ** 2 * p0[0] + 2 * (1 - s) * s * c[0] + s * s * p1[0], (1 - s) ** 2 * p0[1] + 2 * (1 - s) * s * c[1] + s * s * p1[1])
           for s in [i / n for i in range(n + 1)]]
    a, b = [], []
    for i, (u, z) in enumerate(pts):
        (ua, za), (ub, zb) = pts[max(0, i - 1)], pts[min(n, i + 1)]
        L = math.hypot(ub - ua, zb - za)
        pu, pz = -(zb - za) / L * t / 2, (ub - ua) / L * t / 2
        a.append((u + pu, z + pz))
        b.append((u - pu, z - pz))
    return a + b[::-1]


class Wall:
    """A wall from A to B, its face outward to the right of that line: s runs along it from A, d out from it."""

    def __init__(self, ax, ay, bx, by):
        self.ax, self.ay = ax, ay
        self.L = math.hypot(bx - ax, by - ay)
        self.ux, self.uy = (bx - ax) / self.L, (by - ay) / self.L
        self.nx, self.ny = self.uy, -self.ux

    def at(self, s, d=0.0):
        return self.ax + self.ux * s + self.nx * d, self.ay + self.uy * s + self.ny * d

    def rel(self, role, d0, d1, prof, d=0.0):
        x, y = self.at(0.0, d)
        K.relief(role, x, y, self.nx, self.ny, d0, d1, prof)

    def opening(self, role, s, z, w, h, shape, depth, d=0.0):
        x, y = self.at(s, d)
        K.opening(role, x, y, z, w, h, self.nx, self.ny, shape, depth)


def rect_ol(x0, y0, x1, y1, o=0.0):
    return [(x0 - o, y0 - o), (x1 + o, y0 - o), (x1 + o, y1 + o), (x0 - o, y1 + o)]


def rect_walls(x0, y0, x1, y1):
    ol = rect_ol(x0, y0, x1, y1)
    return {'front': Wall(*ol[0], *ol[1]), 'right': Wall(*ol[1], *ol[2]), 'back': Wall(*ol[2], *ol[3]), 'left': Wall(*ol[3], *ol[0])}


def leading(W, c, z, w, h, d, shape='rect', skip=()):
    """The lead cames dividing a window's lights into small panes, standing just proud of the glass."""
    top = z + h - (w / 2 if shape == 'round' else 0.0)
    for u in (c - w / 4, c + w / 4):
        W.rel('lead', -0.1, 0.075, quad(u - 0.035, z, u + 0.035, top), d)
    k = 1
    while z + 0.48 * k < top - 0.15:
        zz = z + 0.48 * k
        if all(abs(zz - q) > 0.2 for q in skip):
            W.rel('lead', -0.1, 0.07, quad(c - w / 2, zz - 0.03, c + w / 2, zz + 0.03), d)
        k += 1


# ------------------------------------------------------------------ windows and doors, each a real recess
def arched_window(W, c, z, w, h, d=0.0):
    """A round-headed window in the rusticated storey: the glass set back in its reveal, the frame of the arch in
    voussoirs round a keystone, the jambs in long and short blocks, its sill; mullion, transom and leading."""
    W.opening('glass', c, z, w, h, 'round', 0.06, d)
    W.rel('reveal', -0.1, 0.26, [(c + u, z + v) for u, v in Kit.arch_band(w + 0.5, h + 0.25, w, h, 'round')], d)
    zc, r0 = z + h - w / 2, (w + 0.5) / 2
    n = 9
    for k in range(n):
        a0, a1 = math.pi * k / n + 0.03, math.pi * (k + 1) / n - 0.03
        r1 = r0 + (0.95 if k == n // 2 else 0.7)
        out = 0.46 if k == n // 2 else 0.36
        W.rel('trim', -0.1, out, [(c + r0 * math.cos(a0), zc + r0 * math.sin(a0)), (c + r1 * math.cos(a0), zc + r1 * math.sin(a0)),
                                  (c + r1 * math.cos(a1), zc + r1 * math.sin(a1)), (c + r0 * math.cos(a1), zc + r0 * math.sin(a1))], d)
    j, zz = 0, z - 0.05
    while zz < zc - 0.3:
        top = min(zz + 0.55, zc - 0.03)
        wj = 0.62 if j % 2 == 0 else 0.4
        for sg in (-1, 1):
            e = c + sg * r0
            W.rel('trim', -0.1, 0.33, quad(min(e, e + sg * wj), zz, max(e, e + sg * wj), top), d)
        zz += 0.6
        j += 1
    W.rel('trim', -0.1, 0.46, quad(c - w / 2 - 0.75, z - 0.32, c + w / 2 + 0.75, z - 0.02), d)
    W.rel('frame', -0.1, 0.13, quad(c - 0.07, z, c + 0.07, zc), d)
    W.rel('frame', -0.1, 0.125, quad(c - w / 2, zc - 0.07, c + w / 2, zc + 0.07), d)
    leading(W, c, z, w, h, d, 'round', skip=(zc,))


def cross_window(W, c, z, w, h, d=0.0, hood='cornice'):
    """A stone cross window: the glass set back in its reveal, an eared architrave round it, the stone mullion and
    transom, the sill on its brackets and a cornice or a pediment over it; leading in the lights."""
    W.opening('glass', c, z, w, h, 'rect', 0.06, d)
    W.rel('reveal', -0.1, 0.24, [(c + u, z + v) for u, v in Kit.arch_band(w + 0.4, h + 0.2, w, h, 'rect')], d)
    W.rel('trim', -0.1, 0.38, [(c + u, z + v) for u, v in Kit.arch_band(w + 1.0, h + 0.5, w + 0.4, h + 0.2, 'rect')], d)
    for sg in (-1, 1):
        e = c + sg * (w / 2 + 0.5)
        W.rel('trim', -0.1, 0.39, quad(min(e, e + sg * 0.18), z + h + 0.05, max(e, e + sg * 0.18), z + h + 0.5), d)
    tz = z + h * 0.64
    W.rel('trim', -0.1, 0.22, quad(c - 0.1, z, c + 0.1, z + h), d)
    W.rel('trim', -0.1, 0.21, quad(c - w / 2, tz - 0.1, c + w / 2, tz + 0.1), d)
    W.rel('trim', -0.1, 0.5, quad(c - w / 2 - 0.7, z - 0.3, c + w / 2 + 0.7, z), d)
    for sg in (-1, 1):
        W.rel('trim', -0.1, 0.42, quad(c + sg * (w / 2 + 0.35) - 0.17, z - 0.75, c + sg * (w / 2 + 0.35) + 0.17, z - 0.3), d)
    hw = w / 2 + 0.85
    if hood == 'cornice':
        W.rel('trim', -0.1, 0.5, quad(c - hw + 0.15, z + h + 0.5, c + hw - 0.15, z + h + 0.72), d)
        W.rel('trim', -0.1, 0.64, quad(c - hw, z + h + 0.72, c + hw, z + h + 0.95), d)
    else:
        W.rel('trim', -0.1, 0.5, quad(c - hw + 0.15, z + h + 0.5, c + hw - 0.15, z + h + 0.7), d)
        W.rel('trim', -0.1, 0.62, [(c - hw, z + h + 0.7), (c + hw, z + h + 0.7), (c + hw, z + h + 0.9), (c, z + h + 1.75), (c - hw, z + h + 0.9)], d)
        W.rel('trim', -0.1, 0.52, [(c - hw + 0.5, z + h + 0.9), (c + hw - 0.5, z + h + 0.9), (c, z + h + 1.5)], d)
    leading(W, c, z, w, h, d, skip=(tz,))


def timber_window(W, c, z, w, h, d):
    """A window in a timber storey: its casing standing out from the frame, the glass set back inside, mullion,
    transom and leading, the sill board."""
    W.opening('glass', c, z, w, h, 'rect', 0.06, d)
    W.rel('frame', -0.1, 0.3, [(c + u, z + v) for u, v in Kit.arch_band(w + 0.36, h + 0.18, w, h, 'rect')], d)
    W.rel('frame', -0.1, 0.38, quad(c - w / 2 - 0.3, z - 0.22, c + w / 2 + 0.3, z + 0.01), d)
    W.rel('frame', -0.1, 0.33, quad(c - w / 2 - 0.25, z + h + 0.18, c + w / 2 + 0.25, z + h + 0.34), d)
    tz = z + h * 0.65
    W.rel('frame', -0.1, 0.2, quad(c - 0.07, z, c + 0.07, z + h), d)
    W.rel('frame', -0.1, 0.19, quad(c - w / 2, tz - 0.06, c + w / 2, tz + 0.06), d)
    leading(W, c, z, w, h, d, skip=(tz,))


def basement_window(W, c, z, w, h, d=0.0):
    W.opening('glass', c, z, w, h, 'rect', 0.06, d)
    W.rel('reveal', -0.1, 0.26, [(c + u, z + v) for u, v in Kit.arch_band(w + 0.4, h + 0.2, w, h, 'rect')], d)
    W.rel('trim', -0.1, 0.36, [(c + u, z + v) for u, v in Kit.arch_band(w + 0.9, h + 0.45, w + 0.4, h + 0.2, 'rect')], d)
    W.rel('trim', -0.1, 0.42, quad(c - w / 2 - 0.55, z - 0.25, c + w / 2 + 0.55, z), d)
    for u in (c - w / 6, c + w / 6):
        W.rel('iron', -0.1, 0.1, quad(u - 0.04, z, u + 0.04, z + h), d)


# ------------------------------------------------------------------ stone storeys
def rusticate(W, z0, z1, holes=(), s0=0.0, s1=None, course=0.8, block=1.9, gap=0.12, out=0.16, d=0.0):
    """Rusticated masonry on a wall: blocks in courses, each standing out of the wall with deep channels between,
    the joints broken course to course, kept clear of the openings (holes: (s0, s1, z0, z1))."""
    s1 = W.L if s1 is None else s1
    n = max(1, round((z1 - z0) / course))
    ch = (z1 - z0) / n
    for c in range(n):
        za, zb = z0 + c * ch, z0 + (c + 1) * ch - gap
        free = [(s0, s1)]
        for ha, hb, hz0, hz1 in holes:
            if hz1 > za and hz0 < zb:
                nf = []
                for fa, fb in free:
                    if hb <= fa or ha >= fb:
                        nf.append((fa, fb))
                        continue
                    if ha > fa:
                        nf.append((fa, ha))
                    if hb < fb:
                        nf.append((hb, fb))
                free = nf
        base = s0 - (c % 2) * block / 2
        for fa, fb in free:
            k = math.floor((fa - base) / block)
            while base + k * block < fb:
                a, b = max(base + k * block, fa), min(base + (k + 1) * block - gap, fb)
                if b - a > 0.3:
                    W.rel('rust', -0.1, out, quad(a, za, b, zb), d)
                k += 1


def quoins(W, z0, z1, ends=(True, True), d=0.0):
    """Long and short quoin blocks up a wall's corners, standing proud of the ashlar."""
    n = max(1, round((z1 - z0) / 0.62))
    h = (z1 - z0) / n
    for i in range(n):
        za, zb = z0 + i * h + 0.05, z0 + (i + 1) * h - 0.05
        if ends[0]:
            W.rel('trim', -0.1, 0.18, quad(-0.16, za, 1.1 if i % 2 == 0 else 0.62, zb), d)
        if ends[1]:
            W.rel('trim', -0.1, 0.18, quad(W.L - (0.62 if i % 2 == 0 else 1.1), za, W.L + 0.16, zb), d)


def stone_face(W, s0, s1, kinds, rust_top=4.6, top=9.0, ground=True, first=True, basement=True, ext=(0.14, 0.14), corners=(True, True),
               hoods=None):
    """The stone storeys of a wall from s0 to s1, in bays (kinds): the rusticated ground storey with its
    round-headed windows, the first floor in ashlar with stone cross windows, quoins at its corners."""
    n = len(kinds)
    B = (s1 - s0) / n
    holes = []
    for i, k in enumerate(kinds):
        c = s0 + B * (i + 0.5)
        if k != 'w':
            continue
        if ground:
            arched_window(W, c, 1.1, 1.3, 2.5)
            holes.append((c - 1.65, c + 1.65, 0.6, 4.7))
        if first:
            hood = 'pediment' if hoods == 'mixed' and i % 2 else 'cornice'
            cross_window(W, c, 5.75, 1.45, 2.2, hood=hood)
        if basement:
            basement_window(W, c, -2.05, 1.1, 0.85)
            holes.append((c - 1.15, c + 1.15, -2.5, -0.75))
    rusticate(W, -2.95, rust_top, holes, s0 - ext[0], s1 + ext[1])
    quoins(W, rust_top + 0.35, top - 0.5, corners)


# ------------------------------------------------------------------ timber storeys
def timber_storey(W, s0, s1, z0, h, kinds, d, ends=(False, False)):
    """One half-timbered storey on a wall from s0 to s1, its face d out: posts at the bays' sides, and in each bay a
    window over a St Andrew's cross ('w'), a Mann figure of curved braces ('m'), a lozenge ('r') or a full cross
    ('x'), all standing proud of the plaster."""
    n = len(kinds)
    B = (s1 - s0) / n
    zb, zt = z0 + 0.3, z0 + h - 0.3
    for i in range(0 if ends[0] else 1, n + (1 if ends[1] else 0)):
        u = s0 + i * B
        W.rel('timber', -0.1, 0.2, quad(u - 0.16, zb, u + 0.16, zt), d)
    for i, k in enumerate(kinds):
        a, b = s0 + i * B + 0.16, s0 + (i + 1) * B - 0.16
        c = (a + b) / 2
        if k == 'w':
            ww = min(1.4, b - a - 0.75)
            wz = z0 + 1.05
            wh = min(2.0, zt - wz - 0.5)
            W.rel('timber', -0.1, 0.18, quad(a, wz - 0.5, b, wz - 0.26), d)
            W.rel('timber', -0.1, 0.16, strut(a + 0.08, zb + 0.04, b - 0.08, wz - 0.52, 0.2), d)
            W.rel('timber', -0.1, 0.15, strut(a + 0.08, wz - 0.52, b - 0.08, zb + 0.04, 0.2), d)
            if zt - (wz + wh + 0.36) > 0.25:
                W.rel('timber', -0.1, 0.18, quad(a, wz + wh + 0.36, b, wz + wh + 0.58), d)
            timber_window(W, c, wz, ww, wh, d)
        elif k == 'm':
            zm = z0 + h * 0.6
            W.rel('timber', -0.1, 0.19, quad(c - 0.15, zb, c + 0.15, zt), d)
            for sg in (-1, 1):
                e = a if sg < 0 else b
                W.rel('timber', -0.1, 0.16, curve((e - sg * 0.06, zb + 0.02), (c + sg * 0.15 + (e - c) * 0.15, z0 + h * 0.3), (c + sg * 0.1, zm), 0.22), d)
                W.rel('timber', -0.1, 0.15, strut(c + sg * 0.1, zm + 0.35, e - sg * 0.25, zt - 0.02, 0.18), d)
        elif k == 'r':
            zm = z0 + h * 0.5
            W.rel('timber', -0.1, 0.17, quad(a, zm - 0.11, b, zm + 0.11), d)
            pts = [(c, zb + 0.15), (b - 0.12, zm), (c, zt - 0.15), (a + 0.12, zm)]
            for j in range(4):
                (u0, v0), (u1, v1) = pts[j], pts[(j + 1) % 4]
                W.rel('timber', -0.1, 0.16 if j % 2 == 0 else 0.15, strut(u0, v0, u1, v1, 0.2), d)
            K.blob('trim', *W.at(c, d + 0.1), zm, 0.22, 0.8)
        elif k == 'x':
            W.rel('timber', -0.1, 0.16, strut(a + 0.08, zb + 0.04, b - 0.08, zt - 0.04, 0.22), d)
            W.rel('timber', -0.1, 0.15, strut(a + 0.08, zt - 0.04, b - 0.08, zb + 0.04, 0.22), d)


def joists(W, s0, s1, z, d0, jet):
    """The joist ends under a jetty, on a wall's face d0 out, carrying the storey above jet further out."""
    n = max(1, int((s1 - s0) / 0.85))
    for i in range(n + 1):
        u = s0 + (s1 - s0) * i / n
        W.rel('timber', -0.1, jet + 0.14, quad(u - 0.12, z - 0.66, u + 0.12, z - 0.36), d0)


def timber_block(ol, levels, top_plate=True):
    """The plaster storeys of a block over the outline ol (a rectangle's corners), each level (z0, h, jetty out):
    its plaster, the jetty beam under it, the sill plate and the top plate, and corner posts."""
    for k, (z0, h, o) in enumerate(levels):
        olk = offset_outline(ol, o)
        K.solid('plaster', olk, z0 + 0.005, z0 + h)
        if k > 0:
            prev = offset_outline(ol, levels[k - 1][2])
            K.band('timber', prev, z0 - 0.36, z0 - 0.01, o - levels[k - 1][2] + 0.05)
        K.band('timber', olk, z0, z0 + 0.3, 0.24)
        if k == len(levels) - 1 and top_plate:
            K.band('timber', olk, z0 + h - 0.3, z0 + h, 0.24)
        for (x, y) in olk:
            K.box('timber', x - 0.27, y - 0.27, x + 0.27, y + 0.27, z0 + 0.3, z0 + h - 0.3)


# ------------------------------------------------------------------ gables and roofs
def slate_slopes(a0, a1, z0, z1, n, o=0.1, e=0.17):
    """A gable roof's two slopes as (across, z) points from eaves to eaves, in n slate courses each: every course's
    foot hangs out and down over the course below, so each casts its own shadow line."""
    mid = (a0 + a1) / 2

    def slope(a):
        out = -1.0 if a < mid else 1.0
        pts = []
        for c in range(n):
            t0, t1 = c / n, (c + 1) / n
            pts.append((a + (mid - a) * t0 + out * o, z0 + (z1 - z0) * t0 - e))
            pts.append((a + (mid - a) * t1, z0 + (z1 - z0) * t1))
        return pts
    return slope(a0) + list(reversed(slope(a1)))[1:]


def shell(a0, a1, z0, z1, n, lip=0.14, t=0.5):
    """A gable roof's end outline as (across, z) points: its slopes in slate courses, its underside t below."""
    mid = (a0 + a1) / 2
    o = 0.1 if lip >= 0.12 else 0.07
    return slate_slopes(a0, a1, z0, z1, n, o, lip + 0.03) + [(a1 + o, z0 - t), (mid, z1 - t * 1.5), (a0 - o, z0 - t)]


def courses_for(run, rise):
    return max(6, round(math.hypot(run, rise) / 0.52))


def roof(axis, c0, c1, a0, a1, z, rise, over=0.75, lip=0.14, t=0.5):
    """A steep gable roof in slate courses: along x (axis 'x', from c0 to c1) or y, over walls a0..a1 across with
    their tops at z, the ridge `rise` above; its eaves `over` out. Returns the underside's height across."""
    slope = rise / ((a1 - a0) / 2)
    ze = z - over * slope
    b0, b1 = a0 - over, a1 + over
    prof = shell(b0, b1, ze, z + rise, courses_for((a1 - a0) / 2 + over, rise + over * slope), lip, t)
    (K.prism_x if axis == 'x' else K.prism_y)('slate', c0, c1, prof)
    mid = (a0 + a1) / 2

    def under(a):
        return ze - t + (z + rise - 1.5 * t - (ze - t)) * (1.0 - abs(a - mid) / (mid - b0))
    return under


def cresting(ax, ay, bx, by, z):
    """The ridge: a lead roll along it, and the iron cresting on it, fleurons on posts under a rail."""
    W = Wall(ax, ay, bx, by)
    W.rel('ridge', -0.26, 0.26, quad(0.0, z - 0.25, W.L, z + 0.24))
    W.rel('iron', -0.05, 0.05, quad(0.0, z + 1.0, W.L, z + 1.1))
    n = max(2, int(W.L / 0.7))
    for i in range(n + 1):
        s = W.L * i / n
        W.rel('iron', -0.05, 0.05, quad(s - 0.05, z + 0.2, s + 0.05, z + 1.05))
        if i % 2 == 0:
            K.blob('iron', *W.at(s), z + 1.25, 0.16, 1.7)


def bargeboards(W, s0, s1, under, d0, d1, a_of_s):
    """Carved bargeboards along a gable's rakes, just under the roof's overhanging verge."""
    pts_top, pts_bot = [], []
    for i in range(13):
        s = s0 + (s1 - s0) * i / 12
        zt = under(a_of_s(s)) - 0.03
        pts_top.append((s, zt))
        pts_bot.append((s, zt - 0.5))
    W.rel('timber', d0, d1, pts_top + pts_bot[::-1])


def timber_gable(W, s0, s1, zb, apex, d, under=None, a_of_s=None, over=0.75):
    """A half-timbered gable on W from s0 to s1, its foot at zb, rising to `apex`, its face d out: the plaster
    triangle, the sill plate and the collar rail, the rake timbers, king post and posts, two windows over crosses
    below and a pair in the peak, braces, and the bargeboards under the roof's verge."""
    m, hw, rise = (s0 + s1) / 2, (s1 - s0) / 2, apex - zb

    def half(z):
        return hw * (1.0 - (z - zb) / rise)

    def rake(u):
        return zb + rise * (1.0 - abs(u - m) / hw)
    W.rel('plaster', -6.0, 0.0, [(s0, zb), (s1, zb), (m, apex)], d)
    zr = zb + rise * 0.45
    for za, zc, dd in ((zb, zb + 0.3, 0.24), (zr - 0.13, zr + 0.13, 0.21)):
        W.rel('timber', -0.1, dd, [(m - half(za), za), (m + half(za), za), (m + half(zc), zc), (m - half(zc), zc)], d)
    W.rel('timber', -0.1, 0.23, strut(s0 + 0.22, zb + 0.12, m, apex - 0.18, 0.34), d)
    W.rel('timber', -0.1, 0.225, strut(s1 - 0.22, zb + 0.12, m, apex - 0.18, 0.34), d)
    W.rel('timber', -0.1, 0.2, quad(m - 0.16, zb + 0.3, m + 0.16, apex - 0.45), d)
    q = hw * 0.45
    ww = min(1.3, q - 0.8)
    if ww > 0.6:
        for sg in (-1, 1):
            c = m + sg * q
            for e in (c - ww / 2 - 0.35, c + ww / 2 + 0.35):
                if abs(e - m) < half(zr - 0.13) - 0.3:
                    W.rel('timber', -0.1, 0.19, quad(e - 0.15, zb + 0.3, e + 0.15, min(zr - 0.13, rake(e) - 0.25)), d)
            wz = zb + 1.0
            wh = min(1.9, zr - 0.13 - wz - 0.35)
            if wh > 0.8 and abs(c) + ww / 2 + 0.5 < m + half(wz + wh):
                W.rel('timber', -0.1, 0.18, quad(c - ww / 2 - 0.35, wz - 0.48, c + ww / 2 + 0.35, wz - 0.26), d)
                W.rel('timber', -0.1, 0.16, strut(c - ww / 2 - 0.2, zb + 0.32, c + ww / 2 + 0.2, wz - 0.5, 0.18), d)
                W.rel('timber', -0.1, 0.15, strut(c - ww / 2 - 0.2, wz - 0.5, c + ww / 2 + 0.2, zb + 0.32, 0.18), d)
                timber_window(W, c, wz, ww, wh, d)
            e = c + sg * (ww / 2 + 0.35)
            far = m + sg * (half(zb + 0.3) - 0.3)
            if abs(far - e) > 0.8:
                W.rel('timber', -0.1, 0.16, strut(e, zb + 0.32, far - sg * 0.6 * abs(far - e), min(zr - 0.15, rake(far - sg * 0.6 * abs(far - e)) - 0.3), 0.2), d)
        for sg in (-1, 1):
            W.rel('timber', -0.1, 0.16, strut(m + sg * 0.16, zr + 0.13, m + sg * min(half(zr + 0.13) - 0.4, 2.2), zr + 0.13 + min(rise * 0.3, 2.0), 0.2), d)
    wz2 = zr + 0.45
    wh2 = min(1.4, (apex - wz2) * 0.45)
    if wh2 > 0.7 and half(wz2 + wh2) > 1.6:
        for sg in (-1, 1):
            timber_window(W, m + sg * 0.7, wz2, 0.7, wh2, d)
    if under is not None:
        bargeboards(W, s0 - over + 0.15, s1 + over - 0.15, under, d + 0.1, d + over - 0.08, a_of_s)
        K.blob('timber', *W.at(m, d + over - 0.2), apex - 0.6, 0.28, 2.2)


def flat(ob):
    """Flat-shades a coursed roof, so its course faces and the undersides of their feet keep their own light."""
    ob.data.polygons.foreach_set('use_smooth', [False] * len(ob.data.polygons))
    return ob


def coursed_pyramid(name, outline, apex, z0, n, lip=0.13, mat=None):
    """A roof from an outline at z0 up to an apex point, in courses (a hip, a pyramid, a half cone on a wall)."""
    ax, ay, az = apex

    def ring(t, dz=0.0):
        return [PL.p(x + (ax - x) * t, y + (ay - y) * t, z0 + (az - z0) * t + dz) for x, y in outline]
    rings = []
    for c in range(n):
        rings.append(ring(c / n - 0.03, -lip - 0.04))
        rings.append(ring(min(0.985, (c + 1) / n)))
    flat(loft(name, mat or ROLES['slate'], rings, smooth=False))


def coursed_hip(name, x0, y0, x1, y1, z, rise, over=0.75, lip=0.14, stop=None):
    """A hipped roof (a pyramid when square) in slate courses, each course's foot standing proud; with `stop` the
    hips stop at that half width and the top is left flat (a spire's skirt)."""
    half = min(x1 - x0, y1 - y0) / 2
    k = rise / half
    xa, ya, xb, yb = x0 - over, y0 - over, x1 + over, y1 + over
    D = half + over - 0.03 if stop is None else half + over - stop
    ze = z - over * k
    n = max(5, round(D * math.hypot(1, k) / 0.52))
    cx, cy = (xa + xb) / 2, (ya + yb) / 2

    def ring(i, zz):
        hx, hy = max((xb - xa) / 2 - i, 0.03), max((yb - ya) / 2 - i, 0.03)
        return [PL.p(cx - hx, cy - hy, zz), PL.p(cx + hx, cy - hy, zz), PL.p(cx + hx, cy + hy, zz), PL.p(cx - hx, cy + hy, zz)]
    rings = []
    for c in range(n):
        i0, i1 = D * c / n, D * (c + 1) / n
        rings += [ring(i0 - 0.1, ze + i0 * k - lip - 0.03), ring(i1, ze + i1 * k)]
    flat(loft(name, ROLES['slate'], rings, smooth=False))
    return ze + D * k


def coursed_spire(name, x, y, z0, r, h, sides, course=0.55, lip=0.13, curve_=1.08):
    """A spire or a turret's cap in slate courses: octagonal (sides 8, a face square to each wall) or round."""
    n = max(6, round(math.hypot(r, h) / course))
    prof = []
    for c in range(n):
        t0, t1 = c / n, (c + 1) / n
        r0 = r * (1 - t0) ** curve_
        r1 = r * (1 - t1) ** curve_ if c < n - 1 else 0.0
        prof += [((r0 + 0.1) * S, (h * t0 - lip - 0.03) * S), (r1 * S, h * t1 * S)]
    turn = math.pi / sides if sides <= 12 else 0.0
    flat(lathe(name, ROLES['slate'], prof, (0.0, 0.0, 0.0), segs=sides, matrix=Matrix.Translation(PL.p(x, y, z0)) @ Matrix.Rotation(turn, 4, 'Z')))


def spire_r(r, h, z0, z, curve_=1.08):
    return r * max(0.0, 1.0 - (z - z0) / h) ** curve_


def finial(x, y, z, h=3.0, balls=1):
    """An iron spike with gilt knops on a cap's tip."""
    K.box('iron', x - 0.07, y - 0.07, x + 0.07, y + 0.07, z - 0.4, z + h)
    for k in range(balls):
        K.blob('gilt', x, y, z + 0.3 + k * h * 0.35, 0.36 - 0.08 * k, 1.15)
    K.blob('gilt', x, y, z + h + 0.12, 0.16, 1.0)


def lucarne(x, y, ang, D, zb, w, h, roof_t=0.25):
    """A lucarne on a spire or cap: its little front wall with the gable over it, D out from the spire's axis at
    the angle ang, its window set back in a timber casing, its coursed roof running back into the spire, a finial."""
    nx, ny = math.cos(ang), math.sin(ang)
    px, py = x + nx * D, y + ny * D
    W = Wall(px + ny * w / 2, py - nx * w / 2, px - ny * w / 2, py + nx * w / 2)
    gr = w * 0.85
    W.rel('plaster', -3.5, 0.0, [(0.0, zb), (w, zb), (w, zb + h), (w / 2, zb + h + gr), (0.0, zb + h)])
    for e in (0.0, w):
        W.rel('timber', -0.1, 0.16, quad(e - 0.14 if e else 0.0, zb, e if e else 0.14, zb + h), 0.0)
    W.rel('timber', -0.1, 0.17, quad(0.0, zb, w, zb + 0.22))
    W.rel('timber', -0.1, 0.17, quad(0.0, zb + h - 0.22, w, zb + h))
    ww, wh = w * 0.5, h * 0.62
    timber_window(W, w / 2, zb + 0.42, ww, wh, 0.0)
    K.relief('slate', px, py, nx, ny, -3.6, 0.42, [(u, z) for u, z in shell(-w / 2 - 0.35, w / 2 + 0.35, zb + h - 0.1, zb + h + gr + 0.12, max(4, round(w / 0.4)), 0.1, roof_t)])
    finial(px + nx * 0.3, py + ny * 0.3, zb + h + gr + 0.2, 1.4)


def chimney(x, y, z0, z1, w=1.3, dd=0.9):
    """A tall stone chimney: its shaft, a band, a corbelled cap and two pots."""
    K.box('stone', x - w / 2, y - dd / 2, x + w / 2, y + dd / 2, z0, z1)
    K.box('trim', x - w / 2 - 0.12, y - dd / 2 - 0.12, x + w / 2 + 0.12, y + dd / 2 + 0.12, z1 - 2.3, z1 - 1.95)
    K.box('trim', x - w / 2 - 0.1, y - dd / 2 - 0.1, x + w / 2 + 0.1, y + dd / 2 + 0.1, z1 - 0.01, z1 + 0.22)
    K.box('trim', x - w / 2 - 0.22, y - dd / 2 - 0.22, x + w / 2 + 0.22, y + dd / 2 + 0.22, z1 + 0.22, z1 + 0.5)
    for sg in (-1, 1):
        K.box('rust', x + sg * w * 0.24 - 0.17, y - 0.17, x + sg * w * 0.24 + 0.17, y + 0.17, z1 + 0.49, z1 + 1.15)


def dormer(x, y, nx, ny, zb, w=1.7, h=2.2, back=4.0):
    """A dormer on a roof slope facing (nx, ny): its timbered front with the window set back, its gable, its little
    coursed roof running back into the slope, an iron finial."""
    W = Wall(x + ny * w / 2, y - nx * w / 2, x - ny * w / 2, y + nx * w / 2)
    gr = w * 0.9
    W.rel('plaster', -back, 0.0, [(0.0, zb - 1.0), (w, zb - 1.0), (w, zb + h), (w / 2, zb + h + gr), (0.0, zb + h)])
    W.rel('timber', -0.1, 0.17, quad(0.0, zb - 0.2, w, zb + 0.05))
    W.rel('timber', -0.1, 0.17, quad(0.0, zb + h - 0.24, w, zb + h))
    for e in (0.0, w):
        W.rel('timber', -0.1, 0.2, quad(e - 0.17 if e else 0.0, zb, e if e else 0.17, zb + h - 0.24))
    W.rel('timber', -0.1, 0.16, strut(0.2, zb + h, w / 2, zb + h + gr - 0.3, 0.16))
    W.rel('timber', -0.1, 0.155, strut(w - 0.2, zb + h, w / 2, zb + h + gr - 0.3, 0.16))
    timber_window(W, w / 2, zb + 0.35, w * 0.52, h * 0.66, 0.0)
    K.relief('slate', x, y, nx, ny, -back - 0.3, 0.5, shell(-w / 2 - 0.4, w / 2 + 0.4, zb + h - 0.12, zb + h + gr + 0.15, max(4, round(w / 0.42)), 0.11, 0.25))
    finial(x + nx * 0.4, y + ny * 0.4, zb + h + gr + 0.25, 1.5)


def clock(W, s, zc, r, d):
    """A clock dial standing out of its square timber frame: the dark blue face, a gilt ring, gilt hands and
    hour marks."""
    x, y = W.at(s, d)
    nx, ny = W.nx, W.ny
    W.rel('timber', -0.1, 0.3, [(s + u, zc - r - 0.55 + v) for u, v in Kit.arch_band(2 * r + 1.1, 2 * r + 1.1, 2 * r + 0.4, 2 * r + 0.75, 'rect')], d)
    W.rel('timber', -0.1, 0.3, quad(s - r - 0.55, zc - r - 0.55, s + r + 0.55, zc - r - 0.2), d)
    rot = Matrix.Rotation(math.atan2(ny, nx) + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
    cylinder('pcDial', ROLES['dial'], r * S, 0.42 * S, (0.0, 0.0, 0.0), segs=40, matrix=Matrix.Translation(PL.p(x, y, zc)) @ rot)
    annulus('pcDialRim', ROLES['gilt'], (r + 0.24) * S, (r - 0.1) * S, 0.0, 0.55 * S, segs=40, matrix=Matrix.Translation(PL.p(x, y, zc)) @ rot)
    c = PL.p(x + nx * 0.5, y + ny * 0.5, zc)
    tan, up = Vector((-ny, nx, 0.0)), Vector((0.0, 0.0, 1.0))
    for a, length in ((math.radians(28.0), 0.55), (math.radians(118.0), 0.82)):
        bar('pcHand', ROLES['gilt'], c, c + (tan * math.cos(a) + up * math.sin(a)) * length * r * S, 0.17 * S)
    for k in range(12):
        a = 2 * math.pi * k / 12
        K.blob('gilt', *W.at(s + math.cos(a) * 0.8 * r, d + 0.48), zc + math.sin(a) * 0.8 * r, 0.13)


def round_window(cx, cy, r, ang, z, w, h, kind):
    """A window on a round tower, facing out at the angle ang."""
    nx, ny = math.cos(ang), math.sin(ang)
    px, py = cx + nx * r, cy + ny * r
    W = Wall(px + ny * 2.0, py - nx * 2.0, px - ny * 2.0, py + nx * 2.0)
    if kind == 'cross':
        cross_window(W, 2.0, z, w, h)
    elif kind == 'arch':
        W.opening('glass', 2.0, z, w, h, 'round', 0.06)
        W.rel('reveal', -0.1, 0.26, [(2.0 + u, z + v) for u, v in Kit.arch_band(w + 0.4, h + 0.2, w, h, 'round')])
        W.rel('trim', -0.1, 0.38, [(2.0 + u, z + v) for u, v in Kit.arch_band(w + 0.95, h + 0.48, w + 0.4, h + 0.2, 'round')])
        W.rel('trim', -0.1, 0.46, quad(2.0 - w / 2 - 0.6, z - 0.3, 2.0 + w / 2 + 0.6, z))
        W.rel('frame', -0.1, 0.13, quad(1.93, z, 2.07, z + h - w / 2))
        leading(W, 2.0, z, w, h, 0.0, 'round')
    else:
        timber_window(W, 2.0, z, w, h, 0.0)


# ------------------------------------------------------------------ the front range
FRZ = [(9.0, 4.0, 0.35), (13.0, 4.0, 0.7)]          # its timber storeys: (foot, height, jetty)
EAVE = 17.0
K.box('stone', -27.0, 0.0, 21.0, 12.0, -3.0, 8.99)
FR = rect_walls(-27.0, 0.0, 21.0, 12.0)
K.string_course('trim', rect_ol(-27.0, 0.0, 21.0, 12.0), 4.75, out=0.32, h=0.42)
K.band('trim', rect_ol(-27.0, 0.0, 21.0, 12.0), 8.5, 8.98, 0.46)
timber_block(rect_ol(-27.0, 0.0, 21.0, 12.0), FRZ)
FRONT_L = ['m', 'w', 'w', 'r', 'w', 'w', 'm', 'w']     # left of the tower, s 0..19
FRONT_R = ['w', 'm', 'w', 'w', 'r', 'w', 'w', 'm']     # right of the tower, s 29..48
stone_face(FR['front'], 0.3, 18.6, FRONT_L, ext=(0.0, 0.0), corners=(False, False), hoods='mixed')
stone_face(FR['front'], 29.4, 47.7, FRONT_R, ext=(0.0, 0.0), corners=(False, False), hoods='mixed')
for z0, h, o in FRZ:
    timber_storey(FR['front'], 0.0, 19.0, z0, h, FRONT_L, o)
    timber_storey(FR['front'], 29.0, 48.0, z0, h, FRONT_R, o)
    joists(FR['front'], 0.0, 18.6, z0, o - 0.35 if o > 0.35 else 0.0, 0.35 if o > 0.35 else 0.46)
    joists(FR['front'], 29.4, 48.0, z0, o - 0.35 if o > 0.35 else 0.0, 0.35 if o > 0.35 else 0.46)
under_fr = roof('x', -27.7, 21.7, -0.7, 12.7, EAVE, 10.5)
cresting(-27.0, 6.0, 21.0, 6.0, EAVE + 10.5)
for cx in (-17.5, 11.5):                               # the cross gables over the front, jettied once more
    gw = 7.4
    K.box('plaster', cx - gw / 2, -1.05, cx + gw / 2, 5.0, EAVE - 0.3, EAVE + 3.6)
    K.band('timber', rect_ol(cx - gw / 2, -1.05, cx + gw / 2, 5.0), EAVE - 0.36, EAVE - 0.01, 0.12)
    Wg = Wall(cx - gw / 2, -1.05, cx + gw / 2, -1.05)
    K.relief('timber', cx, -1.05, 0.0, -1.0, -0.1, 0.24, quad(-gw / 2, EAVE, gw / 2, EAVE + 0.3))
    timber_storey(Wg, 0.0, gw, EAVE, 3.6, ['m', 'w', 'w', 'm'], 0.0, ends=(True, True))
    ug = roof('y', -1.95, 5.5, cx - gw / 2, cx + gw / 2, EAVE + 3.6, 6.2, over=0.8)
    timber_gable(Wg, 0.0, gw, EAVE + 3.6, EAVE + 3.6 + 6.2 - 0.9, 0.0, under=ug, a_of_s=lambda s, x0=cx - gw / 2: x0 + s)
    cresting(cx, -1.9, cx, 5.0, EAVE + 3.6 + 6.2)
for x in (-24.4, -11.0, 5.0, 18.2):
    dormer(x, 1.25, 0.0, -1.0, 19.9)
for x in (-25.0, -10.2, 4.2, 18.9):
    dormer(x, 3.95, 0.0, -1.0, 24.0, w=1.15, h=1.45, back=3.0)
for x in (-23.0, -13.0, 15.5):
    chimney(x, 8.6, 22.0, 30.6)

# ------------------------------------------------------------------ the main tower: portal, oriel, corbel table, clock stage, corner oriels, spire
TX0, TY0, TX1, TY1 = -8.0, -3.0, 2.0, 7.0
TC = ((TX0 + TX1) / 2, (TY0 + TY1) / 2)
TOP = 34.0
K.box('stone', TX0, TY0, TX1, TY1, -3.0, TOP)
TW = rect_walls(TX0, TY0, TX1, TY1)
tol = rect_ol(TX0, TY0, TX1, TY1)
for zz, out, hh in ((4.75, 0.34, 0.45), (9.4, 0.3, 0.42), (17.6, 0.3, 0.42), (26.2, 0.3, 0.42)):
    K.string_course('trim', tol, zz, out=out, h=hh)
rusticate(TW['front'], -2.95, 4.6, [(5.0 - 3.3, 5.0 + 3.3, -1.0, 8.0)], -0.14, 10.14)
for nm_ in ('left', 'right', 'back'):
    rusticate(TW[nm_], -2.95, 4.6, [], -0.14, 10.14)
for W in TW.values():
    quoins(W, 4.95, TOP - 1.6)
K.portal(*TW['front'].at(5.0), 0.15, 2.8, 4.4, 0.0, -1.0, orders=3, shape='round', frame='trim', inner='reveal', door='door')
TW['front'].rel('trim', -0.1, 1.2, quad(5.0 - 3.0, 6.0, 5.0 + 3.0, 6.45))
TW['front'].rel('trim', -0.1, 1.05, quad(5.0 - 2.7, 6.45, 5.0 + 2.7, 6.8))
# the oriel over the portal: a canted bay of three faces on its corbel
OX0, OW, OD = 3.0, 4.6, 1.5
oc = TX0 + 5.0
bay = [(oc - OW / 2, TY0 + 0.1), (oc - OW / 2 + OD, TY0 - OD), (oc + OW / 2 - OD, TY0 - OD), (oc + OW / 2, TY0 + 0.1)]
K.solid('stone', bay, 9.8, 16.6)
for k, (z0, z1, sh) in enumerate(((7.1, 7.9, 0.9), (7.9, 8.8, 0.55), (8.8, 9.85, 0.2))):
    K.solid('trim', offset_outline(bay, -sh) if sh else bay, z0, z1)
K.band('trim', bay, 9.75, 10.15, 0.2)
K.band('trim', bay, 16.5, 16.95, 0.3)
for (ax, ay), (bx, by) in zip(bay, bay[1:]):
    Wo = Wall(ax, ay, bx, by)
    cross_window(Wo, Wo.L / 2, 11.4, min(1.3, Wo.L - 1.25), 3.4, hood='cornice')
coursed_pyramid('pcOrielRoof', offset_outline(bay, 0.45), (oc, TY0 + 0.2, 20.2), 16.9, 7)
finial(oc, TY0 - 0.25, 19.9, 1.6)
# the stages' windows
for nm_ in ('front', 'left', 'right'):
    W = TW[nm_]
    if nm_ != 'front':
        cross_window(W, 5.0, 11.2, 1.5, 3.4, hood='pediment')
    for c in (3.75, 6.25):
        W.opening('glass', c, 19.4, 1.15, 3.6, 'round', 0.06)
        W.rel('reveal', -0.1, 0.26, [(c + u, 19.4 + v) for u, v in Kit.arch_band(1.55, 3.8, 1.15, 3.6, 'round')])
        W.rel('trim', -0.1, 0.36, [(c + u, 19.4 + v) for u, v in Kit.arch_band(2.05, 4.05, 1.55, 3.8, 'round')])
        W.rel('frame', -0.1, 0.13, quad(c - 0.06, 19.4, c + 0.06, 19.4 + 3.6 - 0.58))
        leading(W, c, 19.4, 1.15, 3.6, 0.0, 'round')
    W.rel('trim', -0.1, 0.48, quad(5.0 - 2.4, 19.1, 5.0 + 2.4, 19.4))
    W.rel('trim', -0.1, 0.3, quad(4.92, 19.4, 5.08, 23.4))
    arched_window(W, 5.0, 27.6, 0.95, 2.9)
    W.rel('trim', -0.1, 0.48, quad(1.2, 27.25, 8.8, 27.55))
    for c in (2.7, 7.3):
        cross_window(W, c, 28.0, 0.9, 1.9)
    for k in range(12):                              # the corbel table under the clock stage
        s = 0.45 + k * (W.L - 0.9) / 11
        W.rel('trim', -0.1, 0.24, quad(s - 0.24, 32.2, s + 0.24, 32.75))
        W.rel('trim', -0.1, 0.42, quad(s - 0.24, 32.75, s + 0.24, 33.3))
        W.rel('trim', -0.1, 0.6, quad(s - 0.24, 33.3, s + 0.24, 33.85))
K.band('trim', tol, 33.85, 34.0, 0.75)
# the jettied timber clock stage
CZ0, CZ1 = 34.0, 43.0
col = rect_ol(TX0, TY0, TX1, TY1, 0.6)
K.solid('plaster', col, CZ0 + 0.005, CZ1)
K.band('timber', col, CZ0, CZ0 + 0.32, 0.24)
K.band('timber', col, CZ1 - 0.32, CZ1, 0.24)
CW = {'front': Wall(*col[0], *col[1]), 'right': Wall(*col[1], *col[2]), 'back': Wall(*col[2], *col[3]), 'left': Wall(*col[3], *col[0])}
for nm_, W in CW.items():
    L = W.L
    for u in (1.55, 3.55, L - 3.55, L - 1.55):
        W.rel('timber', -0.1, 0.2, quad(u - 0.16, CZ0 + 0.3, u + 0.16, CZ1 - 0.3))
    for a, b in ((1.71, 3.39), (L - 3.39, L - 1.71)):
        W.rel('timber', -0.1, 0.16, strut(a + 0.05, CZ0 + 0.34, b - 0.05, CZ1 - 0.34, 0.22))
        W.rel('timber', -0.1, 0.15, strut(a + 0.05, CZ1 - 0.34, b - 0.05, CZ0 + 0.34, 0.22))
        W.rel('timber', -0.1, 0.17, quad(a, 38.4, b, 38.62))
    W.rel('timber', -0.1, 0.18, quad(3.7, 35.2, L - 3.7, 35.42))
    W.rel('timber', -0.1, 0.18, quad(3.7, 41.65, L - 3.7, 41.87))
    if nm_ != 'back':
        clock(W, L / 2, 38.5, 1.75, 0.0)
    else:
        timber_window(W, L / 2, 36.6, 1.4, 2.6, 0.0)
K.band('trim', col, CZ1 - 0.02, CZ1 + 0.42, 0.5)
# the corner oriels on their corbels, under coursed caps
for (cx, cy) in col:
    lathe('pcOrielCorbel', ROLES['trim'], [(0.05 * S, 0.0), (0.45 * S, 0.5 * S), (0.7 * S, 1.4 * S), (1.1 * S, 2.1 * S), (1.42 * S, 2.9 * S),
                                            (1.55 * S, 3.4 * S), (0.0, 3.4 * S)], PL.p(cx, cy, 30.7), segs=24)
    lathe('pcOriel', ROLES['stone'], [(1.45 * S, 0.0), (1.45 * S, 9.3 * S)], PL.p(cx, cy, 34.05), segs=24)
    for zz in (38.3, 43.0):
        lathe('pcOrielBand', ROLES['trim'], [(1.62 * S, 0.0), (1.62 * S, 0.4 * S)], PL.p(cx, cy, zz), segs=24)
    a0 = math.atan2(cy - TC[1], cx - TC[0])
    for da in (-0.55, 0.55):
        round_window(cx, cy, 1.45, a0 + da, 39.0, 0.55, 2.0, 'arch')
    coursed_spire('pcOrielCap', cx, cy, 43.35, 1.9, 7.2, 32, course=0.5, lip=0.12)
    finial(cx, cy, 50.4, 2.0)
# the spire: a coursed skirt, the octagonal spire, two tiers of lucarnes, the gilt finial
SZ = coursed_hip('pcSkirt', TX0 - 0.6, TY0 - 0.6, TX1 + 0.6, TY1 + 0.6, CZ1 + 0.4, 9.0, over=0.55, stop=4.4)
SR, SH, SZ0 = 4.45, 19.0, SZ - 0.15
coursed_spire('pcSpire', TC[0], TC[1], SZ0, SR, SH, 8, course=0.58, lip=0.14)
for k in range(4):
    a = -math.pi / 2 + k * math.pi / 2
    lucarne(TC[0], TC[1], a, spire_r(SR, SH, SZ0, SZ0 + 0.8) * math.cos(math.pi / 8) + 0.55, SZ0 - 0.6, 1.5, 2.3)
    a2 = a + math.pi / 4
    lucarne(TC[0], TC[1], a2, spire_r(SR, SH, SZ0, SZ0 + 6.6) * math.cos(math.pi / 8) + 0.35, SZ0 + 6.2, 0.95, 1.5, roof_t=0.18)
ztip = SZ0 + SH
K.box('iron', TC[0] - 0.1, TC[1] - 0.1, TC[0] + 0.1, TC[1] + 0.1, ztip - 0.6, ztip + 4.2)
for zz, rr in ((ztip + 0.3, 0.55), (ztip + 1.7, 0.4), (ztip + 2.8, 0.26)):
    K.blob('gilt', TC[0], TC[1], zz, rr, 1.15)
K.relief('gilt', TC[0], TC[1], 0.0, -1.0, -0.04, 0.04, [(0.1, ztip + 3.2), (1.5, ztip + 3.35), (1.2, ztip + 3.6), (1.5, ztip + 3.85), (0.1, ztip + 3.95)])

# ------------------------------------------------------------------ the left pavilion with its jettied gable, and the round tower
LZ = [(9.0, 4.3, 0.35), (13.3, 4.3, 0.7)]
LE = 17.6
K.box('stone', -40.0, -7.0, -27.0, 14.0, -3.0, 8.99)
LPW = rect_walls(-40.0, -7.0, -27.0, 14.0)
lpol = rect_ol(-40.0, -7.0, -27.0, 14.0)
K.string_course('trim', lpol, 4.75, out=0.32, h=0.42)
K.band('trim', lpol, 8.5, 8.98, 0.46)
timber_block(lpol, LZ)
LP_FRONT = ['w', 'm', 'w', 'w']
stone_face(LPW['front'], 3.8, 13.0, LP_FRONT, ext=(0.0, 0.14), corners=(False, True))
LP_LEFT = ['w', 'm', 'w', 'r', 'w', 'w', 'm']
stone_face(LPW['left'], 0.0, 15.8, LP_LEFT, ext=(0.14, 0.0), corners=(True, False))
for z0, h, o in LZ:
    timber_storey(LPW['front'], 3.4, 13.0, z0, h, LP_FRONT, o)
    timber_storey(LPW['left'], 0.0, 16.0, z0, h, LP_LEFT, o)
    jt, j0 = (0.46, 0.0) if o <= 0.35 else (0.35, o - 0.35)
    joists(LPW['front'], 3.6, 13.0, z0, j0, jt)
    joists(LPW['left'], 0.0, 15.8, z0, j0, jt)
LG = 12.2
under_lp = roof('y', -8.05 - 0.85, 15.5, -40.7, -26.3, LE, LG)
gW = Wall(-40.7, -8.05, -26.3, -8.05)
K.relief('timber', -33.5, -8.05, 0.0, -1.0, -0.1, 0.24, quad(-7.2, LE - 0.01, 7.2, LE + 0.3))
K.band('timber', rect_ol(-40.7, -7.7, -26.3, -7.0), LE - 0.37, LE - 0.01, 0.4)
timber_gable(gW, 0.0, 14.4, LE, LE + LG - 0.95, 0.0, under=under_lp, a_of_s=lambda s: -40.7 + s, over=0.85)
cresting(-33.5, -8.6, -33.5, 14.5, LE + LG)
for y in (-1.0, 7.5):
    dormer(-39.6, y, -1.0, 0.0, LE + 2.4, w=1.6, h=2.0)
chimney(-30.2, 6.0, 24.0, 33.0)
# the round tower: a rusticated foot, two storeys with windows, its corbelled upper storey, a coursed cone
RX, RY, RR = -41.5, -7.5, 4.4
prof = []
for k in range(10):
    z0 = -3.0 + k * 0.78
    prof += [((RR + 0.16) * S, z0 * S), ((RR + 0.16) * S, (z0 + 0.66) * S), (RR * S, (z0 + 0.66) * S), (RR * S, (z0 + 0.78) * S)]
prof += [(RR * S, 15.8 * S)]
lathe('pcRoundTower', ROLES['rust'], prof, PL.p(RX, RY, 0.0), segs=64)
lathe('pcRoundTowerAshlar', ROLES['stone'], [(RR * S, 4.85 * S), (RR * S, 15.6 * S)], PL.p(RX, RY, 0.0), segs=64)
for zz, out in ((4.6, 0.36), (10.1, 0.3)):
    lathe('pcRoundBand', ROLES['trim'], [((RR + out) * S, 0.0), ((RR + out) * S, 0.42 * S)], PL.p(RX, RY, zz), segs=64)
lathe('pcRoundCorbel', ROLES['trim'], [((RR + 0.05) * S, 0.0), ((RR + 0.3) * S, 0.35 * S), ((RR + 0.3) * S, 0.7 * S), ((RR + 0.55) * S, 1.05 * S),
                                         ((RR + 0.55) * S, 1.45 * S), ((RR + 0.05) * S, 1.45 * S)], PL.p(RX, RY, 14.55), segs=64)
lathe('pcRoundUpper', ROLES['stone'], [((RR + 0.4) * S, 0.0), ((RR + 0.4) * S, 6.0 * S)], PL.p(RX, RY, 15.95), segs=64)
lathe('pcRoundCornice', ROLES['trim'], [((RR + 0.55) * S, 0.0), ((RR + 0.75) * S, 0.3 * S), ((RR + 0.75) * S, 0.55 * S), ((RR + 0.4) * S, 0.55 * S)],
      PL.p(RX, RY, 21.7), segs=64)
for a in (-1.6, -2.3, -3.0):
    round_window(RX, RY, RR, a, 5.8, 1.25, 2.3, 'cross')
    round_window(RX, RY, RR, a, 11.0, 1.1, 2.6, 'arch')
    for da in (-0.13, 0.13):
        round_window(RX, RY, RR + 0.4, a + da, 17.5, 0.7, 2.4, 'arch')
coursed_spire('pcRoundCap', RX, RY, 22.1, RR + 1.15, 15.0, 64, course=0.55, lip=0.15, curve_=1.12)
for a in (-1.95, -2.75):
    lucarne(RX, RY, a, spire_r(RR + 1.15, 15.0, 22.1, 24.6, 1.12) + 0.25, 24.0, 1.2, 1.7, roof_t=0.2)
finial(RX, RY, 37.0, 3.0, balls=2)

# ------------------------------------------------------------------ the left connector and the back range with its gable and spired tower
K.box('stone', -36.0, 14.0, -27.0, 22.0, -3.0, 8.99)
LCW = rect_walls(-36.0, 14.0, -27.0, 22.0)
K.string_course('trim', rect_ol(-36.0, 14.0, -27.0, 22.0), 4.75, out=0.32, h=0.42)
K.band('trim', rect_ol(-36.0, 14.0, -27.0, 22.0), 8.5, 8.98, 0.46)
timber_block(rect_ol(-36.0, 14.0, -27.0, 22.0), [(9.0, 4.0, 0.35), (13.0, 4.0, 0.7)])
stone_face(LCW['left'], 0.0, 8.0, ['w', 'm', 'w'], ext=(0.0, 0.0), corners=(False, False))
for z0, h, o in ((9.0, 4.0, 0.35), (13.0, 4.0, 0.7)):
    timber_storey(LCW['left'], 0.0, 8.0, z0, h, ['w', 'm', 'w'], o)
roof('y', 14.0, 22.5, -36.7, -26.3, 17.0, 8.6)
BZ = [(10.0, 4.0, 0.35), (14.0, 4.0, 0.7), (18.0, 4.0, 1.05)]
K.box('stone', -33.0, 21.0, 33.0, 33.0, -3.0, 9.99)
BRW = rect_walls(-33.0, 21.0, 33.0, 33.0)
bol = rect_ol(-33.0, 21.0, 33.0, 33.0)
K.string_course('trim', bol, 4.75, out=0.32, h=0.42)
K.band('trim', bol, 9.5, 9.98, 0.46)
timber_block(bol, BZ)
stone_face(BRW['left'], 0.0, 12.0, ['w', 'm', 'w', 'w'], top=10.0)
for z0, h, o in BZ:
    timber_storey(BRW['left'], 0.0, 12.0, z0, h, ['w', 'm', 'w', 'w'], o)
    timber_storey(BRW['front'], 3.0, 63.0, z0, h, (['w', 'w', 'm'] * 9)[:25], o)
under_br = roof('x', -34.05 - 0.85, 34.05 + 0.85, 21.0 - 1.05, 33.0 + 1.05, 22.0, 12.0)
for xg, ss in ((-34.05, 1), (34.05, -1)):
    Wg = Wall(xg, 33.0 + 1.05, xg, 21.0 - 1.05) if ss > 0 else Wall(xg, 21.0 - 1.05, xg, 33.0 + 1.05)
    if ss > 0:
        timber_gable(Wg, 0.0, Wg.L, 22.0, 33.05, 0.0, under=under_br, a_of_s=lambda s: 34.05 - s, over=0.85)
    else:
        Wg.rel('plaster', -6.0, 0.0, [(0.0, 22.0), (Wg.L, 22.0), (Wg.L / 2, 33.05)])
cresting(-33.5, 27.0, 33.5, 27.0, 34.0)
for x in (-23.0, -14.5, 6.5, 15.0, 24.5):
    dormer(x, 21.9, 0.0, -1.0, 24.9, w=1.6, h=2.0)
for x in (-19.0, 10.5, 20.0):
    dormer(x, 24.2, 0.0, -1.0, 28.6, w=1.15, h=1.45, back=3.0)
for x in (-18.0, 2.0, 20.0):
    chimney(x, 30.4, 28.0, 37.4)
# the back tower and its spire
BX0, BY0, BX1, BY1 = -31.0, 24.0, -24.0, 31.0
K.box('stone', BX0, BY0, BX1, BY1, -3.0, 37.0)
BTW = rect_walls(BX0, BY0, BX1, BY1)
for zz in (33.6,):
    K.string_course('trim', rect_ol(BX0, BY0, BX1, BY1), zz, out=0.3, h=0.42)
K.cornice('trim', rect_ol(BX0, BY0, BX1, BY1), 37.4, out=0.7, h=1.0)
for nm_ in ('front', 'left'):
    W = BTW[nm_]
    quoins(W, 28.0, 36.4)
    for c in (2.3, 4.7):
        round_window(*W.at(c), 0.0, math.atan2(W.ny, W.nx), 30.0, 0.85, 2.6, 'arch')
B_SR = 4.65
coursed_spire('pcBackSpire', (BX0 + BX1) / 2, (BY0 + BY1) / 2, 37.35, B_SR, 16.5, 8, course=0.56, lip=0.14)
for k in range(4):
    a = -math.pi / 2 + k * math.pi / 2
    lucarne((BX0 + BX1) / 2, (BY0 + BY1) / 2, a, spire_r(B_SR, 16.5, 37.35, 38.3) * math.cos(math.pi / 8) + 0.45, 37.9, 1.15, 1.8, roof_t=0.2)
finial((BX0 + BX1) / 2, (BY0 + BY1) / 2, 37.35 + 16.5, 3.4, balls=2)

# ------------------------------------------------------------------ the right wing: hipped roof, oriel, corner turret
RZ = [(9.0, 4.0, 0.35), (13.0, 4.0, 0.7)]
K.box('stone', 21.0, -3.0, 35.0, 24.0, -3.0, 8.99)
RWW = rect_walls(21.0, -3.0, 35.0, 24.0)
rol = rect_ol(21.0, -3.0, 35.0, 24.0)
K.string_course('trim', rol, 4.75, out=0.32, h=0.42)
K.band('trim', rol, 8.5, 8.98, 0.46)
timber_block(rol, RZ)
RW_FRONT = ['w', 'w', 'm', 'w', 'w']
stone_face(RWW['front'], 0.0, 11.6, ['w', 'w', 'n', 'w', 'w'], ext=(0.14, 0.0), corners=(True, False))
for z0, h, o in RZ:
    timber_storey(RWW['front'], 0.0, 11.8, z0, h, RW_FRONT, o)
    jt, j0 = (0.46, 0.0) if o <= 0.35 else (0.35, o - 0.35)
    joists(RWW['front'], 0.0, 11.6, z0, j0, jt)
coursed_hip('pcRightRoof', 20.3, -3.7, 35.7, 24.7, 17.0, 10.5, over=0.75)
cresting(28.0, 4.0, 28.0, 17.0, 17.0 + 10.5)
dormer(25.0, -2.0, 0.0, -1.0, 19.4, w=1.6, h=2.0)
chimney(31.5, 14.0, 22.0, 30.8)
# the oriel on the wing's front, on its corbel, through the first timber storey
oc2 = 21.0 + 5.9
bay2 = [(oc2 - 2.1, -3.0 + 0.1), (oc2 - 2.1 + 1.3, -3.0 - 1.3), (oc2 + 2.1 - 1.3, -3.0 - 1.3), (oc2 + 2.1, -3.0 + 0.1)]
K.solid('stone', bay2, 5.6, 13.3)
for z0, z1, sh in ((3.9, 4.6, 0.85), (4.6, 5.2, 0.5), (5.2, 5.65, 0.2)):
    K.solid('trim', offset_outline(bay2, -sh), z0, z1)
K.band('trim', bay2, 5.55, 5.95, 0.2)
K.band('trim', bay2, 9.2, 9.55, 0.15)
K.band('trim', bay2, 13.2, 13.6, 0.3)
for (ax, ay), (bx, by) in zip(bay2, bay2[1:]):
    Wo = Wall(ax, ay, bx, by)
    cross_window(Wo, Wo.L / 2, 6.4, min(1.15, Wo.L - 1.2), 2.2)
    cross_window(Wo, Wo.L / 2, 10.3, min(1.15, Wo.L - 1.2), 2.0)
coursed_pyramid('pcOriel2Roof', offset_outline(bay2, 0.4), (oc2, -3.6, 16.6), 13.55, 6)
finial(oc2, -3.95, 16.3, 1.4)
# the turret on the wing's front corner
QX, QY, QR = 35.4, -3.4, 2.3
lathe('pcTurretCorbel', ROLES['trim'], [(0.1 * S, 0.0), (0.7 * S, 0.8 * S), (1.3 * S, 1.6 * S), (1.9 * S, 2.3 * S), (QR * S, 2.6 * S), (0.0, 2.6 * S)],
      PL.p(QX, QY, 6.4), segs=32)
lathe('pcTurret', ROLES['stone'], [(QR * S, 0.0), (QR * S, 10.6 * S)], PL.p(QX, QY, 9.0), segs=40)
for zz in (9.0, 13.7, 19.4):
    lathe('pcTurretBand', ROLES['trim'], [((QR + 0.2) * S, 0.0), ((QR + 0.2) * S, 0.4 * S)], PL.p(QX, QY, zz - 0.2), segs=40)
for a in (-1.2, -2.2, -0.2):
    round_window(QX, QY, QR, a, 10.4, 0.75, 2.2, 'arch')
    round_window(QX, QY, QR, a, 15.0, 0.7, 2.0, 'arch')
coursed_spire('pcTurretCap', QX, QY, 19.6, QR + 0.5, 10.0, 40, course=0.52, lip=0.13, curve_=1.1)
finial(QX, QY, 29.6, 2.4, balls=2)

# ------------------------------------------------------------------ the courtyard
K.box('paving', -27.0, 12.0, 21.0, 21.0, -0.3, 0.12)

# ------------------------------------------------------------------ the terrace: retaining wall, balustrade, urns, statues, the stair, fountain, parterres
K.solid('paving', TERR, -0.3, 0.15)
segs_ = list(zip(TERR, TERR[1:]))
GAP = (STAIR[0] - 0.85, STAIR[1] + 0.85)               # the front wall's opening for the stair, in x
OUTS = {w: offset_outline(TERR, w) for w in (0.7, 0.88, 0.45)}   # the wall's, the coping's and the balustrade's lines, mitred


def edge_piece(k, s0, s1, w):
    W = Wall(*TERR[k], *TERR[k + 1])
    return [W.at(s0), W.at(s1), OUTS[w][k + 1] if s1 >= W.L else W.at(s1, w), OUTS[w][k] if s0 <= 0.0 else W.at(s0, w)]


for k, ((ax, ay), (bx, by)) in enumerate(segs_):
    W = Wall(ax, ay, bx, by)
    front = ay == TF and by == TF
    for s0, s1 in (((0.0, GAP[0] - ax), (GAP[1] - ax, W.L)) if front else ((0.0, W.L),)):
        K.solid('rust', edge_piece(k, s0, s1, 0.7), -3.0, 0.1)
        K.solid('trim', edge_piece(k, s0, s1, 0.88), 0.1, 0.42)
    holes = [(GAP[0] - ax, GAP[1] - ax, -4.0, 1.0)] if front else []
    rusticate(W, -2.95, 0.05, holes, -0.2, W.L + 0.2, course=0.75, block=2.1, d=0.7)


def baluster_run(W, s0, s1, z, d=0.35, post_every=5.6):
    """A balustrade along a wall from s0 to s1: posts with their caps, the plinth, turned balusters, the rail."""
    L = s1 - s0
    n = max(1, round(L / post_every))
    posts = [s0 + L * i / n for i in range(n + 1)]
    for p in posts:
        x, y = W.at(p, d)
        K.box('trim', x - 0.38, y - 0.38, x + 0.38, y + 0.38, z, z + 1.25)
        K.box('trim', x - 0.48, y - 0.48, x + 0.48, y + 0.48, z + 1.25, z + 1.42)
    for a, b in zip(posts, posts[1:]):
        W.rel('trim', d - 0.24, d + 0.24, quad(a + 0.38, z, b - 0.38, z + 0.2))
        W.rel('trim', d - 0.27, d + 0.27, quad(a + 0.38, z + 1.0, b - 0.38, z + 1.18))
        m = max(1, int((b - a - 0.76) / 0.36))
        for k in range(m):
            s = a + 0.38 + (b - a - 0.76) * (k + 0.5) / m
            x, y = W.at(s, d)
            K.box('trim', x - 0.07, y - 0.07, x + 0.07, y + 0.07, z + 0.19, z + 1.01)
            K.blob('trim', x, y, z + 0.47, 0.15, 1.5)
            K.blob('trim', x, y, z + 0.83, 0.1, 1.2)
    return [W.at(p, d) for p in posts]


def urn(x, y, z, h=1.25):
    prof = [(0.0, 0.0), (0.3, 0.0), (0.3, 0.09), (0.13, 0.16), (0.14, 0.26), (0.26, 0.36), (0.38, 0.55), (0.36, 0.74), (0.24, 0.86), (0.3, 0.9),
            (0.3, 0.97), (0.12, 1.0), (0.0, 1.06)]
    lathe('pcUrn', ROLES['marble'], [(r * h * S, zz * h * S) for r, zz in prof], PL.p(x, y, z), segs=16, smooth=True)


FIG = {}


def scan_mesh(folder, cut):
    src = import_model(folder, folder + 'Figure')
    stand_sourced(src, cut=cut, turn=0.0, height=1.0, z=0.0, mat=ROLES['marble'], report=False)
    me = src.data
    bpy.data.objects.remove(src, do_unlink=True)
    return me


FIG['madonnina'] = scan_mesh('madonnina', 0.34)
FIG['nepomuk'] = scan_mesh('nepomuk', 0.2)


def statue(figure, x, y, z, h, facing=0.0):
    ob = bpy.data.objects.new('pcStatue', FIG[figure])
    hq.COL.objects.link(ob)
    ob.matrix_world = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(facing, 4, 'Z') @ Matrix.Scale(h * S, 4)


TOPS = []
BAL = OUTS[0.45]
for k, ((ax, ay), (bx, by)) in enumerate(segs_):
    W = Wall(*BAL[k], *BAL[k + 1])
    if ay == TF and by == TF:
        TOPS += baluster_run(W, 0.0, GAP[0] - BAL[k][0] - 0.45, 0.42, d=0.0)
        TOPS += baluster_run(W, GAP[1] - BAL[k][0] + 0.45, W.L, 0.42, d=0.0)
    else:
        TOPS += baluster_run(W, 0.0, W.L, 0.42, d=0.0)
seen = set()
k = 0
for x, y in TOPS:
    key = (round(x, 1), round(y, 1))
    if key in seen:
        continue
    seen.add(key)
    if y < TF + 1.0 or (y < -11.0 and abs(x + 3.0) > 33.0):
        if k % 2 == 0:
            statue(('madonnina', 'nepomuk')[(k // 2) % 2], x, y, 1.84, 2.3, 0.0 if y < TF + 1.0 else (0.6 if x < 0 else -0.6))
        else:
            urn(x, y, 1.84)
    else:
        urn(x, y, 1.84, 1.05)
    k += 1
# the grand stair, its cheek walls with sloping balustrades and newels carrying statues
for i in range(1, NST + 1):
    ztop = 0.15 - (HP + 0.15) * i / (NST + 0.6)
    K.box('trim', STAIR[0] - 0.1, TF - 1.0 - 0.72 * i, STAIR[1] + 0.1, TF + 0.4, -3.0, ztop)
for sx, sg in ((STAIR[0], -1), (STAIR[1], 1)):
    xa, xb = (sx - 0.9, sx) if sg < 0 else (sx, sx + 0.9)
    yb = STAIR_FOOT - 0.3
    K.prism_x('rust', xa, xb, [(TF + 0.5, -3.0), (TF + 0.5, 0.42), (TF - 0.4, 0.42), (yb + 0.6, -2.0), (yb, -2.0), (yb, -3.0)])
    K.prism_x('trim', xa - 0.08, xb + 0.08, [(TF - 0.4, 0.4), (TF - 0.4, 0.62), (yb + 0.6, -1.8), (yb + 0.6, -2.02)])
    xm = (xa + xb) / 2
    K.prism_x('trim', xm - 0.26, xm + 0.26, [(TF - 0.5, 1.42), (TF - 0.5, 1.62), (yb + 1.3, -1.05), (yb + 1.3, -1.25)])
    for j in range(1, 13):
        t = j / 13
        yy = TF - 0.5 + (yb + 1.3 - TF + 0.5) * t
        z0 = 0.62 + (-1.8 - 0.62) * ((yy - TF + 0.4) / (yb + 0.6 - TF + 0.4))
        z1 = 1.42 + (-1.25 - 1.42) * t
        K.box('trim', xm - 0.07, yy - 0.07, xm + 0.07, yy + 0.07, z0 - 0.02, z1 + 0.02)
        K.blob('trim', xm, yy, z0 + (z1 - z0) * 0.35, 0.14, 1.5)
    K.box('trim', xm - 0.5, yb + 0.3, xm + 0.5, yb + 1.3, -2.6, -0.7)
    K.box('trim', xm - 0.6, yb + 0.2, xm + 0.6, yb + 1.4, -0.7, -0.5)
    statue('nepomuk' if sg < 0 else 'madonnina', xm, yb + 0.8, -0.5, 2.4, 0.15 * sg)
# the fountain: its moulded basin, the water, the column with two bowls and a figure on top
FX, FY = -3.0, -12.2
lathe('pcBasin', ROLES['trim'], [(4.05 * S, 0.0), (4.5 * S, 0.0), (4.5 * S, 0.45 * S), (4.75 * S, 0.55 * S), (4.75 * S, 0.85 * S), (4.0 * S, 0.85 * S),
                                 (4.0 * S, 0.3 * S)], PL.p(FX, FY, 0.1), segs=48)
cylinder('pcBasinWater', ROLES['water'], 4.08 * S, 0.5 * S, PL.p(FX, FY, 0.15), segs=48)
lathe('pcFountain', ROLES['trim'], [(r * S, z * S) for r, z in ((0.95, 0.0), (0.95, 0.35), (0.6, 0.55), (0.4, 0.75), (0.32, 1.5), (0.45, 1.75),
                                                                (1.6, 2.15), (2.0, 2.4), (1.95, 2.6), (0.4, 2.65), (0.25, 3.4), (0.35, 3.55),
                                                                (1.05, 3.8), (1.15, 3.98), (0.4, 4.05), (0.3, 4.3), (0.0, 4.3))], PL.p(FX, FY, 0.4), segs=32)
cylinder('pcBowlWater', ROLES['water'], 1.8 * S, 0.15 * S, PL.p(FX, FY, 0.4 + 2.42), segs=32)
cylinder('pcBowlWater2', ROLES['water'], 0.98 * S, 0.12 * S, PL.p(FX, FY, 0.4 + 3.84), segs=24)
statue('madonnina', FX, FY, 4.65, 2.0)
for k in range(4):
    a = math.pi / 4 + k * math.pi / 2
    x, y = FX + 7.0 * math.cos(a), FY + 5.4 * math.sin(a)
    K.box('trim', x - 0.55, y - 0.55, x + 0.55, y + 0.55, 0.1, 1.55)
    K.box('trim', x - 0.68, y - 0.68, x + 0.68, y + 0.68, 1.55, 1.75)
    K.box('trim', x - 0.68, y - 0.68, x + 0.68, y + 0.68, 0.1, 0.35)
    statue(('nepomuk', 'madonnina')[k % 2], x, y, 1.75, 2.3, math.atan2(FY - y, FX - x) + math.pi / 2)
# two figures on pedestals either side of the portal
for x in (-3.0 - 3.3, -3.0 + 3.3):
    K.box('trim', x - 0.75, -5.3, x + 0.75, -3.8, 0.1, 1.9)
    K.box('trim', x - 0.9, -5.45, x + 0.9, -3.65, 1.9, 2.12)
    K.box('trim', x - 0.9, -5.45, x + 0.9, -3.65, 0.1, 0.4)
    statue('nepomuk' if x < -3.0 else 'madonnina', x, -4.55, 2.12, 2.5)


def parterre(x0, y0, x1, y1, seed):
    """A box parterre: a clipped hedge round it and a ring of hedge in its middle, gravel between, beds of flowers
    and clipped balls at its corners."""
    r_ = random.Random(seed)
    K.box('gravel', x0, y0, x1, y1, 0.1, 0.22)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2

    def hedge(pts, closed=True):
        seg = list(zip(pts, pts[1:] + (pts[:1] if closed else [])))
        for (ax, ay), (bx, by) in seg:
            L = math.hypot(bx - ax, by - ay)
            a = math.atan2(by - ay, bx - ax)
            K.turned_box('hedge', (ax + bx) / 2, (ay + by) / 2, L + 0.55, 0.55, 0.2, 0.62, a)
            n = max(1, int(L / 0.42))
            for k in range(n + 1):
                t = k / n
                K.blob('hedge', ax + (bx - ax) * t, ay + (by - ay) * t, 0.66, 0.3, 0.6)
    hedge([(x0 + 0.3, y0 + 0.3), (x1 - 0.3, y0 + 0.3), (x1 - 0.3, y1 - 0.3), (x0 + 0.3, y1 - 0.3)])
    rr = min(x1 - x0, y1 - y0) * 0.3
    hedge([(cx + rr * math.cos(2 * math.pi * k / 20), cy + rr * math.sin(2 * math.pi * k / 20)) for k in range(20)])
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx, by = cx + sx * (x1 - x0) * 0.3, cy + sy * (y1 - y0) * 0.27
            hedge([(bx - 1.6, by - 1.0), (bx + 1.6, by - 1.0), (bx + 1.6, by + 1.0), (bx - 1.6, by + 1.0)])
            role = ('flowerY', 'flowerW', 'flowerL')[(sx + 1 + (sy + 1) // 2) % 3]
            for _ in range(16):
                K.blob(role, bx + r_.uniform(-1.15, 1.15), by + r_.uniform(-0.6, 0.6), 0.42, r_.uniform(0.16, 0.24), 0.7)
            K.blob('hedge', cx + sx * ((x1 - x0) / 2 - 0.3), cy + sy * ((y1 - y0) / 2 - 0.3), 1.1, 0.55, 0.95)
    for n_ in range(30):
        a, e = r_.uniform(0, 2 * math.pi), r_.uniform(0.0, 0.75)
        K.blob(('flowerW', 'flowerL')[n_ % 2], cx + rr * e * math.cos(a), cy + rr * e * math.sin(a), 0.4, r_.uniform(0.15, 0.22), 0.7)


parterre(-33.5, -19.8, -12.0, -8.2, 3)
parterre(6.0, -19.8, 27.5, -6.8, 4)


def gz(x, y):
    """The forest floor's height under a plan point, from the plateau's top."""
    return ground_m(x, y) - HP


# people on the terrace, the stair and the path
spots = [(-20.5, -21.0, 0.15), (-10.5, -5.0, 0.15), (-9.2, -18.5, 0.15), (1.5, -6.0, 0.15), (3.0, -20.0, 0.15), (10.0, -4.5, 0.15),
         (31.0, -12.0, 0.15), (-37.5, -12.5, 0.15), (-9.6, -11.0, 0.15), (-1.0, -19.5, 0.15), (16.5, -4.2, 0.15), (-24.0, -5.2, 0.15),
         (-4.8, TF - 2.6, 0.15 - (HP + 0.15) * 3 / (NST + 0.6)), (-0.6, TF - 4.3, 0.15 - (HP + 0.15) * 5 / (NST + 0.6)),
         (-2.0, TF - 9.0, gz(-2.0, TF - 9.0)), (-4.2, TF - 12.5, gz(-4.2, TF - 12.5))]
K.people(spots, PL.people_scale(1.5), seed=11)

K.build(ROLES, 'pc')
R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world


# ------------------------------------------------------------------ the Carpathian forest close round it, and on the mountains behind
def avoid(x, y, r):
    xp, yp = to_plan(x, y)
    if sd_site(xp, yp) < 2.0 + r / S:
        return True
    if yp < TF + 1.0 and ((yp > TF - 4.0 - r / S and -40.0 < xp < 36.0) or path_d(xp, yp) < 1.0 + r / S):
        return True
    return False


def front_area(x, y):
    xp, yp = to_plan(x, y)
    return min(1.0, (TF - 2.0 - yp) / 6.0)


def hill_area(x, y):
    xp, yp = to_plan(x, y)
    return min(1.0, hill(xp, yp) / 5.0 - 0.15)


def back_area(x, y):
    xp, yp = to_plan(x, y)
    return min(1.0, (yp - TF + 2.0) / 6.0, (sd_site(xp, yp) - 1.0) / 6.0 + 0.4)


TREES = wood(land, front_area, kind='mixed', size=0.042, density=1.25, cap=900, seed=17, edge=0.12, gaps=0.0, avoid=avoid)
TREES += wood(land, hill_area, kind='conifer', size=0.058, density=1.35, cap=900, seed=29, edge=0.1, gaps=0.0, avoid=avoid)
TREES += wood(land, back_area, kind='mixed', size=0.056, density=1.25, cap=2600, seed=23, edge=0.12, gaps=0.0, avoid=avoid)

render('peles-castle')
