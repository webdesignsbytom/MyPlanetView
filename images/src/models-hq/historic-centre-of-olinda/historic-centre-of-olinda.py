# Historic Centre of Olinda (Brazil), built to the HQ standard (hq.py, parts.py, scenery.py), laid out
# in metres in a frame turned square to the camera (a across, +b away). On the hilltop, the Alto da Se:
# the white cathedral with its curved gable and two towers under tile pyramids, on its cobbled square
# with imperial palms; from it two cobbled streets wind down the hill to a street across its foot, lined
# with the town's two-storey houses painted in strong colours, white-framed windows and green shutters,
# under tile roofs; mango and breadfruit trees in the yards, coconut palms, people in the streets.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts, RIM_IN
from mathutils import Vector, noise as mnoise

setup(base=False)
rng = random.Random(2411)
PL = Plan(1.494 / 44.0)
S = PL.S
K = Kit(PL)

TH = math.radians(-32.0)
CT, SN = math.cos(TH), math.sin(TH)


def P2(a, b):
    return (a * CT - b * SN, a * SN + b * CT)


def N2(na, nb):
    return (na * CT - nb * SN, na * SN + nb * CT)


def plan(x, y):
    return x * CT + y * SN, -x * SN + y * CT


def rect(a0, a1, b0, b1):
    return [P2(a0, b0), P2(a1, b0), P2(a1, b1), P2(a0, b1)]


# ------------------------------------------------------------------ the hill, in metres above G
HC, TOP, FLAT, FOOT = (-3.0, 11.0), 8.5, 13.0, 36.0


def H(a, b):
    r = math.hypot(a - HC[0], b - HC[1])
    h = TOP * (1.0 - sst(FLAT, FOOT, r)) + 0.15 * mnoise.noise(Vector((a * 0.12, b * 0.12, 4.4)))
    return h * (1.0 - sst(38.0, 43.4, math.hypot(a, b)))


Z0 = TOP                                                              # the hilltop's level

# ------------------------------------------------------------------ the streets: cobbled, winding down from the square
STREETS = [
    [(-7.0, -3.0), (-10.0, -8.0), (-15.0, -13.0), (-19.0, -19.5), (-23.0, -27.0), (-27.0, -38.0)],
    [(1.0, -3.0), (5.0, -8.0), (11.0, -13.0), (15.0, -19.5), (18.0, -28.0), (20.0, -40.0)],
    [(-40.0, -13.0), (-30.0, -17.5), (-19.0, -19.5), (-6.0, -21.5), (6.0, -21.0), (15.0, -19.5), (26.0, -16.5), (40.0, -11.0)],
]
HALF = 2.4
SQUARE = (-15.0, 9.0, -4.5, 5.0)                                      # the Largo da Se


def seg_dist(a, b, p, q):
    (ax, ay), (bx, by) = p, q
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((a - ax) * dx + (b - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(a - ax - t * dx, b - ay - t * dy)


def street_d(a, b):
    return min(seg_dist(a, b, p, q) for line in STREETS for p, q in zip(line, line[1:]))


def on_square(a, b, m=0.0):
    return SQUARE[0] - m < a < SQUARE[1] + m and SQUARE[2] - m < b < SQUARE[3] + m


class Cobbles:
    """The streets' and the square's cobbles, picked on the ground itself; trees kept off them."""
    order = 0

    def __init__(self, land):
        self.i = land.mat(material('olCobble', '#a49b88', 0.92, vary='#968d7a', vary_scale=60.0, bump=0.35, bump_scale=900.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        a, b = plan(x / S, y / S)
        return self.i if street_d(a, b) < HALF or on_square(a, b) else None

    def clear(self, x, y, r):
        a, b = plan(x / S, y / S)
        return street_d(a, b) > HALF + 0.5 + r / S and not on_square(a, b, 0.8 + r / S)

    def dress(self):
        pass


land = Land(base=lambda x, y: H(*plan(x / S, y / S)) * S, grass=('#6c9a42', '#77a54a'))
land.add(Cobbles(land))
land.build()

# ------------------------------------------------------------------ materials
M['olWhite'] = cavity(material('olWhite', '#f2eee4', 0.88, vary='#e8e3d6', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['olTrim'] = material('olTrim', '#faf7ef', 0.8)
M['olStone'] = material('olStone', '#cfc5b0', 0.85, vary='#c3b8a2', vary_scale=1.0 / (0.8 * S))
M['olTile'] = material('olTile', '#b8603c', 0.85, vary='#a65434', vary_scale=1.0 / (1.2 * S), bump=0.4, bump_scale=1.0 / (0.12 * S))
M['olDoor'] = boarded(material('olDoor', '#5b3a22', 0.75), 0.3 * S, strength=0.3, gap=0.3)
M['olShut'] = boarded(material('olShut', '#2f5c49', 0.75), 0.25 * S, strength=0.25, gap=0.3)
M['olDark'] = material('olDark', '#2c2722', 0.95)
M['olGlass'] = material('olGlass', '#3a454c', 0.35)
M['olPalm'] = material('olPalm', '#4b7f33', 0.8)
COLOURS = ['#e9a23b', '#5f93c9', '#e6cf57', '#78b37f', '#d77a7c', '#b48ac4', '#e27f4a', '#4fb0a6', '#f2eee4', '#8fc0e0']
for k, c in enumerate(COLOURS):
    M[f'olWall{k}'] = cavity(material(f'olWall{k}', c, 0.88, vary=c, vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)

# ------------------------------------------------------------------ the cathedral: white nave under tile, its front with curved gable, two towers
HW, B0, B1 = 6.0, 6.0, 27.0
CA = -3.0
EAVE = Z0 + 10.0
RIDGE = Z0 + 15.0
K.solid('white', rect(CA - HW, CA + HW, B0, B1), Z0 - 0.6, EAVE)
K.plinth('stone', rect(CA - HW, CA + HW, B0, B1), h=0.8, out=0.2)
K.cornice('trim', rect(CA - HW, CA + HW, B0, B1), EAVE - 0.5, out=0.45, h=0.6)
bm = K.bm('tile')
for sa in (-1.0, 1.0):
    add_prism(bm, [bm.verts.new(PL.p(*P2(CA + sa * (HW + 0.9), b), EAVE - 0.25)) for b in (B0 + 0.2, B1 + 0.5)] +
              [bm.verts.new(PL.p(*P2(CA, b), RIDGE)) for b in (B1 + 0.5, B0 + 0.2)],
              [bm.verts.new(PL.p(*P2(CA + sa * (HW + 0.9), b), EAVE + 0.1)) for b in (B0 + 0.2, B1 + 0.5)] +
              [bm.verts.new(PL.p(*P2(CA, b), RIDGE + 0.35)) for b in (B1 + 0.5, B0 + 0.2)])
K.relief('white', *P2(CA, B1), *N2(0.0, 1.0), -0.3, 0.0, [(-HW, EAVE - 0.1), (HW, EAVE - 0.1), (0.0, RIDGE - 0.2)])
for sa in (-1.0, 1.0):
    b_a, b_b = (B1, B0 + 4.0) if sa < 0 else (B0 + 4.0, B1)
    K.row('glass', *P2(CA + sa * HW, b_a), *P2(CA + sa * HW, b_b), 4, Z0 + 4.8, 1.4, 2.8, shape='round', depth=0.3)

FB = B0 - 0.5
fx, fy = P2(CA, FB)
nfx, nfy = N2(0.0, -1.0)
GABLE = [(-HW, Z0 - 0.5), (HW, Z0 - 0.5), (HW, Z0 + 12.0), (4.6, Z0 + 12.6), (3.8, Z0 + 14.0), (2.4, Z0 + 15.0), (1.6, Z0 + 16.6), (0.0, Z0 + 17.2),
         (-1.6, Z0 + 16.6), (-2.4, Z0 + 15.0), (-3.8, Z0 + 14.0), (-4.6, Z0 + 12.6), (-HW, Z0 + 12.0)]
K.relief('white', fx, fy, nfx, nfy, -0.1, 0.6, GABLE)
K.relief('trim', fx, fy, nfx, nfy, 0.5, 0.75, GABLE[2:] + [(u * 0.93, z - 0.55) for u, z in reversed(GABLE[2:])])
for z in (Z0 + 6.0, Z0 + 11.4):
    K.relief('stone', fx, fy, nfx, nfy, 0.5, 0.8, [(-HW - 0.1, z), (HW + 0.1, z), (HW + 0.1, z + 0.6), (-HW - 0.1, z + 0.6)])
for u in (-HW + 0.4, -2.2, 2.2, HW - 0.4):
    K.relief('stone', *P2(CA + u, FB), nfx, nfy, 0.5, 0.85, [(-0.4, Z0 - 0.5), (0.4, Z0 - 0.5), (0.4, Z0 + 11.4), (-0.4, Z0 + 11.4)])
K.portal(*P2(CA, FB - 0.6), Z0, 2.8, 4.8, nfx, nfy, orders=2, shape='round', frame='stone', inner='dark', door='door', step=0.35)
for u in (-4.1, 4.1):
    K.window(*P2(CA + u, FB - 0.6), Z0 + 1.6, 1.2, 2.6, nfx, nfy, shape='round', frame='stone', glass='door', sill=False, bars=False)
for u in (-4.1, 0.0, 4.1):
    K.window(*P2(CA + u, FB - 0.6), Z0 + 7.4, 1.3, 2.6, nfx, nfy, shape='round', frame='stone', glass='glass', sill=True, bars=False)
K.window(*P2(CA, FB - 0.6), Z0 + 12.8, 1.2, 1.4, nfx, nfy, shape='round', frame='stone', glass='dark', sill=False, bars=False)
x, y = P2(CA, FB)
K.turned_box('stone', x, y, 0.3, 0.3, Z0 + 17.1, Z0 + 18.9, TH)
K.turned_box('stone', x, y, 1.3, 0.3, Z0 + 18.0, Z0 + 18.3, TH)
# the towers, a little back from the front, each under its tile pyramid
for sa in (-1.0, 1.0):
    ta = CA + sa * (HW + 2.0)
    tb0, tb1 = B0 - 0.5, B0 + 3.5
    K.solid('white', rect(ta - 2.0, ta + 2.0, tb0, tb1), Z0 - 0.6, Z0 + 18.0)
    K.plinth('stone', rect(ta - 2.0, ta + 2.0, tb0, tb1), h=0.8, out=0.2)
    for z in (Z0 + 11.4, Z0 + 17.4):
        K.band('stone', rect(ta - 2.0, ta + 2.0, tb0, tb1), z, z + 0.6, 0.3)
    for (ua, ub), (nu, nv) in (((ta, tb0), (0.0, -1.0)), ((ta + sa * 2.0, (tb0 + tb1) / 2), (sa, 0.0))):
        K.window(*P2(ua, ub), Z0 + 13.2, 1.3, 3.0, *N2(nu, nv), shape='round', frame='stone', glass='dark', sill=False, bars=False)
        K.window(*P2(ua, ub), Z0 + 7.0, 0.9, 1.6, *N2(nu, nv), shape='rect', frame='stone', glass='glass', sill=True, bars=False)
    K.polygon_roof('tile', rect(ta - 2.4, ta + 2.4, tb0 - 0.4, tb1 + 0.4), (*P2(ta, (tb0 + tb1) / 2), Z0 + 22.4), Z0 + 17.9)
    for ca_, cb_ in ((-2.2, -0.4), (2.2, -0.4), (-2.2, 4.4), (2.2, 4.4)):
        K.blob('stone', *P2(ta + ca_, tb0 + cb_), Z0 + 18.6, 0.35)

# ------------------------------------------------------------------ the houses, lining the streets
RESERVED = (-14.5, 8.5, -5.0, 30.0)
HOUSES = []                                                           # (centre x, centre y, radius) for the trees and palms to keep off
FOOTPRINTS = []                                                       # each house's corners in (a, b)


def separate(p, q):
    """Whether two convex outlines in (a, b) miss each other (touching counts as missing)."""
    for poly in (p, q):
        for i in range(len(poly)):
            (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
            nx, ny = y1 - y0, x0 - x1
            pa = [nx * x + ny * y for x, y in p]
            qa = [nx * x + ny * y for x, y in q]
            L = math.hypot(nx, ny)
            if min(pa) >= max(qa) - 0.05 * L or min(qa) >= max(pa) - 0.05 * L:
                return True
    return False


def house(a, b, ta, tb, side, W, h, k, D=8.0):
    """A house in a terraced row, fronting the street at (a, b): (ta, tb) the street's way, side which
    side it stands, W its frontage, h its height to the eaves above its highest corner."""
    na, nb = tb * side, -ta * side                                    # from the street to the house
    ca, cb = a + na * (HALF + 0.4 + D / 2), b + nb * (HALF + 0.4 + D / 2)
    corners = [(ca + ta * u * W / 2 + na * v * D / 2, cb + tb * u * W / 2 + nb * v * D / 2) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for ca_, cb_ in corners + [(ca, cb)]:
        if math.hypot(*P2(ca_, cb_)) > 40.0 or street_d(ca_, cb_) < HALF + 0.25:
            return False
        if RESERVED[0] < ca_ < RESERVED[1] and RESERVED[2] < cb_ < RESERVED[3]:
            return False
    if not all(separate(corners, f) for f in FOOTPRINTS):
        return False
    cx, cy = P2(ca, cb)
    zs = [H(*c) for c in corners]
    zf = H(a + na * (HALF + 0.4), b + nb * (HALF + 0.4))
    top = max(zs) + h
    poly = [P2(*c) for c in corners]
    area = sum(poly[i][0] * poly[(i + 1) % 4][1] - poly[(i + 1) % 4][0] * poly[i][1] for i in range(4))
    if area < 0:
        poly.reverse()
    K.solid(f'wall{k % len(COLOURS)}', poly, min(zs) - 0.6, top)
    K.cornice('trim', poly, top - 0.35, out=0.22, h=0.4)
    nx, ny = N2(-na, -nb)
    K.side_prism('tile', cx, cy, *N2(na, nb), W + 0.02, [(-D / 2 - 0.6, top - 0.1), (D / 2 + 0.6, top - 0.1), (0.0, top + 2.2)])
    fa, fb = ca - na * D / 2, cb - nb * D / 2
    bays = (-1.6, 0.0, 1.6) if W >= 5.2 else (-1.1, 1.1)
    for j, u in enumerate(bays):
        x, y = P2(fa + ta * u, fb + tb * u)
        if j == len(bays) // 2:
            K.window(x, y, zf, 1.1, 2.5, nx, ny, shape='rect', frame='trim', glass='door', sill=False, bars=False)
        else:
            K.window(x, y, zf + 0.9, 1.0, 1.6, nx, ny, shape='rect', frame='trim', glass='shut', sill=True, bars=False)
        if top - zf > 5.6:
            K.window(x, y, top - 2.9, 1.0, 1.9, nx, ny, shape='rect', frame='trim', glass='shut', sill=True, bars=False)
    FOOTPRINTS.append(corners)
    HOUSES.append((cx, cy, math.hypot(W, D) / 2))
    return True


WIDTHS = (4.6, 5.2, 5.8, 6.4)
HEIGHTS = (4.4, 6.3, 6.9, 5.6, 7.4)
k, last_h = 0, None
for line in (STREETS[0], STREETS[1], STREETS[2]):
    for side in (-1.0, 1.0):
        for (a0, b0), (a1, b1) in zip(line, line[1:]):
            L = math.hypot(a1 - a0, b1 - b0)
            ta, tb = (a1 - a0) / L, (b1 - b0) / L
            sp = 0.3
            while sp < L - 2.0:
                W = rng.choice(WIDTHS)
                if sp + W > L + 0.6:
                    break
                h = rng.choice([v for v in HEIGHTS if v != last_h])
                m = sp + W / 2
                if any(house(a0 + ta * m, b0 + tb * m, ta, tb, side, W, h, k, D) for D in (8.0, 6.0, 4.6)):
                    k += 1
                    last_h = h
                sp += W
# ------------------------------------------------------------------ palms and the yards' trees
PALMS = [(-15.6, -2.0), (9.6, -2.0), (-15.6, 3.0), (9.6, 3.0), (-32.0, -26.0), (27.0, -27.0), (-6.0, -31.0), (8.0, -33.0), (-30.0, 4.0), (24.0, 2.0),
         (-36.0, -6.0), (33.0, -4.0)]
for j, (a, b) in enumerate(PALMS):
    x, y = P2(a, b)
    if on_square(a, b, 1.0) or (all(math.hypot(x - hx, y - hy) > hr + 1.2 for hx, hy, hr in HOUSES) and street_d(a, b) > HALF + 0.6):
        K.palm(x, y, rng.uniform(9.0, 12.0), z=H(a, b), name=f'palm{j}')


def yard(x, y, r):
    a, b = plan(x / S, y / S)
    if RESERVED[0] - 1.0 < a < RESERVED[1] + 1.0 and RESERVED[2] - 1.0 < b < B1 + 1.5:
        return True
    return any(math.hypot(x / S - hx, y / S - hy) < hr + 0.6 + r / S for hx, hy, hr in HOUSES)


wood(land, None, kind='broadleaf', size=0.085, density=0.8, cap=90, seed=2412, gaps=0.35, avoid=yard,
     colours=('#3d7a34', '#4a8a3a', '#356c2f'))
grass_drifts(land, None, size=0.03, density=0.7, cap=160, seed=2413, colours=('#5f8f3a', '#6d9b42', '#557f34'), avoid=yard)

# ------------------------------------------------------------------ people in the square and the streets
SPOTS = []
for _ in range(6000):
    if len(SPOTS) >= 16:
        break
    a, b = rng.uniform(-34.0, 30.0), rng.uniform(-36.0, 5.0)
    if not (street_d(a, b) < HALF - 0.4 or on_square(a, b, -0.6)):
        continue
    x, y = P2(a, b)
    if math.hypot(x, y) > 39.0 or any(math.hypot(x - p, y - q) < 2.6 for p, q, _z in SPOTS):
        continue
    SPOTS.append((x, y, H(a, b)))
K.people(SPOTS, PL.people_scale(1.5), seed=2414)

roles = {'white': M['olWhite'], 'trim': M['olTrim'], 'stone': M['olStone'], 'tile': M['olTile'], 'door': M['olDoor'], 'shut': M['olShut'],
         'dark': M['olDark'], 'glass': M['olGlass'], 'palm': M['olPalm']}
roles.update({f'wall{k}': M[f'olWall{k}'] for k in range(len(COLOURS))})
K.build(roles)
render('historic-centre-of-olinda')
