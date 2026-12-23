# The Medinas of the Comoros Sultanates, Moroni, Grande Comore, in the high-quality look (hq.py, parts.py, scenery.py),
# laid out in metres and kept low, as a museum model. The Old Friday Mosque stands on the waterfront of the old harbour:
# a white hall of two storeys of arcades under a crenellated parapet, its square white minaret rising at the seaward
# corner to a gallery, a little arcaded belvedere and a green cupola. Before it a quay of black basalt steps down into
# the turquoise water; a curved breakwater with its harbour light shelters two wooden boutres riding at their moorings.
# On the black volcanic beach to the west the galawas, the outrigger canoes, are drawn up, and one is paddled out.
# Behind the mosque the medina: tight whitewashed and coral-stone houses, flat-roofed or under tin, with carved
# doors on narrow lanes, palms in their yards and a ring of mango and breadfruit trees at the back.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P medinas-of-the-comoros-sultanates.py --
#      medinas-of-the-comoros-sultanates-1024.png 1024 medinas-of-the-comoros-sultanates.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery as sc
import hq

setup(base=False)
BEFORE = set(bpy.data.objects)
OX, OY = 0.0, 2.0                                   # the harbour drawn 2 m forward of the base's middle, the medina with room behind
PL = Plan(0.062, origin=(OX, OY))
S = PL.S
rng = random.Random(7268)
LEVEL = -0.02                                       # the sea's surface, tile units above G
ZW = LEVEL / S                                      # the same in metres
WATER_COLOUR = '#2e92a6'
QUAY_TOP = ZW + 1.55                                # the quay's paving, metres


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def shore(x):
    """The waterline, its y at x, metres: straight along the quay, curving back to the west round the black beach,
    out to the east where the breakwater leaves the land."""
    west = smooth((-11.0 - x) / 9.0)
    return -5.0 + 3.5 * west + 0.4 * west * math.sin(x / 2.3) - 2.5 * smooth((x - 13.0) / 6.0)


def main_f(x, y):
    return min(1.0, (y - shore(x)) / 4.0)


def town(x, y):
    """The land's top above the water (m): a level waterfront, then the medina climbing gently inland."""
    t = y - shore(x)
    return 1.5 + 0.06 * max(0.0, t - 11.0) + 0.15 * math.sin(x / 4.0) * smooth((t - 11.0) / 5.0)


def profile(f, top):
    """The height (m) across a shore: the seabed shelving up to the waterline, the land rising to its top."""
    if f > -0.25:
        return ZW - 0.3 + (top + 0.3) * smooth((f + 0.25) / 0.75)
    return ZW - 0.3 - 0.5 * smooth((-0.25 - f) / 0.4)


def height(x, y):
    """The ground, metres; at the rim the land comes down to the turf top and the seabed up to just under the water,
    inside the turf's band."""
    z = profile(main_f(x, y), town(x, y))
    d = PL.r(x, y)
    if z > 0.0:
        z *= smooth((PL.reach - 0.8 - d) / 3.0)
    if z < ZW - 0.1:
        z = ZW - 0.1 - (ZW - 0.1 - z) * smooth((PL.reach - 0.4 - d) / 3.0)
    return z


class Sea:
    """The harbour: its bed, level water to the base's edge in a flat matte cut, the black volcanic beach west and
    east of the quay."""
    order = 1

    def __init__(self, land_):
        self.i_side = land_.mat(material('kmWaterSide', sc._shade(WATER_COLOUR, 0.85), 0.75))
        self.i_bed = land_.mat(material('kmBed', '#6f6a5e', 0.9, vary='#655f54', vary_scale=30.0))
        self.i_beach = land_.mat(material('kmBeach', '#55504a', 0.92, vary='#4b4741', vary_scale=40.0, bump=0.25, bump_scale=420.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        rim = math.hypot(x, y) > sc.RIM_IN
        if z < LEVEL + (0.004 if rim else 0.002):
            return self.i_side if rim else self.i_bed
        if rim:
            return None
        X, Y = x / S + OX, y / S + OY
        if (X < -10.8 or X > 14.4) and Y - shore(X) < 3.2 + 0.5 * math.sin(X / 2.0):
            return self.i_beach                         # the black sand: a strip along the waterline, by distance
        return None

    def clear(self, x, y, r):
        X, Y, R = x / S + OX, y / S + OY, r / S
        return min(height(X + i * R, Y + j * R) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))) > ZW + 1.0

    def dress(self):
        """The water, level from under the shore to the base's edge, and its section there down to the wood."""
        r_edge, nr, ns = PLINTH_R - 0.005, 200, 640
        bottom = -hq.TURF + 0.002
        mat = material('kmWater', WATER_COLOUR, 0.1, vary=sc._shade(WATER_COLOUR, 1.1), vary_scale=7.0, bump=0.04, bump_scale=40.0, coat=0.5)
        cut = sc._water_cut('kmWaterCut', WATER_COLOUR, LEVEL, bottom)
        V, F, idx, vid = [], [], [], {}

        def vert(i, j):
            key = (i, j % ns) if i else (0, 0)
            if key not in vid:
                r, a = r_edge * i / nr, 2 * math.pi * key[1] / ns
                vid[key] = len(V)
                V.append((r * math.cos(a), r * math.sin(a), G + LEVEL))
            return vid[key]
        edge = []
        for i in range(nr):
            r = r_edge * (i + 0.5) / nr
            for j in range(ns):
                a = 2 * math.pi * (j + 0.5) / ns
                if main_f(r * math.cos(a) / S + OX, r * math.sin(a) / S + OY) > 0.12:
                    continue
                F.append((vert(0, 0), vert(1, j), vert(1, j + 1)) if i == 0 else (vert(i, j), vert(i + 1, j), vert(i + 1, j + 1), vert(i, j + 1)))
                idx.append(0)
                if i == nr - 1:
                    edge.append(j)
        for j in edge:
            a0, a1 = 2 * math.pi * j / ns, 2 * math.pi * (j + 1) / ns
            b0 = len(V)
            V += [(r_edge * math.cos(a0), r_edge * math.sin(a0), G + bottom), (r_edge * math.cos(a1), r_edge * math.sin(a1), G + bottom)]
            F.append((vert(nr, j), b0, b0 + 1, vert(nr, j + 1)))
            idx.append(1)
        sc._mesh('sea', V, F, [mat, cut], idx, smooth=False)


land = Land(base=lambda x, y: height(x / S + OX, y / S + OY) * S, grass=('#a39680', '#9a8d77'), earth='#8a7a62')
land.add(Sea(land))
land.build()
K = Kit(PL)


def gz(x, y, r=0.0):
    return land.ground(*PL.xy(x, y), r * S) / S


def local(x0, y0, a, u, v):
    return x0 + u * math.cos(a) - v * math.sin(a), y0 + u * math.sin(a) + v * math.cos(a)


# ------------------------------------------------------------------ materials
WOODM = material('kmWood', '#8a6a48', 0.85, vary='#7e6040', vary_scale=60)
HULL_WHITE = material('kmHullWhite', '#e8e2d4', 0.7, vary='#ddd6c6', vary_scale=60)
HULL_WOOD = material('kmHullWood', '#8c6a47', 0.75, vary='#7f5f3f', vary_scale=60)
TEAL = material('kmTeal', '#2f7f86', 0.6)
SAIL = material('kmSail', '#efe9dc', 0.85)
CANOE = material('kmCanoe', '#6b5038', 0.8, vary='#614732', vary_scale=60)
CUPOLA = material('kmCupola', '#5f9e7a', 0.55)
GOLD = material('kmGold', '#d6b04c', 0.35, metallic=0.8)
LIGHT_WHITE = material('kmLightWhite', '#f2efe8', 0.7)
SPOTS = []
BLOBS = {}
HOUSES = []


def blob(mat, x, y, z, r, squash=1.0):
    BLOBS.setdefault(mat, []).append((PL.p(x, y, z), r * S, squash))


def outline(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ------------------------------------------------------------------ the quay of black basalt, its steps down to the water
K.box('basalt', -11.0, -5.6, 14.5, -3.3, ZW - 1.0, QUAY_TOP - 0.1)
K.box('quayTop', -11.0, -5.6, 14.5, -3.3, QUAY_TOP - 0.1, QUAY_TOP)
for k in range(5):
    K.box('quayTop', -2.5, -5.6 - 0.45 * (k + 1), 2.5, -5.6, ZW - 0.6, QUAY_TOP - 0.33 * (k + 1))
SPOTS += [(x, y, QUAY_TOP) for x, y in ((-7.8, -4.5), (4.6, -4.2), (13.0, -4.7))] + [(1.2, -6.5, QUAY_TOP - 0.99)]

# ------------------------------------------------------------------ the breakwater and its harbour light
def strip(pts, w):
    """The outline of a band w metres wide along a line of points, counter-clockwise."""
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        n = math.hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / n, (bx - ax) / n
        left.append((x + nx * w / 2, y + ny * w / 2))
        right.append((x - nx * w / 2, y - ny * w / 2))
    return right + left[::-1]


JETTY = sc._spline([(15.4, -4.4), (15.8, -8.6), (13.8, -12.6), (10.0, -15.2), (6.0, -16.0)], 6)
K.solid('basalt', strip(JETTY, 2.8), ZW - 1.0, ZW + 1.0)            # one curved arm of basalt, its paving set into its top
K.solid('quayTop', strip(JETTY[:-2], 2.2), ZW + 0.9, ZW + 1.1)
LX, LY = JETTY[-1]
lathe('harbourLight', LIGHT_WHITE, [(0.75 * S, 0.0), (0.6 * S, 3.6 * S), (0.0, 3.6 * S)], PL.p(LX, LY, ZW + 0.98), segs=24)
lathe('harbourLantern', TEAL, [(0.75 * S, 0.0), (0.75 * S, 0.3 * S), (0.45 * S, 0.35 * S), (0.45 * S, 1.1 * S), (0.0, 1.5 * S)],
      PL.p(LX, LY, ZW + 4.6), segs=16)
SPOTS += [(15.7, -7.6, ZW + 1.1), (12.0, -14.0, ZW + 1.1)]

# ------------------------------------------------------------------ the Old Friday Mosque: two storeys of arcades, crenellated
MX0, MX1, MY0, MY1 = -9.0, 9.0, -2.2, 7.8
mz = gz(0.0, MY0)
hall = outline(MX0, MY0, MX1, MY1)
K.box('wall', MX0, MY0, MX1, MY1, mz - 2.0, mz + 8.6)
K.band('trim', hall, mz - 0.5, mz + 0.6, 0.2)
K.string_course('trim', hall, mz + 4.4, 0.2, 0.35)
K.cornice('trim', hall, mz + 8.6, 0.5, 0.8)
K.merlons(hall, mz + 8.6, closed=True, w=0.55, h=0.65, step=1.1, depth=0.4, role='wall', caps='wall')
K.box('flatRoof', MX0 + 0.3, MY0 + 0.3, MX1 - 0.3, MY1 - 0.3, mz + 8.5, mz + 8.66)
for z, h, w in ((0.7, 3.0, 1.7), (5.0, 2.5, 1.5)):
    K.row('shade', MX0, MY0, 7.5, MY0, 7, mz + z, w, h, 'round', 0.5)        # the seaward arcades, either side of the doorway
    K.row('shade', MX1, 0.7, MX1, MY1, 3, mz + z, w, h, 'round', 0.5)
    K.row('shade', MX0, MY1, MX0, MY0, 4, mz + z, w, h, 'round', 0.5)
K.opening('door', -0.4, MY0, mz + 0.6, 1.2, 2.4, 0.0, -1.0, 'round', 0.62)  # the carved door seen through the middle arch
land.occupy(*PL.xy(0.0, 2.8), 9.5 * S)
SPOTS.append((-0.9, -2.9, mz))

# the minaret at the seaward corner: a square white shaft, its gallery, the arcaded belvedere and the green cupola
TX0, TX1, TY0, TY1 = 7.5, 11.5, -3.3, 0.7
TCX, TCY = (TX0 + TX1) / 2, (TY0 + TY1) / 2
tz = gz(TCX, TY0)
tower = outline(TX0, TY0, TX1, TY1)
K.box('wall', TX0, TY0, TX1, TY1, tz - 2.0, tz + 13.0)
K.band('trim', tower, tz - 0.5, tz + 0.6, 0.2)
K.string_course('trim', tower, tz + 4.4, 0.2, 0.35)
K.string_course('trim', tower, tz + 8.6, 0.2, 0.35)
for z in (2.0, 6.0, 9.8):
    K.opening('shade', TCX, TY0, tz + z, 0.7, 1.6, 0.0, -1.0, 'round', 0.3)
    K.opening('shade', TX1, TCY, tz + z, 0.7, 1.6, 1.0, 0.0, 'round', 0.3)
K.band('trim', tower, tz + 12.7, tz + 13.2, 0.6)
K.merlons(outline(TX0 - 0.4, TY0 - 0.4, TX1 + 0.4, TY1 + 0.4), tz + 13.2, closed=True, w=0.5, h=0.6, step=0.95, depth=0.3, role='wall', caps='wall')
upper = outline(TCX - 1.2, TCY - 1.2, TCX + 1.2, TCY + 1.2)
K.box('wall', TCX - 1.2, TCY - 1.2, TCX + 1.2, TCY + 1.2, tz + 13.0, tz + 16.4)
for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
    K.opening('shade', TCX + 1.2 * nx, TCY + 1.2 * ny, tz + 13.9, 1.0, 1.8, nx, ny, 'round', 0.3)
K.cornice('trim', upper, tz + 16.4, 0.35, 0.5)
K.merlons(upper, tz + 16.4, closed=True, w=0.4, h=0.45, step=0.8, depth=0.3, role='wall', caps='wall')
lathe('minaretCupola', CUPOLA, [(0.95 * math.cos(t * math.pi / 16) * S, 1.25 * math.sin(t * math.pi / 16) * S) for t in range(9)],
      PL.p(TCX, TCY, tz + 16.35), segs=32, smooth=True)
tube('minaretFinial', GOLD, [PL.p(TCX, TCY, tz + 17.5), PL.p(TCX, TCY, tz + 18.7)], 0.07 * S)
blob(GOLD, TCX, TCY, tz + 18.2, 0.24)
land.occupy(*PL.xy(TCX, TCY), 2.6 * S)


# ------------------------------------------------------------------ the medina: tight houses, flat-roofed or under tin
WALLS = ['wallWhite'] * 6 + ['wallCream'] * 4 + ['wallCoral'] * 4 + ['wallGrey'] * 3
OPEN = ((-10.2, -30.0, 12.4, 8.6), (-14.0, -30.0, -10.2, 0.6))   # the mosque, its waterfront and the little square to the west


def house(hx, hy, w, d, h, wall, tin):
    """A medina house: its walls on the slope, a parapet round a flat roof or a hipped tin roof, a carved door and
    small dark windows on the faces seen."""
    x0, y0, x1, y1 = hx - w / 2, hy - d / 2, hx + w / 2, hy + d / 2
    z0 = min(gz(x, y) for x, y in outline(x0, y0, x1, y1))
    K.box(wall, x0, y0, x1, y1, z0 - 1.2, z0 + h)
    if tin:
        K.hip(tin, x0, y0, x1, y1, z0 + h - 0.05, 1.2, over=0.35)
    else:
        K.band(wall, outline(x0, y0, x1, y1), z0 + h - 0.05, z0 + h + 0.4, 0.15)
        K.box('flatRoof', x0 + 0.1, y0 + 0.1, x1 - 0.1, y1 - 0.1, z0 + h - 0.1, z0 + h + 0.05)
    K.opening('door', hx - 0.2 * w, y0, z0, 1.0, 2.1, 0.0, -1.0, 'rect', 0.25)
    K.opening('dark', hx + 0.22 * w, y0, z0 + 1.1, 0.8, 1.1, 0.0, -1.0, 'rect', 0.25)
    for f in range(1, int(h // 2.4)):
        for u in (-0.22, 0.22):
            K.opening('dark', hx + u * w, y0, z0 + 1.1 + 2.4 * f, 0.8, 1.1, 0.0, -1.0, 'rect', 0.25)
    for f in range(int(h // 2.4)):
        K.opening('dark', x1, hy, z0 + 1.1 + 2.4 * f, 0.8, 1.1, 1.0, 0.0, 'rect', 0.25)
    land.occupy(*PL.xy(hx, hy), 0.6 * max(w, d) * S)
    HOUSES.append((x0, y0, x1, y1))
    return hx - 0.2 * w, y0 - 0.9, z0


for gx in range(-5, 6):                             # packed tight, their fronts to the harbour, lanes a stride wide
    for gy in range(-2, 6):
        hx, hy = 4.9 * gx + rng.uniform(-0.25, 0.25), 4.6 * gy + 1.5 + rng.uniform(-0.25, 0.25)
        w, d = rng.uniform(3.5, 4.2), rng.uniform(3.2, 3.9)
        h = rng.choice((5.8, 7.8, 7.8) if -10.2 < hx < 12.4 else (3.4, 5.8, 5.8, 7.8))   # taller behind the mosque, to show over it
        wall, tin = rng.choice(WALLS), rng.choice((None, None, None, None, 'tinGrey'))
        x0, y0, x1, y1 = hx - w / 2, hy - d / 2, hx + w / 2, hy + d / 2
        if any(x1 > a and x0 < c and y1 > b and y0 < e for a, b, c, e in OPEN):
            continue
        if max(PL.r(x, y) for x, y in outline(x0, y0, x1, y1)) > PL.reach - 3.6 or y0 < max(shore(x0), shore(x1)) + 3.4:
            continue
        door = house(hx, hy, w, d, h, wall, tin)
        if len(HOUSES) % 4 == 1:
            SPOTS.append(door)


def in_house(x, y, r):
    return any(x0 - r < x < x1 + r and y0 - r < y < y1 + r for x0, y0, x1, y1 in HOUSES)


# palms on the square, along the beach and in the yards
for k, (px, py, ph) in enumerate(((-12.0, -1.0, 8.0), (-16.8, -0.4, 7.5), (13.4, -1.8, 8.5), (-19.0, 2.4, 7.0), (12.6, 9.8, 8.0))):
    if not in_house(px, py, 1.0):
        K.palm(px, py, ph, gz(px, py, 0.6), name=f'palm{k}')
        land.occupy(*PL.xy(px, py), 1.2 * S)
SPOTS.append((-11.6, -1.6, gz(-11.6, -1.6)))


# ------------------------------------------------------------------ the boats: two boutres at their moorings, the galawas
def hull(name, x, y, a, L, B, D, rise, zb, mat):
    """A wooden hull, pointed at both ends, its sheer sweeping up to bow and stern, open inside; its waterline at zb."""
    rings = []
    for i in range(15):
        t = -1.0 + 2.0 * i / 14
        w = max(0.06, 0.5 * B * (1.0 - t * t) ** 0.6)
        sheer = zb + 0.6 * D + rise * t ** 4
        keel = zb - 0.4 * D + 0.25 * D * t * t
        inner = max(0.02, w - 0.12)
        pts = [(w, sheer), (0.8 * w, keel + 0.45 * (sheer - keel)), (0.0, keel), (-0.8 * w, keel + 0.45 * (sheer - keel)), (-w, sheer),
               (-inner, sheer), (0.0, keel + 0.3 * D), (inner, sheer)]
        rings.append([PL.p(*local(x, y, a, 0.5 * L * t, v), zz) for v, zz in pts])
    loft(name, mat, rings, cap=True, smooth=False)


def boutre(name, x, y, a, mat, crew):
    """A boutre riding at its mooring: the deep wooden hull with its teal gunwale, the raised poop aft, the mast raked
    forward and the long lateen yard lowered along the boat with its sail furled on it."""
    L, B, D, rise = 12.0, 3.4, 1.7, 1.1
    hull(name, x, y, a, L, B, D, rise, ZW, mat)
    for s in (-1.0, 1.0):
        rail = []
        for k in range(11):
            t = -0.95 + 1.9 * k / 10
            rail.append(PL.p(*local(x, y, a, 0.5 * L * t, s * max(0.06, 0.5 * B * (1.0 - t * t) ** 0.6)), ZW + 0.6 * D + rise * t ** 4 + 0.05))
        tube(f'{name}Rail{s:+.0f}', TEAL, rail, 0.13 * S)
    K.turned_box('deck', *local(x, y, a, -4.0, 0.0), 2.6, 2.4, ZW + 0.9, ZW + 2.1, a)
    mx, my = local(x, y, a, 1.4, 0.0)
    tube(f'{name}Mast', WOODM, [PL.p(mx, my, ZW + 0.4), PL.p(*local(x, y, a, 2.3, 0.0), ZW + 9.5)], 0.15 * S)
    bow, aft = local(x, y, a, 5.6, 0.35), local(x, y, a, -5.2, 0.35)
    tube(f'{name}Yard', WOODM, [PL.p(*bow, ZW + 1.9), PL.p(*aft, ZW + 4.0)], 0.09 * S)
    tube(f'{name}Furled', SAIL, [PL.p(*local(x, y, a, 4.4, 0.4), ZW + 2.2), PL.p(*local(x, y, a, -3.8, 0.4), ZW + 3.8)], 0.26 * S)
    SPOTS.extend((*local(x, y, a, u, 0.0), ZW + 0.7) for u in crew)


def galawa(name, x, y, a, zb):
    """A galawa: a narrow dugout canoe with an outrigger float on either side, carried on two curved booms."""
    hull(name, x, y, a, 5.5, 0.75, 0.6, 0.25, zb, CANOE)
    for u in (-1.0, 1.0):
        tube(f'{name}Boom{u:+.0f}', WOODM, [PL.p(*local(x, y, a, u, -2.0), zb + 0.12), PL.p(*local(x, y, a, u, -1.0), zb + 0.42),
                                            PL.p(*local(x, y, a, u, 1.0), zb + 0.42), PL.p(*local(x, y, a, u, 2.0), zb + 0.12)], 0.06 * S)
    for v in (-2.0, 2.0):
        tube(f'{name}Float{v:+.0f}', CANOE, [PL.p(*local(x, y, a, -1.6, v), zb + 0.08), PL.p(*local(x, y, a, 1.6, v), zb + 0.08)], 0.13 * S)
    land.occupy(*PL.xy(x, y), 2.4 * S)


boutre('boutreWhite', 7.0, -10.6, math.pi - 0.3, HULL_WHITE, (2.6,))
boutre('boutreWood', -3.2, -11.4, 0.15, HULL_WOOD, (-3.4,))
for k, (bx, by, ba) in enumerate(((-13.6, -3.4, -0.25), (-16.2, -2.0, -0.4), (-18.6, -0.2, -0.55))):
    galawa(f'galawaBeach{k}', bx, by, ba, gz(bx, by, 1.0) + 0.25)
galawa('galawaOut', -10.5, -13.8, 0.5, ZW)
SPOTS += [(-10.5, -13.8, ZW + 0.2), (-15.0, -1.4, gz(-15.0, -1.4)), (-12.4, -2.6, gz(-12.4, -2.6))]

# ------------------------------------------------------------------ mango and breadfruit round the back of the town
GREENS = ('#3f6b34', '#4a7a3a', '#365f2e')


def back_ring(x, y):
    """Above 0 in a ring round the back of the town (x, y on the tile)."""
    X, Y = x / S + OX, y / S + OY
    return (PL.r(X, Y) - (PL.reach - 4.6)) / 2.0 if Y > shore(X) + 6.0 else -1.0


wood(land, back_ring, kind='broadleaf', size=0.07, cap=40, seed=81, colours=GREENS,
     avoid=lambda x, y, r: in_house(x / S + OX, y / S + OY, r / S + 0.5))

for mat, els in BLOBS.items():
    blob_cloud(f'{mat.name}Blobs', mat, els, subdivisions=2)
K.people([s for s in SPOTS if not in_house(s[0], s[1], 0.2)], PL.people_scale(1.5), seed=7268)
K.build({'wall': material('kmWall', '#f1ede4', 0.85, vary='#e8e3d8', vary_scale=40),
         'trim': material('kmTrim', '#e2dccd', 0.85, vary='#d9d2c2', vary_scale=40),
         'shade': material('kmShade', '#3c464a', 0.9), 'door': material('kmDoor', '#4a3426', 0.85),
         'dark': material('kmDark', '#2f3436', 0.85), 'flatRoof': material('kmFlatRoof', '#bdb6a8', 0.9, vary='#b3ac9e', vary_scale=60),
         'basalt': material('kmBasalt', '#55524e', 0.9, vary='#4c4945', vary_scale=80, bump=0.3, bump_scale=300),
         'quayTop': material('kmQuayTop', '#9b968c', 0.9, vary='#918c82', vary_scale=80),
         'wallWhite': material('kmWallWhite', '#efeae0', 0.85, vary='#e6e0d4', vary_scale=40),
         'wallCream': material('kmWallCream', '#e6dcc6', 0.85, vary='#ddd2bb', vary_scale=40),
         'wallGrey': material('kmWallGrey', '#cbc4b6', 0.9, vary='#c1baac', vary_scale=40, bump=0.3, bump_scale=400),
         'wallCoral': material('kmWallCoral', '#e0d2bd', 0.9, vary='#d6c7b0', vary_scale=40, bump=0.25, bump_scale=400),
         'tinGrey': material('kmTinGrey', '#7f8a8e', 0.6, vary='#768185', vary_scale=60),
         'deck': WOODM, 'palm': material('kmPalm', '#4f7f3a', 0.8, vary='#467535', vary_scale=40)})

R_TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # the harbour and the mosque's arcades to the camera, the medina behind
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('medinas-of-the-comoros-sultanates')
