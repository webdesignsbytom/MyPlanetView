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
HOUSES = []


def free(cx, cy, r):
    a, b = plan(cx, cy)
    if RESERVED[0] - r < a < RESERVED[1] + r and RESERVED[2] - r < b < RESERVED[3] + r:
        return False
    if math.hypot(cx, cy) > 40.5 - r:
        return False
    return all(math.hypot(cx - hx, cy - hy) > r + hr for hx, hy, hr in HOUSES)


def house(a, b, ta, tb, side, k):
    """A two-storey house fronting the street at (a, b): (ta, tb) the street's way, side which side it stands."""
    na, nb = tb * side, -ta * side                                    # from the street to the house
    W, D = 5.6, 8.0
    ca, cb = a + na * (HALF + 0.4 + D / 2), b + nb * (HALF + 0.4 + D / 2)
    cx, cy = P2(ca, cb)
    if not free(cx, cy, 4.2) or street_d(ca, cb) < HALF + 0.3 + D / 2 - 0.6:
        return False
    corners = [(ca + ta * u * W / 2 + na * v * D / 2, cb + tb * u * W / 2 + nb * v * D / 2) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    zs = [H(*c) for c in corners]
    zf = H(a + na * (HALF + 0.4), b + nb * (HALF + 0.4))
    top = max(zs) + 6.3
    poly = [P2(*c) for c in corners]
    area = sum(poly[i][0] * poly[(i + 1) % 4][1] - poly[(i + 1) % 4][0] * poly[i][1] for i in range(4))
    if area < 0:
        poly.reverse()
    role = f'wall{k % len(COLOURS)}'
    K.solid(role, poly, min(zs) - 0.6, top)
    K.cornice('trim', poly, top - 0.35, out=0.25, h=0.4)
    nx, ny = N2(-na, -nb)
    K.side_prism('tile', cx, cy, *N2(na, nb), W + 0.7, [(-D / 2 - 0.6, top - 0.1), (D / 2 + 0.6, top - 0.1), (0.0, top + 2.3)])
    fa, fb = ca - na * D / 2, cb - nb * D / 2
    for j, u in enumerate((-1.6, 0.0, 1.6)):
        x, y = P2(fa + ta * u, fb + tb * u)
        if j == 1:
            K.window(x, y, zf, 1.1, 2.5, nx, ny, shape='rect', frame='trim', glass='door', sill=False, bars=False)
        else:
            K.window(x, y, zf + 0.9, 1.0, 1.6, nx, ny, shape='rect', frame='trim', glass='shut', sill=True, bars=False)
        K.window(x, y, top - 2.9, 1.0, 1.9, nx, ny, shape='rect', frame='trim', glass='shut', sill=True, bars=False)
    HOUSES.append((cx, cy, 4.2))
    return True


def line_points(line, step):
    out = []
    for (a0, b0), (a1, b1) in zip(line, line[1:]):
        L = math.hypot(a1 - a0, b1 - b0)
        n = max(1, int(L / step))
        for k in range(n):
            t = (k + 0.5) / n
            out.append((a0 + (a1 - a0) * t, b0 + (b1 - b0) * t, (a1 - a0) / L, (b1 - b0) / L))
    return out


k = 0
for line in (STREETS[2], STREETS[0], STREETS[1]):
    for a, b, ta, tb in line_points(line, 6.3):
        for side in (-1.0, 1.0):
            if house(a, b, ta, tb, side, k):
                k += 1

# ------------------------------------------------------------------ palms and the yards' trees
PALMS = [(-15.6, -2.0), (9.6, -2.0), (-15.6, 3.0), (9.6, 3.0), (-32.0, -26.0), (27.0, -27.0), (-6.0, -31.0), (8.0, -33.0), (-30.0, 4.0), (24.0, 2.0),
         (-36.0, -6.0), (33.0, -4.0)]
for j, (a, b) in enumerate(PALMS):
    x, y = P2(a, b)
    if on_square(a, b, 1.0) or (free(x, y, 1.2) and street_d(a, b) > HALF + 0.6):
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
