# Danube Delta, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: an arm of the
# Danube meandering through the flat delta (meander_river, its banks low, reeds in drifts), a fishing village
# of whitewashed houses under steep reed-thatched roofs with blue doors and window frames along a sandy
# street, the white Lipovan church with its green onion domes; a lake with reed beds round it, a jetty with
# the village's boats moored together at its end and a flock of white pelicans on the water; willow woods
# in big groups (scenery's Land, wood, grass_drifts), people.
# Run: blender -b --factory-startup -P danube-delta.py -- danube-delta-1024.png 1024 danube-delta.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import wood_material
from scenery import Land, meander_river, wood, grass_drifts, RIM_IN
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1856)
PL = Plan(0.029, origin=(0.0, -2.0))
S = PL.S
M['ddWhite'] = cavity(material('ddWhite', '#f4f1ea', 0.88, vary='#ebe7de', vary_scale=15), 0.04, 0.5)
M['ddBlue'] = material('ddBlue', '#2f6fb0', 0.6)
M['ddThatch'] = cavity(banded(material('ddThatch', '#9c8455', 0.95, vary='#8d774c', vary_scale=40, bump=0.7, bump_scale=700), 'Z', 1.0 / (0.3 * S), 0.35), 0.03, 0.45)
M['ddRoof'] = cavity(banded(material('ddRoof', '#3f8a80', 0.5, vary='#377c73', vary_scale=30, metallic=0.3), 'Z', 1.0 / (0.5 * S), 0.3), 0.02, 0.45)
M['ddDome'] = material('ddDome', '#3f8f86', 0.35, metallic=0.4)
M['ddDark'] = material('ddDark', '#2a2a2c', 0.9)
M['ddHull'] = wood_material('ddHull', '#3b3630', '#2c2824')
M['ddWood'] = wood_material('ddWood', '#7a6044', '#5e4831')
M['ddPelican'] = material('ddPelican', '#f6f3ee', 0.6)
M['ddBeak'] = material('ddBeak', '#e9ad3c', 0.5)
M['ddWater'] = material('ddWater', '#4f8a83', 0.06, vary='#5a978f', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8)
M['ddStreet'] = material('ddStreet', '#c2ae86', 0.95, vary='#b6a27b', vary_scale=40, bump=0.3, bump_scale=600)

WL = -0.008                                          # the water's level above G, in tile units
LEVEL = WL / S
LCX, LCY, LA, LB, LR = 30.0, -22.0, 17.0, 10.0, 0.35  # the lake: centre, half-axes, turn


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


def lake_e(xm, ym):
    """The lake's elliptic radius: below 1 in the lake."""
    dx, dy = xm - LCX, ym - LCY
    c, s_ = math.cos(LR), math.sin(LR)
    u, v = dx * c + dy * s_, -dx * s_ + dy * c
    return math.hypot(u / LA, v / LB)


def gm(xm, ym):
    """The delta's ground, low and flat, so the channel cuts no tall bank; the lake shelving in."""
    h = 0.3 + 0.1 * mnoise.noise(Vector((xm * 0.07, ym * 0.07, 0.9)))
    e = lake_e(xm, ym)
    if e < 1.25:
        h = LEVEL + (h - LEVEL) * sst(1.0, 1.25, e)
    return h


STREET = (-50.0, 0.0, -16.0, -12.0)                  # x0, x1, y0, y1


class Delta(Land):
    def pick(self, z, nzv, x, y):
        xm, ym = to_m(x, y)
        if lake_e(xm, ym) < 1.0 and z < WL + 0.0008:
            return IW
        if math.hypot(x, y) < RIM_IN and STREET[0] < xm < STREET[1] and STREET[2] + 0.4 * math.sin(xm / 6.0) < ym < STREET[3]:
            return IST
        return Land.pick(self, z, nzv, x, y)


land = Delta(base=lambda x, y: gm(*to_m(x, y)) * S, grass=('#6d9944', '#88a955'))
IW = land.mat(M['ddWater'])
IST = land.mat(M['ddStreet'])
meander_river(land, [PL.xy(-85.0, 24.0), PL.xy(-40.0, 18.0), PL.xy(-15.0, 32.0), PL.xy(10.0, 20.0), PL.xy(35.0, 31.0), PL.xy(85.0, 22.0)], width=0.2,
              depth=0.02, level=WL, wiggle=1.1, seed=1856, bar='pebble', reeds=260, reed_h=0.05, riffles=0, colour='#4f8a83')
land.build()
K = Kit(PL)


# ------------------------------------------------------------------ the village: whitewashed houses, reed thatch, blue trim
def cottage(x0, y0, x1, y1, front):
    zb = min(gm(x, y) for x in (x0, x1) for y in (y0, y1))
    K.box('white', x0, y0, x1, y1, zb - 0.5, zb + 3.0)
    O = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.band('blue', O, zb - 0.5, zb + 0.45, 0.06)
    K.hip('thatch', x0, y0, x1, y1, zb + 2.95, min(x1 - x0, y1 - y0) * 0.62, 0.7)
    fy = front
    yf = y0 if fy < 0 else y1
    n = max(2, int((x1 - x0) / 2.6))
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        if k == n // 2:
            K.opening('blue', x, yf, zb, 1.0, 2.0, 0.0, fy, 'rect', 0.25)
        else:
            K.window(x, yf, zb + 0.9, 0.9, 1.2, 0.0, fy, frame='blue', glass='dark', sill=True, bars=True, depth=0.2)
    for fx, xa in ((-1.0, x0), (1.0, x1)):
        K.window(xa, (y0 + y1) / 2, zb + 0.9, 0.9, 1.2, fx, 0.0, frame='blue', glass='dark', sill=True, bars=True, depth=0.2)
    BUILT.append((x0, y0, x1, y1))


BUILT = []
for x0, x1, w in ((-47.0, -38.0, 6.0), (-34.0, -26.5, 5.5), (-22.5, -14.0, 6.0), (-10.0, -3.0, 5.5)):      # the row north of the street
    cottage(x0, STREET[3] + 1.5, x1, STREET[3] + 1.5 + w, -1.0)
for x0, x1, w in ((-43.0, -35.5, 5.5), (-30.0, -21.0, 6.0), (-17.0, -9.5, 5.5)):                        # and south of it
    cottage(x0, STREET[2] - 1.5 - w, x1, STREET[2] - 1.5, 1.0)

# ------------------------------------------------------------------ the Lipovan church
CX0, CX1, CY0, CY1, CH = 2.0, 10.0, -26.0, -12.0, 7.0
CM = (CX0 + CX1) / 2
zc = min(gm(x, y) for x in (CX0, CX1) for y in (CY0 - 4.0, CY1))
K.box('white', CX0, CY0, CX1, CY1, zc - 0.5, zc + CH)
K.band('white', [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)], zc + CH - 0.4, zc + CH, 0.25)
K.prism_y('roof', CY0 - 0.4, CY1 + 0.4, [(CX0 - 0.5, zc + CH - 0.25), (CM, zc + CH + 3.0), (CX1 + 0.5, zc + CH - 0.25), (CX1 + 0.5, zc + CH + 0.1),
                                          (CM, zc + CH + 3.35), (CX0 - 0.5, zc + CH + 0.1)])
K.prism_y('white', CY0, CY1, [(CX0, zc + CH - 0.05), (CX1, zc + CH - 0.05), (CM, zc + CH + 2.85)])
for y in (-22.5, -19.0, -15.5):
    for fx, xa in ((-1.0, CX0), (1.0, CX1)):
        K.window(xa, y, zc + 2.6, 1.1, 2.2, fx, 0.0, shape='round', frame='blue', glass='dark', sill=False, bars=False, depth=0.2)
TX0, TX1, TY0, TY1, TH = 3.5, 8.5, -30.0, -25.8, 12.0   # the bell tower before the west front
K.box('white', TX0, TY0, TX1, TY1, zc - 0.5, zc + TH)
TO = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.string_course('white', TO, zc + CH, 0.2, 0.35)
K.cornice('white', TO, zc + TH, 0.35, 0.6)
K.portal(CM, TY0, zc, 1.6, 2.8, 0.0, -1.0, orders=1, shape='round', frame='blue', inner='dark', door='blue', step=0.3)
for nx, ny, fx, fy in ((0.0, -1.0, CM, TY0), (-1.0, 0.0, TX0, (TY0 + TY1) / 2), (1.0, 0.0, TX1, (TY0 + TY1) / 2)):
    K.opening('dark', fx, fy, zc + TH - 3.2, 1.1, 2.0, nx, ny, 'round', 0.3)


def onion(x, y, z, r, name):
    prof = [(r * 0.55, 0.0), (r * 0.55, r * 0.5), (r, r * 0.95), (r * 1.08, r * 1.3), (r * 0.95, r * 1.7), (r * 0.6, r * 2.1),
            (r * 0.25, r * 2.45), (r * 0.08, r * 2.75), (0.0, r * 2.85)]
    lathe(name, M['ddDome'], [(a * S, b * S) for a, b in prof], PL.p(x, y, z), segs=32, smooth=True)
    K.box('gold', x - 0.06, y - 0.06, x + 0.06, y + 0.06, z + r * 2.8, z + r * 2.8 + 1.6)
    K.box('gold', x - 0.45, y - 0.05, x + 0.45, y + 0.05, z + r * 2.8 + 1.05, z + r * 2.8 + 1.17)


lathe('ddTowerDrum', M['ddWhite'], [(1.6 * S, 0.0), (1.6 * S, 1.4 * S), (0.0, 1.4 * S)], PL.p(CM, (TY0 + TY1) / 2, zc + TH - 0.1), segs=24)
onion(CM, (TY0 + TY1) / 2, zc + TH + 1.3, 1.5, 'ddOnionTower')
lathe('ddNaveDrum', M['ddWhite'], [(1.2 * S, 0.0), (1.2 * S, 1.6 * S), (0.0, 1.6 * S)], PL.p(CM, CY1 - 3.0, zc + CH + 1.0), segs=24)
onion(CM, CY1 - 3.0, zc + CH + 2.5, 1.15, 'ddOnionNave')
BUILT.append((CX0, TY0, CX1, CY1))


# ------------------------------------------------------------------ the jetty, the boats moored together, the pelicans
def hull(x, y, a, length, width, depth, name, body, band_mat):
    c, s_ = math.cos(a), math.sin(a)
    rings, band = [], []
    for i in range(11):
        t = -0.96 + 1.92 * i / 10
        w = width / 2 * (1 - t * t) ** 0.55
        top = LEVEL + 0.45 + 0.35 * t * t
        u = t * length / 2
        sec = [(-w, top), (-0.9 * w, top - 0.55 * depth), (-0.55 * w, top - 0.9 * depth), (0.0, top - depth), (0.55 * w, top - 0.9 * depth), (0.9 * w, top - 0.55 * depth), (w, top)]
        rings.append([PL.p(x + c * u - s_ * v, y + s_ * u + c * v, z) for v, z in sec])
        wb = w + 0.03
        band.append([PL.p(x + c * u - s_ * v, y + s_ * u + c * v, z) for v, z in ((-wb, top - 0.1), (-wb * 0.98, top - 0.26), (wb * 0.98, top - 0.26), (wb, top - 0.1))])
    loft(name, body, rings, cap=True, smooth=False)
    loft(name + 'Band', band_mat, band, cap=True, smooth=False)


J0, J1 = (17.0, -13.0), (25.5, -18.5)                  # the jetty from the lake's north-west shore
ja = math.atan2(J1[1] - J0[1], J1[0] - J0[0])
jl = math.hypot(J1[0] - J0[0], J1[1] - J0[1])
DZ = LEVEL + 0.8
K.turned_box('wood', (J0[0] + J1[0]) / 2, (J0[1] + J1[1]) / 2, jl, 2.0, DZ - 0.2, DZ, ja)
for k in range(5):
    t = (k + 0.5) / 5
    px, py = J0[0] + (J1[0] - J0[0]) * t, J0[1] + (J1[1] - J0[1]) * t
    for sd in (-0.8, 0.8):
        qx, qy = px - math.sin(ja) * sd, py + math.cos(ja) * sd
        K.box('wood', qx - 0.13, qy - 0.13, qx + 0.13, qy + 0.13, LEVEL - 0.5, DZ - 0.15)
for k, (off, band) in enumerate(((-2.2, M['ddBlue']), (0.0, M['ddWhite']), (2.2, M['ddBlue']))):   # three boats moored side by side at its end
    bx = J1[0] + math.cos(ja) * 2.8 - math.sin(ja) * off
    by = J1[1] + math.sin(ja) * 2.8 + math.cos(ja) * off
    hull(bx, by, ja + math.pi / 2 + 0.06 * (k - 1), 6.5, 1.8, 0.7, f'ddBoat{k}', M['ddHull'], band)
hull(19.0, -25.0, 1.9, 6.0, 1.7, 0.7, 'ddBoat3', M['ddHull'], M['ddBlue'])            # one out on the lake

for k in range(16):                                   # the pelicans, a tight flock on the open water
    a = rng.uniform(0.0, 2 * math.pi)
    rr = 4.2 * math.sqrt(rng.random())
    px, py = 37.0 + rr * math.cos(a) * 1.3, -23.5 + rr * math.sin(a)
    h = rng.uniform(-0.4, 0.4) + 2.6
    K.blob('pelican', px, py, LEVEL + 0.32, 0.78, 0.6)                    # 1.3 times life, to read at map size
    hx, hy = px + 0.85 * math.cos(h), py + 0.85 * math.sin(h)
    K.blob('pelican', hx, hy, LEVEL + 0.98, 0.31)
    K.blob('beak', hx + 0.45 * math.cos(h), hy + 0.45 * math.sin(h), LEVEL + 0.88, 0.18, 0.7)

# ------------------------------------------------------------------ willow woods in groups, reed beds, meadow, people
def keep_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 1.5
    if any(p - m < xm < q + m and s - m < ym < t + m for p, s, q, t in BUILT):
        return True
    if STREET[0] - m < xm < STREET[1] + m and STREET[2] - 2.0 - m < ym < STREET[3] + 2.0 + m:
        return True
    return lake_e(xm, ym) < 1.3 + m / LB


WILLOW = ('#6f8f4f', '#829f5d', '#5f7d45')
for k, (gx, gy, gr, cap) in enumerate(((-30.0, 44.0, 14.0, 60), (2.0, 46.0, 12.0, 50), (34.0, 40.0, 13.0, 55), (48.0, 2.0, 8.0, 25),
                                       (-52.0, -6.0, 7.0, 20), (-28.0, -36.0, 8.0, 25), (-2.0, -44.0, 7.0, 22), (24.0, -42.0, 6.5, 18),
                                       (-44.0, -30.0, 6.0, 16))):
    wood(land, area=(*PL.xy(gx, gy), gr * S), kind='broadleaf', size=0.06, cap=cap, seed=40 + k, colours=WILLOW, avoid=keep_clear,
         gaps=0.08, density=1.8, edge=0.12)


def reed_band(x, y):
    """The reed beds round the lake's edge."""
    e = lake_e(*to_m(x, y))
    return 1.0 - abs(e - 1.02) / 0.2


def jetty_clear(x, y, r):
    xm, ym = to_m(x, y)
    return xm < 29.0 and ym > -21.0 and abs((ym - J0[1]) * math.cos(ja) - (xm - J0[0]) * math.sin(ja)) < 3.0 + r / S


grass_drifts(land, area=reed_band, size=0.055, density=1.8, cap=320, seed=51, colours=('#a6a45f', '#8f9a52', '#b8ad6c'), avoid=jetty_clear)


def meadow_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 0.6
    if any(p - m < xm < q + m and s - m < ym < t + m for p, s, q, t in BUILT):
        return True
    if STREET[0] - m < xm < STREET[1] + m and STREET[2] - m < ym < STREET[3] + m:
        return True
    return lake_e(xm, ym) < 1.2


grass_drifts(land, area=None, size=0.026, density=1.0, cap=300, seed=53, avoid=meadow_clear)
grass_drifts(land, area=lambda x, y: 1.0 if to_m(x, y)[1] < -27.0 else -1.0, size=0.05, density=1.6, cap=260, seed=57,
             colours=('#a6a45f', '#8f9a52', '#b8ad6c'), avoid=meadow_clear)      # reed beds over the front meadow, out to the rim
spots = [(x, y, gm(x, y)) for x, y in ((-40.0, -14.5), (-28.0, -13.5), (-12.0, -14.0), (-2.0, -15.0), (6.0, -32.0), (14.0, -11.0))]
spots += [(20.0, -15.0, DZ), (23.5, -17.0, DZ)]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1856)

K.build({'white': M['ddWhite'], 'blue': M['ddBlue'], 'thatch': M['ddThatch'], 'roof': M['ddRoof'], 'dark': M['ddDark'], 'wood': M['ddWood'],
         'gold': M['gold'], 'pelican': M['ddPelican'], 'beak': M['ddBeak']})

R = Matrix.Rotation(math.radians(8.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('danube-delta')
