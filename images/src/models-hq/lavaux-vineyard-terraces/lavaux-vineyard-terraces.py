# The Lavaux vineyard terraces (Vaud, Switzerland), built to the HQ standard (hq.py, parts.py, scenery.py), seen
# from the corner over Lake Geneva: the lake across the front with sailing boats; its quay wall and the railway
# along the shore; the old wine village of Saint-Saphorin at the water, its houses of cream, ochre and grey stucco
# and stone under brown tile roofs, their fronts to the lake, and its church with its square stone tower and tall
# pyramid roof; the road along the slope above it on its retaining wall; and over the whole hillside the terraces
# climbing to the top, their stone walls with pale copings following the slope's curves, the vines in rows across
# each terrace in parcels of greens, a few vintners' houses among them; woods along the top and the flanks,
# grassy verges and drifts; a few people. The terraces fade out before the rim.
# Run: blender -b --factory-startup -P lavaux-vineyard-terraces.py -- out.png 1024 out.blend [samples]
import os, sys, random, bisect
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts
from mathutils import Vector, noise as mnoise

setup(base=False)
rng = random.Random(3101)
R = 100.0
PL = Plan(1.494 / R)
S = PL.S                                                              # tile units to the metre
K = Kit(PL)

AV = math.atan2(0.73, 0.68)
VX, VY = math.cos(AV), math.sin(AV)                                   # away from the camera, up the slope
UX, UY = VY, -VX                                                      # along the slope, to the right on screen
OX, OY = -VX, -VY                                                     # the fronts, towards the lake and the camera
ROTU = math.atan2(UY, UX)


def wig(u):
    """The slope's curves: how far up its contours swing at u."""
    return 0.05 * math.sin(1.7 * u + 0.4) + 0.025 * math.sin(4.1 * u + 1.3)


def dwig(u):
    return 0.085 * math.cos(1.7 * u + 0.4) + 0.1025 * math.cos(4.1 * u + 1.3)


def uw(x, y):
    """A tile point's place along the slope (u) and up it from its contour (w)."""
    u = x * UX + y * UY
    return u, x * VX + y * VY - wig(u)


def at(u, w):
    v = w + wig(u)
    return (u * UX + v * VX, u * UY + v * VY)


def m(p):
    return (p[0] / S, p[1] / S)


# ------------------------------------------------------------------ the slope: the lake, the shore, the terraces stepping up to the top
W_SHORE, W0, P, RISE, ZS = -0.72, -0.62, 0.07, 0.03, 0.022          # the quay's face, the first wall, a terrace's depth and rise, the shore's height
RA, RB = 0.006, 0.010                                                 # each wall's step in the ground, hidden in the wall
KR = 4                                                                # the road's terrace (twice as deep)
WALLS = [W0 + i * P + (P if i > KR else 0.0) for i in range(21)]
LV = [ZS + (i + 1) * RISE for i in range(21)]
W_TOP = WALLS[-1] + P
KNOTS = [(W0, ZS)] + [(WALLS[i], LV[i - 1]) for i in range(1, 21)] + [(W_TOP, LV[-1])]
KW = [k[0] for k in KNOTS]
W_ROAD = (WALLS[KR] + 0.016, WALLS[KR] + 0.106)
W_RAIL = (W_SHORE + 0.028, W_SHORE + 0.072)


def smooth_h(w):
    if w <= W0:
        return ZS
    if w >= W_TOP:
        return LV[-1] + (w - W_TOP) * RISE / P
    j = bisect.bisect_right(KW, w) - 1
    (w0, z0), (w1, z1) = KNOTS[j], KNOTS[j + 1]
    return z0 + (z1 - z0) * (w - w0) / (w1 - w0)


def stepped_h(w):
    if w < WALLS[0]:
        return ZS
    if w >= W_TOP:
        return smooth_h(w)
    i = bisect.bisect_right(WALLS, w) - 1
    f = w - WALLS[i]
    lo = LV[i - 1] if i > 0 else ZS
    if f < RA:
        return lo
    if f < RB:
        return lo + (LV[i] - lo) * sst(RA, RB, f)
    return LV[i]


def village(u, w):
    return sst(-0.60, -0.55, u) * sst(0.18, 0.13, u) * sst(WALLS[KR] - 0.03, WALLS[KR] - 0.07, w)


def amp(u, w, r):
    """How fully the terraces are stepped: not in the village, dying away before the rim and at the top."""
    return (1.0 - sst(1.02, 1.13, r)) * (1.0 - village(u, w)) * (1.0 - sst(W_TOP - 0.05, W_TOP, w))


def beach(r):
    return sst(1.12, 1.25, r)


def h_land(x, y):
    r = math.hypot(x, y)
    u, w = uw(x, y)
    rb = RB + 0.06 * beach(r)                                         # past the quay's end the shore lies back into a shingle beach
    if w < W_SHORE + RA:
        return 0.0
    if w < W_SHORE + rb:
        z = ZS * sst(W_SHORE + RA, W_SHORE + rb, w)
    else:
        hs = smooth_h(w)
        z = hs + amp(u, w, r) * (stepped_h(w) - hs)
    return z * (1.0 - sst(1.20, 1.46, r))


# ------------------------------------------------------------------ materials
M['lvLake'] = material('lvLake', '#3d7fa6', 0.06, vary='#4a8db4', vary_scale=4, coat=0.8, bump=0.05, bump_scale=40)
M['lvWall'] = cavity(masonry('lvWall', '#a8a49a', '#8a867d', scale=1.0 / (0.45 * S), vary='#9f9b91'), 0.02, 0.55)
M['lvCope'] = material('lvCope', '#bbb6aa', 0.85, vary='#b2ada1', vary_scale=1.0 / (1.0 * S))
M['lvVineA'] = material('lvVineA', '#4b6a2b', 0.85, vary='#587733', vary_scale=1.0 / (1.5 * S), bump=0.5, bump_scale=1.0 / (0.12 * S))
M['lvVineB'] = material('lvVineB', '#5d7a2f', 0.85, vary='#6a8737', vary_scale=1.0 / (1.5 * S), bump=0.5, bump_scale=1.0 / (0.12 * S))
M['lvVineC'] = material('lvVineC', '#3f5d2a', 0.85, vary='#4b6a31', vary_scale=1.0 / (1.5 * S), bump=0.5, bump_scale=1.0 / (0.12 * S))
M['lvVineY'] = material('lvVineY', '#7d8c3a', 0.85, vary='#8a9842', vary_scale=1.0 / (1.5 * S), bump=0.5, bump_scale=1.0 / (0.12 * S))
HOUSE_WALLS = ('#ebe1cb', '#dcc69c', '#d2c9b9', '#f1ece1')
ROOFS = ('#8b5a3a', '#7b4c32', '#96654a')
for k, c in enumerate(HOUSE_WALLS):
    M[f'lvHouse{k}'] = cavity(material(f'lvHouse{k}', c, 0.85, vary=c, vary_scale=1.0 / (2.0 * S), bump=0.15, bump_scale=1.0 / (0.1 * S)), 0.02, 0.6)
for k, c in enumerate(ROOFS):
    M[f'lvRoof{k}'] = cavity(banded(material(f'lvRoof{k}', c, 0.75, vary=c, vary_scale=1.0 / (1.5 * S), bump=0.15, bump_scale=1.0 / (0.1 * S)), 'Z',
                                    0.314 / (0.3 * S), strength=0.3), 0.02, 0.5)
M['lvChurch'] = cavity(rubble('lvChurch', '#d6ccb7', '#b8ad98', 0.8, 0.45, S, vary='#cdc2ac'), 0.03, 0.5)
M['lvTrim'] = material('lvTrim', '#efe9dc', 0.8)
M['lvGlass'] = material('lvGlass', '#3e4c58', 0.3, vary='#4a5a68', vary_scale=4)
M['lvDoor'] = material('lvDoor', '#5a3b22', 0.7)
M['lvShutter'] = material('lvShutter', '#5d7253', 0.7)
M['lvDark'] = material('lvDark', '#2f2c29', 0.9)
M['lvRail'] = material('lvRail', '#5c5a58', 0.4, metallic=0.6)
M['lvSleeper'] = material('lvSleeper', '#6b5a48', 0.9)
M['lvHull'] = material('lvHull', '#f4f4f0', 0.4)
M['lvSail'] = material('lvSail', '#f5f2ea', 0.7, sss=0.05)
M['lvIron'] = material('lvIron', '#2e3134', 0.5, metallic=0.6)


# ------------------------------------------------------------------ the ground's colours by place: the lake (a shoreline test), the shingle, the quay's path, the railway, the road, the village lanes
LANES = [[(-0.58, -0.490), (0.14, -0.490)], [(-0.365, W0 - 0.01), (-0.365, -0.490)], [(0.075, -0.490), (0.075, WALLS[KR] - 0.004)]]


class Shore:
    order = 5

    def __init__(self):
        self.i_lake = land.mat(M['lvLake'])
        self.i_shingle = land.mat(material('lvShingle', '#b3a47f', 0.95, vary='#a89974', vary_scale=60.0, bump=0.4, bump_scale=400.0))
        self.i_path = land.mat(material('lvPath', '#c9bfac', 0.95, vary='#bfb5a2', vary_scale=60.0, bump=0.3, bump_scale=300.0))
        self.i_ballast = land.mat(material('lvBallast', '#8e8780', 0.95, vary='#827b74', vary_scale=80.0, bump=0.4, bump_scale=500.0))
        self.i_road = land.mat(material('lvRoad', '#6f6e70', 0.8, vary='#666567', vary_scale=40.0))
        self.i_lane = land.mat(masonry('lvLane', '#a89e8d', '#8c8373', scale=1.0 / (0.35 * S), vary='#9f9584'))

    @staticmethod
    def lane(u, w):
        for (u0, w0), (u1, w1) in LANES:
            lu, lw = u1 - u0, w1 - w0
            t = max(0.0, min(1.0, ((u - u0) * lu + (w - w0) * lw) / (lu * lu + lw * lw)))
            if math.hypot(u - u0 - lu * t, w - w0 - lw * t) < 0.013:
                return True
        return False

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        u, w = uw(x, y)
        r = math.hypot(x, y)
        if w < W_SHORE + RA:
            return self.i_lake
        if w < W_SHORE + RB + 0.06 * beach(r) and beach(r) > 0.05:
            return self.i_shingle
        n = 0.15 * mnoise.noise(Vector((x * 30.0, y * 30.0, 0.7)))
        if w < W_RAIL[0] and r < 1.14 + n:
            return self.i_path
        if W_RAIL[0] <= w < W_RAIL[1] and r < 1.12 + n:
            return self.i_ballast
        if W_ROAD[0] <= w < W_ROAD[1] and r < 1.16 + n:
            return self.i_road
        if village(u, w) > 0.5 and self.lane(u, w):
            return self.i_lane
        return None

    def clear(self, x, y, r):
        u, w = uw(x, y)
        rr = math.hypot(x, y)
        if w < W0 + r or W_ROAD[0] - r < w < W_ROAD[1] + r:
            return False
        if WALLS[0] - r < w < W_TOP + r and amp(u, w, rr) > 0.25:
            return False                                              # the vineyards: vines only
        return not (village(u, w) > 0.5 and self.lane(u, w))

    def dress(self):
        return None


land = Land(base=h_land, grass=('#7f8b4b', '#87924f'), earth='#7a8549', cut='#737e45')
land.add(Shore())
land.build(rings=520, segs=1560)

taken = []                                                            # footprints the walls and vines keep out of: (u0, u1, w0, w1)


def free(u, w0, w1):
    return not any(a0 < u < a1 and w0 < b1 and w1 > b0 for a0, a1, b0, b1 in taken)


def ccw(pts):
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if area > 0.0 else pts[::-1]


def gable(roof, wall, cx, cy, nx, ny, L, Wd, h, slope, ol=0.45, ow=0.5, t=0.28):
    """A gabled roof over a box L long (along n) and Wd wide with its walls h high: two tiled slopes from
    the eaves to the ridge, overhanging, and the gables under them in the walls' colour."""
    hw = Wd / 2
    zr = h + hw * slope
    ze = h - ow * slope
    side = [(-hw - ow, ze), (0.0, zr), (0.0, zr + t), (-hw - ow, ze + t)]
    K.relief(roof, cx, cy, nx, ny, -L / 2 - ol, L / 2 + ol, ccw(side))
    K.relief(roof, cx, cy, nx, ny, -L / 2 - ol, L / 2 + ol, ccw([(-u, z) for u, z in side]))
    K.relief(wall, cx, cy, nx, ny, -L / 2 + 0.02, L / 2 - 0.02, ccw([(-hw + 0.02, h - 0.12), (hw - 0.02, h - 0.12), (0.0, zr - 0.08)]))


# ------------------------------------------------------------------ houses: a stuccoed or stone body, windows with shutters, a door, a brown tile roof
def house(u0, u1, wf, depth, h, wall, roof, front_gable=False, shutters=True):
    uc, wc = (u0 + u1) / 2, wf + depth / 2
    W, D = (u1 - u0) / S, depth / S
    cx, cy = m(at(uc, wc))
    z0 = land.ground(*at(uc, wf + 0.006), 0.01) / S - 0.15
    K.turned_box(wall, cx, cy, W, D, z0 - 1.5, z0 + h, ROTU)
    K.turned_box('trim', cx, cy, W + 0.3, D + 0.3, z0 + h - 0.45, z0 + h - 0.05, ROTU)
    if front_gable:                                                   # the ridge running up the slope, its gable to the lake
        gable(roof, wall, cx, cy, VX, VY, D, W, z0 + h, 0.9)
    else:
        gable(roof, wall, cx, cy, UX, UY, W, D, z0 + h, 0.84)
    fx, fy = cx + OX * D / 2, cy + OY * D / 2
    n = max(1, int(W / 2.9))
    floors = max(1, int((h - 1.0) / 3.0))
    for f in range(floors):
        for k in range(n):
            a = (k + 0.5) / n * W - W / 2
            px, py = fx + UX * a, fy + UY * a
            if f == 0 and k == n // 2:
                K.opening('door', px, py, z0, 1.1, 2.3, OX, OY, 'rect', 0.25)
                continue
            K.window(px, py, z0 + 1.0 + f * 3.0, 0.95, 1.45, OX, OY, frame='trim', glass='glass', depth=0.2)
            if shutters:
                for s_ in (-1, 1):
                    K.opening('shutter', px + UX * s_ * 0.8, py + UY * s_ * 0.8, z0 + 0.95 + f * 3.0, 0.45, 1.55, OX, OY, 'rect', 0.22)
    taken.append((u0 - 0.01, u1 + 0.01, wf - 0.01, wf + depth + 0.01))
    for t in (-0.3, 0.0, 0.3):
        land.occupy(*at(uc + t * (u1 - u0), wc), 0.6 * depth)
    return z0


# ------------------------------------------------------------------ the village of Saint-Saphorin at the water
ROW_A, ROW_B = (W0 + 0.012, 0.100), (-0.475, 0.092)
for u0, u1, h, wl, rf, fg in ((-0.55, -0.40, 9.0, 0, 0, False), (-0.335, -0.22, 8.0, 1, 1, True), (-0.21, -0.075, 10.0, 2, 2, False),
                              (-0.065, 0.035, 7.5, 3, 0, True), (0.045, 0.13, 7.0, 0, 1, False)):
    house(u0, u1, ROW_A[0], ROW_A[1], h, f'house{wl}', f'roof{rf}', fg)
for u0, u1, h, wl, rf, fg in ((-0.56, -0.45, 8.5, 2, 1, False), (-0.44, -0.325, 9.0, 1, 0, True)):
    house(u0, u1, ROW_B[0], ROW_B[1], h, f'house{wl}', f'roof{rf}', fg)

# the church: its nave with a steep roof and pointed windows, its square stone tower and tall pyramid roof
NU0, NU1 = -0.31, -0.06
NW, ND, NH = (NU1 - NU0) / S, 9.0, 8.5
ncx, ncy = m(at((NU0 + NU1) / 2, ROW_B[0] + ND * S / 2))
nz = land.ground(*at((NU0 + NU1) / 2, ROW_B[0] + 0.006), 0.01) / S - 0.15
K.turned_box('church', ncx, ncy, NW, ND, nz - 1.5, nz + NH, ROTU)
K.turned_box('trim', ncx, ncy, NW + 0.3, ND + 0.3, nz + NH - 0.45, nz + NH - 0.05, ROTU)
gable('roof1', 'church', ncx, ncy, UX, UY, NW, ND, nz + NH, 1.2, ol=0.5, ow=0.6)
nfx, nfy = ncx + OX * ND / 2, ncy + OY * ND / 2
for a in (-5.5, 0.0, 5.5):
    K.gothic_window(nfx + UX * a, nfy + UY * a, nz + 2.4, 1.3, 4.0, OX, OY, lights=2, frame='trim', glass='glass')
for a in (-8.2, 8.2):                                                 # buttresses at its corners
    K.turned_box('church', nfx + UX * a - OX * 0.4, nfy + UY * a - OY * 0.4, 1.0, 1.6, nz - 1.0, nz + NH - 1.5, ROTU)
TU0, TU1 = NU1 + 0.004, NU1 + 0.004 + 5.6 * S
TW, TH = 5.6, 20.0
tcx, tcy = m(at((TU0 + TU1) / 2, ROW_B[0] + 0.012 + TW * S / 2))
tz = land.ground(*at((TU0 + TU1) / 2, ROW_B[0] + 0.018), 0.01) / S - 0.15
K.turned_box('church', tcx, tcy, TW, TW, tz - 1.5, tz + TH, ROTU)
K.turned_box('trim', tcx, tcy, TW + 0.4, TW + 0.4, tz + TH - 0.5, tz + TH - 0.1, ROTU)
tfx, tfy = tcx + OX * TW / 2, tcy + OY * TW / 2
K.window(tfx, tfy, tz + TH - 4.6, 1.2, 2.6, OX, OY, shape='round', frame='trim', glass='dark', sill=False, bars=False, depth=0.3)   # the belfry
K.window(tfx, tfy, tz + TH - 9.0, 0.5, 1.2, OX, OY, shape='round', frame='trim', glass='glass', sill=False, bars=False, depth=0.25)
K.window(tcx - UX * TW / 2, tcy - UY * TW / 2, tz + TH - 4.6, 1.2, 2.6, -UX, -UY, shape='round', frame='trim', glass='dark', sill=False, bars=False, depth=0.3)
corners = [(tcx + UX * a * 3.2 + VX * b * 3.2, tcy + UY * a * 3.2 + VY * b * 3.2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
K.polygon_roof('roof2', corners, (tcx, tcy, tz + TH + 9.5), tz + TH - 0.15)
K.blob('trim', tcx, tcy, tz + TH + 9.7, 0.25, 1.2)
taken.append((NU0 - 0.01, TU1 + 0.01, ROW_B[0] - 0.01, ROW_B[0] + ND * S + 0.02))
for uc in (-0.27, -0.185, -0.10, -0.014):
    land.occupy(*at(uc, ROW_B[0] + ND * S / 2), 0.08)

# vintners' houses among the terraces
for uc, i, wid, h, wl, rf in ((0.48, 9, 9.0, 7.0, 3, 2), (-0.72, 12, 8.0, 6.5, 0, 1), (0.12, 15, 9.5, 7.5, 1, 0), (0.80, 6, 8.0, 6.5, 2, 1)):
    hw = wid * S / 2
    house(uc - hw, uc + hw, WALLS[i] - 0.002, 7.5 * S, h, f'house{wl}', f'roof{rf}', False, shutters=(i % 2 == 0))

# ------------------------------------------------------------------ the terrace walls, their copings, and the quay's wall
SEG = 0.025


def wall_run(wf, wb, lo_w, hi_w, rmax, role='wall', cope=True, lo_z=None):
    u = -1.5
    while u < 1.5:
        u0, u1 = u, u + SEG
        u += SEG
        um = (u0 + u1) / 2
        if math.hypot(*at(um, wf)) > rmax or not free(um, wf, wb):
            continue
        zl = lo_z if lo_z is not None else min(land.z(*at(u0, lo_w)), land.z(*at(u1, lo_w)))
        zh = (land.z(*at(u0, hi_w)) + land.z(*at(u1, hi_w))) / 2
        if zh - zl < 0.003:
            continue
        K.solid(role, [m(at(u0, wf)), m(at(u1, wf)), m(at(u1, wb)), m(at(u0, wb))], zl / S - 0.3, zh / S + 0.05)
        if cope:
            K.solid('cope', [m(at(u0, wf - 0.0015)), m(at(u1, wf - 0.0015)), m(at(u1, wb + 0.0005)), m(at(u0, wb + 0.0005))], zh / S + 0.05, zh / S + 0.25)


for i, wi in enumerate(WALLS):
    wall_run(wi - 0.002, wi + 0.013, wi - 0.006, wi + 0.022, 1.16)
wall_run(W_SHORE - 0.002, W_SHORE + 0.013, W_SHORE - 0.01, W_SHORE + 0.03, 1.12, cope=True, lo_z=-0.6 * S)

# ------------------------------------------------------------------ the vines: rows across each terrace, in parcels of greens, a fallow one here and there
ROW = 1.4 * S
VINES = ('vineA', 'vineA', 'vineA', 'vineB', 'vineB', 'vineC', 'vineY')
for i, wi in enumerate(WALLS):
    if i == KR:
        continue
    wn = WALLS[i + 1] if i + 1 < len(WALLS) else W_TOP
    w0, w1 = wi + 0.017, wn - 0.006
    u = -1.4 + rng.uniform(0.0, ROW)
    while u < 1.4:
        pw = rng.uniform(0.07, 0.2)
        role = rng.choice(VINES)
        fallow = rng.random() < 0.05
        young = role == 'vineY'
        end = u + pw
        while u < end and u < 1.4:
            if not fallow:
                c = at(u, (w0 + w1) / 2)
                r = math.hypot(*c)
                if r < 1.06 and amp(u, (w0 + w1) / 2, r) > 0.8 and free(u, w0, w1):
                    du = dwig(u)
                    ang = math.atan2(VY - du * UY, VX - du * UX)
                    z = min(land.z(*at(u, w0 + 0.003)), land.z(*c), land.z(*at(u, w1 - 0.003))) / S
                    K.turned_box(role, *m(c), (w1 - w0) / S, 0.5, z - 0.2, z + (0.85 if young else 1.25), ang)
            u += ROW
        u += ROW * 0.6                                                # a path between parcels

# ------------------------------------------------------------------ the railway along the shore
WR = (W_RAIL[0] + W_RAIL[1]) / 2
zr = ZS / S
u = -1.5
while u < 1.5:
    c = at(u, WR)
    if math.hypot(*c) < 1.08:
        K.turned_box('sleeper', *m(c), 0.3, 2.6, zr - 0.05, zr + 0.16, ROTU)
    u += 0.75 * S
for g in (-0.75 * S, 0.75 * S):
    u = -1.5
    while u < 1.5:
        u0, u1 = u, u + SEG
        u += SEG
        if math.hypot(*at(u1, WR + g)) > 1.08 or math.hypot(*at(u0, WR + g)) > 1.08:
            continue
        K.solid('rail', [m(at(u0, WR + g - 0.06 * S)), m(at(u1, WR + g - 0.06 * S)), m(at(u1, WR + g + 0.06 * S)), m(at(u0, WR + g + 0.06 * S))], zr + 0.16, zr + 0.32)


# ------------------------------------------------------------------ sailing boats on the lake
def sailboat(name, p, heading, sail_h):
    x, y = m(p)
    mx = Matrix.Translation(PL.p(x, y, 0.0)) @ Matrix.Rotation(heading, 4, 'Z')
    hull = [(-3.0, 0.0), (-2.6, -1.0), (2.0, -1.0), (3.4, 0.0), (2.0, 1.0), (-2.6, 1.0)]
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(mx @ Vector((a * S, b * S * 0.7, -0.4 * S))) for a, b in hull], [bm.verts.new(mx @ Vector((a * S, b * S, 0.8 * S))) for a, b in hull])
    finish(name + 'Hull', bm, M['lvHull'], smooth_sides=False)
    cylinder(name + 'Mast', M['lvIron'], 0.08 * S, sail_h * S, mx @ Vector((0.4 * S, 0.0, 0.8 * S)), segs=6)
    for part, tri in (('Sail', [(0.6, 1.4), (-2.6, 1.4), (0.6, sail_h + 0.6)]), ('Jib', [(0.8, 1.4), (3.2, 1.0), (0.8, sail_h * 0.8)])):
        bm = bmesh.new()
        add_prism(bm, [bm.verts.new(mx @ Vector((a * S, -0.04 * S, z * S))) for a, z in tri], [bm.verts.new(mx @ Vector((a * S, 0.04 * S, z * S))) for a, z in tri])
        finish(name + part, bm, M['lvSail'], smooth_sides=False)


sailboat('boatA', at(0.55, -1.02), math.radians(200), 7.5)
sailboat('boatB', at(-0.62, -1.12), math.radians(-20), 6.5)
sailboat('boatC', at(0.05, -1.28), math.radians(160), 7.0)

# ------------------------------------------------------------------ woods along the top and the flanks, trees in the village, grassy drifts
WOODS = [(-0.75, W_TOP + 0.16, 0.15), (-0.25, W_TOP + 0.20, 0.15), (0.30, W_TOP + 0.17, 0.15), (0.78, W_TOP + 0.05, 0.13), (-1.15, 0.25, 0.13),
         (-1.12, 0.62, 0.12), (1.14, 0.38, 0.13), (1.17, -0.05, 0.12), (-1.18, -0.20, 0.10)]
for k, (u, w, r_) in enumerate(WOODS):
    wood(land, (*at(u, w), r_), kind='mixed', size=0.035, density=1.1, cap=40, seed=3110 + k, colours=('#4f7a38', '#5c8540', '#466b3a'), edge=0.35,
         gaps=0.15, trunks=True)
for k, (u, w) in enumerate(((0.13, -0.43), (-0.585, -0.44), (0.15, -0.555))):
    wood(land, (*at(u, w), 0.035), kind='broadleaf', size=0.03, density=1.2, cap=3, seed=3130 + k, edge=0.2, gaps=0.0, trunks=True)
grass_drifts(land, None, size=0.018, density=0.8, cap=900, seed=3140, colours=('#738244', '#82904c', '#687a3e'))

# ------------------------------------------------------------------ people: on the quay, in the village, on the road, at work among the vines
SPOTS = []
for u, w in ((-0.80, W_SHORE + 0.018), (-0.15, W_SHORE + 0.016), (0.42, W_SHORE + 0.02), (-0.36, -0.55), (-0.30, -0.49), (0.075, -0.43), (0.40, W_ROAD[0] + 0.02),
             (-0.55, W_ROAD[1] - 0.01)):
    p = at(u, w)
    SPOTS.append((*m(p), land.z(*p) / S))
for u, i in ((0.30, 7), (-0.45, 10), (0.62, 13), (-0.10, 17)):
    p = at(u, WALLS[i] + 0.017 + 0.5 * ROW)
    SPOTS.append((*m(p), land.z(*p) / S))
K.people(SPOTS, PL.people_scale(1.5), seed=3150)

roles = {'wall': M['lvWall'], 'cope': M['lvCope'], 'vineA': M['lvVineA'], 'vineB': M['lvVineB'], 'vineC': M['lvVineC'], 'vineY': M['lvVineY'],
         'church': M['lvChurch'], 'trim': M['lvTrim'], 'glass': M['lvGlass'], 'door': M['lvDoor'], 'shutter': M['lvShutter'], 'dark': M['lvDark'],
         'rail': M['lvRail'], 'sleeper': M['lvSleeper']}
roles.update({f'house{k}': M[f'lvHouse{k}'] for k in range(len(HOUSE_WALLS))})
roles.update({f'roof{k}': M[f'lvRoof{k}'] for k in range(len(ROOFS))})
K.build(roles)
render('lavaux-vineyard-terraces')
