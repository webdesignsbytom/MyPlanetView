# Dubrovnik's old town in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and drawn big:
# the walled town fills the tile, a thin band of the Adriatic along its seaward sides and a sliver of Srđ's
# scrubby hillside behind. The massive pale walls all round on their battered bases and cordon, the walk along
# their top between the crenellated outer parapet and the low inner one; square towers on the corners; the
# round Minčeta tower at the high north-west corner with its corbelled parapet and the round crown on top;
# Fort Bokar's drum on the sea at the south-west corner; Fort Lovrijenac on its own rock across the cove to
# the west; St John's Fortress guarding the old port, its breakwater and boats; the Revelin outside the Ploče
# gate; the Pile gate and its bridge over the dry moat. Inside: the Stradun straight through the middle, its
# polished paving, the shops' arched doorways along it; Big Onofrio's fountain and the Franciscans' bell
# tower and church at its west end, their cloister behind; Luža square at its east end with the city bell
# tower and its open belfry, the Sponza Palace's arcaded portico and Gothic windows, St Blaise's church
# under its dome, the Rector's Palace loggia and the cathedral with its domed crossing. Packed stone houses
# stepping up the slopes either side, every window and door a real recess in the wall with its stone frame
# and sill, green shutters or casements set back in it; terracotta roofs in courses with ridge tiles,
# chimneys; people on the walls, the squares and the quays.
# The ground is one piece with the base (ground_tile): the sea level with its top, matte over the edge.
# Run: blender -b --factory-startup -P dubrovnik.py -- dubrovnik-1024.png 1024 dubrovnik.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
import hq
from parts import *
from scenery import wood, _block, _mesh, _nz
import numpy as np

setup(base=False)
S = 0.0082
TURN = math.radians(25.0)                              # the town turned on the tile so the camera looks along the Stradun
CT, ST = math.cos(TURN), math.sin(TURN)


class TurnedPlan(Plan):
    """Plan, its metres turned by TURN about the tile's centre."""

    def p(self, x, y, z=0.0):
        x, y = x - self.ox, y - self.oy
        return Vector(((CT * x - ST * y) * self.S, (ST * x + CT * y) * self.S, G + z * self.S))

    def xy(self, x, y):
        x, y = x - self.ox, y - self.oy
        return ((CT * x - ST * y) * self.S, (ST * x + CT * y) * self.S)


OX0 = 0.0                                              # the tile's centre in the plan (x)


def plan_of(xt, yt):
    """A point on the tile (tile units) in the plan's metres."""
    return (CT * xt + ST * yt) / S + OX0, (-ST * xt + CT * yt) / S


def rim_r(x, y):
    """A plan point's distance from the tile's centre, in metres."""
    return math.hypot(x - OX0, y)


PL = TurnedPlan(S, origin=(OX0, 0.0))
K = Kit(PL)
rng = random.Random(1667)
FINE = hq.SIZE >= 700
CAM = (CT * -0.53 + ST * -0.85, -ST * -0.53 + CT * -0.85)   # the way to the camera on the ground, in the plan's frame
REACH_M = (PLINTH_R - 0.012) / S                       # the base's edge in metres


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def interp(pts, x):
    if x <= pts[0][0]:
        return pts[0][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return pts[-1][1]


def circle(cx, cy, r, n=40, phase=0.0):
    return [(cx + r * math.cos(phase + 2 * math.pi * k / n), cy + r * math.sin(phase + 2 * math.pi * k / n)) for k in range(n)]


# ------------------------------------------------------------------ the plan, in metres (x east, y north; the sea walls face the camera)
WALL = [(-88.0, 112.0), (-40.0, 126.0), (10.0, 130.0), (55.0, 122.0), (88.0, 100.0), (96.0, 70.0), (99.0, 35.0), (101.0, -15.0),
        (106.0, -50.0), (95.0, -112.0), (48.0, -148.0), (-10.0, -160.0), (-62.0, -150.0), (-102.0, -122.0), (-120.0, -86.0),
        (-124.0, -46.0), (-128.0, 4.0), (-114.0, 66.0)]
NW = len(WALL)
EDGES = [(WALL[k], WALL[(k + 1) % NW]) for k in range(NW)]
LAND_EDGES = {0, 1, 2, 3, 4, 16, 17}                   # the land walls; the rest stand in the sea
COAST = [(-200.0, 10.0), (-168.0, 6.0), (-150.0, 0.0), (-131.0, -6.0), (-110.0, -6.0), (60.0, -6.0), (97.0, 55.0), (140.0, 52.0), (200.0, 56.0)]
STR0, STR1 = -20.0, 0.0                                # the Stradun's south and north edges
LOVRO = (-152.0, -40.0)                                # Fort Lovrijenac


def outside_d(px, py):
    """How far a point lies outside the walls' outer face (below 0 inside)."""
    inside = False
    best = 1e9
    for (ax, ay), (bx, by) in EDGES:
        if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
            inside = not inside
        best = min(best, seg_d(px, py, ax, ay, bx, by))
    return -best if inside else best


NORMALS = []
for (ax, ay), (bx, by) in EDGES:
    L_ = math.hypot(bx - ax, by - ay)
    nx_, ny_ = (by - ay) / L_, -(bx - ax) / L_
    if outside_d((ax + bx) / 2 + nx_ * 2.0, (ay + by) / 2 + ny_ * 2.0) < 0:
        nx_, ny_ = -nx_, -ny_
    NORMALS.append((nx_, ny_))


def tg(y):
    """The town's ground in metres above the sea: the Stradun in its hollow, the north half climbing to the land
    walls, the south half rising gently to the sea walls."""
    if y > STR1:
        return 2.5 + 22.0 * smooth((y - STR1 - 2.0) / 118.0)
    if y < STR0:
        return 2.5 + 7.0 * smooth((STR0 - y - 4.0) / 110.0)
    return 2.5


def coast_y(x):
    return interp(COAST, x)


def town_g(x, y):
    """The ground inside the walls: tg, levelled round Luža square, the Sponza, St Blaise, the Rector's Palace and the
    cathedral."""
    w = smooth((x - 26.0) / 6.0) * smooth((97.0 - x) / 4.0) * smooth((y + 124.0) / 10.0) * smooth((34.0 - y) / 6.0)
    return tg(y) + (2.5 - tg(y)) * w


def h_m(x, y):
    """The ground's height in metres: the town inside its walls, the sea outside them, the shore of Pile and Ploče
    and Srđ's foot rising behind, brought down again inside the base's rim."""
    d = outside_d(x, y)
    if d <= -2.2:
        return town_g(x, y)
    if d <= 0.0:                                       # inside the walls' thickness: the step up to the town hides in the masonry
        return min(town_g(x, y), h_out(x, y, 0.01))
    return h_out(x, y, d)


def h_out(x, y, d):
    cy = coast_y(x)
    if y <= cy:
        return 0.0
    h = (7.0 + 34.0 * smooth((y - 40.0) / 130.0) + 2.5 * _nz(x * 0.03, y * 0.03, 2.2)) * smooth((y - cy) / 5.0)
    md = seg_d(x, y, -128.0, 4.0, -114.0, 66.0)
    if md < 26.0 and y < 70.0:                        # the dry moat outside the land wall north of the Pile gate
        h = 0.9 + (h - 0.9) * smooth((md - 16.0) / 9.0)
    return h * smooth((REACH_M - rim_r(x, y)) / 16.0)


# ------------------------------------------------------------------ materials
def stone(name, base, vary, rough=0.84, cav=0.5):
    return cavity(material(name, base, rough, vary=vary, vary_scale=1.0 / (3.0 * S), bump=0.25, bump_scale=1.0 / (0.3 * S)), 0.008, cav)


def tiles(name, base, vary, axis):
    m = material(name, base, 0.74, vary=vary, vary_scale=1.0 / (4.0 * S), bump=0.12, bump_scale=1.0 / (0.25 * S))
    return cavity(banded(m, axis, 0.314 / (0.55 * S), strength=0.3), 0.006, 0.62)


WALLM = cavity(ashlar('dbWall', '#ddd3bb', '#b9ae96', '#d0c5ab', 1.5, 0.7, S), 0.01, 0.5)
TONES = [('#e3d9c3', '#d5cab2'), ('#dacdb1', '#ccbe9f'), ('#e7e0d0', '#d9d1bf'), ('#d6c8aa', '#c7b998')]
ROOFS = [('#c4643a', '#b65a33'), ('#b05530', '#a04c2c'), ('#cf7646', '#c06a3e'), ('#a7553a', '#985039'), ('#bf6d47', '#ad6241'),
         ('#d3824f', '#c47648'), ('#9e6a52', '#8f604a')]
MATS = {
    'wallS': WALLM,
    'walk': stone('dbWalk', '#d4cab4', '#c6bca5'),
    'trim': stone('dbTrim', '#ede6d6', '#e1d9c7', rough=0.7, cav=0.6),
    'shade': material('dbShade', '#5b544a', 0.9),
    'glass': material('dbGlass', '#2f3c49', 0.22, vary='#3c4b58', vary_scale=1.0 / (2.0 * S)),
    'sash': material('dbSash', '#ebe7de', 0.6),
    'shutter': cavity(banded(material('dbShutter', '#3f6b45', 0.6, vary='#477549', vary_scale=1.0 / (4.0 * S)), 'Z', 0.314 / (0.16 * S), strength=0.4), 0.004, 0.6),
    'door': material('dbDoor', '#5b4232', 0.66, vary='#4b3527', vary_scale=1.0 / (0.6 * S)),
    'doorG': material('dbDoorG', '#3f5e42', 0.62),
    'ridge': stone('dbRidge', '#9f4c2e', '#8e4429', rough=0.72),
    'lead': cavity(material('dbLead', '#8d969c', 0.45, vary='#7f888e', vary_scale=1.0 / (3.0 * S), metallic=0.3), 0.006, 0.6),
    'copper': material('dbCopper', '#6e9c88', 0.5, vary='#5f8b78', vary_scale=1.0 / (2.0 * S), metallic=0.15),
    'gilt': material('dbGilt', '#c8a04f', 0.35, metallic=0.7),
    'dial': material('dbDial', '#25355a', 0.45),
    'bell': material('dbBell', '#8a6a3c', 0.35, metallic=0.85),
    'stradun': material('dbStradun', '#e8e1d2', 0.3, vary='#ddd5c4', vary_scale=1.0 / (2.0 * S), coat=0.12),
    'hull': material('dbHull', '#f1efe8', 0.5),
    'hullB': material('dbHullB', '#2f5f8a', 0.5),
    'hullG': material('dbHullG', '#3d6a4a', 0.5),
    'deck': material('dbDeck', '#8a6a48', 0.7),
    'canvas': material('dbCanvas', '#e7e0cf', 0.8),
    'iron': material('dbIron', '#3a3a3a', 0.5, metallic=0.5),
    'leaf': material('dbLeaf', '#46682f', 0.85, vary='#3b5a29', vary_scale=1.0 / (2.0 * S)),
}
for k, (c, v) in enumerate(TONES):
    MATS[f'h{k}'] = stone(f'dbHouse{k}', c, v)
for k, (c, v) in enumerate(ROOFS):
    MATS[f'rx{k}'] = tiles(f'dbTilesX{k}', c, v, 'X')
    MATS[f'ry{k}'] = tiles(f'dbTilesY{k}', c, v, 'Y')
ROCK = cavity(material('dbRock', '#948b7c', 0.92, vary='#787062', vary_scale=1.0 / (3.0 * S), bump=0.9, bump_scale=1.0 / (0.5 * S)), 0.012, 0.45)


# ------------------------------------------------------------------ walls with real openings: helpers
def rect(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def at(x, y, nx, ny, u, d=0.0):
    return x - ny * u + nx * d, y + nx * u + ny * d


def head(uc, w, zs, shape, n=8):
    """An opening's head from (uc - w/2, zs) over to (uc + w/2, zs)."""
    if shape == 'round':
        return [(uc - w / 2 * math.cos(math.pi * k / n), zs + w / 2 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    if shape == 'pointed':
        return [(uc - w / 2, zs), (uc - 0.3 * w, zs + 0.42 * w), (uc, zs + 0.62 * w), (uc + 0.3 * w, zs + 0.42 * w), (uc + w / 2, zs)]
    return [(uc - w / 2, zs), (uc + w / 2, zs)]


def top_of(w, h1, shape):
    return h1 + (w / 2 if shape == 'round' else 0.62 * w if shape == 'pointed' else 0.0)


def skin(role, x, y, nx, ny, lo, hi, zb, zt, holes, t):
    """A wall's face from u = lo to hi and zb to zt, standing t thick in front of the wall behind it (its face on
    the line through (x, y), normal (nx, ny)), pierced by holes (uc, w, h0, spring, shape, kind) that go right
    through it: the wall behind shows at the back of each, t deep, the reveals in between."""
    d0 = -t - 0.06
    cur = lo
    for uc, w, h0, h1, shape, kind in sorted(holes, key=lambda h: h[0]):
        a, b = uc - w / 2, uc + w / 2
        if a > cur + 1e-3:
            K.relief(role, x, y, nx, ny, d0, 0.0, rect(cur, zb, a, zt))
        if h0 > zb + 1e-3:
            K.relief(role, x, y, nx, ny, d0, 0.0, rect(a, zb, b, h0))
        if zt > top_of(w, h1, shape) + 1e-3:
            K.relief(role, x, y, nx, ny, d0, 0.0, head(uc, w, h1, shape) + [(b, zt), (a, zt)])
        cur = b
    if hi > cur + 1e-3:
        K.relief(role, x, y, nx, ny, d0, 0.0, rect(cur, zb, hi, zt))


def frame(x, y, nx, ny, uc, w, h0, h1, shape, b=0.17, proud=0.08, sill=True):
    """An opening's stone surround standing proud of the wall, its inner edge a hair outside the reveal, and its sill."""
    hh = top_of(w, h1, shape) - h0
    K.relief('trim', x, y, nx, ny, -0.05, proud, [(uc + u, h0 + v) for u, v in K.arch_band(w + 2 * b, hh + b, w + 0.02, hh + 0.01, shape)])
    if sill:
        K.relief('trim', x, y, nx, ny, -0.05, proud + 0.12, rect(uc - w / 2 - b - 0.08, h0 - 0.17, uc + w / 2 + b + 0.08, h0 + 0.02))


def fanlight(x, y, nx, ny, t, uc, w, h1, shape):
    if shape != 'rect':
        K.relief('glass', x, y, nx, ny, -t - 0.03, -t + 0.04, head(uc, w - 0.06, h1, shape))
        K.relief('trim', x, y, nx, ny, -t - 0.02, -t + 0.12, rect(uc - w / 2, h1 - 0.07, uc + w / 2, h1 + 0.05))


def fill(x, y, nx, ny, t, hole):
    """What stands in an opening, set back in it: green shutters closed, or a casement with its panes and the
    shutters folded back; a door and its fanlight; a shop's door and counter under one arch; church glass."""
    uc, w, h0, h1, shape, kind = hole
    a, b = uc - w / 2, uc + w / 2
    bk = -t
    if kind in ('win', 'open', 'pane'):
        frame(x, y, nx, ny, uc, w, h0, h1, shape)
        if kind == 'win':
            for u0, u1 in ((a + 0.03, uc - 0.025), (uc + 0.025, b - 0.03)):
                K.relief('shutter', x, y, nx, ny, bk - 0.03, bk + 0.08, rect(u0, h0 + 0.03, u1, h1 - 0.03))
        else:
            K.relief('glass', x, y, nx, ny, bk - 0.03, bk + 0.03, rect(a + 0.02, h0 + 0.02, b - 0.02, h1 - 0.02))
            K.relief('sash', x, y, nx, ny, bk - 0.02, bk + 0.09, rect(uc - 0.045, h0, uc + 0.045, h1))
            zm = h0 + 0.62 * (h1 - h0)
            K.relief('sash', x, y, nx, ny, bk - 0.02, bk + 0.09, rect(a, zm - 0.045, b, zm + 0.045))
            for s in ((-1, 1) if kind == 'open' else ()):
                e = (a - 0.24) if s < 0 else (b + 0.24)
                K.relief('shutter', x, y, nx, ny, 0.02, 0.08, rect(min(e, e + s * w / 2), h0, max(e, e + s * w / 2), h1))
        fanlight(x, y, nx, ny, t, uc, w, h1, shape)
    elif kind == 'church':
        frame(x, y, nx, ny, uc, w, h0, h1, shape, b=0.26, proud=0.12)
        K.relief('glass', x, y, nx, ny, bk - 0.03, bk + 0.04, [(a + 0.03, h0 + 0.03), (b - 0.03, h0 + 0.03)] + list(reversed(head(uc, w - 0.06, h1, shape))))
        K.relief('trim', x, y, nx, ny, bk - 0.02, bk + 0.12, rect(uc - 0.06, h0, uc + 0.06, top_of(w, h1, shape) - 0.1))
        K.relief('trim', x, y, nx, ny, bk - 0.02, bk + 0.12, rect(a, h1 - 0.06, b, h1 + 0.06))
    elif kind in ('door', 'shop'):
        frame(x, y, nx, ny, uc, w, h0, h1, shape, b=0.24, proud=0.12, sill=False)
        top = h1 - (0.07 if shape != 'rect' else 0.03)
        if kind == 'door':
            K.relief('door', x, y, nx, ny, bk - 0.03, bk + 0.08, rect(a + 0.03, h0, b - 0.03, top))
            for s in (-1, 1):
                p0, p1 = sorted((uc + s * 0.08, uc + s * (w / 2 - 0.16)))
                K.relief('door', x, y, nx, ny, bk - 0.02, bk + 0.13, rect(p0, h0 + 0.25, p1, h0 + 0.45 * (top - h0)))
                K.relief('door', x, y, nx, ny, bk - 0.02, bk + 0.13, rect(p0, h0 + 0.55 * (top - h0), p1, top - 0.2))
        else:
            K.relief('doorG', x, y, nx, ny, bk - 0.03, bk + 0.08, rect(a + 0.03, h0, uc - 0.1, top))
            K.relief('trim', x, y, nx, ny, bk - 0.03, bk + 0.22, rect(uc - 0.1, h0, b - 0.03, h0 + 0.95))
            K.relief('glass', x, y, nx, ny, bk - 0.03, bk + 0.03, rect(uc - 0.1, h0 + 0.95, b - 0.03, top))
            K.relief('sash', x, y, nx, ny, bk - 0.02, bk + 0.08, rect(uc + (b - uc) / 2 - 0.04, h0 + 0.95, uc + (b - uc) / 2 + 0.04, top))
        fanlight(x, y, nx, ny, t, uc, w, h1, shape)
    elif kind == 'gun':
        K.relief('trim', x, y, nx, ny, -0.05, 0.25, rect(a - 0.2, h0 - 0.2, b + 0.2, h0 + 0.02))


def faces_of(cx, cy, w, d, a):
    """A w x d box's four faces about (cx, cy), turned by a: (x, y, nx, ny, width). Face 0 looks along -y turned."""
    ex, ey = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    return [(cx - ey[0] * d / 2, cy - ey[1] * d / 2, -ey[0], -ey[1], w),
            (cx + ex[0] * w / 2, cy + ex[1] * w / 2, ex[0], ex[1], d),
            (cx + ey[0] * d / 2, cy + ey[1] * d / 2, ey[0], ey[1], w),
            (cx - ex[0] * w / 2, cy - ex[1] * w / 2, -ex[0], -ex[1], d)]


def box_pts(cx, cy, w, d, a):
    c, s_ = math.cos(a), math.sin(a)
    return [(cx + c * u - s_ * v, cy + s_ * u + c * v) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]


def block(role, cx, cy, w, d, a, z0, z1, t, bands=None, skinned=(True, True, True, True), core=None):
    """A block of masonry whose skinned faces are real walls t thick, pierced by their openings: bands maps a face
    to its storeys [(zb, zt, holes)], from z0 to z1. The core behind stands back t on those faces."""
    bands = bands or {}
    ins = [t if s_ else 0.0 for s_ in skinned]
    u0, u1, v0, v1 = -w / 2 + ins[3], w / 2 - ins[1], -d / 2 + ins[0], d / 2 - ins[2]
    c, s_ = math.cos(a), math.sin(a)
    K.solid(core or role, [(cx + c * u - s_ * v, cy + s_ * u + c * v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], z0, z1 - 0.03)
    F = faces_of(cx, cy, w, d, a)
    for i, (fx, fy, nx, ny, W) in enumerate(F):
        if not skinned[i]:
            continue
        nxt, prv = skinned[(i + 1) % 4], skinned[(i - 1) % 4]
        if i % 2 == 0:
            lo, hi = -W / 2 - (0.0 if prv else 0.01), W / 2 + (0.0 if nxt else 0.01)
        else:
            lo, hi = -W / 2 + (t + 0.07 if prv else -0.01), W / 2 - (t + 0.07 if nxt else -0.01)
        for zb, zt, holes in bands.get(i, [(z0, z1, [])]):
            skin(role, fx, fy, nx, ny, lo, hi, zb, zt, holes, t)
            for h in holes:
                fill(fx, fy, nx, ny, t, h)
    return F


def poly_block(role, outline, z0, z1, t, bands=None):
    """A convex block of masonry (no right-angled corners) whose every face is a wall t thick: bands maps an edge's
    index to its storeys [(zb, zt, holes)]."""
    bands = bands or {}
    K.solid(role, offset_outline(outline, -t), z0, z1 - 0.03)
    n = len(outline)
    for i in range(n):
        (ax, ay), (bx, by) = outline[i], outline[(i + 1) % n]
        L = math.hypot(bx - ax, by - ay)
        nx, ny = (by - ay) / L, -(bx - ax) / L
        mx, my = (ax + bx) / 2, (ay + by) / 2
        cx_ = sum(p[0] for p in outline) / n
        cy_ = sum(p[1] for p in outline) / n
        if (mx - cx_) * nx + (my - cy_) * ny < 0:
            nx, ny = -nx, -ny
        for zb, zt, holes in bands.get(i, [(z0, z1, [])]):
            skin(role, mx, my, nx, ny, -L / 2, L / 2, zb, zt, holes, t)
            for h in holes:
                fill(mx, my, nx, ny, t, h)


def sector(role, cx, cy, r0, r1, a0, a1, z0, z1):
    """Masonry between radii r0 and r1 from bearing a0 to a1 (radians)."""
    n = max(2, int(math.ceil((a1 - a0) / (2 * math.pi / 48))))
    outer = [(cx + r1 * math.cos(a0 + (a1 - a0) * k / n), cy + r1 * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    inner = [(cx + r0 * math.cos(a0 + (a1 - a0) * k / n), cy + r0 * math.sin(a0 + (a1 - a0) * k / n)) for k in reversed(range(n + 1))]
    K.solid(role, outer + inner, z0, z1)


def round_shell(role, cx, cy, r, t, z0, z1, holes=(), glass=False):
    """A round wall t thick on its core, pierced by square-headed openings (bearing in degrees, w, h0, h1)."""
    K.solid(role, circle(cx, cy, r - t, 40), z0, z1 - 0.03)
    spans = sorted((math.radians(b) - w / 2 / r, math.radians(b) + w / 2 / r, h0, h1) for b, w, h0, h1 in holes)
    if not spans:
        sector(role, cx, cy, r - t - 0.06, r, 0.0, math.pi, z0, z1)
        sector(role, cx, cy, r - t - 0.06, r, math.pi, 2 * math.pi, z0, z1)
        return
    cur = spans[0][0]
    for a0, a1, h0, h1 in spans:
        if a0 > cur + 1e-4:
            sector(role, cx, cy, r - t - 0.06, r, cur, a0, z0, z1)
        sector(role, cx, cy, r - t - 0.06, r, a0, a1, z0, h0)
        sector(role, cx, cy, r - t - 0.06, r, a0, a1, h1, z1)
        if glass:
            am = (a0 + a1) / 2
            c, s_ = math.cos(am), math.sin(am)
            K.relief('glass', cx + (r - t) * c, cy + (r - t) * s_, c, s_, -0.04, 0.05, rect(-(a1 - a0) * r / 2 + 0.05, h0, (a1 - a0) * r / 2 - 0.05, h1))
        cur = a1
    end = spans[0][0] + 2 * math.pi
    if end > cur + 1e-4:
        mid = (cur + end) / 2
        sector(role, cx, cy, r - t - 0.06, r, cur, mid, z0, z1)
        sector(role, cx, cy, r - t - 0.06, r, mid, end, z0, z1)


def frustum(role, outline, z0, z1, out):
    """A battered base: the outline at z1, spreading `out` metres wider at z0."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(x, y, z0)) for x, y in offset_outline(outline, out)], [bm.verts.new(PL.p(x, y, z1)) for x, y in outline])


def crown(outline, zt, ring=1.0, corbels=False, role='wallS'):
    """A tower's or fort's top: a moulding, the parapet round it (on corbels, standing out, when asked) and its merlons."""
    if corbels:
        n = len(outline)
        for i in range(n):
            (ax, ay), (bx, by) = outline[i], outline[(i + 1) % n]
            L = math.hypot(bx - ax, by - ay)
            m = max(1, int(L / 1.3))
            ang = math.atan2(by - ay, bx - ax)
            nx, ny = math.sin(ang), -math.cos(ang)
            cx_, cy_ = sum(p[0] for p in outline) / n, sum(p[1] for p in outline) / n
            if ((ax + bx) / 2 - cx_) * nx + ((ay + by) / 2 - cy_) * ny < 0:
                nx, ny = -nx, -ny
            for j in range(m):
                q = (j + 0.5) / m
                px, py = ax + (bx - ax) * q, ay + (by - ay) * q
                K.side_prism('trim', px, py, nx, ny, 0.5, [(-0.3, zt - 1.1), (0.15, zt - 1.1), (0.6, zt - 0.3), (0.6, zt + 0.05), (-0.3, zt + 0.05)])
        K.band(role, offset_outline(outline, -ring), zt, zt + 1.6, ring + 0.6)
        K.band('trim', offset_outline(outline, 0.6), zt + 1.5, zt + 1.75, 0.12)
        K.merlons(offset_outline(outline, 0.6 - ring / 2 - 0.3), zt + 1.75, closed=True, w=1.5, h=1.5, step=2.7, depth=ring * 0.9, role=role)
    else:
        K.band('trim', outline, zt - 0.55, zt - 0.15, 0.22)
        K.band(role, offset_outline(outline, -ring), zt - 0.1, zt + 1.3, ring)
        K.merlons(offset_outline(outline, -ring / 2), zt + 1.3, closed=True, w=1.5, h=1.5, step=2.7, depth=ring * 0.9, role=role)


def visible(nx, ny):
    return nx * CAM[0] + ny * CAM[1] > 0.12


# ------------------------------------------------------------------ the city walls: their run, walk, parapets and merlons
EDGE_Z = []
for k, ((ax, ay), (bx, by)) in enumerate(EDGES):
    land = k in LAND_EDGES
    nx, ny = NORMALS[k]
    ends = []
    for px, py in ((ax, ay), (bx, by)):
        zw = tg(py) + (11.0 if land else 8.0)
        if land:
            og = h_m(px + nx * 8.0, py + ny * 8.0)
            zbot = min(tg(py), og) - 3.0
            zs = min(og + 3.5, zw - 4.0)
        else:
            zbot, zs = -4.0, 4.0
        ends.append((zw, zbot, zs))
    EDGE_Z.append(ends)


def mitre(k_prev, k_next):
    (ax, ay), (bx, by) = NORMALS[k_prev], NORMALS[k_next]
    dot = ax * bx + ay * by
    return (ax + bx) / (1.0 + dot), (ay + by) / (1.0 + dot)


def run(role, a, b, ma, mb, sec_a, sec_b):
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(a[0] - ma[0] * u, a[1] - ma[1] * u, z)) for u, z in sec_a],
              [bm.verts.new(PL.p(b[0] - mb[0] * u, b[1] - mb[1] * u, z)) for u, z in sec_b])


WALK = []                                              # spots along the walk for people
for k, (a, b) in enumerate(EDGES):
    land = k in LAND_EDGES
    T = 5.5 if land else 4.0
    nx, ny = NORMALS[k]
    ma, mb = mitre(k - 1, k), mitre(k, (k + 1) % NW)
    secs, walks, cords = [], [], []
    for zw, zbot, zs in EDGE_Z[k]:
        sc = 2.4 if not land else 1.8
        secs.append([(-sc, zbot), (0.0, zs), (0.0, zw + 1.3), (1.1, zw + 1.3), (1.1, zw), (T - 0.5, zw), (T - 0.5, zw + 0.9), (T, zw + 0.9), (T, zbot)])
        walks.append([(1.15, zw - 0.1), (T - 0.55, zw - 0.1), (T - 0.55, zw + 0.08), (1.15, zw + 0.08)])
        cords.append([(0.1, zs - 0.28), (-0.25, zs - 0.22), (-0.42, zs), (-0.25, zs + 0.22), (0.1, zs + 0.28)])
    run('wallS', a, b, ma, mb, *secs)
    run('walk', a, b, ma, mb, *walks)
    run('trim', a, b, ma, mb, *cords)
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    (zwa, _, _), (zwb, _, _) = EDGE_Z[k]
    m = int(L / 2.9)
    for j in range(m):
        q = (j + 0.5) / m
        if q * L < 6.0 or (1 - q) * L < 6.0:          # the towers stand at the ends
            continue
        px, py = a[0] + (b[0] - a[0]) * q - nx * 0.55, a[1] + (b[1] - a[1]) * q - ny * 0.55
        zw = zwa + (zwb - zwa) * q
        K.turned_box('wallS', px, py, 1.7, 1.1, zw + 0.8, zw + 2.8, ang)
    for q in (0.3, 0.55, 0.8):
        WALK.append((a[0] + (b[0] - a[0]) * q - nx * (T / 2 + 0.3), a[1] + (b[1] - a[1]) * q - ny * (T / 2 + 0.3), zwa + (zwb - zwa) * q + 0.08, k))


def vertex_z(k):
    (zw0, zb0, zs0), (zw1, zb1, zs1) = EDGE_Z[k - 1][1], EDGE_Z[k][0]
    return max(zw0, zw1), min(zb0, zb1), max(zs0, zs1)


def bisector(k):
    (ax, ay), (bx, by) = NORMALS[k - 1], NORMALS[k]
    L = math.hypot(ax + bx, ay + by)
    return (ax + bx) / L, (ay + by) / L


def square_tower(k, size=10.0, extra=5.0, out=0.3, depth=None):
    x, y = WALL[k]
    bx, by = bisector(k)
    d = depth or size
    cx, cy = x + bx * d * out, y + by * d * out
    a = math.atan2(bx, -by)
    zw, zbot, zs = vertex_z(k)
    zt = zw + extra
    ol = box_pts(cx, cy, size, d, a)
    frustum('wallS', ol, zbot, zs, 1.4)
    K.band('trim', ol, zs - 0.25, zs + 0.25, 0.35)
    mid = zs + (zt - zs) * 0.45
    bands = {}
    for i, (fx, fy, nx, ny, W) in enumerate(faces_of(cx, cy, size, d, a)):
        if visible(nx, ny):
            lower = [(0.0, 1.0, mid - 2.4, mid - 1.4, 'rect', 'gun')] if mid - zs > 4.0 else []
            bands[i] = [(zs - 0.5, mid, lower), (mid, zt, [(0.0, 0.7, zt - 6.0, zt - 4.0, 'rect', 'slit')] if zt - mid > 7.0 else [])]
    block('wallS', cx, cy, size, d, a, zs - 0.5, zt, 0.6, bands)
    crown(ol, zt)
    return cx, cy, zt


def round_tower(cx, cy, r, zbot, zs, zt, holes, batter=1.5, corbels=False, cord=True):
    ol = circle(cx, cy, r, 40)
    if batter:
        frustum('wallS', ol, zbot, zs, batter)
    if cord:
        K.band('trim', ol, zs - 0.25, zs + 0.25, 0.35)
    round_shell('wallS', cx, cy, r, 0.7, zs - 0.5, zt, holes)
    crown(ol, zt, ring=1.1, corbels=corbels)


# the towers on the walls' corners
for k, size, extra in ((1, 10.0, 5.0), (2, 11.0, 6.0), (3, 10.0, 5.0), (4, 13.0, 6.0), (6, 9.0, 4.0), (7, 9.0, 4.0), (9, 11.0, 5.0),
                       (11, 11.0, 5.0), (13, 10.0, 5.0), (17, 11.0, 5.0)):
    square_tower(k, size, extra)
for k, r in ((10, 7.0), (12, 7.5), (14, 7.0)):
    x, y = WALL[k]
    bx, by = bisector(k)
    zw, zbot, zs = vertex_z(k)
    cx, cy = x + bx * r * 0.45, y + by * r * 0.45
    b0 = math.degrees(math.atan2(CAM[1], CAM[0]))
    round_tower(cx, cy, r, zbot, zs, zw + 4.5, [(b0 + dd, 0.8, zw - 1.5, zw + 0.5) for dd in (-35, 0, 35)])

# Minčeta: its great battered drum, the corbelled parapet, the round crown standing on it
MX, MY = -92.0, 116.0
mg = tg(112.0)
B0 = math.degrees(math.atan2(CAM[1], CAM[0]))
round_tower(MX, MY, 12.5, mg - 9.0, mg + 9.0, mg + 21.0, [(B0 + dd, 0.8, mg + 13.0, mg + 15.6) for dd in (-60, -25, 10, 45)], batter=3.2,
            corbels=True)
K.band('trim', circle(MX, MY, 12.5, 40), mg + 15.6, mg + 16.0, 0.25)
round_tower(MX, MY, 6.2, mg + 18.0, mg + 18.0, mg + 32.0, [(B0 + dd, 0.9, mg + 25.0, mg + 27.0) for dd in (-50, 0, 50)], batter=0, corbels=True,
            cord=False)

# Fort Bokar's drum on the sea at the south-west corner
round_tower(-123.0, -50.0, 9.5, -4.0, 4.5, 14.5, [(B0 + dd, 1.1, 8.0, 9.2) for dd in (-75, -40, -5, 30, 65)], batter=2.2, corbels=True)

# the Pile gate: its tower with the arched gateway, a niche over it, the bridge across the dry moat
PX, PY = -131.0, 6.0
pile_ol = box_pts(PX, PY, 13.0, 12.0, math.pi / 2)
frustum('wallS', pile_ol, -2.0, 3.0, 1.0)
K.band('trim', pile_ol, 2.75, 3.25, 0.3)
GATE = (0.0, 4.2, 4.2, 7.4, 'round', 'arch')
block('wallS', PX, PY, 13.0, 12.0, math.pi / 2, 2.5, 18.0, 2.2, {2: [(2.5, 9.8, [GATE]), (9.8, 18.0, [(0.0, 1.4, 11.2, 13.0, 'round', 'arch')])]})
crown(pile_ol, 18.0)
K.relief('shade', PX - 6.0 + 2.2, PY, -1.0, 0.0, -0.08, 0.02, [(-2.08, 4.2), (2.08, 4.2)] + list(reversed(head(0.0, 4.16, 7.4, 'round'))))
frame(PX - 6.0, PY, -1.0, 0.0, 0.0, 4.2, 4.2, 7.4, 'round', b=0.45, proud=0.25, sill=False)
frame(PX - 6.0, PY, -1.0, 0.0, 0.0, 1.4, 11.2, 13.0, 'round', b=0.3, proud=0.15)
BX0, BX1 = -137.2, -150.0
skin('wallS', (BX0 + BX1) / 2, PY - 3.0, 0.0, -1.0, -6.4, 6.4, -1.0, 3.95, [(1.4, 6.4, -1.0, 0.6, 'round', 'arch')], 5.94)
K.box('walk', BX1 - 0.5, PY - 2.9, BX0 + 0.3, PY + 2.9, 3.9, 4.25)
for s_ in (-1, 1):
    K.box('wallS', BX1 - 0.5, PY + s_ * 3.0 - 0.35, BX0 + 0.3, PY + s_ * 3.0 + 0.35, 4.1, 5.1)
    K.box('trim', BX1 - 0.6, PY + s_ * 3.0 - 0.45, BX0 + 0.3, PY + s_ * 3.0 + 0.45, 5.1, 5.35)

# ------------------------------------------------------------------ Fort Lovrijenac on its rock across the cove
LX, LY = LOVRO


def rock_h(x, y):
    dx, dy = (x - LX) / 16.0, (y - LY) / 16.5
    rr = math.hypot(dx, dy) * (1.0 + 0.1 * _nz(x * 0.13, y * 0.13, 4.0))
    main = 14.0 * (1.0 - smooth((rr - 0.45) / 0.55))
    h = main + 1.6 * _nz(x * 0.3, y * 0.3, 7.0) + 0.7 * _nz(x * 0.8, y * 0.8, 9.0) - 2.5
    return h if rim_r(x, y) < REACH_M - 7.0 else -3.0


RV, RF = [], []
GX = [LX - 18.0 + 0.8 * i for i in range(46)]
GY = [LY - 18.4 + 0.8 * j for j in range(47)]
idx = {}
for i, x in enumerate(GX):
    for j, y in enumerate(GY):
        idx[i, j] = len(RV)
        RV.append((*PL.xy(x, y), G + max(-3.0, rock_h(x, y)) * S))
for i in range(len(GX) - 1):
    for j in range(len(GY) - 1):
        q = (idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1])
        if max(RV[v][2] for v in q) > G - 1.5 * S and all(rim_r(GX[i + a_], GY[j + b_]) < REACH_M - 4.0 for a_ in (0, 1) for b_ in (0, 1)):
            RF.append(q)
used = sorted({v for f in RF for v in f})
remap = {v: k for k, v in enumerate(used)}
_mesh('lovrijenacRock', [RV[v] for v in used], [[remap[v] for v in f] for f in RF], [ROCK], smooth=False)

LO = [(LX + 0.85 * dx, LY + 0.85 * dy) for dx, dy in ((-10.0, -4.0), (-2.0, -13.0), (10.0, -9.0), (10.0, 8.0), (-3.0, 10.0))]
frustum('wallS', LO, 0.0, 19.5, 2.2)
K.band('trim', LO, 19.25, 19.75, 0.35)
lbands = {}
for i in range(len(LO)):
    (ax, ay), (bx, by) = LO[i], LO[(i + 1) % len(LO)]
    L = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / L, -(bx - ax) / L
    if (ax + bx) / 2 * nx + (ay + by) / 2 * ny - (LX * nx + LY * ny) < 0:
        nx, ny = -nx, -ny
    if visible(nx, ny):
        lbands[i] = [(19.0, 25.5, [(u, 1.2, 21.6, 22.8, 'rect', 'gun') for u in (-L / 4, L / 4)]),
                     (25.5, 33.5, [(u, 1.1, 27.5, 29.2, 'round', 'church') for u in (-L / 3, 0.0, L / 3)])]
poly_block('wallS', LO, 19.0, 33.5, 0.8, lbands)
crown(LO, 33.5, ring=1.2, corbels=True)
LI = offset_outline(LO, -4.6)
poly_block('wallS', LI, 31.0, 39.0, 0.6)
crown(LI, 39.0, ring=0.9)

# ------------------------------------------------------------------ St John's Fortress over the port, the Revelin by the Ploče gate
SJ = [(98.0, -44.0), (112.0, -41.0), (124.0, -47.0), (130.0, -60.0), (124.0, -72.0), (110.0, -76.0), (98.0, -66.0)]


def fort(ol, z0, zs, zt, t=0.7, gun=True, corbels=False):
    frustum('wallS', ol, z0, zs, 2.0)
    K.band('trim', ol, zs - 0.25, zs + 0.25, 0.35)
    cx_, cy_ = sum(p[0] for p in ol) / len(ol), sum(p[1] for p in ol) / len(ol)
    bands = {}
    for i in range(len(ol)):
        (ax, ay), (bx, by) = ol[i], ol[(i + 1) % len(ol)]
        L = math.hypot(bx - ax, by - ay)
        nx, ny = (by - ay) / L, -(bx - ax) / L
        if ((ax + bx) / 2 - cx_) * nx + ((ay + by) / 2 - cy_) * ny < 0:
            nx, ny = -nx, -ny
        if visible(nx, ny) and L > 6.0:
            n = max(1, int(L / 6.0))
            us = [-L / 2 + L * (j + 0.5) / n for j in range(n)]
            mid = zs + (zt - zs) * 0.5
            bands[i] = [(zs - 0.5, mid, [(u, 1.1, zs + 2.0, zs + 3.1, 'rect', 'gun') for u in us] if gun else []),
                        (mid, zt, [(u, 0.8, zt - 4.5, zt - 2.6, 'rect', 'slit') for u in us])]
    poly_block('wallS', ol, zs - 0.5, zt, t, bands)
    crown(ol, zt, ring=1.1, corbels=corbels)


fort(SJ, -4.0, 5.0, 19.0, corbels=True)
square_x, square_y = 105.0, -52.0
sjt = box_pts(square_x, square_y, 10.0, 10.0, 0.12)
blk_b = {}
for i, (fx, fy, nx, ny, W) in enumerate(faces_of(square_x, square_y, 10.0, 10.0, 0.12)):
    if visible(nx, ny):
        blk_b[i] = [(17.0, 21.5, []), (21.5, 28.0, [(0.0, 0.8, 23.0, 25.2, 'round', 'church')])]
block('wallS', square_x, square_y, 10.0, 10.0, 0.12, 17.0, 28.0, 0.6, blk_b)
crown(sjt, 28.0)

RV_ = [(102.0, 74.0), (124.0, 68.0), (136.0, 84.0), (127.0, 99.0), (106.0, 96.0)]
rg = min(h_m(x, y) for x, y in RV_)
fort(RV_, rg - 3.0, rg + 4.0, rg + 15.0)

# ------------------------------------------------------------------ the old port: its quay, the Kaše breakwater, boats
K.solid('walk', [(100.0, 53.0), (107.5, 53.0), (108.6, -14.0), (112.5, -40.5), (106.0, -42.5), (100.6, -14.0)], -1.5, 1.3)


def offset_line(pts, off):
    """A polyline moved `off` metres to its left (right when negative), its corners mitred."""
    out = []
    for k, (x, y) in enumerate(pts):
        ns = []
        if k > 0:
            dx, dy = x - pts[k - 1][0], y - pts[k - 1][1]
            ns.append((-dy / math.hypot(dx, dy), dx / math.hypot(dx, dy)))
        if k < len(pts) - 1:
            dx, dy = pts[k + 1][0] - x, pts[k + 1][1] - y
            ns.append((-dy / math.hypot(dx, dy), dx / math.hypot(dx, dy)))
        nx, ny = sum(n[0] for n in ns), sum(n[1] for n in ns)
        nl = math.hypot(nx, ny)
        dot = ns[0][0] * ns[-1][0] + ns[0][1] * ns[-1][1]
        f = off / math.sqrt((1.0 + dot) / 2.0)
        out.append((x + nx / nl * f, y + ny / nl * f))
    return out


KASE = [(120.0, 60.0), (136.0, 46.0), (145.0, 24.0), (146.0, 2.0), (141.0, -12.0)]
kl, kr = offset_line(KASE, 3.4), offset_line(KASE, -3.4)
ex_, ey_ = KASE[-1]
aL = math.atan2(kl[-1][1] - ey_, kl[-1][0] - ex_)
tip = [(ex_ + 3.4 * math.cos(aL - math.pi * k / 8), ey_ + 3.4 * math.sin(aL - math.pi * k / 8)) for k in range(1, 8)]
K.solid('walk', kl + tip + list(reversed(kr)), -2.0, 2.2)
K.solid('wallS', offset_line(KASE[:-1], 3.45) + list(reversed(offset_line(KASE[:-1], 2.6))), 2.0, 3.4)
K.solid('trim', offset_line(KASE[:-1], 3.55) + list(reversed(offset_line(KASE[:-1], 2.5))), 3.4, 3.62)


def boat(x, y, a, L, hull, cabin=True, canopy=False):
    """A boat afloat: its pointed hull, a band along the gunwale, the deck, a little wheelhouse or a canopy."""
    c, s_ = math.cos(a), math.sin(a)
    W = L * 0.33

    def tr(pts):
        return [(x + c * u - s_ * v, y + s_ * u + c * v) for u, v in pts]
    hl = [(-L / 2, -W * 0.36), (-L / 2 + 0.5, -W / 2), (L * 0.22, -W / 2), (L / 2, 0.0), (L * 0.22, W / 2), (-L / 2 + 0.5, W / 2), (-L / 2, W * 0.36)]
    K.solid(hull, tr(hl), -0.6, 0.72)
    K.solid('sash' if hull != 'hull' else 'hullB', tr(offset_outline(hl, 0.04)), 0.5, 0.8)
    K.solid('deck', tr(offset_outline(hl, -0.22)), 0.6, 0.76)
    if canopy:
        for pu, pv in ((-L * 0.3, -W * 0.36), (L * 0.1, -W * 0.36), (-L * 0.3, W * 0.36), (L * 0.1, W * 0.36)):
            K.solid('sash', tr([(pu - 0.06, pv - 0.06), (pu + 0.06, pv - 0.06), (pu + 0.06, pv + 0.06), (pu - 0.06, pv + 0.06)]), 0.7, 2.6)
        K.solid('canvas', tr([(-L * 0.34, -W * 0.44), (L * 0.14, -W * 0.44), (L * 0.14, W * 0.44), (-L * 0.34, W * 0.44)]), 2.55, 2.75)
    elif cabin:
        K.solid('sash', tr([(-L * 0.3, -W * 0.3), (-L * 0.02, -W * 0.3), (-L * 0.02, W * 0.3), (-L * 0.3, W * 0.3)]), 0.7, 2.1)
        K.solid('deck', tr([(-L * 0.33, -W * 0.36), (L * 0.01, -W * 0.36), (L * 0.01, W * 0.36), (-L * 0.33, W * 0.36)]), 2.08, 2.22)


for x, y, a, L, hull, kind in ((114.0, 30.0, 1.5, 8.0, 'hull', 'cabin'), (131.0, 38.0, -1.15, 8.0, 'hull', 'cabin'), (133.0, 25.0, 1.5, 7.0, 'hullB', 'open'),
                               (132.0, 12.0, -1.6, 9.0, 'hullG', 'cabin'), (131.0, -2.0, 1.4, 12.0, 'hull', 'canopy'), (158.0, 32.0, 0.5, 10.0, 'hull', 'canopy'),
                               (157.0, 12.0, -0.3, 7.0, 'hullB', 'cabin'), (150.0, -28.0, 2.0, 9.0, 'hull', 'canopy'), (139.0, -36.0, 0.6, 6.0, 'hullG', 'open'),
                               (-136.0, -24.0, 1.3, 6.0, 'hullB', 'open'), (-142.0, -8.0, 0.2, 7.0, 'hull', 'cabin')):
    boat(x, y, a, L, hull, cabin=kind == 'cabin', canopy=kind == 'canopy')


# ------------------------------------------------------------------ roofs and houses
def cap(m, z):
    """The ridge tiles' rounded profile across a ridge at (m, z)."""
    return [(m - 0.27, z - 0.1), (m + 0.27, z - 0.1), (m + 0.21, z + 0.08), (m + 0.08, z + 0.17), (m - 0.08, z + 0.17), (m - 0.21, z + 0.08)]


def roof_over(x0, y0, x1, y1, ze, along, tone, wall, s=0.49, ov=0.45, og=0.3, th=0.22, courses=4):
    """A tiled gable roof over a rectangle, its ridge along x or y: courses of tiles stepping down its slopes, the
    eaves standing out ov, the verges og over the gables, the ridge tiles along the top, the stone gables under it.
    Returns the ridge's height."""
    if along == 'x':
        a0, a1, m = y0 - ov, y1 + ov, (y0 + y1) / 2
    else:
        a0, a1, m = x0 - ov, x1 + ov, (x0 + x1) / 2
    z0 = ze + 0.05
    z1 = z0 + (m - a0) * s
    prof = coursed_profile(a0, a1, z0, m, z1, courses, lip=0.07) + [(a1, z0 - th), (m, z1 - th), (a0, z0 - th)]
    gab = [(a0 + ov, ze + 0.1), (a1 - ov, ze + 0.1), (m, z1 - th + 0.08)]
    if along == 'x':
        K.prism_x(f'rx{tone}', x0 - og, x1 + og, prof)
        K.prism_x(wall, x0 + 0.02, x1 - 0.02, gab)
        K.prism_x('ridge', x0 - og - 0.06, x1 + og + 0.06, cap(m, z1))
    else:
        K.prism_y(f'ry{tone}', y0 - og, y1 + og, prof)
        K.prism_y(wall, y0 + 0.02, y1 - 0.02, gab)
        K.prism_y('ridge', y0 - og - 0.06, y1 + og + 0.06, cap(m, z1))
    return z1


def lean_to(x0, x1, yo, yi, ze, rise, tone, ov=0.45, th=0.22, courses=3):
    """A lean-to roof along x from its eaves over yo up to a wall at yi."""
    sgn = 1.0 if yo > yi else -1.0
    a = yo + sgn * ov
    z0, z1 = ze + 0.05, ze + 0.05 + rise
    pts = [(a, z0 - th), (a, z0)]
    for i in range(courses):
        t0, t1 = i / courses, (i + 1) / courses
        pts.append((a + (yi - a) * t0, z0 + (z1 - z0) * t0 + 0.07))
        pts.append((a + (yi - a) * t1, z0 + (z1 - z0) * t1))
    pts.append((yi, z1 - th))
    K.prism_x(f'rx{tone}', x0, x1, pts)


def house(x0, y0, x1, y1, storeys, tone, rtone, along='x', west=False, shop=False, chim=False, lift=0.0, gfun=None):
    """A stone house of the town: its walls real masonry with every window and door a recess in them (stone frames
    and sills, green shutters, casements, doors under arches), a cornice under the eaves, a tiled roof."""
    role = f'h{tone}'
    w, d = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    gfun = gfun or town_g
    zg = gfun(cx, y0)
    zlow = min(gfun(x0, y0), gfun(x1, y1), gfun(x0, y1), gfun(x1, y0)) - 2.0
    gf = 4.2 if shop else 3.9
    ze = zg + gf + 3.3 * (storeys - 1) + 0.5 + lift
    t = 0.45
    cols = max(1, int(w / 2.8))
    pitch = w / cols
    us = [-w / 2 + pitch * (k + 0.5) for k in range(cols)]
    ground = []
    if shop:
        ground = [(u, min(2.1, pitch - 0.8), zg, zg + 2.4, 'round', 'shop') for u in us]
    else:
        dk = rng.randrange(cols)
        for k, u in enumerate(us):
            if k == dk:
                ground.append((u, 1.4, zg, zg + 2.1, 'round', 'door') if rng.random() < 0.6 else (u, 1.2, zg, zg + 2.4, 'rect', 'door'))
            else:
                ground.append((u, 0.8, zg + 1.4, zg + 2.5, 'rect', 'win'))
    south = [(zlow, zg + gf, ground)]
    wcols = max(1, int((d - 1.5) / 3.0))
    wus = [-d / 2 + 0.6 + (d - 1.6 - t) * (k + 0.5) / wcols for k in range(wcols)]
    westb = [(zlow, zg + gf, [(u, 0.8, zg + 1.4, zg + 2.5, 'rect', 'win') for u in wus] if west else [])]
    for f in range(1, storeys):
        z = zg + gf + 3.3 * (f - 1)
        top = f == storeys - 1
        ww, hh = (1.0, 1.45) if top else (1.1, 1.65)
        south.append((z, z + 3.3, [(u, ww, z + 0.85, z + 0.85 + hh, 'rect', 'open' if (pitch >= 2.95 and rng.random() < 0.3) else 'win') for u in us]))
        westb.append((z, z + 3.3, [(u, 1.0, z + 0.85, z + 0.85 + hh, 'rect', 'win') for u in wus]))
    zf = zg + gf + 3.3 * (storeys - 1)
    south.append((zf, ze + 0.15, []))
    westb.append((zf, ze + 0.15, []))
    block(role, cx, cy, w, d, 0.0, zlow, ze + 0.15, t, {0: south, 3: westb}, (True, False, False, True))
    K.relief('trim', cx, y0, 0.0, -1.0, -0.05, 0.26, rect(-w / 2, ze - 0.35, w / 2, ze + 0.1))
    K.relief('trim', cx, y0, 0.0, -1.0, -0.05, 0.08, rect(-w / 2, zg + gf - 0.1, w / 2, zg + gf + 0.1))
    K.relief('trim', x0, cy, -1.0, 0.0, -0.05, 0.26, rect(-d / 2, ze - 0.35, d / 2 + 0.26, ze + 0.09))
    zr = roof_over(x0, y0, x1, y1, ze, along, rtone, role)
    if chim:
        if along == 'x':
            K.chimney(x0 + min(1.6, w * 0.25), cy + 1.1, zr - 1.4, 2.6, 0.9, role, 'trim')
        else:
            K.chimney(cx + 1.1, y1 - min(1.8, d * 0.25), zr - 1.4, 2.6, 0.9, role, 'trim')
    return ze


# ------------------------------------------------------------------ the town's rows of houses, either side of the Stradun
EXCL = [(-140.0, -26.0, -104.0, 13.0), (-103.0, -1.0, -62.0, 19.0), (-102.0, 18.0, -62.0, 49.0), (34.0, -26.0, 66.0, 30.0),
        (62.0, 1.0, 92.0, 30.0), (64.0, -9.0, 80.0, 2.0), (38.0, -50.0, 70.0, -22.0), (56.0, -84.0, 96.0, -50.0), (30.0, -118.0, 98.0, -82.0),
        (88.0, -82.0, 114.0, -36.0)]
EXCL_C = [(MX, MY, 22.0), (-123.0, -50.0, 15.0)]


def free(x0, y0, x1, y1):
    for ex0, ey0, ex1, ey1 in EXCL:
        if x0 < ex1 + 1.0 and x1 > ex0 - 1.0 and y0 < ey1 + 1.0 and y1 > ey0 - 1.0:
            return False
    for cx_, cy_, r_ in EXCL_C:
        if math.hypot(max(x0 - cx_, 0, cx_ - x1), max(y0 - cy_, 0, cy_ - y1)) < r_:
            return False
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    return all(outside_d(px, py) < -10.0 for px, py in ((x0, y0), (x1, y0), (x1, y1), (x0, y1), (xm, y0), (xm, y1), (x0, ym), (x1, ym)))


LANES_N = [-84.0, -58.0, -34.0, -10.0, 13.0, 36.0, 60.0, 82.0]
LANES_S = [-88.0, -64.0, -40.0, -17.0, 6.0, 29.0, 52.0, 76.0]
HOUSES = []


def fill_row(ya, depth, lanes, shop=False, along_p=0.3, stor=(3, 4), facing_n=False):
    """A row of houses whose south faces stand on y = ya, broken by lanes, kept off the walls and the landmarks."""
    xs = [-136.0 + 0.5 * k for k in range(500)]
    ok = [free(x, ya, x + 0.5, ya + depth) and all(abs(x + 0.25 - L) > 2.2 for L in lanes) for x in xs]
    runs, start = [], None
    for x, good in zip(xs, ok):
        if good and start is None:
            start = x
        if not good and start is not None:
            runs.append((start, x))
            start = None
    if start is not None:
        runs.append((start, xs[-1]))
    for xa, xb in runs:
        if xb - xa < 6.0:
            continue
        x = xa
        prev = None
        first = True
        while xb - x >= 6.0:
            w = rng.uniform(7.0, 10.5)
            if xb - x - w < 6.5:
                w = xb - x
            st = rng.choice(stor)
            along = 'y' if (not shop and w < 9.5 and rng.random() < along_p) else 'x'
            sgn = 1 if (len(HOUSES) % 2) else -1                      # neighbours never share a face's plane
            jy = (0.12 + 0.22 * rng.random()) * sgn
            jb = (0.2 + 0.6 * rng.random()) * -sgn
            if facing_n:
                y0, y1 = ya + jb, ya + depth - (0.12 + 0.22 * rng.random())
            else:
                y0, y1 = ya + (abs(jy) if shop else jy), ya + depth + jb
            HOUSES.append(dict(x0=x, y0=y0, x1=x + w, y1=y1, storeys=st, tone=rng.randrange(4), rtone=rng.choice((0, 0, 1, 2, 2, 3, 4, 5, 6)),
                               along=along, west=first, shop=shop, chim=rng.random() < 0.4, lift=sgn * (0.15 + 0.25 * rng.random())))
            first = False
            x += w


ya = STR1
k = 0
while ya < 135.0:
    dep = 12.0 if k == 0 else rng.uniform(10.0, 12.0)
    fill_row(ya, dep, LANES_N if k else [L for L in LANES_N if abs(L) < 70], shop=k == 0, stor=(3,) if k == 0 else (3, 4, 4))
    ya += dep + (4.5 if k else 5.0)
    k += 1
yb = STR0
k = 0
while yb > -170.0:
    dep = 12.0 if k == 0 else rng.uniform(10.0, 12.0)
    fill_row(yb - dep, dep, LANES_S, stor=(3,) if k == 0 else (3, 3, 4), facing_n=k == 0)
    yb -= dep + 4.5
    k += 1
for h in HOUSES:
    house(**h)


# ------------------------------------------------------------------ helpers for the landmarks inside
def archivolt(x, y, nx, ny, uc, w, zs, b=0.22, proud=0.1, shape='round'):
    """The moulded ring round an arch's head, a hair outside its reveal."""
    K.relief('trim', x, y, nx, ny, -0.05, proud, head(uc, w + 2 * b, zs, shape) + list(reversed(head(uc, w + 0.02, zs, shape))))


def ball_cross(cx, cy, z, r=0.32, h=1.3):
    """A gilt ball and a cross on a dome's or lantern's top."""
    lathe(f'ball{cx:.0f}{cy:.0f}', MATS['gilt'], [(r * math.sin(math.pi * k / 8) * S, r * (1 - math.cos(math.pi * k / 8)) * S) for k in range(9)],
          PL.p(cx, cy, z), segs=16, smooth=True)
    K.box('gilt', cx - 0.07, cy - 0.07, cx + 0.07, cy + 0.07, z + 2 * r - 0.05, z + 2 * r + h)
    K.turned_box('gilt', cx, cy, 0.75, 0.14, z + 2 * r + h * 0.62, z + 2 * r + h * 0.62 + 0.14, -TURN + math.radians(30.0))


def drum_dome(cx, cy, z0, r, hd, rise, nwin=8, dome='lead', role='h2'):
    """A dome on its drum: the drum's windows real openings with glass set in them, pilaster strips between,
    a cornice; the dome itself, its ribs, the lantern with its openings, its little cupola, ball and cross."""
    b0 = math.degrees(math.atan2(CAM[1], CAM[0]))
    holes = [(b0 + 360.0 * (k + 0.5) / nwin, 1.0, z0 + 1.0, z0 + hd - 0.9) for k in range(nwin)]
    round_shell(role, cx, cy, r, 0.5, z0, z0 + hd, holes, glass=True)
    for k in range(nwin):
        a = math.radians(b0 + 360.0 * k / nwin)
        K.relief('trim', cx + r * math.cos(a), cy + r * math.sin(a), math.cos(a), math.sin(a), -0.05, 0.22, rect(-0.3, z0, 0.3, z0 + hd - 0.3))
    for b_, w, h0, h1 in holes:
        a = math.radians(b_)
        K.relief('trim', cx + r * math.cos(a), cy + r * math.sin(a), math.cos(a), math.sin(a), -0.05, 0.2, rect(-0.75, h0 - 0.18, 0.75, h0 + 0.02))
    K.band('trim', circle(cx, cy, r, 40), z0 + hd - 0.4, z0 + hd, 0.45)
    zt = z0 + hd
    R = r + 0.35
    prof = [(R * math.cos(math.radians(a)), rise * math.sin(math.radians(a))) for a in range(0, 80, 8)] + [(0.95, rise * 0.995)]
    lathe(f'dome{cx:.0f}{cy:.0f}', MATS[dome], [(a * S, b * S) for a, b in prof], PL.p(cx, cy, zt), segs=48, smooth=True)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        pts = [PL.p(cx + (pr + 0.06) * math.cos(a), cy + (pr + 0.06) * math.sin(a), zt + pz + 0.04) for pr, pz in prof[:-1]]
        tube(f'rib{cx:.0f}{cy:.0f}{k}', MATS['trim'], pts, 0.13 * S)
    zl = zt + rise * 0.98
    round_shell('trim', cx, cy, 0.95, 0.22, zl, zl + 1.7, [(b0 + 45.0 + 90.0 * k, 0.45, zl + 0.35, zl + 1.35) for k in range(4)])
    K.band('trim', circle(cx, cy, 0.95, 24), zl + 1.55, zl + 1.75, 0.18)
    lathe(f'cup{cx:.0f}{cy:.0f}', MATS[dome], [(1.1 * S, 0.0), (0.95 * S, 0.35 * S), (0.6 * S, 0.7 * S), (0.18 * S, 0.9 * S)], PL.p(cx, cy, zl + 1.75), segs=24,
          smooth=True)
    ball_cross(cx, cy, zl + 2.6, 0.26, 1.1)


def arcade(x, y, nx, ny, half, z0, zt, n, w, zs, t=0.84, cap_role='trim'):
    """An open arcade on a wall's line: n round arches on piers, their capitals standing out both sides."""
    us = [-half + 2 * half * (k + 0.5) / n for k in range(n)]
    skin('h2', x, y, nx, ny, -half - 0.01, half + 0.01, z0 - 1.0, zt, [(u, w, z0 - 0.3, zs, 'round', 'arch') for u in us], t)
    for u in us:
        archivolt(x, y, nx, ny, u, w, zs)
    for k in range(1, n):
        u = -half + 2 * half * k / n
        K.relief(cap_role, x, y, nx, ny, -t - 0.12, 0.14, rect(u - 0.62, zs - 0.42, u + 0.62, zs + 0.02))
        K.relief(cap_role, x, y, nx, ny, -t - 0.1, 0.1, rect(u - 0.55, z0 + 0.2, u + 0.55, z0 + 0.5))
    return us


# ------------------------------------------------------------------ the Stradun, Luža and the Pile square: their paving
K.box('stradun', -106.0, STR0, 34.0, STR1, 2.3, 2.62)
K.box('stradun', 34.0, -26.0, 64.0, 30.0, 2.3, 2.6)
K.box('walk', -122.0, -24.0, -106.0, 6.0, 2.3, 2.66)

# Orlando's column on Luža
K.box('trim', 47.0, -21.0, 49.0, -19.0, 2.4, 3.5)
K.box('trim', 47.2, -20.8, 48.8, -19.2, 3.5, 3.8)
lathe('orlando', MATS['trim'], [(0.36 * S, 0.0), (0.33 * S, 4.4 * S), (0.5 * S, 4.6 * S), (0.5 * S, 4.85 * S)], PL.p(48.0, -20.0, 3.8), segs=16, smooth=True)
K.box('trim', 47.75, -20.2, 48.25, -19.8, 8.65, 9.85)
K.blob('trim', 48.0, -20.0, 10.05, 0.24)

# ------------------------------------------------------------------ Big Onofrio's fountain: sixteen sides, its mascarons, the low dome
OX, OY, OZ = -114.0, -10.0, 2.66
K.solid('walk', circle(OX, OY, 5.9, 16, -TURN), 2.3, OZ + 0.3)
K.solid('walk', circle(OX, OY, 5.35, 16, -TURN), 2.3, OZ + 0.6)
K.solid('h2', circle(OX, OY, 4.6, 16, -TURN), OZ + 0.55, OZ + 3.6)
K.band('trim', circle(OX, OY, 4.6, 16, -TURN), OZ + 0.6, OZ + 0.95, 0.16)
K.band('trim', circle(OX, OY, 4.6, 16, -TURN), OZ + 3.3, OZ + 3.75, 0.36)
for k in range(16):
    a = -TURN + 2 * math.pi * (k + 0.5) / 16
    ap = 4.6 * math.cos(math.pi / 16)
    K.blob('trim', OX + (ap + 0.12) * math.cos(a), OY + (ap + 0.12) * math.sin(a), OZ + 2.15, 0.3)
    K.side_prism('trim', OX + ap * math.cos(a), OY + ap * math.sin(a), math.cos(a), math.sin(a), 0.7, [(-0.05, OZ + 1.0), (0.45, OZ + 1.0), (0.55, OZ + 1.35), (-0.05, OZ + 1.35)])
K.solid('h2', circle(OX, OY, 3.9, 16, -TURN), OZ + 3.7, OZ + 4.7)
lathe('onofrio', MATS['h2'], [(a * S, b * S) for a, b in ((4.05, 0.0), (3.9, 0.7), (3.35, 1.6), (2.35, 2.35), (1.15, 2.8), (0.35, 2.95))], PL.p(OX, OY, OZ + 4.7), segs=16)
lathe('onofrioTop', MATS['trim'], [(0.42 * S, 0.0), (0.42 * S, 0.35 * S), (0.2 * S, 0.5 * S), (0.3 * S, 0.8 * S), (0.05 * S, 1.05 * S)], PL.p(OX, OY, OZ + 7.6), segs=16)

# ------------------------------------------------------------------ the Franciscans: their church on the Stradun, the bell tower, the cloister
FZ = 2.5
fr_holes = [(-10.5, 2.4, FZ + 0.12, FZ + 4.0, 'round', 'door')] + [(u, 1.4, FZ + 8.5, FZ + 12.0, 'round', 'church') for u in (-4.0, 1.5, 7.0, 12.5)]
block('h1', -79.0, 9.0, 30.0, 16.0, 0.0, FZ - 2.0, FZ + 16.0, 0.8, {0: [(FZ - 2.0, FZ + 16.0, fr_holes)], 3: [(FZ - 2.0, FZ + 16.0, [])]},
      (True, False, False, True))
K.relief('trim', -79.0, 1.0, 0.0, -1.0, -0.05, 0.4, [(-12.6, FZ + 5.45), (-8.4, FZ + 5.45), (-10.5, FZ + 7.1)])
K.relief('h1', -79.0, 1.0, 0.0, -1.0, -0.05, 0.25, [(-12.1, FZ + 5.62), (-8.9, FZ + 5.62), (-10.5, FZ + 6.85)])
K.band('trim', box_pts(-79.0, 9.0, 30.0, 16.0, 0.0), FZ + 15.55, FZ + 16.0, 0.38)
roof_over(-94.0, 1.0, -64.0, 17.0, FZ + 16.0, 'x', 3, 'h1', s=0.55)

FT = tg(4.0)
TX, TY = -98.0, 4.0
tb = {}
for i in (0, 3):
    tb[i] = [(FT - 2.0, FT + 9.0, []), (FT + 9.0, FT + 17.0, [(0.0, 0.9, FT + 12.0, FT + 14.2, 'round', 'church')]),
             (FT + 17.0, FT + 26.0, [(0.0, 1.0, FT + 20.0, FT + 22.6, 'round', 'church')])]
block('h2', TX, TY, 7.0, 7.0, 0.0, FT - 2.0, FT + 26.0, 0.6, tb, (True, False, False, True))
for z in (FT + 9.0, FT + 17.0):
    K.band('trim', box_pts(TX, TY, 7.0, 7.0, 0.0), z - 0.16, z + 0.16, 0.2)
K.band('trim', box_pts(TX, TY, 7.0, 7.0, 0.0), FT + 25.75, FT + 26.15, 0.3)
bel = {i: [(FT + 26.0, FT + 32.5, [(-1.5, 1.6, FT + 26.8, FT + 30.2, 'round', 'arch'), (1.5, 1.6, FT + 26.8, FT + 30.2, 'round', 'arch')])] for i in range(4)}
for i, (fx, fy, nx, ny, W) in enumerate(block('h2', TX, TY, 7.0, 7.0, 0.0, FT + 26.0, FT + 32.5, 1.1, bel, core='shade')):
    for u in (-1.5, 1.5):
        archivolt(fx, fy, nx, ny, u, 1.6, FT + 30.2, b=0.18)
        K.relief('trim', fx, fy, nx, ny, -0.05, 0.16, rect(u - 1.0, FT + 26.62, u + 1.0, FT + 26.82))
K.cornice('trim', box_pts(TX, TY, 7.0, 7.0, 0.0), FT + 33.2, out=0.55, h=0.7)
K.solid('trim', box_pts(TX, TY, 7.0, 7.0, 0.0), FT + 32.45, FT + 33.17)
K.parapet(box_pts(TX, TY, 7.5, 7.5, 0.0), FT + 33.17, closed=True, h=1.0, spacing=0.55, role='trim')
OCT = circle(TX, TY, 2.3, 8, -TURN)
ob = {}
for i in range(8):
    (ax, ay), (bx, by) = OCT[i], OCT[(i + 1) % 8]
    L = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / L, -(bx - ax) / L
    if ((ax + bx) / 2 - TX) * nx + ((ay + by) / 2 - TY) * ny < 0:
        nx, ny = -nx, -ny
    if visible(nx, ny):
        ob[i] = [(FT + 33.17, FT + 36.0, [(0.0, 0.7, FT + 33.9, FT + 35.0, 'round', 'arch')])]
poly_block('h2', OCT, FT + 33.17, FT + 36.0, 0.35, ob)
K.band('trim', OCT, FT + 35.75, FT + 36.1, 0.25)
lathe('frDome', MATS['lead'], [(a * S, b * S) for a, b in ((2.6, 0.0), (2.48, 0.7), (2.12, 1.5), (1.52, 2.15), (0.78, 2.55), (0.3, 2.7))], PL.p(TX, TY, FT + 36.1), segs=8)
ball_cross(TX, TY, FT + 38.75)

house(-100.0, 20.0, -92.0, 40.0, 3, 1, 3, 'y', True)
house(-100.0, 40.3, -64.0, 48.0, 3, 0, 3, 'x', True)
house(-72.0, 20.0, -64.0, 39.7, 2, 2, 1, 'y', False)
for x, y in ((-85.0, 27.0), (-79.0, 33.0)):
    zc = tg(y) + 4.2
    K.blob('leaf', x, y, zc, 2.3, 0.8)
    K.blob('leaf', x + 1.3, y - 0.8, zc - 0.6, 1.4, 0.8)
    K.box('door', x - 0.15, y - 0.15, x + 0.15, y + 0.15, tg(y) - 0.2, zc - 1.0)

# ------------------------------------------------------------------ the city bell tower on Luža: its clock, the open belfry and its bell, the dome
BTX, BTY, BW, CZ = 72.0, -2.0, 6.5, 2.5
bt = {0: [(CZ - 1.0, CZ + 7.0, []), (CZ + 7.0, CZ + 12.0, [(0.0, 0.8, CZ + 8.5, CZ + 10.4, 'round', 'church')]),
          (CZ + 12.0, CZ + 20.0, [(0.0, 0.8, CZ + 14.5, CZ + 17.0, 'round', 'church')])],
      3: [(CZ - 1.0, CZ + 7.0, [(0.0, 1.7, CZ + 0.1, CZ + 3.2, 'round', 'door')]),
          (CZ + 7.0, CZ + 12.0, [(0.0, 0.8, CZ + 8.5, CZ + 10.4, 'round', 'church')]), (CZ + 12.0, CZ + 20.0, [])]}
F = block('h2', BTX, BTY, BW, BW, 0.0, CZ - 1.0, CZ + 20.0, 0.6, bt, (True, False, False, True))
for z in (CZ + 7.0, CZ + 12.0):
    K.band('trim', box_pts(BTX, BTY, BW, BW, 0.0), z - 0.16, z + 0.16, 0.22)
K.band('trim', box_pts(BTX, BTY, BW, BW, 0.0), CZ + 19.6, CZ + 20.05, 0.35)
fx, fy, nx, ny, W = F[3]
ZC = CZ + 15.6


def disc(r, n=28, uc=0.0, zc=ZC):
    return [(uc + r * math.cos(2 * math.pi * k / n), zc + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


K.relief('trim', fx, fy, nx, ny, -0.05, 0.22, disc(1.9))
K.relief('dial', fx, fy, nx, ny, -0.05, 0.3, disc(1.6))
for k in range(12):
    a = 2 * math.pi * k / 12
    K.relief('gilt', fx, fy, nx, ny, 0.25, 0.36, disc(0.11 if k % 3 else 0.17, 8, 1.32 * math.cos(a), ZC + 1.32 * math.sin(a)))
for ang, Lh, wh in ((math.radians(150.0), 0.85, 0.09), (math.radians(62.0), 1.22, 0.06)):
    c, s_ = math.cos(ang), math.sin(ang)
    K.relief('gilt', fx, fy, nx, ny, 0.25, 0.4, [(-s_ * wh, ZC + c * wh), (c * Lh, ZC + s_ * Lh), (s_ * wh, ZC - c * wh), (-c * 0.2, ZC - s_ * 0.2)])
K.relief('gilt', fx, fy, nx, ny, 0.25, 0.44, disc(0.13, 10))
ZB0, ZB1 = CZ + 20.0, CZ + 26.5
for sx in (-1, 1):
    for sy in (-1, 1):
        K.box('h2', BTX + sx * BW / 2, BTY + sy * BW / 2, BTX + sx * (BW / 2 - 1.25), BTY + sy * (BW / 2 - 1.25), ZB0 - 0.1, ZB1)
for fx, fy, nx, ny, W in faces_of(BTX, BTY, BW, BW, 0.0):
    K.relief('h2', fx, fy, nx, ny, -1.25, 0.0, head(0.0, W - 2.5, ZB0 + 3.6, 'round') + [(W / 2 - 1.25, ZB1), (-W / 2 + 1.25, ZB1)])
    archivolt(fx, fy, nx, ny, 0.0, W - 2.5, ZB0 + 3.6, b=0.2)
    K.relief('trim', fx, fy, nx, ny, -1.35, 0.12, rect(-W / 2 + 0.9, ZB0 + 3.2, -W / 2 + 1.4, ZB0 + 3.6))
    K.relief('trim', fx, fy, nx, ny, -1.35, 0.12, rect(W / 2 - 1.4, ZB0 + 3.2, W / 2 - 0.9, ZB0 + 3.6))
K.box('h2', BTX - BW / 2, BTY - BW / 2, BTX + BW / 2, BTY + BW / 2, ZB1 - 0.05, ZB1 + 0.5)
K.band('trim', box_pts(BTX, BTY, BW, BW, 0.0), ZB1 + 0.1, ZB1 + 0.6, 0.38)
lathe('bell', MATS['bell'], [(a * S, b * S) for a, b in ((1.15, 0.0), (1.06, 0.22), (0.82, 0.75), (0.72, 1.55), (0.56, 1.98), (0.2, 2.12))], PL.p(BTX, BTY, ZB0 + 0.95),
      segs=32, smooth=True)
K.box('door', BTX - 2.0, BTY - 0.22, BTX + 2.0, BTY + 0.22, ZB0 + 3.05, ZB0 + 3.45)
BOCT = circle(BTX, BTY, 2.45, 8, -TURN)
K.solid('h2', BOCT, ZB1 + 0.45, ZB1 + 1.9)
K.band('trim', BOCT, ZB1 + 1.6, ZB1 + 1.95, 0.25)
lathe('btDome', MATS['lead'], [(a * S, b * S) for a, b in ((2.72, 0.0), (2.58, 0.8), (2.15, 1.75), (1.45, 2.4), (0.65, 2.78), (0.22, 2.9))], PL.p(BTX, BTY, ZB1 + 1.95), segs=8)
ball_cross(BTX, BTY, ZB1 + 4.8, 0.28, 1.0)

# ------------------------------------------------------------------ the Sponza Palace: the arcaded portico on the square, Gothic windows over it
SZ = 2.5
us = arcade(64.0, 14.5, -1.0, 0.0, 11.5, SZ, SZ + 6.6, 6, 3.0, SZ + 4.2)
skin('h2', 66.0, 3.0, 0.0, -1.0, -2.0, 2.0, SZ - 1.0, SZ + 6.6, [(0.0, 2.4, SZ - 0.3, SZ + 3.8, 'round', 'arch')], 0.84)
archivolt(66.0, 3.0, 0.0, -1.0, 0.0, 2.4, SZ + 3.8)
K.box('walk', 64.1, 3.1, 68.0, 25.9, SZ - 0.3, SZ + 0.22)
block('h2', 78.0, 14.5, 20.0, 23.0, 0.0, SZ - 1.0, SZ + 6.6, 0.6,
      {3: [(SZ - 1.0, SZ + 6.6, [(-6.0, 1.0, SZ + 1.4, SZ + 3.0, 'rect', 'pane'), (0.0, 2.0, SZ + 0.22, SZ + 3.4, 'round', 'door'), (6.0, 1.0, SZ + 1.4, SZ + 3.0, 'rect', 'pane')])],
       0: [(SZ - 1.0, SZ + 6.6, [(u, 1.0, SZ + 1.4, SZ + 3.0, 'rect', 'win') for u in (-5.0, 0.0, 5.0)])]}, (True, False, False, True))
sp_up = {3: [(SZ + 6.6, SZ + 11.0, [(u, 2.4 if abs(u) < 1 else 1.4, SZ + 7.6, SZ + (9.4 if abs(u) < 1 else 9.8), 'pointed', 'church') for u in (-9.6, -5.0, 0.0, 5.0, 9.6)]),
             (SZ + 11.0, SZ + 15.4, [(u, 1.0, SZ + 12.0, SZ + 13.5, 'rect', 'pane') for u in us])],
         0: [(SZ + 6.6, SZ + 11.0, [(u, 1.3, SZ + 7.8, SZ + 9.8, 'pointed', 'church') for u in (-6.0, 0.0, 6.0)]),
             (SZ + 11.0, SZ + 15.4, [(u, 1.0, SZ + 12.0, SZ + 13.5, 'rect', 'pane') for u in (-6.0, 0.0, 6.0)])]}
block('h2', 76.0, 14.5, 24.0, 23.0, 0.0, SZ + 6.6, SZ + 15.4, 0.6, sp_up, (True, False, False, True))
SPB = box_pts(76.0, 14.5, 24.0, 23.0, 0.0)
K.band('trim', SPB, SZ + 6.45, SZ + 6.8, 0.25)
K.band('trim', SPB, SZ + 10.85, SZ + 11.15, 0.2)
K.cornice('trim', SPB, SZ + 15.4, out=0.6, h=0.8)
roof_over(64.0, 3.0, 88.0, 26.0, SZ + 15.4, 'y', 3, 'h2', s=0.42)

# ------------------------------------------------------------------ St Blaise's church: its portal up its steps, pilasters, pediment and dome
BZ = 2.5
for x0, z1 in ((42.5, BZ + 0.3), (43.6, BZ + 0.6), (44.7, BZ + 0.9)):
    K.box('walk', x0, -41.5, 46.0, -30.5, BZ - 0.4, z1)
sb = {3: [(BZ - 1.0, BZ + 6.4, [(0.0, 2.4, BZ + 0.9, BZ + 4.6, 'round', 'door')]), (BZ + 6.4, BZ + 12.3, [(0.0, 1.6, BZ + 7.4, BZ + 10.0, 'round', 'church')])],
      0: [(BZ - 1.0, BZ + 12.3, [(u, 1.4, BZ + 6.4, BZ + 9.8, 'round', 'church') for u in (-6.5, 0.0, 6.5)])]}
F = block('h3', 56.0, -36.0, 20.0, 16.0, 0.0, BZ - 1.0, BZ + 12.3, 0.7, sb, (True, False, False, True))
for i, us_ in ((3, (-7.3, -3.2, 3.2, 7.3)), (0, (-9.4, -3.25, 3.25, 9.4))):
    fx, fy, nx, ny, W = F[i]
    for u in us_:
        K.relief('trim', fx, fy, nx, ny, -0.05, 0.3, rect(u - 0.45, BZ + 0.9, u + 0.45, BZ + 11.8))
        K.relief('trim', fx, fy, nx, ny, -0.05, 0.42, rect(u - 0.6, BZ + 11.4, u + 0.6, BZ + 11.8))
SBB = box_pts(56.0, -36.0, 20.0, 16.0, 0.0)
K.band('trim', SBB, BZ + 11.8, BZ + 12.35, 0.45)
K.band('h3', SBB, BZ + 12.3, BZ + 13.0, 0.0001)
K.band('trim', SBB, BZ + 13.0, BZ + 13.25, 0.5)
K.pediment(46.0, -28.0, 46.0, -44.0, BZ + 13.25, 3.4, out=0.6, role='trim', fill='h3')
roof_over(46.0, -44.0, 66.0, -28.0, BZ + 13.25, 'x', 0, 'h3', s=0.375)
drum_dome(58.0, -36.0, BZ + 13.0, 3.4, 3.6, 3.2, 8, 'lead', 'h3')
for y in (-43.6, -28.4):
    lathe(f'sbUrn{y:.0f}', MATS['trim'], [(a * S, b * S) for a, b in ((0.3, 0.0), (0.42, 0.3), (0.2, 0.6), (0.28, 0.85), (0.05, 1.1))], PL.p(45.8, y, BZ + 13.25), segs=12,
          smooth=True)

# ------------------------------------------------------------------ the Rector's Palace: its loggia's arches on carved capitals, the windows over it
RZ = 2.5
us = arcade(60.0, -67.0, -1.0, 0.0, 13.0, RZ, RZ + 6.4, 6, 3.0, RZ + 4.0)
skin('h2', 62.0, -80.0, 0.0, -1.0, -2.0, 2.0, RZ - 1.0, RZ + 6.4, [(0.0, 2.4, RZ - 0.3, RZ + 3.6, 'round', 'arch')], 0.84)
archivolt(62.0, -80.0, 0.0, -1.0, 0.0, 2.4, RZ + 3.6)
K.box('walk', 60.1, -79.9, 64.0, -54.1, RZ - 0.3, RZ + 0.22)
block('h2', 78.0, -67.0, 28.0, 26.0, 0.0, RZ - 1.0, RZ + 6.4, 0.6,
      {3: [(RZ - 1.0, RZ + 6.4, [(-6.5, 1.0, RZ + 1.4, RZ + 3.0, 'rect', 'pane'), (0.0, 2.2, RZ + 0.22, RZ + 3.6, 'round', 'door'), (6.5, 1.0, RZ + 1.4, RZ + 3.0, 'rect', 'pane')])],
       0: [(RZ - 1.0, RZ + 6.4, [(u, 1.0, RZ + 1.6, RZ + 3.2, 'rect', 'win') for u in (-9.0, -3.0, 3.0, 9.0)])]}, (True, False, False, True))
rp_up = {3: [(RZ + 6.4, RZ + 10.6, [(u, 1.6, RZ + 7.4, RZ + 9.5, 'round', 'church') for u in us]), (RZ + 10.6, RZ + 14.6, [(u, 1.0, RZ + 11.6, RZ + 13.1, 'rect', 'pane') for u in us])],
         0: [(RZ + 6.4, RZ + 10.6, [(u, 1.6, RZ + 7.4, RZ + 9.5, 'round', 'church') for u in (-12.0, -6.0, 0.0, 6.0, 12.0)]),
             (RZ + 10.6, RZ + 14.6, [(u, 1.0, RZ + 11.6, RZ + 13.1, 'rect', 'pane') for u in (-12.0, -6.0, 0.0, 6.0, 12.0)])]}
block('h2', 76.0, -67.0, 32.0, 26.0, 0.0, RZ + 6.4, RZ + 14.6, 0.6, rp_up, (True, False, False, True))
RPB = box_pts(76.0, -67.0, 32.0, 26.0, 0.0)
K.band('trim', RPB, RZ + 6.25, RZ + 6.6, 0.25)
K.band('trim', RPB, RZ + 10.45, RZ + 10.75, 0.2)
K.cornice('trim', RPB, RZ + 14.6, out=0.6, h=0.8)
roof_over(60.0, -80.0, 92.0, -54.0, RZ + 14.6, 'y', 3, 'h2', s=0.45)

# ------------------------------------------------------------------ the cathedral: its Baroque front, nave and aisles, transept, the dome over the crossing
KZ = town_g(36.0, -100.0)
for x0, z1 in ((32.6, KZ + 0.3), (33.7, KZ + 0.6), (34.8, KZ + 0.82)):
    K.box('walk', x0, -110.0, 36.0, -90.0, KZ - 0.4, z1)
kf = {3: [(KZ - 3.0, KZ + 7.0, [(0.0, 2.8, KZ + 0.82, KZ + 5.4, 'round', 'door'), (-7.5, 1.8, KZ + 0.82, KZ + 4.2, 'round', 'door'), (7.5, 1.8, KZ + 0.82, KZ + 4.2, 'round', 'door'),
                               (-3.8, 1.0, KZ + 1.6, KZ + 4.4, 'round', 'arch'), (3.8, 1.0, KZ + 1.6, KZ + 4.4, 'round', 'arch')]),
          (KZ + 7.0, KZ + 12.0, [(u, 1.0, KZ + 7.8, KZ + 10.0, 'round', 'arch') for u in (-7.5, -3.8, 3.8, 7.5)] + [(0.0, 1.4, KZ + 7.8, KZ + 10.0, 'round', 'church')])],
      0: [(KZ - 3.0, KZ + 12.0, [])]}
F = block('h2', 38.0, -100.0, 4.0, 24.0, 0.0, KZ - 3.0, KZ + 12.0, 0.7, kf, (True, False, False, True))
fx, fy, nx, ny, W = F[3]
for u in (-3.8, 3.8, -7.5, 7.5):
    if abs(u) < 5:
        archivolt(fx, fy, nx, ny, u, 1.0, KZ + 4.4, b=0.16)
    archivolt(fx, fy, nx, ny, u, 1.0, KZ + 10.0, b=0.16)
for u in (-5.6, -2.3, 2.3, 5.6):
    px, py = fx - ny * u, fy + nx * u
    lathe(f'kCol{u:.0f}', MATS['trim'], [(a * S, b * S) for a, b in ((0.56, 0.0), (0.56, 0.3), (0.44, 0.45), (0.4, 9.6), (0.58, 9.85), (0.58, 10.25))],
          PL.p(px + nx * 0.2, py + ny * 0.2, KZ + 0.82), segs=16, smooth=True)
KFB = box_pts(38.0, -100.0, 4.0, 24.0, 0.0)
K.band('trim', KFB, KZ + 11.05, KZ + 11.6, 0.5)
K.band('trim', KFB, KZ + 11.6, KZ + 12.2, 0.75)
kup = {3: [(KZ + 12.0, KZ + 19.0, [(0.0, 2.2, KZ + 13.4, KZ + 16.0, 'round', 'church'), (-4.6, 0.9, KZ + 13.8, KZ + 15.8, 'round', 'arch'), (4.6, 0.9, KZ + 13.8, KZ + 15.8, 'round', 'arch')])]}
F = block('h2', 38.4, -100.0, 3.2, 14.0, 0.0, KZ + 12.0, KZ + 19.0, 0.6, kup, (False, False, False, True))
fx, fy, nx, ny, W = F[3]
for u in (-6.4, -2.4, 2.4, 6.4):
    K.relief('trim', fx, fy, nx, ny, -0.05, 0.3, rect(u - 0.4, KZ + 12.2, u + 0.4, KZ + 18.3))
K.band('trim', box_pts(38.4, -100.0, 3.2, 14.0, 0.0), KZ + 18.3, KZ + 19.0, 0.45)
K.pediment(36.8, -93.0, 36.8, -107.0, KZ + 19.0, 3.0, out=0.6, role='trim', fill='h2')
for y in (-111.6, -88.4, -106.6, -93.4):
    zf = KZ + 12.2 if abs(y + 100.0) > 10 else KZ + 19.0
    K.box('trim', 35.6, y - 0.4, 36.4, y + 0.4, zf, zf + 0.5)
    lathe(f'kUrn{y:.0f}', MATS['trim'], [(a * S, b * S) for a, b in ((0.32, 0.0), (0.45, 0.35), (0.22, 0.7), (0.3, 0.95), (0.05, 1.25))], PL.p(36.0, y, zf + 0.5), segs=12,
          smooth=True)
for s_ in (-1, 1):                                      # the scrolls from the upper front down to the lower one's ends
    y0 = -100.0 + s_ * 6.99
    K.prism_x('h2', 37.0, 39.8, [(y0, KZ + 12.1), (y0, KZ + 16.2)] + [(y0 + s_ * 3.0 * math.sin(math.radians(a)), KZ + 12.1 + 4.1 * math.cos(math.radians(a))) for a in range(15, 91, 15)])
    K.blob('trim', 36.9, y0 + s_ * 3.0, KZ + 12.55, 0.42)
nave_w = [(u, 1.3, KZ + 12.4, KZ + 14.8, 'round', 'church') for u in (-15.0, -10.0, -5.0, 14.5)]
block('h2', 59.0, -100.0, 38.0, 14.0, 0.0, KZ - 3.0, KZ + 17.0, 0.7, {0: [(KZ + 11.2, KZ + 17.0, nave_w)]}, (True, False, False, False))
K.band('trim', box_pts(59.0, -100.0, 38.0, 14.0, 0.0), KZ + 16.6, KZ + 17.0, 0.35)
block('h2', 59.0, -109.5, 38.0, 5.0, 0.0, KZ - 3.0, KZ + 10.0, 0.6, {0: [(KZ - 3.0, KZ + 10.0, [(u, 1.2, KZ + 4.4, KZ + 7.2, 'round', 'church') for u in (-15.0, -10.0, -5.0, 14.5)])]},
      (True, False, False, False))
K.relief('trim', 59.0, -112.0, 0.0, -1.0, -0.05, 0.3, rect(-19.0, KZ + 9.6, 19.0, KZ + 10.0))
lean_to(40.0, 78.0, -112.0, -107.0, KZ + 10.0, 1.4, 3)
K.solid('h2', [(40.0, -93.0), (78.0, -93.0), (78.0, -88.0), (40.0, -88.0)], KZ - 3.0, KZ + 10.0)
lean_to(40.0, 78.0, -88.0, -93.0, KZ + 10.0, 1.4, 3)
roof_over(40.0, -107.0, 78.0, -93.0, KZ + 17.0, 'x', 3, 'h2', s=0.5)
TZ = town_g(66.0, -116.6)
tr_ = {0: [(KZ - 3.0, TZ + 8.6, [(0.0, 2.0, TZ + 0.1, TZ + 3.9, 'round', 'door')]), (TZ + 8.6, KZ + 17.0, [(0.0, 1.6, TZ + 10.0, TZ + 13.2, 'round', 'church')])]}
block('h2', 66.0, -100.0, 8.0, 32.0, 0.0, KZ - 3.0, KZ + 17.0, 0.7, tr_, (True, False, False, True))
K.band('trim', box_pts(66.0, -100.0, 8.0, 32.0, 0.0), KZ + 16.6, KZ + 17.0, 0.35)
roof_over(62.0, -116.0, 70.0, -84.0, KZ + 17.0, 'y', 3, 'h2')
K.pediment(62.0, -116.0, 70.0, -116.0, KZ + 17.0, 2.0, out=0.5, role='trim', fill='h2')
K.solid('h2', box_pts(66.0, -100.0, 11.0, 11.0, 0.0), KZ + 16.0, KZ + 20.5)
K.cornice('trim', box_pts(66.0, -100.0, 11.0, 11.0, 0.0), KZ + 20.5, out=0.45, h=0.6)
drum_dome(66.0, -100.0, KZ + 20.4, 5.0, 4.4, 5.2, 8, 'lead')
APS = [(78.0 + 5.5 * math.cos(math.radians(a)), -100.0 + 5.5 * math.sin(math.radians(a))) for a in range(-90, 91, 30)]
K.solid('h2', APS, KZ - 3.0, KZ + 15.0)
K.band('trim', APS, KZ + 14.6, KZ + 15.0, 0.3)
K.polygon_roof('rx3', [(78.0 + 5.95 * math.cos(math.radians(a)), -100.0 + 5.95 * math.sin(math.radians(a))) for a in range(-90, 91, 30)], (78.0, -100.0, KZ + 18.0), KZ + 15.05)


# ------------------------------------------------------------------ outside the walls: the road along Srđ's foot, the houses of Pile and Ploče above it
ROAD = [(-200.0, 40.0), (-160.0, 30.0), (-135.0, 60.0), (-118.0, 98.0), (-110.0, 142.0), (-40.0, 154.0), (20.0, 158.0), (70.0, 142.0), (100.0, 120.0),
        (140.0, 110.0), (200.0, 106.0)]


def road_d(x, y):
    return min(seg_d(x, y, *ROAD[k], *ROAD[k + 1]) for k in range(len(ROAD) - 1))


def hill_ok(x0, y0, x1, y1):
    pts = ((x0, y0), (x1, y0), (x1, y1), (x0, y1), ((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1))
    if not all(outside_d(x, y) > 11.0 and y > coast_y(x) + 7.0 and rim_r(x, y) < REACH_M - 10.0 for x, y in pts):
        return False
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if h_m(cx, cy) < 2.5 or road_d(cx, cy) < 3.0 + 0.5 * math.hypot(x1 - x0, y1 - y0) or math.hypot(cx - MX, cy - MY) < 28.0:
        return False
    if 94.0 < cx < 144.0 and 58.0 < cy < 108.0 or -162.0 < cx < -122.0 and -8.0 < cy < 20.0:
        return False
    return seg_d(cx, cy, -128.0, 4.0, -114.0, 66.0) > 21.0


HILL_HOUSES = []
hr = random.Random(5150)
for yy in range(16, 180, 11):
    xx = -200.0 + hr.uniform(0.0, 8.0)
    while xx < 200.0:
        w, d = hr.uniform(6.5, 9.5), hr.uniform(7.0, 8.5)
        y0 = yy + hr.uniform(-2.5, 2.5)
        if hr.random() < 0.86 and hill_ok(xx, y0, xx + w, y0 + d):
            house(xx, y0, xx + w, y0 + d, hr.choice((2, 2, 3)), hr.randrange(4), hr.choice((0, 1, 2, 2, 3, 4, 5)), 'y' if hr.random() < 0.3 else 'x', True, False,
                  hr.random() < 0.5, 0.0, h_m)
            HILL_HOUSES.append(((2 * xx + w) / 2, y0 + d / 2, w / 2, d / 2))
            xx += w + hr.uniform(2.5, 7.0)
        else:
            xx += hr.uniform(3.0, 6.0)


# ------------------------------------------------------------------ the ground: one piece with the base, the sea level with its top
def seg_np(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = np.clip(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
    return np.hypot(px - ax - t * dx, py - ay - t * dy)


def outside_np(px, py):
    best = np.full(px.shape, 1e9)
    inside = np.zeros(px.shape, bool)
    for (ax, ay), (bx, by) in EDGES:
        best = np.minimum(best, seg_np(px, py, ax, ay, bx, by))
        inside ^= ((ay > py) != (by > py)) & (px < ax + (py - ay) * (bx - ax) / (by - ay))
    return np.where(inside, -best, best)


def ground_material():
    """The ground's paint from its attributes: the sea from deep blue to the clear green-blue by the walls and
    rocks; Srđ's scrub, olive-green with dry grass and pale stone through it; the moat's garden; the town's paving."""
    mat = bpy.data.materials.new('dbGround')
    mat.use_nodes = True
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')

    def attr(name):
        a = n.new('ShaderNodeAttribute')
        a.attribute_name = name
        return a.outputs['Fac']

    def noise(scale, detail=4.0):
        t = n.new('ShaderNodeTexNoise')
        t.inputs['Scale'].default_value = scale
        t.inputs['Detail'].default_value = detail
        l.new(tc.outputs['Object'], t.inputs['Vector'])
        return t.outputs['Fac']

    def op(kind, a, b=None):
        m = n.new('ShaderNodeMath')
        m.operation = kind
        for k, s_ in enumerate((a, b)):
            if s_ is None:
                continue
            if isinstance(s_, (int, float)):
                m.inputs[k].default_value = s_
            else:
                l.new(s_, m.inputs[k])
        return m.outputs[0]

    def jitter(src, sock, amt):
        m = n.new('ShaderNodeMath')
        m.operation = 'MULTIPLY_ADD'
        l.new(op('SUBTRACT', sock, 0.5), m.inputs[0])
        m.inputs[1].default_value = amt
        l.new(src, m.inputs[2])
        return m.outputs[0]

    def step(src, lo, hi):
        r = n.new('ShaderNodeMapRange')
        r.clamp = True
        l.new(src, r.inputs['Value'])
        r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
        return r.outputs['Result']

    def mix(fac, a, b):
        m = n.new('ShaderNodeMix')
        m.data_type = 'RGBA'
        if isinstance(fac, (int, float)):
            m.inputs['Factor'].default_value = fac
        else:
            l.new(fac, m.inputs['Factor'])
        for idx, c in ((6, a), (7, b)):
            if isinstance(c, str):
                m.inputs[idx].default_value = lin(c)
            else:
                l.new(c, m.inputs[idx])
        return m.outputs[2]

    w_land = step(jitter(attr('land'), noise(140.0), 0.12), 0.46, 0.54)
    w_town = step(attr('town'), 0.45, 0.55)
    scrub = mix(step(noise(9.0), 0.35, 0.7), '#6b7144', '#838253')
    scrub = mix(op('MULTIPLY', step(noise(38.0, 5.0), 0.5, 0.7), 0.85), scrub, '#ada58a')
    scrub = mix(op('MULTIPLY', step(noise(120.0, 6.0), 0.58, 0.72), 0.7), scrub, '#56633a')
    garden = mix(step(noise(22.0), 0.3, 0.7), '#6b9244', '#7a9e4c')
    hill = mix(step(attr('moat'), 0.4, 0.6), scrub, garden)
    town = mix(step(noise(70.0, 5.0), 0.3, 0.7), '#d2c8b1', '#c4b9a0')
    hill = mix(step(jitter(attr('road'), noise(60.0), 0.2), 0.42, 0.58), hill, mix(step(noise(90.0), 0.3, 0.7), '#b9ae98', '#aaa08a'))
    land = mix(w_town, hill, town)
    sh = jitter(attr('shallow'), noise(14.0), 0.3)
    water = mix(step(sh, 0.05, 0.55), '#1d5c84', '#2a83a3')
    water = mix(step(sh, 0.55, 0.95), water, '#4caeb2')
    water = mix(op('MULTIPLY', step(noise(3.5), 0.52, 0.75), 0.3), water, '#2d7fa4')
    l.new(mix(w_land, water, land), bsdf.inputs['Base Color'])
    pos = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], pos.inputs[0])
    rad = op('SQRT', op('ADD', op('MULTIPLY', pos.outputs['X'], pos.outputs['X']), op('MULTIPLY', pos.outputs['Y'], pos.outputs['Y'])))
    edge = step(rad, PLINTH_R - 0.014, PLINTH_R - 0.008)
    wet = op('MULTIPLY', op('SUBTRACT', 1.0, w_land), op('SUBTRACT', 1.0, edge))
    rough = n.new('ShaderNodeMath')
    rough.operation = 'MULTIPLY_ADD'
    l.new(wet, rough.inputs[0])
    rough.inputs[1].default_value = -0.6
    rough.inputs[2].default_value = 0.92
    l.new(rough.outputs[0], bsdf.inputs['Roughness'])
    l.new(op('MULTIPLY', wet, 0.3), bsdf.inputs['Coat Weight'])
    bt = n.new('ShaderNodeTexNoise')
    bt.inputs['Scale'].default_value = 320.0
    bt.inputs['Detail'].default_value = 8.0
    l.new(tc.outputs['Object'], bt.inputs['Vector'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value = 0.002
    l.new(op('MULTIPLY', w_land, 0.3), bump.inputs['Strength'])
    l.new(bt.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return cavity(mat, 0.02, 0.62)


GM = ground_material()
turf = ground_tile(lambda x, y: h_m(*plan_of(x, y)) * S, [GM], lambda z, nz, x, y: 0, rings=300 if FINE else 150, segs=900 if FINE else 450)
me = turf.data
co = np.zeros(len(me.vertices) * 3)
me.vertices.foreach_get('co', co)
px, py = (CT * co[0::3] + ST * co[1::3]) / S + OX0, (-ST * co[0::3] + CT * co[1::3]) / S
od = outside_np(px, py)
cyv = np.interp(px, [c[0] for c in COAST], [c[1] for c in COAST])
landv = np.clip(0.5 + np.maximum((py - cyv) / 2.0, (0.6 - od) / 2.0), 0.0, 1.0)
townv = np.clip(0.5 - od / 1.5, 0.0, 1.0)
moatv = np.clip((24.0 - seg_np(px, py, -128.0, 4.0, -114.0, 66.0)) / 6.0, 0.0, 1.0) * (py < 70.0) * (od > 0.0)
dsea = np.minimum(np.where(od > 0.0, od, 99.0), np.where(py < cyv, cyv - py, 0.0))
dsea = np.minimum(dsea, np.hypot(px - LX, py - LY) - 15.0)
dsea = np.minimum(dsea, np.min([seg_np(px, py, *KASE[k], *KASE[k + 1]) for k in range(len(KASE) - 1)], axis=0) - 3.4)
shallowv = np.clip(1.0 - dsea / 12.0, 0.0, 1.0)
roadv = np.clip(3.4 - np.min([seg_np(px, py, *ROAD[k], *ROAD[k + 1]) for k in range(len(ROAD) - 1)], axis=0), 0.0, 1.0) * (od > 4.0)
for name, v in (('land', landv), ('town', townv), ('moat', moatv), ('shallow', shallowv), ('road', roadv)):
    at_ = me.attributes.new(name, 'FLOAT', 'POINT')
    at_.data.foreach_set('value', v.astype(np.float32))
me.update()

# ------------------------------------------------------------------ rocks: at the sea walls' feet, along the shores, round Lovrijenac's rock
rr = random.Random(77)
RKV, RKF = [], []


def rock(x, y, r, z=-0.5):
    if rim_r(x, y) + r < REACH_M - 7.0:
        _block(RKV, RKF, *PL.xy(x, y), z * S, r * S, rr)


for k, ((ax, ay), (bx, by)) in enumerate(EDGES):
    if k in LAND_EDGES or k in (6, 7):
        continue
    nx, ny = NORMALS[k]
    L = math.hypot(bx - ax, by - ay)
    for j in range(int(L / 3.2)):
        q = (j + rr.random()) / int(L / 3.2)
        off = rr.uniform(1.6, 4.2)
        rock(ax + (bx - ax) * q + nx * off, ay + (by - ay) * q + ny * off, rr.uniform(1.1, 2.3))
for x in [-196.0 + 3.4 * k for k in range(20)] + [100.0 + 3.4 * k for k in range(30)]:
    y = coast_y(x)
    rock(x + rr.uniform(-1.0, 1.0), y + rr.uniform(-1.2, 0.8), rr.uniform(1.0, 2.2))
for k in range(40):
    a = 2 * math.pi * k / 40
    for r_ in [5.0 + 0.5 * j for j in range(40)]:
        if rock_h(LX + r_ * math.cos(a), LY + r_ * math.sin(a)) < 0.4:
            break
    rock(LX + (r_ + rr.uniform(-0.5, 1.2)) * math.cos(a), LY + (r_ + rr.uniform(-0.5, 1.2)) * math.sin(a), rr.uniform(1.0, 2.0))
_mesh('dbRocks', RKV, RKF, [ROCK], smooth=False)


# ------------------------------------------------------------------ trees on Srđ's foot and the shores: pines and olives in clumps, a few cypresses
class Hill:
    """The ground outside the walls, for scenery's wood() (tile units)."""
    flat = False

    def __init__(self):
        self.taken = {}

    def z(self, x, y):
        return h_m(*plan_of(x, y)) * S

    def ground(self, x, y, r=0.0):
        return min(self.z(x + r * i, y + r * j) for i, j in ((0, 0), (0.7, 0.7), (-0.7, 0.7), (0.7, -0.7), (-0.7, -0.7)))

    def slope(self, x, y, e=0.008):
        return math.hypot(self.z(x + e, y) - self.z(x - e, y), self.z(x, y + e) - self.z(x, y - e)) / (2 * e)

    def occupy(self, x, y, r):
        self.taken.setdefault((int(math.floor(x / 0.1)), int(math.floor(y / 0.1))), []).append((x, y, r))

    def clear(self, x, y, r=0.0):
        cx_, cy_ = int(math.floor(x / 0.1)), int(math.floor(y / 0.1))
        return not any(math.hypot(x - ox, y - oy) < 0.8 * (r + orr) for i in (-1, 0, 1) for j in (-1, 0, 1)
                       for ox, oy, orr in self.taken.get((cx_ + i, cy_ + j), ()))


def hill_mask(x, y):
    px_, py_ = plan_of(x, y)
    od_ = outside_d(px_, py_)
    return min((od_ - 13.0) / 22.0, (py_ - coast_y(px_) - 9.0) / 16.0, (h_m(px_, py_) - 5.0) / 8.0, 1.0)


def keep_clear(x, y, r):
    px_, py_ = plan_of(x, y)
    rm = r / S + 2.0
    if math.hypot(px_ - MX, py_ - MY) < 26.0 + rm or (-160.0 < px_ < -124.0 and -6.0 < py_ < 18.0):
        return True
    if 96.0 < px_ < 142.0 and 60.0 < py_ < 106.0:
        return True
    if road_d(px_, py_) < 3.0 + 0.5 * rm or any(abs(px_ - hx) < hw + rm and abs(py_ - hy) < hd + rm for hx, hy, hw, hd in HILL_HOUSES):
        return True
    return math.hypot(px_ - LX, py_ - LY) < 18.0 + rm


HILL = Hill()
wood(HILL, hill_mask, 'broadleaf', size=0.024, density=1.4, cap=340, seed=411, colours=('#4f6b34', '#5d7a3c', '#456030'), edge=0.3, gaps=0.2,
     avoid=keep_clear)
wood(HILL, hill_mask, 'conifer', size=0.011, density=0.6, cap=24, seed=97, colours=('#3c5530', '#435d35', '#354c2a'), edge=0.2, gaps=0.6, avoid=keep_clear)

# ------------------------------------------------------------------ people: on the walls' walk, the Stradun, Luža, the bridge, the quays and Lovrijenac
SP = [(x, y, z) for x, y, z, k in WALK if k not in LAND_EDGES or rng.random() < 0.5]
SP += [(rng.uniform(-100.0, 28.0), rng.uniform(STR0 + 1.5, STR1 - 1.5), 2.62) for _ in range(26)]
SP += [(rng.uniform(38.0, 62.0), rng.uniform(-22.0, 26.0), 2.6) for _ in range(9)]
SP += [(rng.uniform(-121.0, -107.0), rng.uniform(-22.0, 4.0), 2.66) for _ in range(5)]
SP += [(rng.uniform(-149.0, -139.0), PY + rng.uniform(-1.6, 1.6), 4.25) for _ in range(3)]
SP += [(rng.uniform(102.0, 106.5), rng.uniform(-30.0, 48.0), 1.3) for _ in range(6)]
SP += [(KASE[k][0] + (KASE[k + 1][0] - KASE[k][0]) * q, KASE[k][1] + (KASE[k + 1][1] - KASE[k][1]) * q, 2.2) for k in range(4) for q in (0.3, 0.7)]
SP += [((LO[k][0] + LI[k][0]) / 2, (LO[k][1] + LI[k][1]) / 2, 33.5) for k in range(len(LO))]
K.people(SP, PL.people_scale(1.5), seed=6200302)

K.build(MATS, 'db')
render('dubrovnik')
