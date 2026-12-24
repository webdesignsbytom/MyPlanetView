# The Ruins of León Viejo in Nicaragua in the high-quality look (hq.py, parts.py, scenery.py): the Spanish town
# founded in 1524 and left in 1610 after Momotombo's quakes, its excavated footings on a mown lawn. In the middle
# the cathedral's foundation walls in warm tan rubble, broken to uneven heights, their buttress stubs, the gaps of
# the west portal and the side doors with their jambs and thresholds, the two rows of brick pier bases between the
# naves and the raised brick presbytery with the altar's base; in front of it the Plaza Mayor, a lawn framed and
# crossed by gravel walks. Round them the low adobe footings of the town's houses, room by room; on the right the
# ruins of La Merced, its church and the pier bases of its cloister, the modern shelter roofed over its sanctuary
# and the small modern monument before its door. Guanacaste trees at the sides at the back, visitors on the
# walks, a low grove and a broken footing out on the front lawn; behind, Momotombo, a broad massif, forest-green on
# its lower flanks with two groves, a rough faceted cone above ribbed with ravines and a notch in its crater's rim,
# coming down inside the rim. The ground is one piece with the base.
# Run: blender -b --factory-startup -P ruins-of-leon-viejo.py -- ruins-of-leon-viejo-1024.png 1024 ruins-of-leon-viejo.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN, _nz

setup(base=False)
S = 0.056
PK = Plan(S)
TH = math.radians(-28.0)                      # the site's front turned to the camera
CT, ST = math.cos(TH), math.sin(TH)

# the plan in the site's frame, metres: u across the view, v away from the camera
CATH = (-12.0, 10.0, -7.5, 3.5)               # the cathedral's walls (their middle lines)
CW = 1.1                                      # their thickness
PRES = 5.2                                    # where the presbytery's platform begins
PLAZA = (-8.5, 8.5, -20.5, -10.5)             # the Plaza Mayor
MERCED = (14.0, 19.5, -10.0, 6.0)             # La Merced's church
CLOISTER = (19.5, 24.0, -6.5, 3.0)            # its cloister
SHELTER = (13.4, 20.1, 0.6, 6.6)              # the modern shelter over its sanctuary
MONUMENT = (17.4, -14.2)
HOUSES = [((-23.0, -15.0, -8.5, 2.5), (-19.0,), (-3.0,), {'right': [(6.5, 1.4)], 'front': [(2.6, 1.3)]}, 11),    # the town's house plots: outline,
          ((-17.0, -11.0, -17.5, -12.0), (-14.0,), (), {'right': [(2.6, 1.3)], 'back': [(1.8, 1.2)]}, 12),     # room walls across u and v, doors, seed
          ((10.5, 14.0, -20.0, -15.5), (), (-17.2,), {'left': [(1.4, 1.2)]}, 13),
          ((-20.0, -13.0, 5.0, 11.0), (-16.6,), (), {'front': [(4.5, 1.3)], 'right': [(3.0, 1.2)]}, 14)]
VOLCANO = (2.5, 16.5, 17.5, 10.5, 9.0, 12.5)  # Momotombo: its summit, its foot's half-width and depth in front and behind, its height
PATHS = [[(8.5, -13.0), (14.0, -12.6), (16.75, -10.6)], [(-3.0, -10.5), (-3.0, -8.2)], [(-8.5, -14.9), (-11.6, -14.9)],
         [(-12.6, -2.0), (-15.6, -2.0)], [(-8.5, -11.5), (-13.6, -9.0), (-13.6, -2.0)], [(8.5, -18.6), (10.4, -18.6)]]
APPROACH = ((0.0, -20.5), (0.0, -26.0))
GUANACASTE = [(-14.5, 14.0, 6.6, 3.6), (17.5, 10.5, 6.4, 3.6)]       # u, v, the crown's height and radius, at the massif's sides
GROVES = [(-9.5, 15.5, 3.0), (14.0, 14.5, 2.8)]                     # the groves on the massif's lower flanks: u, v, radius
FRONT_GROVE = (6.2, -22.6, 2.2)                                      # the low grove on the front lawn


def to_tile(u, v):
    return ((u * CT - v * ST) * S, (u * ST + v * CT) * S)


def to_local(x, y):
    u, v = x / S, y / S
    return (u * CT + v * ST, -u * ST + v * CT)


def in_rect(u, v, r, m=0.0):
    return r[0] - m < u < r[1] + m and r[2] - m < v < r[3] + m


def sd_rect(u, v, r):
    """Signed distance to a rectangle's edge, positive inside."""
    dx, dy = max(r[0] - u, u - r[1]), max(r[2] - v, v - r[3])
    if dx <= 0.0 and dy <= 0.0:
        return -max(dx, dy)
    return -math.hypot(max(dx, 0.0), max(dy, 0.0))


def seg_d(u, v, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((u - a[0]) * dx + (v - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(u - a[0] - t * dx, v - a[1] - t * dy), t


def path_d(u, v):
    return min(seg_d(u, v, a, b)[0] for p in PATHS for a, b in zip(p, p[1:]))


RUINS = [CATH, MERCED, CLOISTER] + [h[0] for h in HOUSES]


class Volcano:
    """Momotombo: a broad massif behind the ruins, its foot two thirds of the tile wide, the full flanks easing out
    at the toe, rising into a cone cut into nine facets that meet in creases, gullied by broad ravines with spurs
    between and lumpy all over; its crater a dish behind a jagged rim notched towards the camera, a pale fumarole in
    it. Forest-green scrub on the lower flanks and up the ravines, bare grey-brown rock and scree above, rusty near
    the top. Its far side comes down to the lawn well inside the rim."""
    order = 0

    def __init__(self, land, seed=1610):
        self.u, self.v, self.a, self.bf, self.bb, hm = VOLCANO
        self.H, self.seed = hm * S, seed
        rng = random.Random(seed)
        self.n = 9
        self.phase = rng.uniform(0.0, 2 * math.pi)
        self.rad = [1.0 + rng.uniform(-0.1, 0.05) for _ in range(self.n)]
        self.lean = [rng.uniform(-1.0, 1.0) for _ in range(self.n)]
        self.front = -0.5 * math.pi                                                  # towards the camera, in the site's frame
        self.i_veg = land.mat(material('lvScrub', '#557c37', 0.92, vary='#4b6f31', vary_scale=1.0 / (0.6 * S), bump=0.35, bump_scale=1.0 / (0.08 * S)))
        self.i_veg2 = land.mat(material('lvScrub2', '#63853f', 0.92, vary='#587a39', vary_scale=1.0 / (0.6 * S), bump=0.35, bump_scale=1.0 / (0.08 * S)))
        self.i_rock = land.mat(scenery_rock('lvCone', '#6f635a', '#62574f', scale=0.05, bump=0.8))
        self.i_rock2 = land.mat(scenery_rock('lvCone2', '#7e7064', '#6f6257', scale=0.05, bump=0.8))
        self.i_scree = land.mat(scenery_rock('lvScree', '#8d7f70', '#7f7264', scale=0.03, bump=0.9, ao=0.015))
        self.i_rust = land.mat(scenery_rock('lvRust', '#86604c', '#765443', scale=0.04, bump=0.7))
        self.i_crater = land.mat(scenery_rock('lvCrater', '#574d47', '#4b4240', scale=0.04, bump=0.8))
        self.i_fume = land.mat(material('lvFume', '#d8cf9e', 0.9, vary='#cdbf8a', vary_scale=1.0 / (0.3 * S), bump=0.3, bump_scale=1.0 / (0.05 * S)))

    def polar(self, x, y):
        """Bearing round the summit, how far out to the foot (0 to 1) and the facet's tilt, in the site's frame,
        and the distance from the tile's middle (m)."""
        u, v = to_local(x, y)
        du, dv = (u - self.u) / self.a, (v - self.v) / (self.bf if v < self.v else self.bb)
        a = math.atan2(dv, du)
        f = ((a - self.phase) / (2 * math.pi) * self.n) % self.n
        i = int(f)
        w, j = f - i, (i + 1) % self.n
        t = math.hypot(du, dv) / (self.rad[i] * (1.0 - w) + self.rad[j] * w)
        return a, t, self.lean[i] * (1.0 - w) + self.lean[j] * w, math.hypot(u, v)

    def field(self, x, y):
        """The massif's height here (tile units) and how deep in a ravine."""
        a, t, lean, r = self.polar(x, y)
        keep = 1.0 - sst(20.5, 24.8, r)                                                  # the far side down inside the rim
        if t >= 1.0 or keep <= 0.0:
            return 0.0, 0.0
        sd, tc = self.seed, 0.1
        da = math.atan2(math.sin(a - self.front), math.cos(a - self.front))
        rim = 1.0 - 0.1 * math.exp(-(da / 0.4) ** 2) + 0.04 * _nz(a * 3.0, 0.0, sd + 1.0)        # the rim jagged, notched to the front
        if t > tc:
            s = (t - tc) / (1.0 - tc)
            z = rim * (1.0 - s) ** 1.1 * sst(1.0, 0.82, t) + 0.06 * lean * s * (1.0 - s) * 4.0     # full flanks easing out at the toe, each facet tilted its own way
        else:
            s = t / tc
            z = rim - 0.12 * (1.0 - s * s) ** 1.5                                                  # the crater's dish
        gully = max(0.0, 1.0 - 2.6 * abs(_nz(a * 2.6, t * 1.1, sd + 2.0))) ** 2 * sst(0.14, 0.32, t) * (1.0 - sst(0.75, 0.97, t))
        rib = 1.0 - abs(_nz(a * 6.5, t * 2.0, sd + 3.0))
        z -= (0.08 * gully - 0.025 * rib * sst(0.16, 0.36, t)) * (1.0 - t) ** 0.5                # broad ravines, the spurs between
        fade = sst(0.08, 0.25, t) * (1.0 - sst(0.85, 1.0, t))
        z += (0.025 * _nz(x * 11.0, y * 11.0, sd + 4.0) + 0.01 * _nz(x * 26.0, y * 26.0, sd + 5.0)) * fade         # lumpy, rough all over
        return max(0.0, z) * self.H * keep, gully

    def shape(self, x, y, z):
        return z + self.field(x, y)[0]

    def pick(self, z, nzv, x, y):
        mz, gully = self.field(x, y)
        rel = mz / self.H
        if rel < 0.035 + 0.025 * _nz(x * 8.0, y * 8.0, self.seed + 10.0):
            return None                                                                  # the foot runs out into the lawn
        a, t, lean, r = self.polar(x, y)
        if t < 0.1:
            return self.i_fume if _nz(x * 30.0, y * 30.0, self.seed + 9.0) > 0.35 else self.i_crater
        veg = 0.34 + 0.08 * _nz(x * 6.0, y * 6.0, self.seed + 5.0) + 0.25 * gully
        if rel < veg:
            return self.i_veg if _nz(x * 9.0, y * 9.0, self.seed + 6.0) > -0.15 else self.i_veg2
        if rel > 0.8 and _nz(x * 7.0, y * 7.0, self.seed + 7.0) > 0.35:
            return self.i_rust
        if nzv < 0.8:
            return self.i_rock if _nz(x * 3.0, y * 3.0, self.seed + 8.0) > -0.1 else self.i_rock2
        return self.i_scree

    def clear(self, x, y, r):
        return self.field(x, y)[0] < 0.36 * self.H

    def dress(self):
        pass


class Site:
    """The lawn, the Plaza Mayor's lawn and its gravel walks, the paths between the ruins."""
    order = 0

    def __init__(self, land):
        self.gravel = land.mat(material('lvGravel', '#cdb68c', 0.95, vary='#bea67c', vary_scale=1.0 / (0.6 * S), bump=0.4, bump_scale=1.0 / (0.06 * S)))
        self.plaza = land.mat(material('lvPlaza', '#84ab4f', 0.92, vary='#79a147', vary_scale=5.0, bump=0.15, bump_scale=320.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        u, v = to_local(x, y)
        if in_rect(u, v, PLAZA):
            vm = (PLAZA[2] + PLAZA[3]) / 2
            if sd_rect(u, v, PLAZA) < 1.3 or abs(u) < 0.7 or abs(v - vm) < 0.7:
                return self.gravel
            return self.plaza
        if path_d(u, v) < 0.75:
            return self.gravel
        d, t = seg_d(u, v, *APPROACH)
        if d < 1.4 * (1.0 - t):
            return self.gravel
        return 0                                                         # grass even where steep: never a brown cut face

    def clear(self, x, y, r):
        u, v = to_local(x, y)
        m = r / S + 0.6
        if any(in_rect(u, v, rect, m + 0.6) for rect in RUINS + [PLAZA, SHELTER]):
            return False
        if path_d(u, v) < 0.9 + m or seg_d(u, v, *APPROACH)[0] < 1.6 + m or math.hypot(u - MONUMENT[0], v - MONUMENT[1]) < 2.5 + m:
            return False
        return all(math.hypot(u - gu, v - gv) > cr + m for gu, gv, h, cr in GUANACASTE)

    def dress(self):
        pass


land = Land(base=lambda x, y: 0.003 * _nz(x * 1.6, y * 1.6, 3.7), grass=('#6c9a43', '#77a44b'), earth='#7a5f42')
site = land.add(Site(land))
volcano = land.add(Volcano(land))
land.build(rings=340, segs=1080)


def zg(u, v):
    """The finished ground's height in metres."""
    return land.z(*to_tile(u, v)) / S


# ------------------------------------------------------------------ materials
STONE = cavity(rubble('lvStone', '#b8936a', '#7a6047', 0.55, 0.3, S, vary='#caa67b', joint=0.07), 0.03, 0.5)
STONE2 = cavity(rubble('lvStone2', '#a98e6e', '#74604b', 0.5, 0.28, S, vary='#bea283', joint=0.07), 0.03, 0.5)
ADOBE = cavity(material('lvAdobe', '#b9855b', 0.95, vary='#a97753', vary_scale=1.0 / (0.7 * S), bump=0.5, bump_scale=1.0 / (0.05 * S)), 0.03, 0.55)
BRICK = cavity(ashlar('lvBrick', '#bb7a53', '#9c6e52', '#c78a62', 0.3, 0.1, S, rough=0.85), 0.03, 0.5)
JAMB = cavity(material('lvJamb', '#cdb48c', 0.9, vary='#c0a67e', vary_scale=1.0 / (0.4 * S), bump=0.4, bump_scale=1.0 / (0.05 * S)), 0.03, 0.5)
WHITE = cavity(material('lvWhite', '#ece7dc', 0.75, vary='#e2dccf', vary_scale=1.0 / (0.5 * S), bump=0.1, bump_scale=1.0 / (0.05 * S)), 0.02, 0.6)
PLAQUE = material('lvPlaque', '#6a5532', 0.4, metallic=0.7)
POST = material('lvPost', '#5e4a37', 0.85, vary='#55422f', vary_scale=1.0 / (0.3 * S))
ROOF = cavity(banded(material('lvRoof', '#9d5236', 0.8, vary='#8f4a31', vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.05 * S)),
                     'Z', 0.314 / (0.12 * S), strength=0.6), 0.03, 0.5)
TRUNK = material('lvTrunk', '#8b7f6d', 0.85, vary='#7d7262', vary_scale=1.0 / (0.3 * S), bump=0.5, bump_scale=1.0 / (0.05 * S))
GUAN1 = material('lvGuan1', '#557f37', 0.85, vary='#4d7432', vary_scale=1.0 / (0.4 * S), bump=0.6, bump_scale=1.0 / (0.08 * S))
GUAN2 = material('lvGuan2', '#4a7330', 0.85, vary='#43692c', vary_scale=1.0 / (0.4 * S), bump=0.6, bump_scale=1.0 / (0.08 * S))
MATS = {'stone': STONE, 'stone2': STONE2, 'adobe': ADOBE, 'brick': BRICK, 'jamb': JAMB, 'white': WHITE, 'plaque': PLAQUE, 'post': POST,
        'roof': ROOF, 'guan1': GUAN1, 'guan2': GUAN2}


def place(build):
    """Builds a piece in the site's own frame and turns it into the scene's."""
    before = set(bpy.data.objects)
    build()
    mw = Matrix.Rotation(TH, 4, 'Z')
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = mw @ ob.matrix_world


# ------------------------------------------------------------------ the footings
def footing(K, a, b, role, h, t, rng, gaps=(), ext=(True, True), stones=0.5):
    """A wall's footing from a to b, t metres thick and about h high, broken into lengths with uneven tops (each a
    little thicker or thinner than the next and lapping it, so no two faces lie on each other), a loose stone or
    two on top; gaps (the middle along it, the width) left open; ext runs it on over the corner at each end."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    ang = math.atan2(dy, dx)
    lo, hi = -(t / 2 + 0.03) if ext[0] else 0.0, L + (t / 2 + 0.03 if ext[1] else 0.0)
    spans, s = [], lo
    for c, w in sorted(gaps):
        spans.append((s, c - w / 2))
        s = c + w / 2
    spans.append((s, hi))
    for s0, s1 in spans:
        s = s0
        while s < s1 - 0.05:
            w = min(rng.uniform(1.3, 2.3), s1 - s)
            if s1 - (s + w) < 0.6:
                w = s1 - s
            c = s + w / 2
            px, py = a[0] + dx * c, a[1] + dy * c
            low = min(zg(a[0] + dx * s, a[1] + dy * s), zg(a[0] + dx * (s + w), a[1] + dy * (s + w)))
            top = zg(px, py) + h * rng.uniform(0.78, 1.15)
            K.turned_box(role, px, py, w + 0.05, t + rng.uniform(-0.06, 0.06), low - 0.35, top, ang)
            if rng.random() < stones:
                q = rng.uniform(-0.3, 0.3) * w
                K.blob(role, px + dx * q, py + dy * q, top - 0.06, rng.uniform(0.22, 0.32), rng.uniform(0.55, 0.75))
            s += w


def rect_walls(K, r, role, h, t, rng, doors):
    """A rectangle's four footings: the front and back run over the corners, the sides butt into them.
    doors: {side: [(middle along it from its start, width)]}, sides 'front', 'back', 'left', 'right'."""
    u0, u1, v0, v1 = r
    footing(K, (u0, v0), (u1, v0), role, h, t, rng, doors.get('front', ()))
    footing(K, (u0, v1), (u1, v1), role, h, t, rng, doors.get('back', ()))
    footing(K, (u0, v0 + t / 2), (u0, v1 - t / 2), role, h, t, rng, doors.get('left', ()), ext=(False, False))
    footing(K, (u1, v0 + t / 2), (u1, v1 - t / 2), role, h, t, rng, doors.get('right', ()), ext=(False, False))


def pier(K, u, v, h, w=1.5):
    """A brick pier's base: its wider footing course, then the stump of the pier broken off at h."""
    z = zg(u, v)
    K.box('brick', u - w / 2, v - w / 2, u + w / 2, v + w / 2, z - 0.3, z + 0.32)
    K.box('brick', u - w / 2 + 0.22, v - w / 2 + 0.22, u + w / 2 - 0.22, v + w / 2 - 0.22, z + 0.3, z + h)


def jambs(K, u, v, along_u, w, rng):
    """A doorway's dressed jamb stones standing a little higher than the wall, and its threshold slab."""
    z = zg(u, v)
    for a0, a1 in ((-w / 2 - 0.55, -w / 2 + 0.06), (w / 2 - 0.06, w / 2 + 0.55)):        # each over its wall's broken end
        top = z + rng.uniform(1.35, 1.6)
        if along_u:
            K.box('jamb', u + a0, v - 0.62, u + a1, v + 0.62, z - 0.3, top)
        else:
            K.box('jamb', u - 0.62, v + a0, u + 0.62, v + a1, z - 0.3, top)
    if along_u:
        K.box('jamb', u - w / 2 + 0.04, v - 0.5, u + w / 2 - 0.04, v + 0.5, z - 0.3, z + 0.16)
    else:
        K.box('jamb', u - 0.5, v - w / 2 + 0.04, u + 0.5, v + w / 2 - 0.04, z - 0.3, z + 0.16)


def cathedral():
    K = Kit(PK)
    rng = random.Random(1524)
    u0, u1, v0, v1 = CATH
    vm = (v0 + v1) / 2
    rect_walls(K, CATH, 'stone', 1.15, CW, rng, {'front': [(9.0, 2.6)], 'back': [(7.0, 2.2)], 'left': [(vm - v0 - CW / 2, 3.2)]})
    jambs(K, u0, vm, False, 3.2, rng)                                     # the west portal
    jambs(K, u0 + 9.0, v0, True, 2.6, rng)                                # the side door on the plaza
    jambs(K, u0 + 7.0, v1, True, 2.2, rng)
    for u in (u0 + 4.0, u0 + 13.0, u1 - 2.0):                             # buttress stubs along the sides
        for v, sgn in ((v0, -1.0), (v1, 1.0)):
            K.box('stone', u - 0.65, v + sgn * 0.3, u + 0.65, v + sgn * 1.45, zg(u, v + sgn) - 0.3, zg(u, v + sgn) + rng.uniform(0.85, 1.1))
    for v in (v0 + 1.5, v1 - 1.5):                                        # and at the east end's corners
        K.box('stone', u1 + 0.3, v - 0.65, u1 + 1.45, v + 0.65, zg(u1 + 1.0, v) - 0.3, zg(u1 + 1.0, v) + rng.uniform(0.85, 1.1))
    inner0, inner1 = v0 + CW / 2, v1 - CW / 2
    for f in (1.0 / 3.0, 2.0 / 3.0):                                      # the piers between the nave and its aisles
        v = inner0 + (inner1 - inner0) * f
        u = u0 + 2.9
        while u < PRES - 1.8:
            pier(K, u, v, rng.uniform(0.75, 1.15))
            u += 3.0
    z = zg(PRES, vm)                                                      # the presbytery raised over the nave, its step and the altar's base
    K.box('brick', PRES, inner0 - 0.1, u1 - CW / 2 + 0.1, inner1 + 0.1, z - 0.3, z + 0.55)
    K.box('jamb', PRES - 0.85, inner0 + 1.2, PRES + 0.05, inner1 - 1.2, z - 0.3, z + 0.27)
    K.box('stone', u1 - 2.9, vm - 1.3, u1 - 1.5, vm + 1.3, z + 0.5, z + 1.45)
    K.box('jamb', u1 - 3.05, vm - 1.45, u1 - 1.35, vm + 1.45, z + 1.43, z + 1.6)
    for k in range(14):                                                   # fallen stones along the walls
        side = rng.choice(('front', 'back'))
        u = rng.uniform(u0 + 1.0, u1 - 1.0)
        v = (v0 - 1.0 if side == 'front' else v1 + 1.0) + rng.uniform(-0.3, 0.3)
        if path_d(u, v) > 1.0:
            K.blob('stone', u, v, zg(u, v) + 0.05, rng.uniform(0.2, 0.35), 0.6)
    K.build(MATS, 'lvCathedral')


def merced():
    K = Kit(PK)
    rng = random.Random(1528)
    u0, u1, v0, v1 = MERCED
    rect_walls(K, MERCED, 'stone2', 1.05, 1.0, rng, {'front': [(2.75, 2.2)], 'right': [(4.0, 1.6)]})
    jambs(K, u0 + 2.75, v0, True, 2.2, rng)
    z = zg((u0 + u1) / 2, v1 - 2.5)
    K.box('brick', u0 + 0.4, v1 - 5.0, u1 - 0.4, v1 - 0.4, z - 0.3, z + 0.4)             # its sanctuary's floor
    for du in (-1.0, 1.0):                                                                # the tombs found there, their stone kerbs
        cu = (u0 + u1) / 2 + du * 1.1
        K.band('jamb', [(cu - 0.45, v1 - 3.9), (cu + 0.45, v1 - 3.9), (cu + 0.45, v1 - 1.7), (cu - 0.45, v1 - 1.7)], z + 0.38, z + 0.62, 0.18)
    c0, c1, w0, w1 = CLOISTER                                                             # the cloister: its outer walls in adobe, the piers round its court
    footing(K, (c0 + 0.5, w0), (c1, w0), 'adobe', 0.85, 0.85, rng)
    footing(K, (c0 + 0.5, w1), (c1, w1), 'adobe', 0.85, 0.85, rng, [(2.4, 1.4)])
    footing(K, (c1, w0 + 0.42), (c1, w1 - 0.42), 'adobe', 0.85, 0.85, rng, [(5.5, 1.4)], ext=(False, False))
    for k in range(6):                                                                    # the gallery's piers round the court
        pier(K, c1 - 1.6, w0 + 2.0 + k * (w1 - w0 - 4.0) / 5, rng.uniform(0.6, 0.95), w=0.95)
    for v in (w0 + 2.0, w1 - 2.0):
        pier(K, c0 + 1.25, v, rng.uniform(0.6, 0.95), w=0.95)
    K.build(MATS, 'lvMerced')


def houses():
    K = Kit(PK)
    for (u0, u1, v0, v1), cuts_u, cuts_v, doors, seed in HOUSES:
        rng = random.Random(seed)
        rect_walls(K, (u0, u1, v0, v1), 'adobe', 0.85, 0.85, rng, doors)
        for cu in cuts_u:                                                 # the room walls, from wall to wall's middle, a doorway through each
            footing(K, (cu, v0), (cu, v1), 'adobe', 0.75, 0.75, rng, [((v1 - v0) * rng.uniform(0.3, 0.6), 1.1)], ext=(False, False))
        for cv in cuts_v:
            ua = cuts_u[0] if cuts_u else u1
            footing(K, (u0, cv), (ua, cv), 'adobe', 0.75, 0.75, rng, [((ua - u0) * 0.5, 1.1)], ext=(False, False))
    K.build(MATS, 'lvHouses')


def modern():
    """The shelter over La Merced's sanctuary: round timber posts, tie beams and a low hipped roof of clay tiles;
    the monument before its door: a stepped base, a white stele and its bronze plaque."""
    K = Kit(PK)
    u0, u1, v0, v1 = SHELTER
    eave = zg((u0 + u1) / 2, (v0 + v1) / 2) + 3.4
    for u in (u0, (u0 + u1) / 2, u1):
        for v in (v0, v1):
            cylinder('lvPost', POST, 0.14 * S, (eave + 0.3 - zg(u, v) + 0.2) * S, PK.p(u, v, zg(u, v) - 0.2), segs=10)
    for v in (v0, v1):
        K.box('post', u0 - 0.15, v - 0.12, u1 + 0.15, v + 0.12, eave - 0.3, eave + 0.02)
    for u in (u0, u1):
        K.box('post', u - 0.11, v0 + 0.05, u + 0.11, v1 - 0.05, eave - 0.27, eave - 0.03)
    K.hip('roof', u0, v0, u1, v1, eave, 1.3, over=0.7)
    mu, mv = MONUMENT
    z = zg(mu, mv)
    K.box('jamb', mu - 1.7, mv - 1.7, mu + 1.7, mv + 1.7, z - 0.3, z + 0.3)
    K.box('jamb', mu - 1.2, mv - 1.2, mu + 1.2, mv + 1.2, z + 0.28, z + 0.62)
    K.box('white', mu - 0.55, mv - 0.28, mu + 0.55, mv + 0.28, z + 0.6, z + 3.0)
    K.box('white', mu - 0.68, mv - 0.38, mu + 0.68, mv + 0.38, z + 2.98, z + 3.2)
    K.relief('plaque', mu, mv - 0.28, 0.0, -1.0, -0.02, 0.05, [(-0.36, z + 1.5), (0.36, z + 1.5), (0.36, z + 2.3), (-0.36, z + 2.3)])
    K.build(MATS, 'lvModern')


def fragments():
    """Out on the lawn at the front left: a short broken length of a house's footing and stones fallen from it."""
    K = Kit(PK)
    rng = random.Random(15)
    footing(K, (-13.6, -19.6), (-11.0, -20.2), 'stone2', 0.6, 0.75, rng, ext=(False, False), stones=0.8)
    for u, v in ((-14.6, -18.6), (-12.2, -21.4), (-10.2, -21.0), (-9.5, -19.2), (-12.9, -18.6), (-14.4, -20.8)):
        K.blob('stone2', u, v, zg(u, v) + 0.04, rng.uniform(0.22, 0.34), 0.6)
    K.build(MATS, 'lvFragments')


def guanacastes():
    """The guanacastes: a short stout trunk forking into heavy limbs, a very broad, flat-topped umbrella of a crown."""
    K = Kit(PK)
    rng = random.Random(9)
    for k, (u, v, h, cr) in enumerate(GUANACASTE):
        z = zg(u, v) - 0.3
        cylinder(f'lvGuanTrunk{k}', TRUNK, 0.55 * S, 2.8 * S, PK.p(u, v, z), segs=10, r2=0.45 * S)
        for j in range(4):
            a = 2 * math.pi * j / 4 + rng.uniform(-0.4, 0.4)
            q = cr * rng.uniform(0.45, 0.6)
            bar(f'lvGuanLimb{k}{j}', TRUNK, PK.p(u, v, z + 2.6), PK.p(u + q * math.cos(a), v + q * math.sin(a), z + h - 0.9), 0.32 * S)
        for j in range(44):
            a, q = rng.uniform(0.0, 2 * math.pi), cr * math.sqrt(rng.random())
            r = rng.uniform(1.2, 1.8) * (1.0 - 0.25 * q / cr)
            K.blob(rng.choice(('guan1', 'guan1', 'guan2')), u + q * math.cos(a), v + q * math.sin(a),
                   z + h + rng.uniform(-0.25, 0.35) - 0.9 * (q / cr) ** 2, r, rng.uniform(0.42, 0.52))
    K.build(MATS, 'lvGuan')


place(cathedral)
place(merced)
place(houses)
place(modern)
place(guanacastes)
place(fragments)


# ------------------------------------------------------------------ the groves, scrub on the massif's foot, the visitors
def groves(x, y):
    u, v = to_local(x, y)
    return max(1.0 - math.hypot(u - cu, v - cv) / r for cu, cv, r in GROVES) + 0.2 * _nz(x * 2.4, y * 2.4, 6.6)


def front_grove(x, y):
    u, v = to_local(x, y)
    return 1.0 - math.hypot(u - FRONT_GROVE[0], v - FRONT_GROVE[1]) / FRONT_GROVE[2] + 0.15 * _nz(x * 3.0, y * 3.0, 7.7)


def volcano_foot(x, y):
    rel = volcano.field(x, y)[0] / volcano.H
    return min(rel - 0.05, 0.3 - rel) * 6.0 + 0.25 * _nz(x * 3.0, y * 3.0, 8.8)


wood(land, groves, kind='broadleaf', size=0.07, density=2.0, cap=30, seed=91, colours=('#2f5a2a', '#386630', '#2b5226'), gaps=0.05, edge=0.0)
wood(land, front_grove, kind='broadleaf', size=0.05, density=2.0, cap=8, seed=95, colours=('#3a6630', '#447236', '#355d2c'), gaps=0.0, edge=0.0)
wood(land, volcano_foot, kind='broadleaf', size=0.036, density=1.4, cap=150, seed=93, colours=('#4f7434', '#5a7d3a', '#466b2f'), gaps=0.35, edge=0.0)

KP = Kit(PK)
spots = []
for u, v in ((-2.5, -14.0), (3.0, -17.5), (-5.5, -18.6), (0.4, -21.8), (-0.6, -23.4), (-4.6, -5.2), (1.5, 0.5), (2.0, -2.0),
             (15.6, -12.2), (16.7, -3.0), (-17.5, -4.0), (-12.6, -16.5)):
    x, y = to_tile(u, v)
    spots.append((x / S, y / S, land.z(x, y) / S))
KP.people(spots, PK.people_scale(1.5), seed=1422898)

render('ruins-of-leon-viejo')
