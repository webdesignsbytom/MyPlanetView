# The Pico Island vineyards (Criação Velha, Azores), built to the HQ standard (hq.py, parts.py, scenery.py), seen
# from the corner over the Atlantic: the deep blue sea across the front breaking white on the black lava shore,
# its rocks and boulders, a small cove with a stone slipway and a fishing boat; behind it the lava field closed
# into the currais, the little plots of the black basalt dry-stone walls, long walls running down to the sea and
# short ones across them, staggered, with the canadas (walled lanes) between, the vines sprawling green inside,
# a plot gone to grass here and there; the red Moinho do Frade windmill with its cap and sails standing among
# them, the black stone adegas (wine houses) with white-framed doors, one whitewashed; at the back the road with
# its hedges of blue hydrangeas, a white manor house with black stone window frames, a small white chapel, green
# pastures behind their own black walls, and woods; a few people.
# Run: blender -b --factory-startup -P pico-island-vineyards.py -- out.png 1024 out.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts, scenery_rock
import scenery as sc
from mathutils import Vector, noise as mnoise

setup(base=False)
rng = random.Random(3201)
R = 70.0
PL = Plan(1.494 / R)
S = PL.S                                                              # tile units to the metre
K = Kit(PL)

AV = math.atan2(0.73, 0.68)
VX, VY = math.cos(AV), math.sin(AV)                                   # away from the camera, inland
UX, UY = VY, -VX                                                      # along the coast, to the right on screen
OX, OY = -VX, -VY                                                     # the fronts, towards the sea and the camera
ROTU = math.atan2(UY, UX)
ROTV = math.atan2(VY, VX)


def T(u, v):
    return (u * UX + v * VX, u * UY + v * VY)


def uv(x, y):
    return x * UX + y * UY, x * VX + y * VY


def m(p):
    return (p[0] / S, p[1] / S)


def nz(x, y, f, s):
    return mnoise.noise(Vector((x * f, y * f, s)))


def ccw(pts):
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if area > 0.0 else pts[::-1]


# ------------------------------------------------------------------ the land: the sea, the black lava shore, the lava field rising gently inland to the pastures
COVE_U = 0.36


def shore(u):
    """The coast's line (v) at u: ragged lava, with a small cove."""
    return -0.68 + 0.05 * math.sin(2.3 * u + 0.7) + 0.03 * math.sin(5.9 * u + 1.1) + 0.012 * math.sin(13.0 * u + 2.0) + 0.10 * math.exp(-((u - COVE_U) / 0.09) ** 2)


V_TOP, V_ROAD = 0.72, (0.80, 0.86)                                    # the vineyards' top; the road


def h_land(x, y):
    r = math.hypot(x, y)
    u, v = uv(x, y)
    d = v - shore(u)
    if d <= 0.0:
        return 0.0
    rough = (0.005 * (1.0 - sst(0.04, 0.2, d)) + 0.0012) * (0.6 + nz(x, y, 28.0, 0.3))
    z = 0.03 * sst(0.0, 0.022, d) + 0.09 * min(d, 1.4) + max(0.0, rough) + 0.09 * sst(0.75, 1.3, v)
    return z * (1.0 - sst(1.26, 1.46, r))


# ------------------------------------------------------------------ materials
M['pcSea'] = material('pcSea', '#2d6a90', 0.06, vary='#3a7aa0', vary_scale=4, coat=0.8, bump=0.08, bump_scale=30)
M['pcWall'] = cavity(rubble('pcWall', '#48443f', '#403c38', 0.7, 0.4, S, vary='#423e3a'), 0.02, 0.6)
M['pcAdega'] = cavity(rubble('pcAdega', '#5c5752', '#47433f', 0.8, 0.45, S, vary='#544f4a'), 0.02, 0.6)
M['pcBasalt'] = cavity(material('pcBasalt', '#4a4642', 0.85, vary='#433f3b', vary_scale=1.0 / (0.5 * S)), 0.02, 0.6)
M['pcWhite'] = cavity(material('pcWhite', '#f3f0e8', 0.85, vary='#ebe7dd', vary_scale=1.0 / (1.5 * S)), 0.02, 0.6)
M['pcRoof'] = cavity(banded(material('pcRoof', '#a2553a', 0.75, vary='#954d34', vary_scale=1.0 / (1.5 * S), bump=0.15, bump_scale=1.0 / (0.1 * S)), 'Z',
                            0.314 / (0.3 * S), strength=0.3), 0.02, 0.5)
M['pcMill'] = cavity(material('pcMill', '#b23a2c', 0.8, vary='#a63428', vary_scale=1.0 / (1.0 * S), bump=0.15, bump_scale=1.0 / (0.1 * S)), 0.02, 0.6)
M['pcCap'] = material('pcCap', '#5a5450', 0.8)
M['pcSail'] = material('pcSail', '#ece4d2', 0.85, sss=0.03)
M['pcSpar'] = material('pcSpar', '#6b5038', 0.8)
M['pcDoor'] = material('pcDoor', '#5a3b22', 0.7)
M['pcShutter'] = material('pcShutter', '#3f6a55', 0.7)
M['pcGlass'] = material('pcGlass', '#3e4c58', 0.3, vary='#4a5a68', vary_scale=4)
M['pcDark'] = material('pcDark', '#33302d', 0.9)
for k, c in enumerate(('#6a9a3a', '#78a744', '#5d8b35')):
    M[f'pcVine{k}'] = material(f'pcVine{k}', c, 0.85, vary=c, vary_scale=1.0 / (1.0 * S), bump=0.6, bump_scale=1.0 / (0.1 * S))
M['pcHydrangea'] = material('pcHydrangea', '#7d8fd6', 0.8, vary='#9a8fd8', vary_scale=1.0 / (0.6 * S), bump=0.5, bump_scale=1.0 / (0.08 * S))
M['pcLeaf'] = material('pcLeaf', '#4d7a35', 0.85, vary='#56833b', vary_scale=1.0 / (1.0 * S), bump=0.5, bump_scale=1.0 / (0.1 * S))
M['pcBoulder'] = scenery_rock('pcBoulder', '#4f4a46', dark='#47433f', scale=0.03, bump=0.7, ao=0.012)
M['pcHull'] = material('pcHull', '#f2f1ec', 0.45)
M['pcHullBand'] = material('pcHullBand', '#2f5d86', 0.5)

# ------------------------------------------------------------------ the walls' plan: long walls down to the sea, the canadas (walled lanes) between some, short walls across
LONG = []                                                             # (u at the top, wobble seed)
u = -1.36
while u < 1.36:
    LONG.append(u)
    u += rng.uniform(0.17, 0.23)
LANES = (3, 8)                                                        # the strips that are lanes (canadas)
LANE_W = 0.024


def long_u(j, v):
    """Where long wall j runs at v (it wobbles a little)."""
    return LONG[j] + 0.012 * math.sin(v * 6.5 + 1.7 * j) + 0.006 * math.sin(v * 17.0 + 0.9 * j)


def strip_of(u, v):
    for j in range(len(LONG) - 1):
        if long_u(j, v) <= u < long_u(j + 1, v):
            return j
    return -1


def in_lane(u, v):
    j = strip_of(u, v)
    return j in LANES and u < long_u(j, v) + LANE_W and shore(u) + 0.05 < v < V_ROAD[0]


# ------------------------------------------------------------------ the ground's colours: the sea (a shoreline test) and its surf, the black lava shore, the lanes, the road, the pastures
class Coast:
    order = 5

    def __init__(self):
        self.i_sea = land.mat(M['pcSea'])
        self.i_foam = land.mat(material('pcFoam', '#d8e7ec', 0.6, vary='#c6dbe2', vary_scale=60.0))
        self.i_rock = land.mat(scenery_rock('pcLava', '#4d4844', dark='#45403c', scale=0.03, bump=0.8, ao=0.015))
        self.i_lane = land.mat(material('pcLane', '#605b54', 0.95, vary='#56514b', vary_scale=60.0, bump=0.5, bump_scale=400.0))
        self.i_road = land.mat(material('pcRoad', '#5f5e60', 0.8, vary='#575658', vary_scale=40.0))
        self.i_grass = land.mat(material('pcPasture', '#6c8e43', 0.92, vary='#77994a', vary_scale=5.0, bump=0.15, bump_scale=320.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        u, v = uv(x, y)
        r = math.hypot(x, y)
        d = v - shore(u)
        if d <= 0.0:
            return self.i_foam if d > -0.009 + 0.004 * nz(x, y, 40.0, 1.1) and r < 1.36 else self.i_sea
        if d < 0.05 + 0.02 * nz(x, y, 18.0, 2.2) and r < 1.38 + 0.03 * nz(x, y, 9.0, 4.4):
            return self.i_rock
        n = 0.12 * nz(x, y, 25.0, 0.5)
        if V_ROAD[0] <= v < V_ROAD[1] and r < 1.16 + n:
            return self.i_road
        if in_lane(u, v) and r < 1.22 + n:
            return self.i_lane
        if v > V_ROAD[1] or (v > V_TOP + 0.02 + 0.02 * nz(x, y, 12.0, 3.3) and v < V_ROAD[0]):
            return self.i_grass
        return None

    def clear(self, x, y, r):
        u, v = uv(x, y)
        if v - shore(u) < 0.06 + r or V_ROAD[0] - r < v < V_ROAD[1] + r:
            return False
        return not in_lane(u, v)

    def dress(self):
        return None


land = Land(base=h_land, grass=('#6a6259', '#726a60'), earth='#635b53', cut='#5d564e')
land.add(Coast())
land.build(rings=420, segs=1260)
taken = []                                                            # (x, y, r) spots the walls and vines keep out of


def free(p, r=0.0):
    return all(math.hypot(p[0] - x, p[1] - y) > rr + r for x, y, rr in taken)


# ------------------------------------------------------------------ buildings: the red windmill, the adegas, the manor house, the chapel
def gable(roof, wall, cx, cy, nx, ny, L, Wd, h, slope, ol=0.35, ow=0.4, t=0.25):
    """A gabled roof over a box L long (along n) and Wd wide with its walls h high: two tiled slopes,
    overhanging, and the gables under them in the walls' colour."""
    hw = Wd / 2
    zr = h + hw * slope
    ze = h - ow * slope
    side = [(-hw - ow, ze), (0.0, zr), (0.0, zr + t), (-hw - ow, ze + t)]
    K.relief(roof, cx, cy, nx, ny, -L / 2 - ol, L / 2 + ol, ccw(side))
    K.relief(roof, cx, cy, nx, ny, -L / 2 - ol, L / 2 + ol, ccw([(-a, z) for a, z in side]))
    K.relief(wall, cx, cy, nx, ny, -L / 2 + 0.02, L / 2 - 0.02, ccw([(-hw + 0.02, h - 0.12), (hw - 0.02, h - 0.12), (0.0, zr - 0.08)]))


def building(p, W, D, H, wall, frame, front_gable=False, storeys=1, shutters=False, k_=1.0):
    """A small building at tile point p, W along the coast and D deep, H to its eaves: a door and windows
    to the sea in their frames, a red tile roof."""
    W, D, H = W * k_, D * k_, H * k_
    cx, cy = m(p)
    z0 = land.ground(p[0], p[1], 0.5 * max(W, D) * S) / S - 0.1
    K.turned_box(wall, cx, cy, W, D, z0 - 1.2, z0 + H, ROTU)
    if front_gable:
        gable('roof', wall, cx, cy, VX, VY, D, W, z0 + H, 0.75)
    else:
        gable('roof', wall, cx, cy, UX, UY, W, D, z0 + H, 0.7)
    fx, fy = cx + OX * D / 2, cy + OY * D / 2
    n = max(2, int(W / (2.6 * k_)))
    for f in range(storeys):
        for k in range(n):
            a = (k + 0.5) / n * W - W / 2
            px, py = fx + UX * a, fy + UY * a
            if f == 0 and k == n // 2:
                K.opening(frame, px, py, z0, 1.7 * k_, 2.65 * k_, OX, OY, 'rect', 0.2)
                K.opening('door', px, py, z0, 1.2 * k_, 2.3 * k_, OX, OY, 'rect', 0.26)
                continue
            K.window(px, py, z0 + (1.0 + f * 3.0) * k_, 0.9 * k_, 1.25 * k_, OX, OY, frame=frame, glass='glass', depth=0.2)
            if shutters:
                for s_ in (-1, 1):
                    K.opening('shutter', px + UX * s_ * 0.75, py + UY * s_ * 0.75, z0 + 0.95 + f * 3.0, 0.42, 1.35, OX, OY, 'rect', 0.22)
    taken.append((p[0], p[1], 0.55 * math.hypot(W, D) * S + 0.012))
    land.occupy(p[0], p[1], 0.55 * math.hypot(W, D) * S)
    return z0


# the Moinho do Frade: a red tower tapering up, a white band, a grey cap, four sails to the sea
MILL = T(-0.22, shore(-0.22) + 0.20)
mx, my = m(MILL)
mz = land.ground(MILL[0], MILL[1], 3.0 * S) / S - 0.2
MK = 1.3                                                              # the windmill's scale
R0, R1, MH = 2.4 * MK, 1.9 * MK, 8.6 * MK
lathe('millTower', M['pcMill'], [(R0 * S, 0.0), (R0 * S, 0.3 * S), (R1 * S, MH * S)], PL.p(mx, my, mz), segs=28)
lathe('millBand', M['pcWhite'], [(R1 * S + 0.0015, 0.0), (R1 * S + 0.0015, 0.45 * MK * S)], PL.p(mx, my, mz + MH - 0.55 * MK), segs=28)
lathe('millCap', M['pcCap'], [(R1 * S + 0.006, 0.0), (R1 * S + 0.006, 0.35 * MK * S), (0.0, 2.9 * MK * S)], PL.p(mx, my, mz + MH), segs=28)
K.window(mx + OX * R0 * 0.97, my + OY * R0 * 0.97, mz, 1.0 * MK, 2.1 * MK, OX, OY, shape='round', frame='white', glass='door', sill=False, bars=False, depth=0.5)
K.window(mx + OX * (R0 + R1) * 0.5, my + OY * (R0 + R1) * 0.5, mz + 4.6 * MK, 0.6 * MK, 0.85 * MK, OX, OY, shape='rect', frame='white', glass='dark', sill=False, bars=False, depth=0.4)
HUB = Vector((mx + OX * (R1 + 1.0 * MK), my + OY * (R1 + 1.0 * MK), mz + MH + 0.7 * MK))


def blade(name, mat, theta, a0, a1, w, t, off):
    """A thin flat piece in the sails' plane (along the coast and up), from a0 to a1 out along theta."""
    c, s_ = math.cos(theta), math.sin(theta)
    dirv = Vector((UX * c, UY * c, s_))
    side = Vector((-UX * s_, -UY * s_, c))
    outv = Vector((OX, OY, 0.0))
    quad = [dirv * a0 + side * (off - w / 2), dirv * a1 + side * (off - w / 2), dirv * a1 + side * (off + w / 2), dirv * a0 + side * (off + w / 2)]
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(PL.p(*(HUB + q + outv * t))) for q in quad], [bm.verts.new(PL.p(*(HUB + q - outv * t))) for q in quad])
    finish(name, bm, mat, smooth_sides=False)


for k in range(4):
    th = math.radians(40.0 + 90.0 * k)
    blade(f'millSpar{k}', M['pcSpar'], th, 0.0, 6.2 * MK, 0.22 * MK, 0.12 * MK, 0.0)
    blade(f'millSail{k}', M['pcSail'], th, 1.0 * MK, 6.0 * MK, 1.5 * MK, 0.05 * MK, 0.85 * MK)
cylinder('millHub', M['pcSpar'], 0.35 * MK * S, 0.5 * MK * S, PL.p(HUB.x, HUB.y, HUB.z - 0.25 * MK), segs=10)
taken.append((MILL[0], MILL[1], (R0 + 1.4 * MK) * S))
land.occupy(MILL[0], MILL[1], (R0 + 1.0 * MK) * S)

# the adegas among the plots and by the cove, one whitewashed; the manor house and the chapel at the back
for u, dv, W, D, H, wall, fg in ((COVE_U - 0.02, 0.16, 6.5, 5.0, 3.6, 'adega', True), (0.62, 0.30, 7.0, 5.5, 3.8, 'adega', False),
                                  (-0.70, 0.26, 6.0, 5.0, 3.4, 'white', True), (0.08, 0.50, 6.5, 5.0, 3.6, 'adega', False), (-0.42, 0.62, 5.5, 4.5, 3.2, 'adega', True)):
    building(T(u, shore(u) + dv), W, D, H, wall, 'white', fg, k_=1.3)
building(T(0.55, V_ROAD[1] + 0.13), 13.0, 8.0, 6.6, 'white', 'basalt', False, storeys=2, shutters=True)
CH = T(-0.50, V_ROAD[1] + 0.12)
cz = building(CH, 6.0, 9.0, 4.6, 'white', 'basalt', True)
chx, chy = m(CH)
bx, by = chx + OX * 4.5, chy + OY * 4.5                               # the bell gable over the chapel's front
K.relief('white', bx, by, OX, OY, -0.35, 0.05, [(-1.0, cz + 4.6 + 3.0 * 0.75), (1.0, cz + 4.6 + 3.0 * 0.75), (1.0, cz + 4.6 + 3.9), (0.0, cz + 4.6 + 4.6),
                                                (-1.0, cz + 4.6 + 3.9)])
K.window(bx, by, cz + 4.6 + 2.35, 0.7, 1.1, OX, OY, shape='round', frame='basalt', glass='dark', sill=False, bars=False, depth=0.45)
for a in (-3.0, 3.0):                                                 # black stone corners on its front
    K.turned_box('basalt', bx + UX * a, by + UY * a, 0.5, 0.5, cz - 0.5, cz + 4.6, ROTU)


# ------------------------------------------------------------------ the dry-stone walls: black basalt, stacked, their tops uneven
def wall_line(pts, base_h, seed, lanes_open=False):
    """A wall along tile points pts (in order), base_h metres high give or take, ending inside the rim
    (and, lanes_open, leaving the lanes open)."""
    wr = random.Random(seed)
    hh = base_h
    for (ax, ay), (bx_, by_) in zip(pts, pts[1:]):
        mxp, myp = (ax + bx_) / 2, (ay + by_) / 2
        lim = 1.37 + 0.035 * math.sin(3.0 * math.atan2(myp, mxp) * 7.0 + seed)
        if math.hypot(mxp, myp) > lim or math.hypot(ax, ay) > lim + 0.01 or math.hypot(bx_, by_) > lim + 0.01 or not free((mxp, myp), 0.004):
            continue
        if lanes_open and in_lane(*uv(mxp, myp)):
            continue
        dx, dy = bx_ - ax, by_ - ay
        ln = math.hypot(dx, dy)
        px, py = -dy / ln * 0.34 * S, dx / ln * 0.34 * S
        hh = 0.7 * hh + 0.3 * (base_h + wr.uniform(-0.3, 0.3))
        z = min(land.z(ax, ay), land.z(bx_, by_)) / S
        K.solid('wall', [m((ax - px, ay - py)), m((bx_ - px, by_ - py)), m((bx_ + px, by_ + py)), m((ax + px, ay + py))], z - 0.3, z + hh)


STEP = 0.02
for j in range(len(LONG)):
    v0 = shore(LONG[j]) + 0.055
    pts = []
    v = v0
    while v < (V_ROAD[0] - 0.012 if j in LANES or j - 1 in LANES else V_TOP + 0.004):
        pts.append(T(long_u(j, v), v))
        v += STEP
    wall_line(pts, 1.5, 3210 + j)
    if j in LANES:                                                    # the lane's other wall
        wall_line([T(long_u(j, vv) + LANE_W, vv) for vv in [v0 + 0.01 + STEP * i for i in range(int((V_ROAD[0] - v0 - 0.02) / STEP))]], 1.5, 3240 + j)
CELLS = []                                                            # each plot: (strip, v0, v1)
for j in range(len(LONG) - 1):
    if j in LANES:
        continue
    us = (LONG[j] + LONG[j + 1]) / 2
    v = shore(us) + 0.055 + rng.uniform(0.0, 0.05)
    edges = [shore(us) + 0.055]
    while v < V_TOP:
        edges.append(v)
        v += rng.uniform(0.06, 0.15)
    edges.append(V_TOP)
    for k, ve in enumerate(edges[1:-1]):
        n = 6
        tilt = rng.uniform(-0.024, 0.024)
        pts = [T(long_u(j, ve) + (long_u(j + 1, ve) - long_u(j, ve)) * i / n + 0.006 * math.sin(i + j), ve + 0.006 * math.sin(2.1 * i + k) + tilt * (i / n - 0.5))
               for i in range(n + 1)]
        wall_line(pts, 1.35, 3300 + 37 * j + k)
    for a, b in zip(edges, edges[1:]):
        CELLS.append((j, a, b))
wall_line([T(uu, V_TOP + 0.004 * math.sin(uu * 9.0)) for uu in [-1.36 + 0.02 * i for i in range(137)]], 1.6, 3400, lanes_open=True)   # the vineyards' top wall
FIELD = [-0.95, -0.35, 0.20, 0.85]                                    # the pastures' walls, up from the road
for k, uf in enumerate(FIELD):
    wall_line([T(uf + 0.02 * math.sin(vv * 5.0 + k), vv) for vv in [V_ROAD[1] + 0.03 + 0.02 * i for i in range(30)]], 1.4, 3500 + k)

# ------------------------------------------------------------------ the vines sprawling in the plots; a plot gone to grass here and there
GRASSED = []
for j, a, b in CELLS:
    if rng.random() < 0.14:
        GRASSED.append((j, a, b))
        continue
    role = f'vine{rng.randrange(3)}'
    if b - a < 0.05:
        continue
    for _ in range(rng.randint(6, 10)):
        v = rng.uniform(a + 0.026, b - 0.026)
        u0, u1 = long_u(j, v) + 0.022, long_u(j + 1, v) - 0.022
        if u1 <= u0:
            continue
        p = T(rng.uniform(u0, u1), v)
        rr = rng.uniform(1.0, 1.8)
        if math.hypot(*p) > 1.34 or not free(p, rr * S):
            continue
        x, y = m(p)
        K.blob(role, x, y, land.z(*p) / S + 0.15, rr, 0.42)


def grassed(x, y):
    u, v = uv(x, y)
    j = strip_of(u, v)
    for jj, a, b in GRASSED:
        if jj == j and a + 0.02 < v < b - 0.02 and long_u(j, v) + 0.02 < u < long_u(j + 1, v) - 0.02:
            return 0.3
    return -1.0


grass_drifts(land, grassed, size=0.022, density=1.6, cap=500, seed=3601, colours=('#7d8f4a', '#8c9a52', '#6f8243'))
def side_band(x, y):
    u, v = uv(x, y)
    if math.hypot(x, y) > 1.28 and shore(u) + 0.07 < v < V_ROAD[0] - 0.01 and nz(x, y, 10.0, 5.5) > -0.2:
        return 0.3
    return -1.0


grass_drifts(land, side_band, size=0.02, density=1.4, cap=400, seed=3603, colours=('#7d8f4a', '#8c9a52', '#6f8243'))
grass_drifts(land, lambda x, y: 0.3 if uv(x, y)[1] > V_ROAD[1] + 0.02 else -1.0, size=0.02, density=0.8, cap=500, seed=3602,
             colours=('#5f8a3c', '#6c9644', '#557d36'))

# ------------------------------------------------------------------ the road's hydrangea hedges, the woods at the back
for side_v, seed in ((V_ROAD[0] - 0.012, 3701), (V_ROAD[1] + 0.012, 3702)):
    hr = random.Random(seed)
    uu = -1.3
    while uu < 1.3:
        p = T(uu, side_v + hr.uniform(-0.004, 0.004))
        if math.hypot(*p) < 1.18 and free(p, 0.01):
            x, y = m(p)
            z = land.z(*p) / S
            K.blob('leaf', x, y, z + 0.5, 0.9, 0.8)
            for _ in range(2):
                K.blob('hydrangea', x + hr.uniform(-0.6, 0.6), y + hr.uniform(-0.6, 0.6), z + 1.0 + hr.uniform(0.0, 0.3), 0.42, 0.85)
        uu += 0.75 * S * 1.6
for k, (u, v, r_) in enumerate(((-0.85, 1.10, 0.14), (-0.20, 1.18, 0.13), (0.30, 1.12, 0.12), (0.95, 0.95, 0.12), (-1.15, 0.92, 0.10))):
    wood(land, (*T(u, v), r_), kind='broadleaf', size=0.03, density=1.2, cap=30, seed=3720 + k, colours=('#4a7a36', '#56853c', '#426d31'), edge=0.35,
         gaps=0.15, trunks=True)

# ------------------------------------------------------------------ the shore: boulders on the lava and in the surf; the cove's slipway and its boat
V_, F_ = [], []
br = random.Random(3801)
for _ in range(260):
    u = br.uniform(-1.35, 1.35)
    d = br.uniform(-0.03, 0.06)
    p = T(u, shore(u) + d)
    r = br.uniform(0.006, 0.022) * (1.6 if br.random() < 0.1 else 1.0)
    if math.hypot(*p) + r > sc.REACH - 0.10 or abs(u - COVE_U) < 0.05:
        continue
    sc._block(V_, F_, p[0], p[1], land.z(*p) - 0.35 * r, r, br)
for j in LANES:                                                       # loose stones along the lanes' edges
    v = shore(LONG[j]) + 0.07
    while v < V_ROAD[0] - 0.02:
        for e in (0.005, LANE_W - 0.005):
            p = T(long_u(j, v) + e + br.uniform(-0.002, 0.002), v + br.uniform(-0.004, 0.004))
            if math.hypot(*p) < 1.20 and br.random() < 0.7:
                sc._block(V_, F_, p[0], p[1], land.z(*p) - 0.002, br.uniform(0.0025, 0.005), br)
        v += 0.011
for _ in range(220):                                                  # and on the lava ground at the sides, out to the edge
    a, rr = br.uniform(0.0, 2.0 * math.pi), br.uniform(1.28, sc.REACH - 0.07)
    p = (rr * math.cos(a), rr * math.sin(a))
    u, v = uv(*p)
    if not shore(u) + 0.07 < v < V_ROAD[0] - 0.01 or not free(p, 0.01):
        continue
    r = br.uniform(0.004, 0.011)
    sc._block(V_, F_, p[0], p[1], land.z(*p) - 0.35 * r, r, br)
sc._mesh('pcBoulders', V_, F_, [M['pcBoulder']], smooth=False)
for i in range(4):                                                    # the slipway down into the cove
    v = shore(COVE_U) + 0.05 - i * 0.022
    q = [T(COVE_U - 0.028, v), T(COVE_U + 0.028, v), T(COVE_U + 0.028, v + 0.024), T(COVE_U - 0.028, v + 0.024)]
    z1 = max(0.004, land.z(*T(COVE_U, v + 0.012))) / S
    K.solid('basalt', [m(p_) for p_ in q], -0.5, z1 + 0.15)
bxp, byp = m(T(COVE_U + 0.09, shore(COVE_U) - 0.07))
K.turned_box('hull', bxp, byp, 5.8, 2.0, -0.3, 0.7, ROTV + 0.4)
K.turned_box('hullBand', bxp, byp, 5.9, 2.05, 0.45, 0.62, ROTV + 0.4)
K.turned_box('hull', bxp - math.cos(ROTV + 0.4) * 0.8, byp - math.sin(ROTV + 0.4) * 0.8, 1.6, 1.3, 0.7, 1.9, ROTV + 0.4)

# ------------------------------------------------------------------ people: by the windmill, among the vines, on the lanes and the road, at the cove
SPOTS = []
for u, dv in ((-0.16, 0.16), (0.30, 0.24), (-0.55, 0.36), (0.15, 0.40), (COVE_U + 0.06, 0.08)):
    p = T(u, shore(u) + dv)
    SPOTS.append((*m(p), land.z(*p) / S))
for j in LANES:
    p = T(long_u(j, 0.2) + LANE_W / 2, 0.2)
    SPOTS.append((*m(p), land.z(*p) / S))
for u in (-0.2, 0.75):
    p = T(u, (V_ROAD[0] + V_ROAD[1]) / 2)
    SPOTS.append((*m(p), land.z(*p) / S))
K.people(SPOTS, PL.people_scale(1.5), seed=3901)

roles = {'wall': M['pcWall'], 'adega': M['pcAdega'], 'basalt': M['pcBasalt'], 'white': M['pcWhite'], 'roof': M['pcRoof'], 'door': M['pcDoor'],
         'shutter': M['pcShutter'], 'glass': M['pcGlass'], 'dark': M['pcDark'], 'vine0': M['pcVine0'], 'vine1': M['pcVine1'], 'vine2': M['pcVine2'],
         'hydrangea': M['pcHydrangea'], 'leaf': M['pcLeaf'], 'hull': M['pcHull'], 'hullBand': M['pcHullBand']}
K.build(roles)
render('pico-island-vineyards')
