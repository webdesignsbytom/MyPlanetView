# Volunteer Point, East Falkland (HQ, rebuilt 28 Dec 2026): the king penguin colony on its trampled turf behind
# Volunteer Beach. The kings are the stars, drawn larger than life so they read at map size, each one a proper
# king: upright and sleek, a silver-grey back parted from the white front by a dark line, the black head with
# its orange-gold ear patches, the upper breast's orange blush fading to yellow, the long slim down-curved bill
# with its orange stripe, flippers held a little out. Some call with the head thrown back, some preen over the
# shoulder, some rest with the head sunk; brown downy chicks stand in creches. A file of kings walks down the
# white sand to the gentle surf, a few stand in the swash, and a small group of gentoos keeps apart on the turf.
# The shepherd's house (now the warden's) has real recessed sash windows and a panelled door in a porch, a red
# corrugated-iron roof with its ridge, fascia, bargeboards and gutter, a chimney and a water tank. White stones
# mark the colony's edge for visitors, a few fence posts and wires stand by the house, the Land Rover track runs
# off to the west, and whitegrass tussocks and dark diddle-dee lie about in grouped clumps.
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy, bmesh
from mathutils import Vector, noise as mnoise
from hq import *
from parts import *
from scenery import *

setup(base=False)
S = 0.115                                           # tile units per metre
REACH = (PLINTH_R - 0.006) / S                      # the base's radius in metres
RIM = (PLINTH_R - 0.045) / S                        # from here out only grass or sea, so the side wears one of them
PL = Plan(S)
K = Kit(PL)
AZ = math.radians(32.0)                             # the camera's bearing (hq.render)
RX, RY = math.cos(AZ), -math.sin(AZ)                # the screen's right, on the plan
FX, FY = -math.sin(AZ), -math.cos(AZ)               # towards the camera, on the plan
E = 2.1                                             # the birds drawn this much larger than life
NX_, NY_ = 0.55, 0.835                              # the shore's normal, seawards, as the camera sees it


def view(x, y):
    """A plan point (metres) as the camera sees it: u to the right, v towards the camera."""
    return x * RX + y * RY, x * FX + y * FY


def model(u, v):
    return u * RX + v * FX, u * RY + v * FY


def st(u, v):
    """(s seawards across the shore, t along it) for a view point."""
    return NX_ * u + NY_ * v, -NY_ * u + NX_ * v


def uv(s, t):
    return NX_ * s - NY_ * t, NY_ * s + NX_ * t


def nz(x, y, seed=0.0):
    return mnoise.noise(Vector((x, y, seed)))


def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


# ------------------------------------------------------------------ materials
SEA = material('vpSea', '#2f7f99', 0.24, vary='#3a8ca5', vary_scale=6.0, bump=0.06, bump_scale=60.0, coat=0.3)
SEA['own_cut'] = True
SHALLOW = material('vpShallow', '#4fa9b0', 0.24, vary='#62b8bb', vary_scale=9.0, bump=0.06, bump_scale=60.0, coat=0.3)
FOAM = material('vpFoam', '#eef3f1', 0.7, vary='#dfe9e7', vary_scale=40.0, bump=0.2, bump_scale=300.0)
SAND = material('vpSand', '#ece4cc', 0.92, vary='#e1d7ba', vary_scale=14.0, bump=0.2, bump_scale=420.0)
WETSAND = material('vpWetSand', '#cdc0a0', 0.6, vary='#c2b593', vary_scale=14.0, bump=0.1, bump_scale=300.0)
MUD = material('vpColonyGround', '#857b5a', 0.95, vary='#978d6b', vary_scale=22.0, bump=0.3, bump_scale=380.0)
GUANO = material('vpGuano', '#a39c7e', 0.95, vary='#b2ab8e', vary_scale=22.0, bump=0.3, bump_scale=380.0)
TRACK = material('vpTrack', '#9d8e6c', 0.95, vary='#8d7f60', vary_scale=40.0, bump=0.35, bump_scale=420.0)
DRY = material('vpWhitegrassGround', '#9aa065', 0.93, vary='#a7a671', vary_scale=7.0, bump=0.2, bump_scale=320.0)
DIDDLE = material('vpDiddleDee', '#454a2c', 0.9, vary='#3d4228', vary_scale=300.0, bump=0.8, bump_scale=900.0)
DIDDLE2 = material('vpDiddleDeeBrown', '#55492f', 0.9, vary='#4a3f29', vary_scale=300.0, bump=0.8, bump_scale=900.0)
STONE = material('vpWhiteStone', '#ecebe4', 0.75, vary='#dcdad0', vary_scale=60.0, bump=0.3, bump_scale=200.0)

WALLW = banded(material('vpWeatherboard', '#efeee8', 0.6, vary='#e5e3da', vary_scale=20.0), 'Z', 19.6, strength=0.5)
ROOF = banded(material('vpRoofIron', '#a8483a', 0.42, vary='#9c4236', vary_scale=8.0, metallic=0.2), 'X', 26.0, strength=0.4, profile='SIN')
ROOFY = banded(material('vpRoofIronY', '#a8483a', 0.42, vary='#9c4236', vary_scale=8.0, metallic=0.2), 'Y', 26.0, strength=0.4, profile='SIN')
TANK = banded(material('vpTank', '#7f8d87', 0.4, vary='#748079', vary_scale=10.0, metallic=0.4), 'Z', 26.0, strength=0.4, profile='SIN')
ROLES = {
    'wall': WALLW,
    'reveal': material('vpReveal', '#e9e8e1', 0.6),
    'frame': material('vpFrame', '#f6f5f0', 0.45),
    'trim': material('vpTrimGreen', '#4e6f55', 0.5),
    'glass': material('vpGlass', '#2b3a46', 0.45),
    'door': material('vpDoor', '#35587a', 0.45),
    'panel': material('vpDoorPanel', '#3e6488', 0.45),
    'brass': material('vpBrass', '#c9a54a', 0.3, metallic=0.8),
    'roof': ROOF,
    'roofY': ROOFY,
    'ridge': material('vpRidge', '#9a4235', 0.4, metallic=0.2),
    'gutter': material('vpGutter', '#d8dadb', 0.4, metallic=0.3),
    'plinth': material('vpPlinth', '#a9a69c', 0.9, vary='#9b988d', vary_scale=40.0, bump=0.3, bump_scale=300.0),
    'chimney': material('vpChimney', '#a5a39b', 0.85, vary='#97958c', vary_scale=40.0, bump=0.3, bump_scale=300.0),
    'pot': material('vpChimneyPot', '#b56a45', 0.8),
    'tank': TANK,
    'post': material('vpPost', '#8b8172', 0.9, vary='#7a7062', vary_scale=60.0, bump=0.4, bump_scale=300.0),
    'wire': material('vpWire', '#5d6062', 0.5, metallic=0.6),
}

# the birds' paints, one mesh for the whole flock with a paint per face
PAINTS = [('white', '#f3f1ea', 0.6), ('yellow', '#f7e3a6', 0.6), ('orange', '#f5a03a', 0.55), ('gold', '#f8a01d', 0.5),
          ('head', '#2c3236', 0.45), ('line', '#272c30', 0.5), ('back', '#6c7985', 0.45), ('beak', '#26292c', 0.4),
          ('mandible', '#f2883a', 0.45), ('feet', '#3e4144', 0.7), ('down', '#7f5d40', 0.95), ('downhead', '#6b4d36', 0.95),
          ('gback', '#353b40', 0.5), ('gbeak', '#f07c27', 0.45), ('gfeet', '#f08f45', 0.6)]
PI = {name: k for k, (name, _, _) in enumerate(PAINTS)}
PMATS = []
for name, col, rough in PAINTS:
    if name in ('down', 'downhead'):
        PMATS.append(material('vpBird_' + name, col, rough, vary='#8f6c4c' if name == 'down' else '#5e432f', vary_scale=900.0, bump=0.7, bump_scale=1400.0))
    else:
        PMATS.append(material('vpBird_' + name, col, rough))

# ------------------------------------------------------------------ the ground: sea, surf, beach, turf, the colony's trampled floor
SHORE = 6.5                                         # the waterline's distance seawards of the tile's middle


def shore_s(u, v):
    """Metres seawards of the waterline (the sea above 0, the land below)."""
    s, t = st(u, v)
    return s - (SHORE + 0.8 * math.sin(t / 5.1 + 0.7) + 0.45 * math.sin(t / 2.2 + 2.0))


def beach_w(u, v):
    """The beach's width: about 5 m, narrowing to nothing near the rim, where the turf comes down to the sea."""
    r = math.hypot(u, v)
    return (3.3 + 0.45 * nz(u / 6.0, v / 6.0, 1.3)) * sst(REACH - 1.0, REACH - 4.0, r)


CS, CA_, CB_ = -1.3, 9.2, 4.0                      # the colony: its middle's s, its half length along the shore and across


HU, HV = -5.6, -6.2                                 # the house's middle, as the camera sees it


def colony_m(u, v):
    """Above 0 inside the colony, its edge ragged, kept back from the house."""
    s, t = st(u, v)
    return 1.0 - (t / CA_) ** 2 - ((s - CS) / CB_) ** 2 + 0.16 * nz(u / 3.5, v / 3.5, 4.2) - 1.6 * sst(6.6, 4.8, math.hypot(u - HU, v - HV))


TRACK_PTS = [(-3.9, -3.6), (-6.2, -2.9), (-8.4, -2.4), (-10.4, -2.3), (-11.5, -2.4)]


def seg_d(pu, pv, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((pu - a[0]) * dx + (pv - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(pu - a[0] - t * dx, pv - a[1] - t * dy)


def track_d(u, v):
    return min(seg_d(u, v, a, b) for a, b in zip(TRACK_PTS, TRACK_PTS[1:]))


def ground_m(u, v):
    """The ground's height in metres."""
    ss = shore_s(u, v)
    r = math.hypot(u, v)
    if ss > 0.0:                                    # the sea: level, its swell rising in long low crests, all calm at the rim
        s, t = st(u, v)
        z = 0.0
        for k, (c, a) in enumerate(CRESTS):
            z += a * math.exp(-((ss - c) / 0.45) ** 2) * (0.55 + 0.45 * nz(t / 4.5, k * 3.1, 2.0))
        return z * sst(0.0, 0.8, ss) * (1.0 - sst(REACH - 3.5, REACH - 1.2, r))
    w = max(beach_w(u, v), 1.6)
    zl = 0.42 * min(1.0, -ss / w) ** 1.35
    if -ss > w:                                     # the turf behind: a gentle rise, softly rolling
        zl += 0.14 * sst(0.0, 4.0, -ss - w) + 0.07 * nz(u / 6.0, v / 6.0, 0.4) * sst(0.0, 3.0, -ss - w)
    return zl


CRESTS = ((1.3, 0.09), (3.1, 0.07), (5.0, 0.05))     # the swells' distance out from the waterline, and height


class Site:
    """The ground's paint: sea, shallows, surf, wet and dry sand, the colony's trampled floor, the track, whitegrass."""
    order = 0

    def __init__(self, land_):
        self.sea, self.shallow, self.foam = land_.mat(SEA), land_.mat(SHALLOW), land_.mat(FOAM)
        self.sand, self.wet = land_.mat(SAND), land_.mat(WETSAND)
        self.mud, self.guano, self.track, self.dry = land_.mat(MUD), land_.mat(GUANO), land_.mat(TRACK), land_.mat(DRY)

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        u, v = view(x / S, y / S)
        ss = shore_s(u, v)
        if math.hypot(x / S, y / S) > RIM:
            return self.sea if ss > 0.0 else None
        if ss > 0.0:
            return self.shallow if ss < 2.4 + 0.5 * nz(u / 3.0, v / 3.0, 9.0) else self.sea
        if -ss < beach_w(u, v):
            return self.wet if -ss < 0.9 + 0.2 * nz(u * 0.8, v * 0.8, 3.0) else self.sand
        cm = colony_m(u, v)
        if cm > -0.12:
            return self.guano if nz(u / 1.6, v / 1.6, 5.0) > 0.28 else self.mud
        if track_d(u, v) < 1.1 and abs(abs(seg_side(u, v)) - 0.75) < 0.32:
            return self.track
        if nz(u / 5.0, v / 5.0, 11.0) > 0.12:
            return self.dry
        return None

    def clear(self, x, y, r):
        return True

    def dress(self):
        """Nothing to lay: the paint is the ground's."""


def seg_side(u, v):
    """Which side of the track's middle (signed metres), for its two wheel ruts."""
    best, side = 1e9, 0.0
    for a, b in zip(TRACK_PTS, TRACK_PTS[1:]):
        d = seg_d(u, v, a, b)
        if d < best:
            dx, dy = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(dx, dy)
            best, side = d, ((u - a[0]) * dy - (v - a[1]) * dx) / ln
    return side


land = Land(base=lambda x, y: ground_m(*view(x / S, y / S)) * S, grass=('#7c9a4c', '#86a454'))
land.add(Site(land))
land.build()


def gz(x, y):
    """The ground's height in metres at a plan point."""
    return land.z(x * S, y * S) / S


# ------------------------------------------------------------------ the surf: foam along the swash and breaking on the swells
def shore_line(t):
    return SHORE + 0.8 * math.sin(t / 5.1 + 0.7) + 0.45 * math.sin(t / 2.2 + 2.0)


def ribbon(bm, pts, widths, lift=0.02):
    """A soft strip of foam through plan points (metres), each its width across, its middle a little raised."""
    rows = []
    n = len(pts)
    for k, ((x, y), w) in enumerate(zip(pts, widths)):
        a, b = pts[min(k + 1, n - 1)], pts[max(k - 1, 0)]
        dx, dy = a[0] - b[0], a[1] - b[1]
        ln = math.hypot(dx, dy) or 1.0
        ox, oy = -dy / ln, dx / ln
        row = []
        for f, up in ((-0.5, 0.0), (0.0, 1.0), (0.5, 0.0)):
            px, py = x + ox * w * f, y + oy * w * f
            row.append(bm.verts.new(PL.p(px, py, gz(px, py) + lift + 0.04 * up * min(1.0, w / 0.4))))
        rows.append(row)
    for r0, r1 in zip(rows, rows[1:]):
        bm.faces.new((r0[0], r0[1], r1[1], r1[0]))
        bm.faces.new((r0[1], r0[2], r1[2], r1[1]))


SURF = bmesh.new()
frng = random.Random(77)
for c, w0, long_ in ((0.1, 0.45, True), (CRESTS[0][0] - 0.2, 0.5, False), (CRESTS[1][0] - 0.2, 0.42, False), (CRESTS[2][0] - 0.2, 0.34, False)):
    t = -REACH
    while t < REACH:
        L = frng.uniform(5.0, 11.0) if long_ else frng.uniform(2.0, 6.0)
        pts, ws = [], []
        tt = t
        while tt <= t + L:
            u, v = uv(shore_line(tt) + c + 0.08 * nz(tt / 1.5, c, 3.0), tt)
            if math.hypot(u, v) > REACH - 0.7:
                break
            f = math.sin(math.pi * (tt - t) / L) ** 0.6
            pts.append(model(u, v))
            ws.append(0.03 + w0 * f * (0.75 + 0.25 * nz(tt / 1.2, c, 4.0)))
            tt += 0.22
        if len(pts) > 3:
            ribbon(SURF, pts, ws)
        t += L + (frng.uniform(0.3, 1.0) if long_ else frng.uniform(1.0, 3.2))
finish('vpSurf', SURF, FOAM, smooth_all=True)


# ------------------------------------------------------------------ the birds
class Flock:
    """Many birds as one mesh, a paint per face."""

    def __init__(self):
        self.V, self.F, self.MI = [], [], []

    def build(self, name):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.V, [], self.F)
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        for f, mi in zip(bm.faces, self.MI):
            f.material_index = mi
            f.smooth = True
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        for m in PMATS:
            me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


_ico = bmesh.new()
bmesh.ops.create_icosphere(_ico, subdivisions=1, radius=1.0)
ICO_V = [tuple(v.co) for v in _ico.verts]
ICO_F = [tuple(v.index for v in f.verts) for f in _ico.faces]
_ico.free()

NSEG = 28
KING = [(0.035, 0.05, 0.046, 0.0), (0.065, 0.098, 0.09, 0.004), (0.12, 0.132, 0.12, 0.009), (0.2, 0.148, 0.136, 0.014),
        (0.28, 0.152, 0.141, 0.018), (0.36, 0.149, 0.139, 0.021), (0.44, 0.138, 0.13, 0.024), (0.5, 0.126, 0.121, 0.025),
        (0.55, 0.113, 0.11, 0.024), (0.585, 0.103, 0.101, 0.023), (0.615, 0.094, 0.093, 0.021), (0.64, 0.087, 0.087, 0.019),
        (0.665, 0.082, 0.083, 0.017), (0.69, 0.079, 0.081, 0.016), (0.715, 0.078, 0.082, 0.016), (0.74, 0.079, 0.085, 0.017),
        (0.765, 0.08, 0.087, 0.019), (0.79, 0.079, 0.086, 0.021), (0.815, 0.075, 0.082, 0.021), (0.84, 0.067, 0.074, 0.02),
        (0.865, 0.055, 0.062, 0.017), (0.888, 0.039, 0.045, 0.012), (0.905, 0.02, 0.024, 0.007), (0.913, 0.0, 0.0, 0.004)]
GENTOO = [(z * 0.8, rx * 0.95, ry * 0.95, cy * 0.8) for z, rx, ry, cy in KING]
CHICK = [(0.035, 0.08, 0.08, 0.0), (0.08, 0.165, 0.158, 0.0), (0.17, 0.215, 0.205, 0.008), (0.29, 0.232, 0.222, 0.012),
         (0.41, 0.224, 0.214, 0.014), (0.5, 0.195, 0.188, 0.012), (0.57, 0.155, 0.152, 0.01), (0.62, 0.118, 0.118, 0.012),
         (0.655, 0.1, 0.104, 0.016), (0.69, 0.1, 0.106, 0.019), (0.73, 0.104, 0.11, 0.021), (0.77, 0.098, 0.104, 0.022),
         (0.805, 0.08, 0.086, 0.02), (0.83, 0.054, 0.058, 0.016), (0.847, 0.026, 0.028, 0.01), (0.853, 0.0, 0.0, 0.008)]


def ear(z, a):
    """The ear patch: a comma, broad behind the eye, its tail running down the side of the neck."""
    for z0, z1, a0, a1 in ((0.752, 0.803, 1.2, 2.2), (0.727, 0.752, 1.32, 2.05), (0.702, 0.727, 1.42, 1.85), (0.655, 0.702, 1.48, 1.7)):
        if z0 < z <= z1:
            return a0 < a < a1
    return False


def king_paint(z, a):
    if z < 0.045:
        return 'feet'
    if ear(z, a):
        return 'gold'
    if z > 0.655:
        return 'head'
    lim = 1.22 if z < 0.45 else 1.22 - (z - 0.45) * 2.3
    if a < lim:
        return 'orange' if z > 0.595 else ('yellow' if z > 0.555 else 'white')
    if a < lim + 0.24 and z > 0.1:
        return 'line'
    return 'back'


def gentoo_paint(z, a):
    if z < 0.036:
        return 'gfeet'
    if z > 0.532:
        return 'white' if 0.62 < z < 0.672 and 0.45 < a < 1.7 else 'head'
    lim = 1.25 if z < 0.4 else 1.25 - (z - 0.4) * 2.6
    return 'white' if a < lim else 'gback'


def chick_paint(z, a):
    return 'downhead' if z > 0.64 else 'down'


def body(fl, T, prof, paint, fluff=0.0, seed=0.0):
    rings = []
    for z, rx, ry, cy in prof[:-1]:
        ring = []
        for k in range(NSEG):
            ph = 2 * math.pi * k / NSEG
            j = 1.0 + fluff * nz(math.cos(ph) * 7.0 + seed, math.sin(ph) * 7.0, z * 34.0) if fluff else 1.0
            ring.append(len(fl.V))
            fl.V.append(T((rx * j * math.sin(ph), cy + ry * j * math.cos(ph), z)))
        rings.append(ring)
    bot = len(fl.V)
    fl.V.append(T((0.0, prof[0][3], prof[0][0] - 0.012)))
    top = len(fl.V)
    fl.V.append(T((0.0, prof[-1][3], prof[-1][0])))
    for k in range(NSEG):
        j = (k + 1) % NSEG
        a = abs(math.atan2(math.sin(2 * math.pi * (k + 0.5) / NSEG), math.cos(2 * math.pi * (k + 0.5) / NSEG)))
        fl.F.append((bot, rings[0][j], rings[0][k]))
        fl.MI.append(PI[paint(prof[0][0] - 0.01, a)])
        for i in range(len(rings) - 1):
            fl.F.append((rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]))
            fl.MI.append(PI[paint((prof[i][0] + prof[i + 1][0]) / 2, a)])
        fl.F.append((rings[-1][k], rings[-1][j], top))
        fl.MI.append(PI[paint(prof[-1][0], a)])


def ellip(fl, T, c, r, paint):
    b = len(fl.V)
    for x, y, z in ICO_V:
        fl.V.append(T((c[0] + x * r[0], c[1] + y * r[1], c[2] + z * r[2])))
    for f in ICO_F:
        fl.F.append(tuple(b + i for i in f))
        fl.MI.append(PI[paint])


def beak(fl, T, y0, z0, L, w0, h0, droop, lower, upper, stripe=0.7, side=None):
    """A slim bill: hexagonal sections tapering to a point and curving down; its lower faces `lower` to `stripe`."""
    rings = []
    angs = [math.pi / 6 + math.pi * k / 3 for k in range(6)]
    for t in (0.0, 0.2, 0.4, 0.6, 0.8, 0.94):
        yc, zc = y0 + L * t, z0 - droop * t * t
        w, h = w0 * (1.0 - t) ** 0.75 + 0.002, h0 * (1.0 - t) ** 0.85 + 0.002
        ring = []
        for a in angs:
            ring.append(len(fl.V))
            fl.V.append(T((w * math.cos(a), yc, zc + h * math.sin(a))))
        rings.append((t, ring))
    tip = len(fl.V)
    fl.V.append(T((0.0, y0 + L * 1.0, z0 - droop * 1.05)))
    base = len(fl.V)
    fl.V.append(T((0.0, y0 - 0.01, z0)))
    for k in range(6):
        j = (k + 1) % 6
        sm = math.sin((angs[k] + angs[j] + (2 * math.pi if j == 0 else 0.0)) / 2)
        low = sm < -0.1 or (side is not None and sm < side)
        for (t0, r0), (t1, r1) in zip(rings, rings[1:]):
            fl.F.append((r0[k], r0[j], r1[j], r1[k]))
            fl.MI.append(PI[lower if low and t0 < stripe else upper])
        fl.F.append((rings[-1][1][k], rings[-1][1][j], tip))
        fl.MI.append(PI[lower if low and stripe >= 1.0 else upper])
        fl.F.append((rings[0][1][j], rings[0][1][k], base))
        fl.MI.append(PI[upper])


def flipper(fl, T, s_, out, paint, scale=1.0):
    d = Vector((s_ * out, -0.06, -1.0)).normalized()
    p0 = Vector((s_ * 0.1 * scale, 0.0, 0.545 * scale))
    L = 0.3 * scale
    rings = []
    for t in (0.0, 0.3, 0.6, 0.85):
        c = p0 + d * L * t
        wy, tx = 0.037 * scale * (1.0 - 0.5 * t), 0.009 * scale * (1.0 - 0.4 * t)
        ring = []
        for qx, qy in ((-tx, -wy), (tx, -wy), (tx, wy), (-tx, wy)):
            ring.append(len(fl.V))
            fl.V.append(T((c.x + qx, c.y + qy, c.z)))
        rings.append(ring)
    tip = len(fl.V)
    c = p0 + d * L
    fl.V.append(T((c.x, c.y, c.z)))
    for k in range(4):
        j = (k + 1) % 4
        for r0, r1 in zip(rings, rings[1:]):
            fl.F.append((r0[k], r0[j], r1[j], r1[k]))
            fl.MI.append(PI[paint])
        fl.F.append((rings[-1][k], rings[-1][j], tip))
        fl.MI.append(PI[paint])
    fl.F.append(tuple(reversed(rings[0])))
    fl.MI.append(PI[paint])


def placer(x, y, yaw, f, pose):
    """local bird point (metres, facing +y) -> tile point: posed, scaled, turned, set on the ground."""
    z0 = min(gz(x + 0.25 * i, y + 0.25 * j) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
    cy_, sy_ = math.cos(yaw), math.sin(yaw)
    lean, pitch, turn = pose.get('lean', 0.0), pose.get('pitch', 0.0), pose.get('turn', 0.0)
    stretch, hunch = pose.get('stretch', 0.0), pose.get('hunch', 0.0)
    cl, sl = math.cos(lean), math.sin(lean)

    def T(p):
        x_, y_, z_ = p
        if hunch and z_ > 0.58:
            z_ = 0.58 + (z_ - 0.58) * (1.0 - hunch)
        if stretch:
            z_ += stretch * sst(0.56, 0.7, z_)
        w = sst(0.64, 0.74, z_)
        if w > 0.0 and (pitch or turn):
            dy, dz = y_ - 0.02, z_ - 0.7
            a = pitch * w
            dy, dz = dy * math.cos(a) - dz * math.sin(a), dy * math.sin(a) + dz * math.cos(a)
            b = turn * w
            x_, dy = x_ * math.cos(b) - dy * math.sin(b), x_ * math.sin(b) + dy * math.cos(b)
            y_, z_ = 0.02 + dy, 0.7 + dz
        if lean:
            y_, z_ = y_ * cl + z_ * sl, -y_ * sl + z_ * cl
        x_, y_, z_ = x_ * f, y_ * f, z_ * f
        return tuple(PL.p(x + x_ * cy_ - y_ * sy_, y + x_ * sy_ + y_ * cy_, z0 + z_))
    return T


def king(fl, x, y, yaw, f, pose):
    T = placer(x, y, yaw, f, pose)
    body(fl, T, KING, king_paint)
    beak(fl, T, 0.083, 0.785, 0.15, 0.024, 0.03, 0.03, 'mandible', 'beak', side=0.05)
    for s_ in (-1, 1):
        flipper(fl, T, s_, pose.get('flip', 0.3), 'back')
        ellip(fl, T, (s_ * 0.048, 0.07, 0.012), (0.036, 0.062, 0.014), 'feet')
    ellip(fl, T, (0.0, -0.135, 0.05), (0.035, 0.055, 0.02), 'back')


def gentoo(fl, x, y, yaw, f, pose):
    T = placer(x, y, yaw, f, pose)
    body(fl, T, GENTOO, gentoo_paint)
    beak(fl, T, 0.058, 0.64, 0.072, 0.02, 0.022, 0.008, 'gbeak', 'head', stripe=1.0, side=0.5)
    for s_ in (-1, 1):
        flipper(fl, T, s_, pose.get('flip', 0.3), 'gback', scale=0.8)
        ellip(fl, T, (s_ * 0.04, 0.06, 0.012), (0.032, 0.055, 0.013), 'gfeet')


def chick(fl, x, y, yaw, f, seed):
    T = placer(x, y, yaw, f, {})
    body(fl, T, CHICK, chick_paint, fluff=0.09, seed=seed)
    beak(fl, T, 0.1, 0.73, 0.07, 0.016, 0.017, 0.012, 'beak', 'beak')


def facing(dx, dy):
    """The yaw that turns a bird's front to plan direction (dx, dy)."""
    return math.atan2(-dx, dy)


rng = random.Random(4711)
FL = Flock()
BIRDS = []                                          # (x, y, r) plan metres, kept clear by the tussocks and stones
CAM = math.atan2(-FX, FY)                           # the yaw that faces the camera


def poisson(n_try, inside, gap, taken):
    out = []
    for _ in range(n_try):
        s, t = rng.uniform(CS - CB_ - 1.0, CS + CB_ + 1.0), rng.uniform(-CA_ - 1.0, CA_ + 1.0)
        u, v = uv(s, t)
        if not inside(u, v):
            continue
        if any((u - a) ** 2 + (v - b) ** 2 < gap * gap for a, b in taken):
            continue
        taken.append((u, v))
        out.append((u, v))
    return out


# the creches first, then the adults packed round them
CRECHES = [uv(0.3, 4.4), uv(0.4, -4.0), uv(-2.8, 0.4), uv(-1.5, 7.3)]
TAKEN = []
chicks = poisson(1500, lambda u, v: colony_m(u, v) > 0.08 and any(math.hypot(u - a, v - b) < 1.6 for a, b in CRECHES), 1.0, TAKEN)
adults = poisson(12000, lambda u, v: colony_m(u, v) > 0.0 and shore_s(u, v) < -4.1, 0.82, TAKEN)
for k, (u, v) in enumerate(chicks):
    x, y = model(u, v)
    chick(FL, x, y, CAM + rng.uniform(-1.6, 1.6), E * rng.uniform(0.92, 1.04), seed=k * 1.7)
    BIRDS.append((x, y, 0.5))
for u, v in adults:
    x, y = model(u, v)
    q = rng.random()
    if q < 0.12:
        pose = dict(pitch=1.05, stretch=0.06, flip=0.45)            # calling, the head thrown back
    elif q < 0.22:
        pose = dict(turn=rng.choice((-1, 1)) * 2.1, pitch=-0.35, hunch=0.12, flip=0.36)  # preening over a shoulder
    elif q < 0.32:
        pose = dict(pitch=-0.25, hunch=0.35, flip=0.34)              # resting, the head sunk
    else:
        pose = dict(turn=rng.uniform(-0.45, 0.45), pitch=rng.uniform(-0.15, 0.2), flip=rng.uniform(0.38, 0.52))
    yaw = CAM + rng.uniform(-1.1, 1.1) if rng.random() < 0.68 else rng.uniform(-math.pi, math.pi)
    king(FL, x, y, yaw, E * rng.uniform(0.95, 1.05), pose)
    BIRDS.append((x, y, 0.4))

# the file of kings walking down the beach to the sea and back, a few in the swash, a group at the water's edge
WALKERS = []
for k in range(7):
    a = k / 6.0
    s, t = CS + CB_ + 0.4 + a * (SHORE - (CS + CB_ + 0.4) - 0.3), 1.2 + a * 2.4 + rng.uniform(-0.45, 0.45)
    WALKERS.append((s, t, k % 3 != 2))
for s, t in ((SHORE - 0.6, 4.4), (SHORE - 0.2, 5.4), (SHORE - 1.1, 6.0), (SHORE + 0.25, 4.8), (SHORE - 0.8, 3.4), (SHORE + 0.4, 6.1),
             (SHORE - 1.5, 5.0), (SHORE - 0.4, -2.6), (SHORE - 1.0, -3.4), (SHORE + 0.2, -3.0), (SHORE - 1.6, -2.4),
             (SHORE - 2.0, 8.6), (SHORE - 2.6, 9.4), (SHORE - 1.7, 9.9), (SHORE - 2.9, 8.4), (SHORE - 2.2, 10.6), (SHORE - 1.2, 8.9),
             (SHORE - 0.5, 11.2), (SHORE - 0.9, -6.4), (SHORE - 1.6, -6.9), (SHORE - 0.3, -7.3)):
    WALKERS.append((s, t, None))
for s, t, seawards in WALKERS:
    u, v = uv(s, t)
    ss = shore_s(u, v)
    if ss > 0.55 or math.hypot(u, v) > REACH - 2.0:
        continue
    x, y = model(u, v)
    dx, dy = model(*uv(1.0, 0.0))
    if seawards is None:
        yaw = CAM + rng.uniform(-1.3, 1.3) if rng.random() < 0.6 else facing(dx, dy) + rng.uniform(-0.6, 0.6)
        pose = dict(turn=rng.uniform(-0.4, 0.4), flip=rng.uniform(0.38, 0.55))
    else:
        yaw = facing(dx, dy) if seawards else facing(-dx, -dy)
        yaw += rng.uniform(-0.25, 0.25)
        pose = dict(lean=0.2, pitch=-0.12, flip=0.62)
    king(FL, x, y, yaw, E * rng.uniform(0.95, 1.05), pose)
    BIRDS.append((x, y, 0.4))

# the gentoos, a small group of their own on the turf
GU, GV = uv(-5.6, -7.0)
for k in range(8):
    a = 2 * math.pi * k / 8 + rng.uniform(-0.3, 0.3)
    rr = 0.6 + 1.0 * (k % 3) / 2.0
    u, v = GU + rr * math.cos(a), GV + rr * math.sin(a)
    x, y = model(u, v)
    gentoo(FL, x, y, CAM + rng.uniform(-1.4, 1.4), E * rng.uniform(0.95, 1.05), dict(turn=rng.uniform(-0.6, 0.6), flip=0.35))
    BIRDS.append((x, y, 0.35))
FL.build('vpPenguins')

# ------------------------------------------------------------------ the shepherd's house: openings cut into its walls
WALLS = []
CUTS = []


def at(x, y, nx, ny, u, d):
    return x - ny * u + nx * d, y + nx * u + ny * d


def cutter(x, y, nx, ny, prof, d_out, d_in):
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(PL.p(*at(x, y, nx, ny, u, d_out), z)) for u, z in prof],
              [bm.verts.new(PL.p(*at(x, y, nx, ny, u, -d_in), z)) for u, z in prof])
    CUTS.append(bm)


def sash(x, y, z, w, h, nx, ny):
    """A sash window cut into the wall: the glass set back, the frame in the reveal, the meeting rail and glazing
    bars, the green architrave boards and drip on the face, the sill."""
    cutter(x, y, nx, ny, quad(-w / 2, z, w / 2, z + h), 0.3, 0.2)
    K.relief('glass', x, y, nx, ny, -0.18, -0.16, quad(-w / 2 - 0.04, z - 0.04, w / 2 + 0.04, z + h + 0.04))
    f = 0.065
    for q in (quad(-w / 2 - 0.02, z - 0.02, w / 2 + 0.02, z + f), quad(-w / 2 - 0.02, z + h - f, w / 2 + 0.02, z + h + 0.02),
              quad(-w / 2 - 0.02, z, -w / 2 + f, z + h), quad(w / 2 - f, z, w / 2 + 0.02, z + h)):
        K.relief('frame', x, y, nx, ny, -0.17, -0.08, q)
    K.relief('frame', x, y, nx, ny, -0.165, -0.07, quad(-w / 2, z + h * 0.5 - 0.035, w / 2, z + h * 0.5 + 0.035))
    K.relief('frame', x, y, nx, ny, -0.17, -0.11, quad(-0.018, z, 0.018, z + h))
    a = 0.1
    K.relief('trim', x, y, nx, ny, -0.02, 0.035, quad(-w / 2 - a, z - 0.02, -w / 2, z + h))
    K.relief('trim', x, y, nx, ny, -0.02, 0.035, quad(w / 2, z - 0.02, w / 2 + a, z + h))
    K.relief('trim', x, y, nx, ny, -0.02, 0.04, quad(-w / 2 - a - 0.03, z + h, w / 2 + a + 0.03, z + h + 0.13))
    K.relief('trim', x, y, nx, ny, -0.02, 0.085, quad(-w / 2 - a - 0.05, z + h + 0.13, w / 2 + a + 0.05, z + h + 0.165))
    K.relief('frame', x, y, nx, ny, -0.14, 0.09, quad(-w / 2 - a - 0.04, z - 0.07, w / 2 + a + 0.04, z + 0.015))


def door(x, y, z, w, h, nx, ny):
    """A panelled door set back in its opening, its frame in the reveal, architrave boards and a knob."""
    cutter(x, y, nx, ny, quad(-w / 2, z, w / 2, z + h), 0.3, 0.24)
    K.relief('door', x, y, nx, ny, -0.22, -0.16, quad(-w / 2 - 0.03, z - 0.02, w / 2 + 0.03, z + h + 0.03))
    for z0, z1 in ((0.1, 0.42), (0.52, 0.9)):
        for u0, u1 in ((-w / 2 + 0.09, -0.035), (0.035, w / 2 - 0.09)):
            K.relief('panel', x, y, nx, ny, -0.17, -0.135, quad(u0, z + h * z0, u1, z + h * z1))
    f = 0.06
    for q in (quad(-w / 2 - 0.02, z, -w / 2 + f, z + h), quad(w / 2 - f, z, w / 2 + 0.02, z + h), quad(-w / 2 - 0.02, z + h - f, w / 2 + 0.02, z + h + 0.02)):
        K.relief('frame', x, y, nx, ny, -0.2, -0.08, q)
    K.relief('brass', x, y, nx, ny, -0.17, -0.1, quad(w / 2 - 0.2, z + h * 0.47, w / 2 - 0.14, z + h * 0.53))
    a = 0.11
    K.relief('trim', x, y, nx, ny, -0.02, 0.035, quad(-w / 2 - a, z, -w / 2, z + h))
    K.relief('trim', x, y, nx, ny, -0.02, 0.035, quad(w / 2, z, w / 2 + a, z + h))
    K.relief('trim', x, y, nx, ny, -0.02, 0.04, quad(-w / 2 - a - 0.03, z + h, w / 2 + a + 0.03, z + h + 0.14))
    K.relief('trim', x, y, nx, ny, -0.02, 0.085, quad(-w / 2 - a - 0.05, z + h + 0.14, w / 2 + a + 0.05, z + h + 0.175))


def gable_prism(bm, x0, x1, y0, y1, zb, ze, zr):
    """A house's body as one solid along x: its walls and both gables."""
    PL.prism_x(bm, x0, x1, [(y0, zb), (y1, zb), (y1, ze), ((y0 + y1) / 2, zr), (y0, ze)])


def roof_x(x0, x1, y0, y1, ze, zr, over_e=0.4, over_g=0.35, t=0.1, role='roof'):
    """A corrugated-iron gable roof along x over walls y0..y1 (eaves ze, ridge zr): both slopes standing just
    clear of the walls' sloping tops, the ridge capping, the green fascia and bargeboards, a gutter on each eave."""
    yc, half = (y0 + y1) / 2, (y1 - y0) / 2
    m = (zr - ze) / half
    zo = ze - over_e * m
    for sgn in (-1, 1):
        ye = yc + sgn * (half + over_e)
        K.prism_x(role, x0 - over_g, x1 + over_g, [(ye, zo + 0.04), (yc, zr + 0.04), (yc, zr + 0.04 + t), (ye, zo + 0.04 + t)])
        yf = ye + sgn * 0.035
        K.prism_x('trim', x0 - over_g - 0.03, x1 + over_g + 0.03, [(ye - sgn * 0.03, zo - 0.13), (yf, zo - 0.13), (yf, zo + 0.04 + t + 0.01),
                                                                   (ye - sgn * 0.03, zo + 0.04 + t + 0.01)])
        gy = yf + sgn * 0.075
        K.prism_x('gutter', x0 - over_g, x1 + over_g, [(gy + 0.07 * math.cos(math.pi * k / 6), zo - 0.1 - 0.07 * math.sin(math.pi * k / 6)) for k in range(7)] +
                  [(gy - 0.07, zo - 0.06), (gy + 0.07, zo - 0.06)])
    zt = zr + 0.04 + t
    cap = [(yc - 0.2, zt - 0.2 * m + 0.012), (yc, zt + 0.012), (yc + 0.2, zt - 0.2 * m + 0.012), (yc + 0.2, zt - 0.2 * m + 0.05),
           (yc, zt + 0.07), (yc - 0.2, zt - 0.2 * m + 0.05)]
    K.prism_x('ridge', x0 - over_g - 0.02, x1 + over_g + 0.02, cap)
    for xe in (x0 - over_g - 0.01, x1 + over_g - 0.05):     # bargeboards along both gables' roof edges
        prof = [(yc - half - over_e - 0.03, zo - 0.1), (yc, zr - 0.08), (yc + half + over_e + 0.03, zo - 0.1),
                (yc + half + over_e + 0.03, zo + 0.06 + t), (yc, zr + 0.07 + t), (yc - half - over_e - 0.03, zo + 0.06 + t)]
        K.prism_x('trim', xe, xe + 0.06, prof)
    return m


def roof_y(x0, x1, y0, y1, ze, zr, over_e=0.25, over_g=0.25, t=0.09):
    """The porch's roof, its ridge along y."""
    xc, half = (x0 + x1) / 2, (x1 - x0) / 2
    m = (zr - ze) / half
    zo = ze - over_e * m
    for sgn in (-1, 1):
        xe = xc + sgn * (half + over_e)
        K.prism_y('roofY', y0 - over_g, y1, [(xe, zo + 0.04), (xc, zr + 0.04), (xc, zr + 0.04 + t), (xe, zo + 0.04 + t)])
        xf = xe + sgn * 0.035
        K.prism_y('trim', y0 - over_g - 0.03, y1, [(xe - sgn * 0.03, zo - 0.12), (xf, zo - 0.12), (xf, zo + 0.05 + t), (xe - sgn * 0.03, zo + 0.05 + t)])
    zt = zr + 0.04 + t
    K.prism_y('ridge', y0 - over_g - 0.02, y1, [(xc - 0.16, zt - 0.16 * m + 0.012), (xc, zt + 0.012), (xc + 0.16, zt - 0.16 * m + 0.012),
                                                 (xc + 0.16, zt - 0.16 * m + 0.05), (xc, zt + 0.065), (xc - 0.16, zt - 0.16 * m + 0.05)])
    K.prism_y('trim', y0 - over_g - 0.05, y0 - over_g + 0.02, [(xc - half - over_e - 0.03, zo - 0.1), (xc, zr - 0.08), (xc + half + over_e + 0.03, zo - 0.1),
                                      (xc + half + over_e + 0.03, zo + 0.06 + t), (xc, zr + 0.07 + t), (xc - half - over_e - 0.03, zo + 0.06 + t)])


CX, CY = model(HU, HV)
HX, HY = 2.8, 2.0                                  # the house's half length and half depth
X0, X1, Y0, Y1 = CX - HX, CX + HX, CY - HY, CY + HY
ZF = max(gz(CX + i * HX, CY + j * HY) for i in (-1, 0, 1) for j in (-1, 0, 1)) + 0.3   # the floor, on its low plinth
ZE, ZR = ZF + 2.3, ZF + 4.0
bm = bmesh.new()
gable_prism(bm, X0, X1, Y0, Y1, ZF - 1.0, ZE, ZR)
WALLS.append(bm)
K.band('plinth', [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)], ZF - 1.0, ZF + 0.06, 0.05)
for cx_, cy_, sx, sy in ((X0, Y0, -1, -1), (X1, Y0, 1, -1), (X0, Y1, -1, 1)):     # the corner boards, one on each face
    K.box('trim', cx_ - sx * 0.14, cy_ - sy * 0.02, cx_ + sx * 0.045, cy_ + sy * 0.05, ZF + 0.03, ZE - 0.02)
    K.box('trim', cx_ - sx * 0.02, cy_ - sy * 0.14, cx_ + sx * 0.05, cy_ + sy * 0.045, ZF + 0.03, ZE - 0.02)
roof_x(X0, X1, Y0, Y1, ZE, ZR)
# the porch on the front, the door in its face
PX0, PX1, PY0 = CX - 0.55, CX + 1.35, Y0 - 1.35
PZE, PZR = ZF + 2.05, ZF + 2.95
bm = bmesh.new()
PL.prism_y(bm, PY0, Y0 + 0.3, [(PX0, ZF - 1.0), (PX1, ZF - 1.0), (PX1, PZE), ((PX0 + PX1) / 2, PZR), (PX0, PZE)])
WALLS.append(bm)
K.band('plinth', [(PX0, PY0), (PX1, PY0), (PX1, Y0), (PX0, Y0)], ZF - 1.0, ZF + 0.06, 0.05)
for cx_ in (PX0, PX1):
    K.box('trim', cx_ - 0.06, PY0 - 0.06, cx_ + 0.06, PY0 + 0.1, ZF + 0.03, PZE - 0.02)
roof_y(PX0, PX1, PY0, Y0 + 0.95, PZE, PZR)
door((PX0 + PX1) / 2, PY0, ZF, 0.9, 1.95, 0.0, -1.0)
K.box('plinth', (PX0 + PX1) / 2 - 0.65, PY0 - 0.5, (PX0 + PX1) / 2 + 0.65, PY0 + 0.05, ZF - 0.8, ZF - 0.14)
sash(PX0, (PY0 + Y0) / 2, ZF + 1.05, 0.55, 0.75, -1.0, 0.0)
# the front's sash windows either side of the porch, one in the west gable and a little one in its peak
for xw in (CX - 1.75, CX + 2.05):
    sash(xw, Y0, ZF + 0.8, 0.9, 1.15, 0.0, -1.0)
sash(X0, CY, ZF + 0.8, 0.9, 1.15, -1.0, 0.0)
sash(X0, CY, ZE + 0.45, 0.45, 0.55, -1.0, 0.0)
# the chimney at the west end, the gutter's downpipe, the water tank at the east end
CHX, CHY = X0 + 0.75, CY + 0.4
K.box('chimney', CHX - 0.3, CHY - 0.25, CHX + 0.3, CHY + 0.25, ZR - 1.6, ZR + 0.85)
K.box('chimney', CHX - 0.37, CHY - 0.32, CHX + 0.37, CHY + 0.32, ZR + 0.85, ZR + 0.98)
for k, px_ in enumerate((CHX - 0.15, CHX + 0.15)):
    K.solid('pot', [(px_ + 0.085 * math.cos(2 * math.pi * j / 10), CHY + 0.085 * math.sin(2 * math.pi * j / 10)) for j in range(10)], ZR + 0.96, ZR + 1.26 + 0.06 * k)
K.box('gutter', X0 + 0.18, Y0 - 0.58, X0 + 0.27, Y0 - 0.49, ZF - 0.1, ZE - 0.4)
TX, TY, TR = X1 + 1.0, Y0 + 0.8, 0.62
TZ = gz(TX, TY)
for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
    K.box('post', TX + i * 0.47 - 0.07, TY + j * 0.47 - 0.07, TX + i * 0.47 + 0.07, TY + j * 0.47 + 0.07, TZ - 0.3, TZ + 0.55)
K.box('post', TX - 0.66, TY - 0.66, TX + 0.66, TY + 0.66, TZ + 0.55, TZ + 0.65)
lathe('vpWaterTank', TANK, [(0.0, 0.0), (TR * S, 0.0), (TR * S, 1.3 * S), (TR * 1.03 * S, 1.33 * S), (TR * 0.98 * S, 1.36 * S), (0.0, 1.4 * S)],
      (*PL.xy(TX, TY), G + (TZ + 0.65) * S), segs=32)
K.box('gutter', TX - TR - 0.12, TY - 0.05, X1 - 0.02, TY + 0.05, ZE - 0.55, ZE - 0.47)
# the fence posts and wires by the house
FENCE = [(X1 + 0.5, Y0 - 2.6), (X1 + 2.0, Y0 - 2.6), (X1 + 2.0, Y0 - 0.9), (X1 + 2.0, Y0 + 0.8), (X1 + 2.0, Y1 + 0.2)]
FENCE2 = [(X0 - 0.5, Y0 - 2.6), (X0 + 1.1, Y0 - 2.6), (PX0 - 0.5, Y0 - 2.6)]


def wire(a, b):
    (ax, ay, az), (bx, by, bz) = a, b
    ln = math.hypot(bx - ax, by - ay)
    ox, oy = -(by - ay) / ln * 0.02, (bx - ax) / ln * 0.02
    sec = ((ox, oy, -0.02), (-ox, -oy, -0.02), (-ox, -oy, 0.02), (ox, oy, 0.02))
    bmw = K.bm('wire')
    add_prism(bmw, [bmw.verts.new(PL.p(ax + qx, ay + qy, az + qz)) for qx, qy, qz in sec],
              [bmw.verts.new(PL.p(bx + qx, by + qy, bz + qz)) for qx, qy, qz in sec])


for line in (FENCE, FENCE2):
    pts = [(px_, py_, gz(px_, py_)) for px_, py_ in line]
    for px_, py_, zp in pts:
        K.box('post', px_ - 0.065, py_ - 0.065, px_ + 0.065, py_ + 0.065, zp - 0.3, zp + 1.15)
    for a, b in zip(pts, pts[1:]):
        for hgt in (0.62, 1.0):
            wire((a[0], a[1], a[2] + hgt), (b[0], b[1], b[2] + hgt))

# ------------------------------------------------------------------ build: the walls cut by their openings, the rest of the kit
K.build(ROLES, 'vp')
CUTC = bpy.data.collections.new('vpCuts')
bpy.context.scene.collection.children.link(CUTC)
for k, bm in enumerate(CUTS):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(f'vpCut{k}')
    bm.to_mesh(me)
    bm.free()
    me.materials.append(ROLES['reveal'])
    CUTC.objects.link(bpy.data.objects.new(f'vpCut{k}', me))
house = finish('vpHouseWalls', WALLS[0], WALLW, smooth_sides=False)
JOIN = bpy.data.collections.new('vpJoin')
bpy.context.scene.collection.children.link(JOIN)
for k, bm in enumerate(WALLS[1:]):
    part = finish(f'vpHousePart{k}', bm, WALLW, smooth_sides=False)
    bpy.context.scene.collection.objects.unlink(part)
    JOIN.objects.link(part)
for name, op, operands in (('join', 'UNION', JOIN), ('openings', 'DIFFERENCE', CUTC)):
    mod = house.modifiers.new(name, 'BOOLEAN')
    mod.operation = op
    mod.solver = 'MANIFOLD'
    mod.operand_type = 'COLLECTION'
    mod.collection = operands
    mod.material_mode = 'TRANSFER'
dg = bpy.context.evaluated_depsgraph_get()
me = bpy.data.meshes.new_from_object(house.evaluated_get(dg))
house.modifiers.clear()
house.data = me
print('CUT house', len(WALLS), 'solids ->', len(me.polygons), 'faces')
for col in (CUTC, JOIN):
    for ob in list(col.objects):
        m_ = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(m_)
    bpy.data.collections.remove(col)

# ------------------------------------------------------------------ the white stones round the colony's landward side
STONES = []
for k in range(26):
    t = 9.6 - k * 0.76
    s = CS - CB_ * 1.18 * math.sqrt(max(0.0, 1.0 - (t / (CA_ * 1.18)) ** 2)) - 0.2
    u, v = uv(s, t)
    x, y = model(u, v)
    if math.hypot(u, v) > REACH - 2.0 or colony_m(u, v) > -0.15 or (X0 - 1.5 < x < X1 + 2.6 and PY0 - 3.0 < y < Y1 + 1.0):
        continue
    zz = gz(x, y)
    STONES.append(((*PL.xy(x, y), G + (zz + 0.1) * S), rng.uniform(0.22, 0.28) * S, rng.uniform(0.5, 0.62)))
    BIRDS.append((x, y, 0.4))
blob_cloud('vpStones', STONE, STONES, subdivisions=2)

# ------------------------------------------------------------------ diddle-dee and whitegrass, in grouped clumps
from mathutils.kdtree import KDTree
BKD = KDTree(len(BIRDS))
for k, (x, y, r) in enumerate(BIRDS):
    BKD.insert((x, y, 0.0), k)
BKD.balance()


def open_ground(x, y, r=0.0):
    """Plan point (metres) clear of the colony, the beach, the house, the track, the birds and the stones."""
    u, v = view(x, y)
    if colony_m(u, v) > -0.45 or shore_s(u, v) > -max(beach_w(u, v), 1.6) - 1.0 or math.hypot(u, v) > REACH - 0.9 - r:
        return False
    if X0 - 2.2 < x < X1 + 3.4 and PY0 - 2.6 < y < Y1 + 1.2:
        return False
    if track_d(u, v) < 1.6 + r:
        return False
    return not any(d < BIRDS[k][2] + r + 0.4 for _, k, d in BKD.find_range((x, y, 0.0), r + 1.1))


DD = []                                             # each clump's (x, y, reach), for the tussocks to keep off
DDB = [[], []]
for k in range(2500):
    u, v = rng.uniform(-REACH, REACH), rng.uniform(-REACH, REACH)
    if nz(u / 4.0, v / 4.0, 21.0) < -0.1 or rng.random() > 0.7:
        continue
    x, y = model(u, v)
    R = rng.uniform(0.45, 0.95)
    if not open_ground(x, y, R):
        continue
    if any((x - a) ** 2 + (y - b) ** 2 < 0.6 * (R + r) ** 2 for a, b, r in DD):
        continue
    DD.append((x, y, R))
    tone = 0 if nz(u / 3.0, v / 3.0, 22.0) > -0.1 else 1
    for j in range(rng.randint(7, 13)):             # a low dark cushion: little mounds crowding together
        a = rng.uniform(0.0, 2 * math.pi)
        o = R * 0.75 * math.sqrt(rng.random())
        bx, by = x + o * math.cos(a), y + o * math.sin(a)
        br = rng.uniform(0.17, 0.3) * (1.0 - 0.35 * o / R)
        DDB[tone].append(((*PL.xy(bx, by), G + (gz(bx, by) + 0.2 * br) * S), br * S, rng.uniform(0.5, 0.66)))
for k, mat_ in enumerate((DIDDLE, DIDDLE2)):
    if DDB[k]:
        blob_cloud(f'vpDiddleDee{k}', mat_, DDB[k], subdivisions=2)


def whitegrass_area(x, y):
    u, v = view(x / S, y / S)
    return nz(u / 5.0, v / 5.0, 11.0) + 0.02


DKD = KDTree(max(1, len(DD)))
for k, (x, y, r) in enumerate(DD):
    DKD.insert((x, y, 0.0), k)
DKD.balance()
grass_drifts(land, area=whitegrass_area, size=0.055, density=1.5, cap=750, seed=17, colours=('#b9b27c', '#aaa56d', '#c5be8a'),
             avoid=lambda x, y, h: not open_ground(x / S, y / S, h / S) or bool(DKD.find_range((x / S, y / S, 0.0), 1.1)))

for k, (u, v, r) in enumerate(((-9.6, 4.8, 3.2), (-10.6, -4.6, 2.2), (8.6, -6.0, 2.4))):     # whitegrass on the colony's flanks
    grass_drifts(land, area=(*PL.xy(*model(u, v)), r * S), size=0.055, density=1.6, cap=90, seed=41 + k, colours=('#b9b27c', '#aaa56d', '#c5be8a'),
                 avoid=lambda x, y, h: not open_ground(x / S, y / S, h / S) or bool(DKD.find_range((x / S, y / S, 0.0), 1.1)))

render('volunteer-point')
