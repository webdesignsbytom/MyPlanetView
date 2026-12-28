# Durham in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and seen from the south-east, so
# the Chapel of the Nine Altars shows its east front: the Norman cathedral drawn big on its peninsula above the River
# Wear. The great central tower in its two stages, each face with a pair of tall windows below and a pair of louvred
# belfry openings above, clasping buttresses stepping in at the corners and crocketed pinnacles over its battlements;
# the twin west towers with their tiers of interlaced blind arcading, paired belfry lancets, battlements and corner
# turrets; the Galilee Chapel at the west end on the gorge's edge; the long nave and choir with their aisles, flat
# Norman buttresses, round-headed windows with chevron mouldings, nook shafts and hood moulds, corbelled battlements
# and lead roofs with their rolls; the south transept's great Perpendicular window under its gable; the Chapel of the
# Nine Altars with its rose window over three lancets, tiers of paired lancets between deep buttresses with
# pinnacles, its gable and turrets, its big south window. Every window and door is cut into the wall in real depth
# (the walls are cut by boolean), the glass, louvres or door set well back, tracery, mullions and transoms standing
# in front of it. The Castle's octagonal keep on its motte behind, its cross windows cut deep, its stair turret.
# Warm golden-brown sandstone in coursed ashlar. The wooded gorge a narrow band down to the river, which runs off the
# tile level with its top; Prebends Bridge with its three arches and cutwaters; rowers on the river, walkers.
# The ground is one piece with the base (scenery.Land).
# Run: blender -b --factory-startup -P durham.py -- durham-1024.png 1024 durham.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils.kdtree import KDTree

setup(base=False)
S = 0.0165                                          # tile units per metre
REACH = (PLINTH_R - 0.006) / S
CA, SA = math.cos(math.radians(30.0)), math.sin(math.radians(30.0))
U0, V0 = -4.0, 8.0                                  # where the cathedral's middle (x = -17, y = 0) sits as the camera sees it
OX, OY = -17.0 - (CA * U0 + SA * V0), -(SA * U0 - CA * V0)
PL = Plan(S, origin=(OX, OY))
K = Kit(PL)                                         # the cathedral and the keep, set on the peninsula's top afterwards
KB = Kit(PL)                                        # the bridge, at the river
ZB = 10.0                                           # the peninsula's top above the river
TURN = math.radians(-62.0)                          # the whole tile turned so the camera sees the south and east fronts


def view(mx, my):
    """A plan point (metres) as the camera sees it about the tile's middle: u to the right, v towards the camera."""
    dx, dy = mx - OX, my - OY
    return CA * dx + SA * dy, SA * dx - CA * dy


def model(u, v):
    return OX + CA * u + SA * v, OY + SA * u - CA * v


def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


# ------------------------------------------------------------------ materials
def sandstone(name, base, vary, mortar):
    return cavity(ashlar(name, base, mortar, vary, 2.7, 1.1, S), 0.02, 0.5)


WALL = sandstone('duSandstone', '#c69d66', '#b78d58', '#e6e0d8')
TOWER = sandstone('duSandstoneTower', '#bd955f', '#aa854f', '#e3ddd5')
EE = sandstone('duSandstoneEE', '#cba56f', '#b99463', '#e6e0d8')
KEEPW = sandstone('duKeepStone', '#c8a671', '#b69361', '#e6e0d8')
TRIM = cavity(material('duTrim', '#dbbb88', 0.72, vary='#cdac78', vary_scale=1.0 / S, bump=0.2, bump_scale=1.0 / (0.1 * S)), 0.02, 0.55)
REVEAL = cavity(material('duReveal', '#a68057', 0.85, vary='#97734d', vary_scale=1.0 / S), 0.02, 0.5)
GLASS = material('duGlass', '#27313d', 0.5)
SHADE = material('duShade', '#2c2723', 0.95)
LOUVRE = material('duLouvre', '#6a5c4c', 0.8)
DOOR = material('duDoor', '#4e3524', 0.7, vary='#3f2b1e', vary_scale=1.0 / (0.3 * S))
LEAD = cavity(banded(material('duLead', '#7b858c', 0.48, vary='#6e787f', vary_scale=1.0 / (2.0 * S), metallic=0.3), 'X', 40.0, strength=0.15), 0.02, 0.6)
LEADY = cavity(banded(material('duLeadY', '#7b858c', 0.48, vary='#6e787f', vary_scale=1.0 / (2.0 * S), metallic=0.3), 'Y', 40.0, strength=0.15), 0.02, 0.6)
ROLL = material('duLeadRoll', '#8e989e', 0.42, metallic=0.3)
FLAT = material('duLeadFlat', '#6f787e', 0.55, metallic=0.25)
OAR = material('duOar', '#e9e2cf', 0.5)
HULL = material('duHull', '#f1ece0', 0.4)
HULL2 = material('duHullBlue', '#2f5d8a', 0.45)
ROLES = {'wall': WALL, 'tower': TOWER, 'ee': EE, 'keep': KEEPW, 'trim': TRIM, 'reveal': REVEAL, 'glass': GLASS, 'shade': SHADE,
         'louvre': LOUVRE, 'door': DOOR, 'lead': LEAD, 'leadY': LEADY, 'roll': ROLL, 'flat': FLAT}
WATER = material('duWear', '#4a6a5f', 0.16, vary='#557668', vary_scale=8.0, bump=0.05, bump_scale=70.0, coat=0.5)
WATER['own_cut'] = True
PATH = material('duPath', '#c7b693', 0.95, vary='#b9a785', vary_scale=60.0, bump=0.3, bump_scale=700.0)
FLOOR = material('duWoodFloor', '#506a34', 0.95, vary='#5c7539', vary_scale=40.0, bump=0.4, bump_scale=500.0)
FLAGS = cavity(ashlar('duFlags', '#c4ae89', '#a08c6c', '#b7a17c', 1.3, 0.9, S), 0.015, 0.5)

# ------------------------------------------------------------------ the river, the gorge and the peninsula
HW = 10.0                                           # the river's half width
PATH_W = 3.4                                        # the towpath's shelf beside it
GW = 9.0                                            # the wooded gorge's width
FAR_H = 3.2                                         # the far bank's top
CTRL = [(207.0, 108.0), (196.0, 96.0), (185.0, 89.0), (168.0, 81.5), (148.0, 74.0), (126.0, 71.0), (104.0, 72.0), (86.0, 78.0),
        (73.0, 89.0), (63.0, 104.0)]                # the river's middle as (bearing, metres out) about the tile's middle


def catmull(pts, per):
    P = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(per):
            t = k / per
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    return out + [pts[-1]]


RIVER = catmull([(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a, r in CTRL], 60)
NORM = []                                           # each point's normal towards the peninsula
for i, (u, v) in enumerate(RIVER):
    a, b = RIVER[max(i - 1, 0)], RIVER[min(i + 1, len(RIVER) - 1)]
    tu, tv = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(tu, tv)
    nu, nv = -tv / ln, tu / ln
    if nu * -u + nv * -v < 0:
        nu, nv = -nu, -nv
    NORM.append((nu, nv))
KD = KDTree(len(RIVER))
for i, (u, v) in enumerate(RIVER):
    KD.insert((u, v, 0.0), i)
KD.balance()


def river_d(u, v):
    """How far a spot lies from the river's middle, above 0 on the peninsula's side."""
    co, i, dist = KD.find((u, v, 0.0))
    nu, nv = NORM[i]
    return dist if (u - co.x) * nu + (v - co.y) * nv >= 0 else -dist


def river_at(bearing):
    """The river's middle nearest a bearing: its point, its normal to the peninsula and its index."""
    a = math.radians(bearing)
    best = min(range(len(RIVER)), key=lambda i: abs(math.atan2(RIVER[i][1], RIVER[i][0]) - math.atan2(math.sin(a), math.cos(a))))
    return RIVER[best], NORM[best], best


# Prebends Bridge across the river, its axis square to the river, from the peninsula's side (s < 0) out
(BU, BV), (BNU, BNV), _ = river_at(127.0)
BAU, BAV = -BNU, -BNV                               # along the bridge, outwards
DECK = 4.6
SA_, SB_ = -17.6, 14.2                              # the bridge's ends, into the gorge's side and onto the far bank's ramp


def bridge_local(u, v):
    du, dv = u - BU, v - BV
    return du * BAU + dv * BAV, -du * BAV + dv * BAU


KU, KV = -12.0, -58.0                               # the keep, behind the cathedral as the camera sees it
KX, KY = model(KU, KV)
KZ = 5.0                                            # the motte's top


def ground_m(u, v):
    """The ground's height in metres above the river at a spot (camera coordinates)."""
    d = river_d(u, v)
    if abs(d) <= HW:
        return 0.0
    a = abs(d) - HW
    if a < 0.6:
        h = 0.4 * sst(0.0, 0.6, a)
    elif a < PATH_W:
        h = 0.4
    elif d > 0:
        gw = GW + 1.2 * math.sin(0.08 * u + 0.05 * v) + 0.7 * math.sin(0.19 * u - 0.13 * v)
        t = min(1.0, (a - PATH_W) / gw)
        h = 0.4 + (ZB - 0.4) * t * t * (3 - 2 * t)
    else:
        t = min(1.0, (a - PATH_W) / 3.0)
        h = 0.4 + (FAR_H - 0.4) * t * t * (3 - 2 * t)
    s, c = bridge_local(u, v)
    if s > 11.0 and abs(c) < 9.0:                     # the far bank's ramp up to the bridge's deck
        h = max(h, (DECK - 0.05) * sst(11.0, 13.5, s) * (1.0 - sst(3.2, 7.5, abs(c))))
    km = math.hypot(u - KU, v - KV)
    if d > 0 and km < 14.0:                           # the castle's motte
        h += KZ * (1.0 - sst(9.6, 14.0, km))
    return h


# ------------------------------------------------------------------ the cathedral's plan (x east, y north, z above the peninsula's top)
AH, MH, RIDGE = 12.0, 22.5, 27.6                    # the aisles' and high walls' heads, the high roofs' ridge
NAVE, CHOIR = (-57.0, -10.0), (4.0, 36.0)
TX0, TX1, TY, TT = -10.5, 4.5, 7.5, 61.5            # the central tower
WX0, WX1, WT = -68.0, -57.0, 43.0                   # the west towers
GX0, GX1, GY, GH = -82.0, -67.8, 12.5, 10.5         # the Galilee
NX0, NX1, NY, NH = 36.0, 48.0, 20.0, 23.5           # the Chapel of the Nine Altars
RECTS = [(GX0, -GY, GX1, GY), (WX0, -16.5, WX1, 16.5), (NAVE[0], -15.6, NAVE[1], 15.6), (-10.5, -28.0, 4.5, 28.0),
         (CHOIR[0], -15.6, CHOIR[1], 15.6), (NX0, -NY, NX1, NY)]


def near_church(mx, my, m):
    return (any(x0 - m < mx < x1 + m and y0 - m < my < y1 + m for x0, y0, x1, y1 in RECTS)
            or math.hypot(mx - KX, my - KY) < 9.0 + m)


def seg_d(pu, pv, a, b):
    du, dv = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((pu - a[0]) * du + (pv - a[1]) * dv) / (du * du + dv * dv)))
    return math.hypot(pu - a[0] - t * du, pv - a[1] - t * dv)


BRIDGE_IN = (BU + BAU * SA_, BV + BAV * SA_)
PATHS = [([(-11.0, 40.0), (BRIDGE_IN[0] + 4.0, BRIDGE_IN[1] - 2.0), BRIDGE_IN], 1.3)]


def on_path(u, v):
    return any(seg_d(u, v, a, b) < hw for pts, hw in PATHS for a, b in zip(pts, pts[1:]))


class Site:
    """The peninsula's paint: the river, the towpaths on both banks, the gorge's wooded floor, flags at the
    cathedral's and the keep's feet, the path down to the bridge."""
    order = 0

    def __init__(self, land_):
        self.water = land_.mat(WATER)
        self.path = land_.mat(PATH)
        self.floor = land_.mat(FLOOR)
        self.flags = land_.mat(FLAGS)

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        mx, my = x / S + OX, y / S + OY
        u, v = view(mx, my)
        d = river_d(u, v)
        if abs(d) < HW:
            return self.water
        r = math.hypot(u, v)
        if HW + 0.9 < abs(d) < HW + PATH_W - 0.3 and r < REACH - 2.0:
            return self.path
        if d > 0 and near_church(mx, my, 2.2):
            return self.flags
        if d > 0 and on_path(u, v) and r < REACH - 2.0:
            return self.path
        if HW + PATH_W < d < HW + PATH_W + GW - 1.0:
            return self.floor
        return None

    def clear(self, x, y, r):
        mx, my = x / S + OX, y / S + OY
        u, v = view(mx, my)
        d = river_d(u, v)
        rr = r / S
        return abs(d) > HW + PATH_W + rr and not near_church(mx, my, rr + 3.0) and not on_path(u, v)

    def dress(self):
        """Nothing to lay: the paint is the ground's."""


land = Land(base=lambda x, y: ground_m(*view(x / S + OX, y / S + OY)) * S, grass=('#5d8a39', '#679343'))
land.add(Site(land))
land.build()


def gz(u, v):
    """The ground's height in metres at a spot (camera coordinates)."""
    mx, my = model(u, v)
    tx, ty = PL.xy(mx, my)
    return land.z(tx, ty) / S


# ------------------------------------------------------------------ openings cut into the walls
WALLS = {}                                          # role -> the walls the openings are cut into, one solid each
CUTS = []                                           # one solid per cutter: overlapping cutters in one mesh cancel out


def wb(role):
    bm = bmesh.new()
    WALLS.setdefault(role, []).append(bm)
    return bm


def wbox(role, x0, y0, x1, y1, z0, z1):
    PL.box(wb(role), min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), z0, z1)


def wsolid(role, outline, z0, z1):
    PL.solid(wb(role), outline, z0, z1)


def at(x, y, nx, ny, u, d):
    return x - ny * u + nx * d, y + nx * u + ny * d


def cutter(x, y, nx, ny, prof, d_out, d_in):
    """A cutter through a wall's face: the (u, z) outline from d_out in front of the face to d_in behind it."""
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(PL.p(*at(x, y, nx, ny, u, d_out), z)) for u, z in prof],
              [bm.verts.new(PL.p(*at(x, y, nx, ny, u, -d_in), z)) for u, z in prof])
    CUTS.append(bm)


ARCH_R = {'pointed': 1.0, 'lancet': 1.3, 'perp': 0.72}


def curve(w, h, shape, n=12):
    """An opening's head, w wide and h high, as (u, z) from its right springing over to its left."""
    if shape == 'rect':
        return [(w / 2, h), (-w / 2, h)]
    if shape == 'round':
        sp = h - w / 2
        return [(w / 2 * math.cos(math.pi * k / n), sp + w / 2 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    R = ARCH_R[shape] * w
    cx = w / 2 - R
    amax = math.acos(-cx / R)
    sp = h - R * math.sin(amax)
    right = [(cx + R * math.cos(amax * k / n), sp + R * math.sin(amax * k / n)) for k in range(n)] + [(0.0, h)]
    return right + [(-u, z) for u, z in reversed(right[:-1])]


def outline(w, h, shape):
    return [(-w / 2, 0.0), (w / 2, 0.0)] + curve(w, h, shape)


def head_z(w, h, shape, u):
    c = curve(w, h, shape)
    for (u0, z0), (u1, z1) in zip(c, c[1:]):
        if u1 <= u <= u0 and u0 > u1:
            return z0 + (z1 - z0) * (u - u0) / (u1 - u0)
    return c[0][1]


def head_band(wo, ho, wi, hi, shape):
    """The arched head of a moulding between two openings, from springing to springing."""
    return curve(wo, ho, shape) + list(reversed(curve(wi, hi, shape)))


def hood_shape(w, h, shape, t, drop):
    """A hood mould over an opening w x h: the band t wide round its head, dropping `drop` at each end."""
    o, i = curve(w + 2 * t, h + t, shape), curve(w, h, shape)
    sp = i[0][1]
    return [(w / 2, sp - drop), (w / 2 + t, sp - drop)] + o + [(-w / 2 - t, sp - drop), (-w / 2, sp - drop)] + list(reversed(i))


def opening(x, y, z, w, h, nx, ny, shape='round', depth=1.0, orders=1, step=0.4, kind='glass', lights=1, transoms=(), heads=False,
            chevron=False, shafts=True, hood=True, sill=True, geometric=False, frame='trim'):
    """A window, door or blind arch cut into the wall in real depth: the opening, its orders stepping back round it,
    the glass (or louvres, a door, or the wall itself in a blind arch) set well back, mullions, transoms and tracery
    standing in front of the glass, nook shafts in the orders' angles with a roll over each, chevron round the outer
    order, and a hood mould and a sill standing proud of the face."""
    cutter(x, y, nx, ny, [(u, z + v) for u, v in outline(w, h, shape)], 0.6, depth)
    rec = [0.0] + [0.25 * (orders + 1 - k) for k in range(1, orders + 1)]
    for k in range(1, orders + 1):
        o = step * k
        cutter(x, y, nx, ny, [(u, z - 0.03 * k + v) for u, v in outline(w + 2 * o, h + o, shape)], 0.5 + 0.03 * k, rec[k])
    if kind in ('glass', 'louvre', 'door'):
        role = {'glass': 'glass', 'louvre': 'shade', 'door': 'door'}[kind]
        K.relief(role, x, y, nx, ny, -(depth - 0.04), -(depth - 0.16), [(u, z - 0.08 + v) for u, v in outline(w + 0.24, h + 0.16, shape)])
    sp = curve(w, h, shape)[0][1]
    front = -(rec[1] + 0.12) if orders else -0.12
    if kind == 'louvre':
        zz = z + 0.45
        while zz + 0.3 < z + sp:
            K.relief('louvre', x, y, nx, ny, -(depth - 0.2), front - 0.12, quad(-w / 2 - 0.1, zz, w / 2 + 0.1, zz + 0.17))
            zz += 0.55
    if kind == 'door':
        for k in range(1, 4):
            u = -w / 2 + w * k / 4
            K.relief('door', x, y, nx, ny, -(depth - 0.1), -(depth - 0.22), quad(u - 0.04, z, u + 0.04, z + head_z(w, h, shape, u)))
        for zz in (0.25, 0.7):
            K.relief('trim', x, y, nx, ny, -(depth - 0.1), -(depth - 0.24), quad(-w / 2 + 0.1, z + h * zz, w / 2 - 0.25, z + h * zz + 0.1))
    dm0, dm1 = -(depth - 0.1), front
    if lights > 1:
        lw = w / lights
        for k in range(1, lights):
            u = -w / 2 + lw * k
            top = sp + 0.3 if geometric else head_z(w, h, shape, u) + 0.3
            K.relief(frame, x, y, nx, ny, dm0, dm1, quad(u - 0.1, z - 0.1, u + 0.1, z + top))
        for t in transoms:
            K.relief(frame, x, y, nx, ny, dm0, dm1 - 0.05, quad(-w / 2 - 0.1, z + h * t - 0.09, w / 2 + 0.1, z + h * t + 0.09))
        if heads:                                   # each light's arched head under the springing
            hl = sp - 0.1
            for k in range(lights):
                uc = -w / 2 + lw * (k + 0.5)
                c = curve(lw, hl, 'round' if shape == 'round' else 'pointed')
                top = sp + (0.15 if geometric else 0.7)
                K.relief(frame, x, y, nx, ny, dm0, dm1 - 0.03, [(uc + uu, z + zz) for uu, zz in [(lw / 2, top), (-lw / 2, top)] + list(reversed(c))])
        if geometric:                               # Geometric tracery: a ring over each pair of lights, a big ring over them all
            rr = w * 0.2
            zc = z + sp + (h - sp) * 0.42
            ring_relief(x, y, nx, ny, 0.0, zc, rr + 0.14, rr - 0.12, dm0, dm1 - 0.02, frame)
            for s_ in (-1, 1):
                ring_relief(x, y, nx, ny, s_ * w / 4, z + sp + 0.55, w * 0.11 + 0.1, w * 0.11 - 0.1, dm0, dm1 - 0.06, frame)
    if shafts and orders:
        for k in range(1, orders + 1):
            d0, d1 = -(rec[k] + 0.08), -(rec[k + 1] if k < orders else 0.0) - 0.05
            for s_ in (-1, 1):
                u = s_ * (w / 2 + step * (k - 0.5))
                K.relief(frame, x, y, nx, ny, d0, d1, quad(u - 0.12, z - 0.03 * k, u + 0.12, z + sp - 0.3))
                K.relief(frame, x, y, nx, ny, d0, d1 + 0.02, quad(u - 0.19, z + sp - 0.34, u + 0.19, z + sp - 0.02))
            if shape == 'round' or shape == 'lancet':
                wo, wi = w + 2 * step * k - 0.06, w + 2 * step * (k - 1) + 0.06
                K.relief(frame, x, y, nx, ny, d0, d1 - 0.03, [(u, z + zz) for u, zz in head_band(wo, h + step * k - 0.03, wi, h + step * (k - 1) + 0.03, shape)])
    ro = w / 2 + step * orders
    if chevron and shape == 'round':                # chevron: a band round the outer order and its zigzag of teeth
        K.relief(frame, x, y, nx, ny, -0.1, 0.1, [(u, z + zz) for u, zz in head_band(2 * ro + 1.0, h + step * orders + 0.5, 2 * ro + 0.04, h + step * orders + 0.02, 'round')])
        n = max(5, round(math.pi * (ro + 0.26) / 0.62))
        for k in range(n):
            a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
            am = (a0 + a1) / 2
            K.relief(frame, x, y, nx, ny, -0.05, 0.25, [((ro + 0.06) * math.cos(a0), z + sp + (ro + 0.06) * math.sin(a0)),
                                                        ((ro + 0.06) * math.cos(a1), z + sp + (ro + 0.06) * math.sin(a1)),
                                                        ((ro + 0.47) * math.cos(am), z + sp + (ro + 0.47) * math.sin(am))])
    if hood:
        gap = 0.56 if (chevron and shape == 'round') else 0.06
        wh, hh = 2 * (ro + gap), h + step * orders + gap
        K.relief(frame, x, y, nx, ny, -0.1, 0.3, [(u, z + zz) for u, zz in hood_shape(wh, hh, shape, 0.22, 0.45)])
        hs = curve(wh, hh, shape)[0][1]
        for s_ in (-1, 1):
            K.relief(frame, x, y, nx, ny, -0.1, 0.36, quad(s_ * (wh / 2 + 0.11) - 0.2, z + hs - 0.8, s_ * (wh / 2 + 0.11) + 0.2, z + hs - 0.42))
    if sill:
        K.relief(frame, x, y, nx, ny, -0.1, 0.26, quad(-(ro + 0.25), z - 0.32, ro + 0.25, z - 0.03))


def ring_relief(x, y, nx, ny, uc, zc, ro, ri, d0, d1, role):
    """A ring of tracery as two half rings, so each is one plain outline."""
    n = 16
    for s_ in (1, -1):
        outer = [(uc + ro * math.cos(math.pi * k / n), zc + s_ * ro * math.sin(math.pi * k / n)) for k in range(n + 1)]
        inner = [(uc + ri * math.cos(math.pi * k / n), zc + s_ * ri * math.sin(math.pi * k / n)) for k in range(n, -1, -1)]
        K.relief(role, x, y, nx, ny, d0, d1, outer + inner)


def rose(x, y, zc, r, nx, ny, role, depth=1.1, spokes=12):
    """A rose window cut into the wall: the round opening with an order round it, the glass set back, and its
    tracery standing in front of the glass: the rim, a ring of little roundels, spokes from a ring at the hub;
    mouldings standing proud round it on the face."""
    def circ(rr, n=48):
        return [(rr * math.cos(2 * math.pi * k / n), zc + rr * math.sin(2 * math.pi * k / n)) for k in range(n)]
    cutter(x, y, nx, ny, circ(r), 0.6, depth)
    cutter(x, y, nx, ny, circ(r + 0.5), 0.55, 0.3)
    K.relief('glass', x, y, nx, ny, -(depth - 0.04), -(depth - 0.16), circ(r + 0.15))
    d0, d1 = -(depth - 0.1), -0.42
    ring_relief(x, y, nx, ny, 0.0, zc, r + 0.1, r - 0.32, d0, d1, 'trim')
    ring_relief(x, y, nx, ny, 0.0, zc, r * 0.3 + 0.16, r * 0.3 - 0.16, d0, d1, 'trim')
    K.relief('trim', x, y, nx, ny, d0, d1 + 0.05, [(r * 0.12 * math.cos(2 * math.pi * k / 12), zc + r * 0.12 * math.sin(2 * math.pi * k / 12)) for k in range(12)])
    for k in range(spokes):
        a = 2 * math.pi * k / spokes
        ca, sa = math.cos(a), math.sin(a)
        pu, pz = -sa * 0.11, ca * 0.11
        r0, r1 = r * 0.3, r - 0.25
        K.relief('trim', x, y, nx, ny, d0, d1 - 0.03, [(r0 * ca + pu, zc + r0 * sa + pz), (r1 * ca + pu, zc + r1 * sa + pz),
                                                     (r1 * ca - pu, zc + r1 * sa - pz), (r0 * ca - pu, zc + r0 * sa - pz)])
        b = a + math.pi / spokes                      # a roundel between each pair of spokes near the rim
        rc = r * 0.7
        ring_relief(x, y, nx, ny, rc * math.cos(b), zc + rc * math.sin(b), r * 0.15 + 0.08, r * 0.15 - 0.08, d0, d1 - 0.06, 'trim')
    ring_relief(x, y, nx, ny, 0.0, zc, r + 0.95, r + 0.55, -0.1, 0.2, role)
    ring_relief(x, y, nx, ny, 0.0, zc, r + 1.25, r + 0.98, -0.1, 0.36, role)


def arcade(x, y, nx, ny, u0, u1, z0, h, n):
    """Interlaced blind arcading: the field cut back into the wall, shafts standing in it and round arches each
    spanning two bays, overlapping, at two depths so they read as interlaced."""
    cutter(x, y, nx, ny, quad(u0, z0, u1, z0 + h), 0.5, 0.32)
    p = (u1 - u0) / n
    zs = z0 + h - p - 0.18
    for k in range(n + 1):
        u = u0 + p * k
        K.relief('trim', x, y, nx, ny, -0.4, -0.06, quad(u - 0.13, z0 - 0.05, u + 0.13, zs))
        K.relief('trim', x, y, nx, ny, -0.4, -0.03, quad(u - 0.2, zs - 0.28, u + 0.2, zs + 0.02))
    for k in range(n - 1):
        uc = u0 + p * (k + 1)
        band = [(uc + uu, zs + zz) for uu, zz in head_band(2 * p + 0.22, p + 0.11, 2 * p - 0.22, p - 0.11, 'round')]
        K.relief('trim', x, y, nx, ny, -0.4, -0.08 - 0.05 * (k % 2), band)


def offset_line(pts, d, closed=False):
    n = len(pts)
    segs = [(pts[k], pts[(k + 1) % n]) for k in range(n if closed else n - 1)]
    nrm = []
    for (ax, ay), (bx, by) in segs:
        ln = math.hypot(bx - ax, by - ay)
        nrm.append(((by - ay) / ln, -(bx - ax) / ln))
    out = []
    for k in range(n):
        if closed:
            a, b = nrm[k - 1], nrm[k]
        else:
            a, b = nrm[max(k - 1, 0)], nrm[min(k, len(nrm) - 1)]
        dot = a[0] * b[0] + a[1] * b[1]
        out.append((pts[k][0] + d * (a[0] + b[0]) / (1 + dot), pts[k][1] + d * (a[1] + b[1]) / (1 + dot)))
    return out


def battlement(pts, z, role, closed=False, out=0.3, t=0.7, wall_h=0.75, merlon_h=0.85, step=1.8, mw=0.95, corbels=True):
    """A battlemented parapet on a wall head along pts (the outside to the right of the line): the corbel table
    under it, the parapet wall corbelled out from the face, merlons with their copings."""
    inner, outer = offset_line(pts, out - t, closed), offset_line(pts, out, closed)
    n = len(pts)
    for k in range(n if closed else n - 1):
        j = (k + 1) % n
        K.solid(role, [inner[k], inner[j], outer[j], outer[k]], z - 0.12, z + wall_h)
        (ax, ay), (bx, by) = pts[k], pts[j]
        ln = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / ln, (by - ay) / ln
        nx, ny = uy, -ux
        a = math.atan2(uy, ux)
        m = max(1, round(ln / step))
        for q in range(m):
            s = (q + 0.5) * ln / m
            cx, cy = ax + ux * s + nx * (out - t / 2), ay + uy * s + ny * (out - t / 2)
            K.turned_box(role, cx, cy, mw, t, z + wall_h - 0.05, z + wall_h + merlon_h, a)
            K.turned_box('trim', cx, cy, mw + 0.12, t + 0.12, z + wall_h + merlon_h - 0.06, z + wall_h + merlon_h + 0.1, a)
        if corbels:
            for q in range(max(1, int(ln / 0.9))):
                s = (q + 0.5) * ln / max(1, int(ln / 0.9))
                cx, cy = ax + ux * s + nx * (out / 2 - 0.05), ay + uy * s + ny * (out / 2 - 0.05)
                K.turned_box('trim', cx, cy, 0.36, out + 0.1, z - 0.55, z - 0.08, a)


def lead_roof(axis, a0, a1, c0, c1, z0, z1, rolls=1.4):
    """A lead roof over a vessel: two slopes from eaves at c0 and c1 (height z0) to the ridge between them (z1), run from
    a0 to a1 along `axis`; the lead's rolls down each slope every `rolls` metres, and the ridge roll."""
    cm = (c0 + c1) / 2
    prism = K.prism_x if axis == 'x' else K.prism_y
    prism('lead' if axis == 'x' else 'leadY', a0, a1, [(c0, z0 - 0.4), (c0, z0), (cm, z1), (c1, z0), (c1, z0 - 0.4), (cm, z1 - 0.5)])
    n = max(1, int((a1 - a0) / rolls))
    for k in range(1, n):
        a = a0 + (a1 - a0) * k / n
        for c in (c0, c1):
            prism('roll', a - 0.1, a + 0.1, [(c, z0 - 0.06), (cm, z1 - 0.06), (cm, z1 + 0.13), (c, z0 + 0.13)])
    prism('roll', a0, a1, [(cm - 0.24, z1 - 0.1), (cm + 0.24, z1 - 0.1), (cm + 0.16, z1 + 0.15), (cm, z1 + 0.26), (cm - 0.16, z1 + 0.15)])


def lead_lean(axis, a0, a1, c_out, z_out, c_in, z_in, rolls=1.4):
    """An aisle's lean-to lead roof from its eave at c_out up to the high wall at c_in, with its rolls."""
    prism = K.prism_x if axis == 'x' else K.prism_y
    prism('lead' if axis == 'x' else 'leadY', a0, a1, [(c_out, z_out - 0.4), (c_out, z_out), (c_in, z_in), (c_in, z_in - 0.4)])
    n = max(1, int((a1 - a0) / rolls))
    for k in range(1, n):
        a = a0 + (a1 - a0) * k / n
        prism('roll', a - 0.1, a + 0.1, [(c_out, z_out - 0.06), (c_in, z_in - 0.06), (c_in, z_in + 0.13), (c_out, z_out + 0.13)])


def cross(x, y, z, along_x, h=1.9):
    K.box('trim', x - 0.15, y - 0.15, x + 0.15, y + 0.15, z - 0.3, z + h)
    if along_x:
        K.box('trim', x - 0.6, y - 0.13, x + 0.6, y + 0.13, z + h * 0.6, z + h * 0.6 + 0.26)
    else:
        K.box('trim', x - 0.13, y - 0.6, x + 0.13, y + 0.6, z + h * 0.6, z + h * 0.6 + 0.26)


def gable_end(axis, face, inward, c0, c1, z0, apex, role):
    """A gable on an end wall at `face` (x when axis is 'x'), the building lying `inward` (+1 or -1) from it, across
    from c0 to c1: its wall (cut like the others), a coping standing proud along its rakes with crockets up them, and a
    cross at its apex."""
    cm = (c0 + c1) / 2
    s = (apex - z0) / (cm - c0)
    f0, f1 = sorted((face, face + inward * 1.0))
    (PL.prism_x if axis == 'x' else PL.prism_y)(wb(role), f0, f1, [(c0, z0 - 0.4), (c1, z0 - 0.4), (cm, apex)])
    g0, g1 = sorted((face - inward * 0.3, face + inward * 1.1))
    prism = K.prism_x if axis == 'x' else K.prism_y
    prism('trim', g0, g1, [(c0 - 0.45, z0 - 0.1), (cm, apex + 0.45 * s), (c1 + 0.45, z0 - 0.1), (c1 + 0.2, z0 - 0.1), (cm, apex - 0.2 * s), (c0 - 0.2, z0 - 0.1)])
    for i in range(1, 6):
        t = i / 6
        for cc in (c0 + (cm - c0) * t, c1 + (cm - c1) * t):
            zz = z0 + (apex - z0) * t + 0.55 + 0.35 * s
            if axis == 'x':
                K.blob('trim', face - inward * 0.1, cc, zz, 0.3)
            else:
                K.blob('trim', cc, face - inward * 0.1, zz, 0.3)
    if axis == 'x':
        cross(face + inward * 0.4, cm, apex + 0.45 * s, False)
    else:
        cross(cm, face + inward * 0.4, apex + 0.45 * s, True)


def turret(role, x, y, r, z0, z1, rings=(), cap_h=4.5, crown=True):
    """An octagonal turret: rings of moulding round it, a battlemented crown, and a faceted spirelet with crockets up
    its edges and a finial."""
    oc = [(x + r * math.cos(math.pi / 8 + k * math.pi / 4), y + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    K.solid(role, oc, z0, z1)
    for zr in rings:
        K.band('trim', oc, zr - 0.18, zr + 0.18, 0.16)
    zc = z1
    if crown:
        battlement(oc, z1, role, closed=True, out=0.18, t=0.45, wall_h=0.45, merlon_h=0.6, step=1.15, mw=0.5, corbels=False)
        zc = z1 + 0.5
    rc = r * 0.86
    base = [(x + rc * math.cos(math.pi / 8 + k * math.pi / 4), y + rc * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    K.solid(role, base, zc - 0.6, zc + 0.05)
    K.polygon_roof('trim', base, (x, y, zc + cap_h), zc)
    K.band('trim', base, zc - 0.05, zc + 0.3, 0.1)
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        for t in (0.25, 0.45, 0.65, 0.82):
            K.blob('trim', x + rc * (1 - t) * math.cos(a), y + rc * (1 - t) * math.sin(a), zc + cap_h * t, max(0.17, r * 0.12))
    K.blob('trim', x, y, zc + cap_h + 0.22, max(0.24, r * 0.17), 1.5)


def rect_ol(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ------------------------------------------------------------------ the nave and the choir, their aisles
for (x0, x1), name in ((NAVE, 'nave'), (CHOIR, 'choir')):
    xe = x1 + 0.4 if name == 'nave' else x1 + 0.3
    wbox('wall', x0 - 0.4, -7.0, xe, 7.0, -1.0, MH)
    for sy in (-1.0, 1.0):
        wbox('wall', x0, sy * 6.8, x1, sy * 15.6, -1.0, AH)
    ol = rect_ol(x0, -15.6, x1, 15.6)
    K.plinth('trim', ol, h=0.95 if name == 'nave' else 1.05, out=0.3)
    K.string_course('trim', ol, 2.75 if name == 'nave' else 2.85, out=0.2, h=0.3)
    K.string_course('trim', rect_ol(x0, -7.0, x1, 7.0), 16.35 if name == 'nave' else 16.45, out=0.2, h=0.3)
    roof_x0, roof_x1 = (x0 - 0.3, TX0 + 0.3) if name == 'nave' else (TX1 - 0.3, 41.0)
    lead_roof('x', roof_x0, roof_x1, -6.7, 6.7, MH - 0.1, RIDGE)
    for sy in (-1.0, 1.0):
        lead_lean('x', x0, x1, sy * 15.3, AH - 0.05, sy * 7.0, 16.0)
    battlement([(x0, -15.6), (x1, -15.6)], AH, 'wall')
    battlement([(x1, 15.6), (x0, 15.6)], AH, 'wall', corbels=False)
    battlement([(x0 - 0.4, -7.0), (x1 + 0.4, -7.0)], MH, 'wall')
    battlement([(x1 + 0.4, 7.0), (x0 - 0.4, 7.0)], MH, 'wall', corbels=False)
    n = 6 if name == 'nave' else 4
    bay = (x1 - x0) / n
    for k in range(1, n):                           # the flat Norman buttresses, and pilaster strips on the clerestory
        xb = x0 + bay * k
        K.side_prism('wall', xb, -15.6, 0.0, -1.0, 1.8, [(-0.3, -1.0), (0.85, -1.0), (0.85, 1.4), (0.6, 1.75), (0.6, AH - 0.7), (-0.3, AH - 0.7)])
        K.side_prism('wall', xb, -7.0, 0.0, -1.0, 1.3, [(-0.3, 15.9), (0.38, 15.9), (0.38, MH - 0.7), (-0.3, MH - 0.7)])
    for k in range(n):
        xc = x0 + bay * (k + 0.5)
        if name == 'nave':
            opening(xc, -15.6, 3.0, 2.2, 6.2, 0.0, -1.0, 'round', depth=1.1, orders=1, chevron=True, sill=False)
            opening(xc, -7.0, 16.7, 1.8, 4.2, 0.0, -1.0, 'round', depth=0.9, orders=1, step=0.35, sill=False)
        else:                                       # the choir's aisle windows were given Decorated tracery
            opening(xc, -15.6, 3.0, 2.6, 6.4, 0.0, -1.0, 'pointed', depth=1.1, orders=2, step=0.3, lights=2, heads=True, geometric=True,
                    shafts=False, sill=False)
            opening(xc, -7.0, 16.7, 1.8, 4.2, 0.0, -1.0, 'round', depth=0.9, orders=1, step=0.35, sill=False)

# ------------------------------------------------------------------ the transepts
for sy in (-1.0, 1.0):
    y_end = sy * 28.0
    wbox('wall', -10.0, sy * 7.0, 4.0, y_end, -1.0, MH)
    ol = rect_ol(-10.0, min(sy * 7.0, y_end), 4.0, max(sy * 7.0, y_end))
    K.plinth('trim', ol, h=1.15, out=0.3)
    K.string_course('trim', ol, 2.65, out=0.2, h=0.3)
    if sy < 0:                                      # the great window breaks the upper string course on the south end
        run = [(1.5, -28.0), (4.0, -28.0), (4.0, -7.0), (-10.0, -7.0), (-10.0, -28.0), (-7.5, -28.0)]
        outer = offset_line(run, 0.2)
        for k in range(len(run) - 1):
            K.solid('trim', [run[k], run[k + 1], outer[k + 1], outer[k]], 14.45, 14.75)
    else:
        K.string_course('trim', ol, 14.6, out=0.2, h=0.3)
    lead_roof('y', min(sy * 7.6, sy * 27.4), max(sy * 7.6, sy * 27.4), -9.7, 3.7, MH - 0.1, RIDGE)
    gable_end('y', y_end, -sy, -10.0, 4.0, MH - 0.05, RIDGE + 0.6, 'wall')
    if sy < 0:
        battlement([(4.0, -28.0), (4.0, -7.5)], MH + 0.15, 'wall')
        battlement([(-10.0, -7.5), (-10.0, -28.0)], MH + 0.15, 'wall', corbels=False)
    else:
        battlement([(4.0, 7.5), (4.0, 28.0)], MH + 0.15, 'wall', corbels=False)
        battlement([(-10.0, 28.0), (-10.0, 7.5)], MH + 0.15, 'wall', corbels=False)
    for xc in (-10.0, 4.0):                         # the turrets at the end's corners
        turret('wall', xc + (0.3 if xc > 0 else -0.3), y_end + sy * 0.3, 1.55, -1.0, MH + 3.6, rings=(2.75, 14.6, MH), cap_h=5.0)
# the south transept's end: two Norman windows, the great Perpendicular window over them
opening(-6.0, -28.0, 3.0, 2.0, 5.6, 0.0, -1.0, 'round', depth=1.0, orders=1, chevron=True, sill=False)
opening(0.0, -28.0, 3.0, 2.0, 5.6, 0.0, -1.0, 'round', depth=1.0, orders=1, chevron=True, sill=False)
opening(-3.0, -28.0, 10.2, 6.8, 12.6, 0.0, -1.0, 'perp', depth=1.4, orders=2, step=0.35, lights=5, transoms=(0.34, 0.6), heads=True,
        shafts=False)
K.side_prism('wall', -3.0, -28.0, 0.0, -1.0, 1.0, [(-0.3, -1.0), (0.7, -1.0), (0.7, 8.6), (-0.3, 9.2)])
for y in (-24.4, -18.2):                            # its east side
    opening(4.0, y, 3.0, 2.0, 5.6, 1.0, 0.0, 'round', depth=1.0, orders=1, chevron=True, sill=False)
    opening(4.0, y, 16.6, 1.8, 4.4, 1.0, 0.0, 'round', depth=0.9, orders=1, step=0.35, sill=False)
opening(4.0, -11.3, 16.9, 1.8, 4.2, 1.0, 0.0, 'round', depth=0.9, orders=1, step=0.35, sill=False)
for y in (24.4, 18.2, 11.3):
    opening(4.0, y, 16.6, 1.8, 4.4, 1.0, 0.0, 'round', depth=0.9, orders=1, step=0.35, sill=False)
K.side_prism('wall', 4.0, -21.3, 1.0, 0.0, 1.0, [(-0.3, -1.0), (0.8, -1.0), (0.8, 1.4), (0.55, 1.75), (0.55, MH - 0.7), (-0.3, MH - 0.7)])

# ------------------------------------------------------------------ the central tower
wbox('tower', TX0, -TY, TX1, TY, -1.0, TT)
TOL = rect_ol(TX0, -TY, TX1, TY)
for zz in (28.4, 45.1):
    K.string_course('trim', TOL, zz, out=0.3, h=0.42)
battlement(TOL, TT, 'tower', closed=True, out=0.35, t=0.75, wall_h=0.85, merlon_h=0.95, step=1.7)
K.box('flat', TX0 + 0.7, -TY + 0.7, TX1 - 0.7, TY - 0.7, TT - 0.4, TT + 0.18)
TC = (TX0 + TX1) / 2
for cx, sx in ((TX0, -1.0), (TX1, 1.0)):            # clasping buttresses stepping in at the corners, pinnacles over them
    for cy, sy in ((-TY, -1.0), (TY, 1.0)):
        for z0, z1, hw in ((MH, 45.0, 1.75), (45.0, 55.0, 1.5), (55.0, TT - 0.6, 1.25)):
            K.box('tower', cx - hw, cy - hw, cx + hw, cy + hw, z0, z1)
            K.band('trim', rect_ol(cx - hw, cy - hw, cx + hw, cy + hw), z1 - 0.05, z1 + 0.3, 0.12)
        turret('tower', cx + sx * 0.35, cy + sy * 0.35, 1.15, TT - 0.6, TT + 4.2, rings=(TT + 1.6,), cap_h=5.2, crown=False)
for fx, fy, nx, ny in ((TC, -TY, 0.0, -1.0), (TX1, 0.0, 1.0, 0.0)):
    for u in (-3.15, 3.15):
        px, py = at(fx, fy, nx, ny, u, 0.0)
        opening(px, py, 29.3, 2.5, 12.6, nx, ny, 'perp', depth=1.3, orders=2, step=0.32, lights=2, transoms=(0.5,), heads=True, shafts=False,
                sill=True)
        opening(px, py, 46.5, 2.5, 12.2, nx, ny, 'perp', depth=1.3, orders=2, step=0.32, kind='louvre', lights=2, transoms=(0.56,), heads=True,
                shafts=False, sill=True)
    for zz, hh in ((29.5, 12.0), (46.7, 11.6)):     # the blind panel between each pair
        opening(fx, fy, zz, 0.75, hh, nx, ny, 'perp', depth=0.3, orders=1, step=0.16, kind='blind', shafts=False, hood=False, sill=False)
    px, py = at(fx, fy, nx, ny, 0.0, 0.35)
    K.pinnacle(px, py, TT + 1.7, 4.4, 0.85, shaft='tower', top='trim', crockets='trim')
for fx, fy, nx, ny in ((TC, TY, 0.0, 1.0), (TX0, 0.0, -1.0, 0.0)):
    px, py = at(fx, fy, nx, ny, 0.0, 0.35)
    K.pinnacle(px, py, TT + 1.7, 4.4, 0.85, shaft='tower', top='trim', crockets='trim')

# ------------------------------------------------------------------ the west towers and the front between them
wbox('wall', WX0, -5.5, WX1 + 0.4, 5.5, -1.0, MH)
gable_end('x', WX0, 1.0, -5.5, 5.5, MH - 0.05, RIDGE + 0.6, 'wall')
for y0, y1 in ((-16.5, -5.5), (5.5, 16.5)):
    south = y0 < 0
    wbox('tower', WX0, y0, WX1, y1, -1.0, WT)
    ol = rect_ol(WX0, y0, WX1, y1)
    K.plinth('trim', ol, h=1.25, out=0.3)
    for zz in (12.6, 22.75, 28.55, 34.35):
        K.string_course('trim', ol, zz, out=0.22, h=0.32)
    battlement(ol, WT, 'tower', closed=True, out=0.3, t=0.7, wall_h=0.8, merlon_h=0.9, step=1.75)
    K.box('flat', WX0 + 0.7, y0 + 0.7, WX1 - 0.7, y1 - 0.7, WT - 0.4, WT + 0.16)
    for cx, sx in ((WX0, -1.0), (WX1, 1.0)):
        for cy, sy in ((y0, -1.0), (y1, 1.0)):
            K.box('tower', min(cx - sx * 1.5, cx + sx * 0.5), min(cy - sy * 1.5, cy + sy * 0.5), max(cx - sx * 1.5, cx + sx * 0.5),
                  max(cy - sy * 1.5, cy + sy * 0.5), -1.0, WT - 0.7)
            turret('tower', cx + sx * 0.25, cy + sy * 0.25, 1.25, 35.0, WT + 2.6, rings=(WT - 0.1,), cap_h=4.4)
    yc = (y0 + y1) / 2
    faces = [(WX1, yc, 1.0, 0.0, 23.0 if south else 28.8)]
    if south:
        faces.append(((WX0 + WX1) / 2, y0, 0.0, -1.0, 0.0))
    for fx, fy, nx, ny, low in faces:
        if low < 1.0:
            opening(fx, fy, 3.6, 2.0, 5.4, nx, ny, 'round', depth=1.1, orders=1, chevron=True)
            for u in (-2.7, 2.7):
                px, py = at(fx, fy, nx, ny, u, 0.0)
                opening(px, py, 13.8, 1.6, 5.2, nx, ny, 'round', depth=0.35, orders=1, step=0.3, kind='blind', hood=False, sill=False)
            opening(fx, fy, 13.8, 1.6, 5.2, nx, ny, 'round', depth=1.0, orders=1, step=0.3, chevron=True, hood=False, sill=False)
        if low < 24.0:
            arcade(fx, fy, nx, ny, -3.9, 3.9, 23.25, 5.0, 6)
        arcade(fx, fy, nx, ny, -3.9, 3.9, 29.05, 5.0, 5)
        for u in (-1.85, 1.85):
            px, py = at(fx, fy, nx, ny, u, 0.0)
            opening(px, py, 35.0, 1.7, 6.5, nx, ny, 'lancet', depth=1.0, orders=1, step=0.35, kind='louvre', hood=True, sill=True)

# ------------------------------------------------------------------ the Galilee Chapel on the gorge's edge
wbox('ee', GX0, -GY, GX1, GY, -6.0, GH)
GOL = rect_ol(GX0, -GY, GX1, GY)
K.string_course('trim', GOL, 1.6, out=0.2, h=0.3)
battlement(GOL, GH, 'ee', closed=True, out=0.3, t=0.65, wall_h=0.7, merlon_h=0.8, step=1.7)
lead_roof('y', -GY + 0.4, GY - 0.4, GX0 + 0.35, GX1 - 0.15, GH - 0.1, GH + 2.4)
for x in (-78.3, -71.6):
    opening(x, -GY, 2.0, 3.0, 6.2, 0.0, -1.0, 'perp', depth=1.2, orders=2, step=0.3, lights=3, heads=True, shafts=False)
for x, w in ((-81.2, 1.6), (-75.0, 1.4), (-68.9, 1.4)):
    K.side_prism('ee', x, -GY, 0.0, -1.0, w, [(-0.3, -6.0), (1.7, -6.0), (1.7, 3.8), (1.15, 5.0), (1.15, GH - 0.65), (-0.3, GH - 0.65)])
K.side_prism('ee', GX0, -GY + 0.8, -1.0, 0.0, 1.6, [(-0.3, -6.0), (1.7, -6.0), (1.7, 3.8), (1.15, 5.0), (1.15, GH - 0.65), (-0.3, GH - 0.65)])

# ------------------------------------------------------------------ the Chapel of the Nine Altars
wbox('ee', NX0 - 0.3, -NY, NX1, NY, -1.0, NH)
NOL = rect_ol(NX0, -NY, NX1, NY)
K.plinth('trim', NOL, h=1.35, out=0.32)
K.string_course('trim', NOL, 1.95, out=0.2, h=0.3)
lead_roof('y', -NY + 0.5, NY - 0.5, NX0 + 0.35, NX1 - 0.35, NH - 0.1, 28.6)
for sy in (-1.0, 1.0):
    gable_end('y', sy * NY, -sy, NX0, NX1, NH - 0.05, 29.3, 'ee')
battlement([(NX1, -18.4), (NX1, -7.6)], NH, 'ee')
battlement([(NX1, 7.6), (NX1, 18.4)], NH, 'ee')
battlement([(NX0, 18.4), (NX0, 15.8)], NH, 'ee', corbels=False)
battlement([(NX0, -15.8), (NX0, -18.4)], NH, 'ee', corbels=False)
# the centre of the east front: its gable, the rose window, three lancets under it
PL.prism_x(wb('ee'), NX1 - 1.0, NX1, [(-7.0, NH - 0.3), (7.0, NH - 0.3), (0.0, 30.6)])
K.prism_x('trim', NX1 - 1.1, NX1 + 0.3, [(-7.45, NH - 0.05), (0.0, 30.6 + 0.45 * 7.3 / 7.0), (7.45, NH - 0.05), (7.2, NH - 0.05), (0.0, 30.6 - 0.2 * 7.3 / 7.0),
                                         (-7.2, NH - 0.05)])
for i in range(1, 6):
    t = i / 6
    for yy in (-7.0 * (1 - t), 7.0 * (1 - t)):
        K.blob('trim', NX1 + 0.1, yy, NH + 7.1 * t + 0.75, 0.3)
cross(NX1 - 0.4, 0.0, 31.0, False)
opening(NX1, 0.0, 24.4, 1.1, 3.2, 1.0, 0.0, 'lancet', depth=0.4, orders=1, step=0.25, kind='blind', shafts=False, sill=False)
rose(NX1, 0.0, 17.5, 4.3, 1.0, 0.0, 'trim', depth=1.2, spokes=12)
for y in (-3.1, 0.0, 3.1):
    opening(NX1, y, 2.4, 1.55, 8.6, 1.0, 0.0, 'lancet', depth=1.1, orders=1, step=0.35)
for yc in (-16.4, -10.25, 10.25, 16.4):             # the side bays: paired lancets in two tiers
    for u in (-1.05, 1.05):
        opening(NX1, yc + u, 2.4, 1.2, 7.6, 1.0, 0.0, 'lancet', depth=1.0, orders=1, step=0.3, hood=False)
        opening(NX1, yc + u, 12.4, 1.2, 8.2, 1.0, 0.0, 'lancet', depth=1.0, orders=1, step=0.3, hood=False)
    for zz in (2.4, 12.4):
        K.relief('trim', NX1, yc, 1.0, 0.0, -0.1, 0.3, [(u, zz + v) for u, v in hood_shape(3.9, 8.6 if zz < 5 else 9.2, 'pointed', 0.22, 0.5)])
for y in (-13.4, -7.0, 7.0, 13.4):                  # the deep buttresses with their pinnacles
    K.side_prism('ee', NX1, y, 1.0, 0.0, 1.7, [(-0.3, -1.0), (2.4, -1.0), (2.4, 7.6), (1.9, 8.7), (1.9, 16.2), (1.3, 17.3), (1.3, NH - 0.35), (-0.3, NH - 0.35)])
    K.pinnacle(NX1 + 0.65, y, NH - 0.35, 7.4, 1.3, shaft='ee', top='trim', crockets='trim')
for sy in (-1.0, 1.0):                              # the turrets at its east corners
    turret('ee', NX1 + 0.4, sy * (NY + 0.4), 1.9, -1.0, NH + 3.5, rings=(1.95, 11.6, NH - 0.2), cap_h=5.8)
K.box('ee', NX0 - 1.0, -NY - 1.4, NX0 + 1.0, -NY + 0.6, -1.0, 20.5)
K.pinnacle(NX0, -NY - 0.4, 20.5, 6.4, 1.3, shaft='ee', top='trim', crockets='trim')
# its south end: the great window under the gable, a blind arcade of lancets under it
opening(42.0, -NY, 6.4, 6.0, 13.8, 0.0, -1.0, 'pointed', depth=1.3, orders=2, step=0.32, lights=4, heads=True, geometric=True, shafts=True)
for x in (39.2, 41.0, 42.8, 44.6):
    opening(x, -NY, 2.0, 1.05, 3.4, 0.0, -1.0, 'lancet', depth=0.35, orders=0, kind='blind', shafts=False, hood=False, sill=False)
opening(42.0, -NY, 24.0, 1.0, 2.8, 0.0, -1.0, 'lancet', depth=0.4, orders=1, step=0.22, kind='blind', shafts=False, sill=False)

# ------------------------------------------------------------------ the Castle's keep on its motte
KR = 8.6
KOL = [(KX + KR * math.cos(math.pi / 8 + k * math.pi / 4), KY + KR * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
wsolid('keep', KOL, KZ - 2.5, KZ + 19.0)
K.band('trim', KOL, KZ - 0.4, KZ + 0.9, 0.32)
for zz in (KZ + 6.6, KZ + 12.6):
    K.string_course('trim', KOL, zz, out=0.22, h=0.32)
battlement(KOL, KZ + 19.0, 'keep', closed=True, out=0.3, t=0.7, wall_h=0.8, merlon_h=0.9, step=1.75)
K.solid('flat', offset_outline(KOL, -0.7), KZ + 18.6, KZ + 19.15)
KF = KR * math.cos(math.pi / 8)
for k in (0, 7, 6, 5):                              # the faces the camera sees: east, south-east, south, south-west
    a = k * math.pi / 4
    nx, ny = math.cos(a), math.sin(a)
    fx, fy = KX + KF * nx, KY + KF * ny
    for zz in (KZ + 8.0, KZ + 14.0):
        opening(fx, fy, zz, 1.4, 2.4, nx, ny, 'rect', depth=0.8, orders=1, step=0.16, lights=2, transoms=(0.56,), shafts=False, sill=True)
    if k == 6:                                      # the door over its steps
        opening(fx, fy, KZ + 1.1, 1.8, 3.3, nx, ny, 'perp', depth=0.9, orders=2, step=0.22, kind='door', shafts=False, sill=False)
        for i in range(3):
            K.relief('trim', fx, fy, nx, ny, -0.2, 0.55 + 0.45 * (2 - i), quad(-1.6 + 0.12 * i, KZ - 0.3, 1.6 - 0.12 * i, KZ + 0.36 * (i + 1)))
    else:
        opening(fx, fy, KZ + 2.6, 1.1, 1.9, nx, ny, 'rect', depth=0.7, orders=1, step=0.14, lights=1, shafts=False, sill=True)
TA = -math.pi / 8                                   # the stair turret on its corner
TXk, TYk = KX + (KR + 1.2) * math.cos(TA), KY + (KR + 1.2) * math.sin(TA)
TOLk = [(TXk + 2.3 * math.cos(math.pi / 8 + k * math.pi / 4), TYk + 2.3 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
wsolid('keep', TOLk, KZ - 2.0, KZ + 22.6)
battlement(TOLk, KZ + 22.6, 'keep', closed=True, out=0.25, t=0.55, wall_h=0.6, merlon_h=0.75, step=1.3, mw=0.6, corbels=False)
for k in (7, 0):
    a = k * math.pi / 4
    fx, fy = TXk + 2.3 * math.cos(math.pi / 8) * math.cos(a), TYk + 2.3 * math.cos(math.pi / 8) * math.sin(a)
    for zz in (KZ + 5.0, KZ + 11.0, KZ + 17.0):
        opening(fx, fy, zz, 0.45, 1.5, math.cos(a), math.sin(a), 'rect', depth=0.6, orders=0, shafts=False, hood=False, sill=False)

# ------------------------------------------------------------------ build: the walls cut by their openings, the rest of the kit
CB = set(bpy.data.objects)
K.build(ROLES, 'du')
CUTC = bpy.data.collections.new('duCuts')
bpy.context.scene.collection.children.link(CUTC)
for k, bm in enumerate(CUTS):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(f'duCut{k}')
    bm.to_mesh(me)
    bm.free()
    me.materials.append(REVEAL)
    CUTC.objects.link(bpy.data.objects.new(f'duCut{k}', me))
for role, shells in WALLS.items():                 # the walls joined into one solid first, then the openings cut out of it
    ob = finish(f'du{role}Walls', shells[0], ROLES[role], smooth_sides=False)
    JOIN = bpy.data.collections.new(f'du{role}Join')
    bpy.context.scene.collection.children.link(JOIN)
    for k, bm in enumerate(shells[1:]):
        part = finish(f'du{role}Part{k}', bm, ROLES[role], smooth_sides=False)
        bpy.context.scene.collection.objects.unlink(part)
        JOIN.objects.link(part)
    for name, op, operands in (('join', 'UNION', JOIN), ('openings', 'DIFFERENCE', CUTC)):
        mod = ob.modifiers.new(name, 'BOOLEAN')
        mod.operation = op
        mod.solver = 'MANIFOLD'
        mod.operand_type = 'COLLECTION'
        mod.collection = operands
        mod.material_mode = 'TRANSFER'
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    ob.data = me
    print('CUT', role, len(shells), 'solids ->', len(me.polygons), 'faces')
    for part in list(JOIN.objects):
        pm = part.data
        bpy.data.objects.remove(part)
        bpy.data.meshes.remove(pm)
    bpy.data.collections.remove(JOIN)
for ob in list(CUTC.objects):
    me = ob.data
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
bpy.data.collections.remove(CUTC)
LIFT = Matrix.Translation(Vector((0.0, 0.0, ZB * S)))
for ob in set(bpy.data.objects) - CB:
    ob.matrix_world = LIFT @ ob.matrix_world

# ------------------------------------------------------------------ Prebends Bridge
BM = model(BU, BV)
BAX, BAY = CA * BAU + SA * BAV, SA * BAU - CA * BAV
BCX, BCY = -BAY, BAX


def bpt(s, c, z):
    return PL.p(BM[0] + s * BAX + c * BCX, BM[1] + s * BAY + c * BCY, z)


def belev(role, prof, c0, c1):
    """An elevation (s, z) of the bridge run across it from c0 to c1."""
    bm = KB.bm(role)
    add_prism(bm, [bm.verts.new(bpt(s, c1, z)) for s, z in prof], [bm.verts.new(bpt(s, c0, z)) for s, z in prof])


def bsect(role, prof, s0, s1):
    """A section (c, z) of the bridge run along it from s0 to s1."""
    bm = KB.bm(role)
    add_prism(bm, [bm.verts.new(bpt(s1, c, z)) for c, z in prof], [bm.verts.new(bpt(s0, c, z)) for c, z in prof])


ARCHES = [(-12.3, 1.2, 0.4), (-7.2, 2.8, 0.9), (0.0, 2.8, 0.9), (7.2, 2.8, 0.9), (12.3, 1.2, 0.4)]
BW = 2.6
prof = [(SA_, DECK), (SA_, -0.8)]
for c, R, sp in ARCHES:
    prof += [(c - R, -0.8), (c - R, sp)] + [(c - R * math.cos(math.pi * k / 14), sp + R * math.sin(math.pi * k / 14)) for k in range(1, 14)] + [(c + R, sp), (c + R, -0.8)]
prof += [(SB_, -0.8), (SB_, DECK)]
belev('bridge', prof, -BW, BW)
for c, R, sp in ARCHES:                             # the arch rings standing proud on both faces
    ring = [(c + R + 0.45, sp)] + [(c + (R + 0.45) * math.cos(math.pi * k / 14), sp + (R + 0.45) * math.sin(math.pi * k / 14)) for k in range(1, 14)] + \
           [(c - R - 0.45, sp), (c - R, sp)] + [(c - R * math.cos(math.pi * k / 14), sp + R * math.sin(math.pi * k / 14)) for k in range(1, 14)] + [(c + R, sp)]
    for c0, c1 in ((BW - 0.05, BW + 0.12), (-BW - 0.12, -BW + 0.05)):
        belev('bridgeTrim', ring, c0, c1)
for s in (-3.6, 3.6):                               # the cutwaters on the piers
    for sg in (-1.0, 1.0):
        bm = KB.bm('bridge')
        pts = [(s - 0.8, sg * (BW - 0.1)), (s + 0.8, sg * (BW - 0.1)), (s, sg * (BW + 1.5))]
        add_prism(bm, [bm.verts.new(bpt(a, b, 2.4)) for a, b in pts], [bm.verts.new(bpt(a, b, -0.8)) for a, b in pts])
        bmt = KB.bm('bridgeTrim')
        base = [bmt.verts.new(bpt(a, b, 2.35)) for a, b in ((s - 0.9, sg * (BW - 0.1)), (s + 0.9, sg * (BW - 0.1)), (s, sg * (BW + 1.65)))]
        tip = bmt.verts.new(bpt(s, sg * (BW - 0.1), 3.4))
        for k in range(3):
            bmt.faces.new((base[k], base[(k + 1) % 3], tip))
        bmt.faces.new(list(reversed(base)))
for sg in (-1.0, 1.0):
    a, b = sorted((sg * (BW - 0.1), sg * (BW + 0.2)))
    bsect('bridgeTrim', [(a, DECK - 0.35), (b, DECK - 0.35), (b, DECK - 0.02), (a, DECK - 0.02)], SA_ + 0.6, SB_ - 0.3)
    a, b = sorted((sg * (BW - 0.55), sg * (BW + 0.08)))
    bsect('bridge', [(a, DECK - 0.1), (b, DECK - 0.1), (b, DECK + 1.05), (a, DECK + 1.05)], SA_ + 0.6, SB_ - 0.3)
    a, b = sorted((sg * (BW - 0.63), sg * (BW + 0.16)))
    bsect('bridgeTrim', [(a, DECK + 1.0), (b, DECK + 1.0), (b, DECK + 1.22), (a, DECK + 1.22)], SA_ + 0.5, SB_ - 0.2)
bsect('bridgePath', [(-BW + 0.5, DECK - 0.08), (BW - 0.5, DECK - 0.08), (BW - 0.5, DECK + 0.06), (-BW + 0.5, DECK + 0.06)], SA_ + 0.3, SB_)
KB.build({'bridge': cavity(ashlar('duBridgeStone', '#c3a173', '#e6e0d8', '#b9976a', 2.2, 0.9, S), 0.02, 0.5), 'bridgeTrim': TRIM, 'bridgePath': PATH}, 'pb')


# ------------------------------------------------------------------ rowers on the river
def boat(bearing, off, length, beam, crew, sweep, hull, seed):
    (u, v), (nu, nv), i = river_at(bearing)
    a_, b_ = RIVER[max(i - 3, 0)], RIVER[min(i + 3, len(RIVER) - 1)]
    tu, tv = b_[0] - a_[0], b_[1] - a_[1]
    ln = math.hypot(tu, tv)
    tu, tv = tu / ln, tv / ln
    u, v = u + nu * off, v + nv * off
    mx, my = model(u, v)
    hx, hy = CA * tu + SA * tv, SA * tu - CA * tv
    a = math.atan2(hy, hx)
    m = Matrix.Translation(PL.p(mx, my, 0.0)) @ Matrix.Rotation(a, 4, 'Z')
    lathe(f'duBoat{seed}', hull, [(0.0, -0.12 * S), (0.36 * S, 0.0), (0.5 * S, 0.3 * S), (0.42 * S, 0.42 * S), (0.0, 0.42 * S)], (0, 0, 0), segs=24,
          sx=length, sy=beam, matrix=m)
    spots = []
    for k in range(crew):
        t = (k - (crew - 1) / 2) * (length * 0.62 / max(crew, 1))
        px, py = mx + hx * t, my + hy * t
        spots.append((px, py, -0.62))
        sides = (-1.0, 1.0) if not sweep else ((-1.0,) if k % 2 else (1.0,))
        for sd in sides:
            qx, qy = -hy * sd, hx * sd
            p0 = PL.p(px + hx * 0.2, py + hy * 0.2, 0.95)
            p1 = PL.p(px + qx * 3.6 - hx * 0.4, py + qy * 3.6 - hy * 0.4, 0.06)
            bar(f'duOar{seed}{k}{sd}', OAR, p0, p1, 0.11 * S)
            box_m(f'duBlade{seed}{k}{sd}', HULL2, Matrix.Translation(p1) @ Matrix.Rotation(a, 4, 'Z'), (0.55 * S, 0.22 * S, 0.06 * S))
    K.people(spots, PL.people_scale(1.5), seed=seed)


boat(109.0, -2.5, 13.0, 1.0, 4, True, HULL, 4101)
boat(158.0, 2.0, 8.0, 0.8, 1, False, HULL, 4102)
boat(92.0, 1.5, 10.0, 0.9, 2, False, HULL2, 4103)

# ------------------------------------------------------------------ trees: the wooded gorge in a narrow band, groups on the banks
def tile_view(x, y):
    return view(x / S + OX, y / S + OY)


def gorge_mask(x, y):
    u, v = tile_view(x, y)
    d = river_d(u, v)
    lo, hi = HW + PATH_W + 0.8, HW + PATH_W + 0.72 * GW
    return min(d - lo, hi - d) / 2.5


def keep_clear(x, y, r):
    u, v = tile_view(x, y)
    s, c = bridge_local(u, v)
    return (abs(c) < 6.0 + r / S and SA_ - 4.0 < s < SB_ + 4.0) or near_church(x / S + OX, y / S + OY, r / S + 3.0)


wood(land, gorge_mask, kind='broadleaf', size=0.05, density=1.5, cap=140, seed=11, edge=0.25, gaps=0.3, avoid=keep_clear)
for k, (u, v, r, cap) in enumerate(((44.0, -46.0, 9.0, 8), (62.0, -22.0, 7.0, 5), (-44.0, -64.0, 7.0, 5), (14.0, -74.0, 6.0, 4), (80.0, 6.0, 7.0, 6),
                                         (74.0, 24.0, 6.0, 4))):
    tx, ty = PL.xy(*model(u, v))
    wood(land, (tx, ty, r * S), kind='broadleaf', size=0.05, density=1.4, cap=cap, seed=61 + 5 * k, edge=0.15, gaps=0.1, avoid=keep_clear)

# ------------------------------------------------------------------ walkers
WALK = [(BU + BAU * -9.0 + BAV * 0.6, BV + BAV * -9.0 - BAU * 0.6, DECK + 0.06), (BU + BAU * 6.0 - BAV * 0.5, BV + BAV * 6.0 + BAU * 0.5, DECK + 0.06)]
for bearing, side in ((100.0, 1.0), (115.0, 1.0), (165.0, 1.0), (98.0, -1.0), (140.0, -1.0)):
    (u, v), (nu, nv), _ = river_at(bearing)
    dd = side * (HW + 1.9)
    WALK.append((u + nu * dd, v + nv * dd, None))
for u, v in ((-14.0, 42.0), (-24.0, 46.0), (6.0, 36.0), (30.0, 52.0), (-36.0, 30.0), (-2.0, -66.0), (-22.0, -70.0)):
    WALK.append((u, v, None))
SPOTS = []
for u, v, z in WALK:
    mx, my = model(u, v)
    SPOTS.append((mx, my, gz(u, v) if z is None else z))
K.people(SPOTS, PL.people_scale(1.5), seed=6200401)

ROT = Matrix.Rotation(TURN, 4, 'Z')
for ob in bpy.data.objects:
    ob.matrix_world = ROT @ ob.matrix_world
render('durham')
