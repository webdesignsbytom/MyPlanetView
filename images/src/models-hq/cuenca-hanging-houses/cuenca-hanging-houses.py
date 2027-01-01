# The Hanging Houses of Cuenca in the high-quality look (hq.py, parts.py), laid out in metres and seen from the
# Huecar gorge. The old town stands on its limestone crag, the cliff a real face built of beds of grey, cream and
# ochre limestone of uneven thickness, each bed undercut into an overhang, a bench or a weathered slope, split by
# joints, cut by gullies with scree fans at their feet, scrub on the ledges and grey water streaks down the face;
# the cliff falls with the crag's sides at both ends, inside the rim. On the brink the hanging houses, whitewashed
# and ochre, their walls running down to a shelf of the rock: every window and door a real recess with its frame,
# sill, glass and glazing bars, shutters or doors set back in it; their wooden galleries stacked two and three high
# over the drop, each on its beam ends and struts, with posts, rails and balusters, under the deep eaves of coursed
# tile roofs with rafter ends, ridge tiles and chimneys. Behind them the old town's houses stepping up the crag in
# terraces, in their colours, with shutters, iron balconies and grilles. Across the side gorge the San Pablo bridge:
# two iron lattice girders with chords, verticals, crossed lattice bars, gusset plates, cross girders, bracing and
# a plank deck, on tall piers of coursed stone blocks with their plinths and caps; on the far crag the Convent of
# San Pablo (the Parador): the church's front with pilasters, portal, window and pediment, its belfry tower with
# bells under a tiled pyramid, and the convent's range of windows. Below, the gorge's floor: the Huecar, level and
# matte at the rim, its gravel banks and riverside path, the huerta's garden plots, poplars in groups along the
# water, willows, fruit trees and shrubs; people on the bridge, the path and the crag.
# The ground is one piece with the base (ground_tile); the cliff faces stand on it, their tops wrapping back onto it.
# Run: blender -b --factory-startup -P cuenca-hanging-houses.py -- cuenca-hanging-houses-1024.png 1024 cuenca-hanging-houses.blend [samples]
import bisect, math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise
import numpy as np
import time
T0 = time.time()


def stage(what):
    print(f'STAGE {what} {time.time() - T0:.1f}s', flush=True)



setup(base=False)
BEFORE = set(bpy.data.objects)
S = 0.026                                             # metres to the tile's units
PL = Plan(S)
K = Kit(PL)
REACH = PL.reach                                      # the base's radius in metres
TURN = math.radians(-12.0)                            # the scene turned on the tile at the end
rng = random.Random(1478)
ZT = 28.0                                             # the crag's brink above the river
ZK = 27.0                                             # the far crag's top, by the convent
DMAX = 3.0                                            # the deepest a cliff face goes in behind its line
STEP_IN = 3.6                                         # where the crag's ground rises, behind a face's line
HW = 2.5                                              # the river's half width


def nz(x, y, f, seed):
    return mnoise.noise(Vector((x * f, y * f, seed)))


# ------------------------------------------------------------------ materials
def stone(name, base, vary, rough=0.86, bump=0.16, cav=0.55, scale=2.5):
    return cavity(material(name, base, rough, vary=vary, vary_scale=1.0 / (scale * S), bump=bump, bump_scale=1.0 / (0.3 * S)), 0.008, cav)


def tiles(name, base, vary, axis):
    m = material(name, base, 0.74, vary=vary, vary_scale=1.0 / (2.5 * S), bump=0.15, bump_scale=1.0 / (0.22 * S))
    return cavity(banded(m, axis, 0.628 / (0.34 * S), strength=0.34), 0.006, 0.6)


def rockmat(name, c, v):
    return cavity(material(name, c, 0.9, vary=v, vary_scale=1.0 / (1.6 * S), bump=0.55, bump_scale=1.0 / (0.35 * S)), 0.03, 0.42)


ROLES = {
    'wW': stone('cuWhite', '#f3efe6', '#e7e1d4', bump=0.12),
    'wC': stone('cuCream', '#eddcb9', '#e1cfaa'),
    'wO': stone('cuOchre', '#e2c28c', '#d5b27a'),
    'wY': stone('cuYellow', '#ead08c', '#ddc078'),
    'wB': stone('cuBlue', '#cfdbe1', '#c1ced5'),
    'wT': stone('cuApricot', '#e5b689', '#d8a678'),
    'wS': stone('cuSand', '#dac7a3', '#ccb893'),
    'rubble': cavity(rubble('cuRubble', '#c6b190', '#8e7d63', 0.75, 0.42, S, vary='#b29d7d'), 0.01, 0.55),
    'trim': stone('cuTrim', '#e6dabf', '#dacdb0', rough=0.76, cav=0.6),
    'glass': material('cuGlass', '#3f515f', 0.35, vary='#4c6274', vary_scale=1.0 / (2.0 * S)),
    'sash': material('cuSash', '#eee9df', 0.6),
    'wood': cavity(material('cuGallery', '#5a3a2b', 0.66, vary='#4a2f22', vary_scale=1.0 / (1.5 * S), bump=0.12, bump_scale=1.0 / (0.08 * S)), 0.006, 0.6),
    'beam': material('cuBeam', '#4a3022', 0.7, vary='#3d281c', vary_scale=1.0 / (1.0 * S)),
    'door': material('cuDoor', '#5f3e27', 0.62, vary='#4f3320', vary_scale=1.0 / (0.6 * S), bump=0.1, bump_scale=1.0 / (0.1 * S)),
    'shutter': cavity(banded(material('cuShutter', '#6e4d33', 0.66, vary='#5e412b', vary_scale=1.0 / (3.0 * S)), 'Z', 0.628 / (0.12 * S), strength=0.35), 0.004, 0.6),
    'shutterG': cavity(banded(material('cuShutterG', '#56704f', 0.62, vary='#4b6446', vary_scale=1.0 / (3.0 * S)), 'Z', 0.628 / (0.12 * S), strength=0.35), 0.004, 0.6),
    'iron': material('cuIron', '#3f3a36', 0.5, metallic=0.45),
    'ridge': stone('cuRidge', '#a9593a', '#9a4e33', rough=0.72),
    'pier': cavity(material('cuPier', '#cdb995', 0.85, vary='#b9a47e', vary_scale=1.0 / (1.2 * S), bump=0.25, bump_scale=1.0 / (0.15 * S)), 0.01, 0.6),
    'pierCore': material('cuPierJoint', '#8b7b62', 0.9),
    'girder': material('cuGirder', '#6c4636', 0.5, vary='#5f3d30', vary_scale=1.0 / (1.5 * S), metallic=0.35),
    'deck': cavity(banded(material('cuDeck', '#9c7b57', 0.8, vary='#8c6c4b', vary_scale=1.0 / (1.0 * S)), 'X', 0.628 / (0.25 * S), strength=0.3), 0.005, 0.6),
    'par': stone('cuParador', '#dfc9a0', '#d2bb90'),
    'parTrim': stone('cuParTrim', '#ece1c8', '#e0d4b8', rough=0.72, cav=0.6),
    'parStone': cavity(ashlar('cuParAshlar', '#d9c69f', '#b4a283', '#ceba92', 1.0, 0.5, S), 0.01, 0.5),
    'bronze': material('cuBell', '#8c6a3a', 0.35, metallic=0.85),
    'trunk': material('cuTrunk', '#6d5a46', 0.85, vary='#5c4b3a', vary_scale=1.0 / (0.6 * S)),
    'pave': stone('cuPave', '#d6c8ab', '#cabb9c', rough=0.82, bump=0.12),
}
ROOFC = [('#c06a43', '#b05e3a'), ('#b9633f', '#a85838'), ('#c77a4e', '#b86d45'), ('#ad5d3f', '#9e5238'), ('#cd8456', '#bf774c')]
for _k, (_c, _v) in enumerate(ROOFC):
    ROLES[f'rx{_k}'] = tiles(f'cuTilesX{_k}', _c, _v, 'X')
    ROLES[f'ry{_k}'] = tiles(f'cuTilesY{_k}', _c, _v, 'Y')
ROCKC = [('#d7c5a3', '#cbb995'), ('#c8b38d', '#bba57f'), ('#bdb099', '#afa28b'), ('#d2bb90', '#c4ad82'), ('#b8a88e', '#aa9a80'),
         ('#ccbb99', '#bfae8c'), ('#aea292', '#a09484')]
ROCKM = [rockmat(f'cuBed{k}', c, v) for k, (c, v) in enumerate(ROCKC)]
ROCKM.append(rockmat('cuStain', '#a39b8d', '#958d80'))  # the grey streaks water leaves down the face
STAIN = len(ROCKM) - 1
GREENS = [material(f'cuLeaf{k}', c, 0.85, vary=v, vary_scale=1.0 / (2.0 * S), bump=0.35, bump_scale=1.0 / (0.3 * S))
          for k, (c, v) in enumerate((('#6f9b3c', '#628d35'), ('#5f8a35', '#547c2f'), ('#7fa846', '#729a3f'), ('#557c36', '#4b6e30'),
                                      ('#6b843f', '#5f7738'), ('#4d6e33', '#43612d')))]
POPLAR, POPLAR2, POPLAR3, WILLOW, SHRUB, SHRUBD = range(6)
GM = [material('cuMeadow', '#86a650', 0.9, vary='#79994a', vary_scale=1.0 / (4.0 * S), bump=0.3, bump_scale=1.0 / (0.4 * S)),
      material('cuMeadow2', '#7c9d49', 0.9, vary='#718f42', vary_scale=1.0 / (4.0 * S), bump=0.3, bump_scale=1.0 / (0.4 * S)),
      material('cuHuecar', '#2e5c50', 0.28, vary='#356657', vary_scale=1.0 / (6.0 * S), bump=0.03, bump_scale=1.0 / (1.5 * S)),
      material('cuGravel', '#cbbb98', 0.92, vary='#bcab87', vary_scale=1.0 / (1.0 * S), bump=0.35, bump_scale=1.0 / (0.15 * S)),
      material('cuPath', '#d8c8a5', 0.9, vary='#ccba95', vary_scale=1.0 / (2.0 * S), bump=0.2, bump_scale=1.0 / (0.3 * S)),
      cavity(material('cuScree', '#bba783', 0.92, vary='#a89470', vary_scale=1.0 / (1.2 * S), bump=0.6, bump_scale=1.0 / (0.3 * S)), 0.015, 0.6),
      ROCKM[1],
      material('cuStreet', '#cdbd9e', 0.84, vary='#bfae8e', vary_scale=1.0 / (2.0 * S), bump=0.2, bump_scale=1.0 / (0.25 * S)),
      material('cuSoil', '#9c7a56', 0.95, vary='#8d6c4a', vary_scale=1.0 / (1.0 * S), bump=0.4, bump_scale=1.0 / (0.2 * S)),
      banded(material('cuCrop', '#6f9a3f', 0.88, vary='#628c37', vary_scale=1.0 / (1.0 * S), bump=0.3, bump_scale=1.0 / (0.25 * S)), 'Y', 0.628 / (0.7 * S), strength=0.6),
      material('cuCrop2', '#93a64e', 0.88, vary='#869a46', vary_scale=1.0 / (1.0 * S), bump=0.3, bump_scale=1.0 / (0.25 * S)),
      material('cuScrub', '#99985c', 0.92, vary='#8a8a52', vary_scale=1.0 / (3.0 * S), bump=0.35, bump_scale=1.0 / (0.4 * S)),
      ROCKM[4],
      rockmat('cuRockD', '#9c8b6e', '#8c7b5f'),
      material('cuScrubD', '#7a874a', 0.92, vary='#6d7a42', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.3 * S))]
MEADOW, MEADOW2, WATER, BANK, PATH, SCREE, ROCK, STREET, SOIL, CROP, CROP2, SCRUB, ROCKL, ROCKD, SCRUBD = range(15)


# ------------------------------------------------------------------ the lie of the land: the crag's brink, the far crag's, the river
def spline(pts, per=24):
    """A Catmull-Rom curve through the points."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(per):
            t = k / per
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[c] + (p2[c] - p0[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2
                                    + (3 * p1[c] - p0[c] - 3 * p2[c] + p3[c]) * t3) for c in (0, 1)))
    out.append(tuple(pts[-1]))
    return out


def resample(poly, ds):
    out = [poly[0]]
    prev, need = poly[0], ds
    for p in poly[1:]:
        seg = math.dist(prev, p)
        while seg >= need:
            t = need / seg
            prev = (prev[0] + (p[0] - prev[0]) * t, prev[1] + (p[1] - prev[1]) * t)
            out.append(prev)
            seg, need = math.dist(prev, p), ds
        need -= seg
        prev = p
    return out


def frames(pts, ds):
    """Points every ds metres along a line, each with its outward normal (to the right of travel) and its distance along."""
    P = resample(spline(pts), ds)
    out = []
    for k, (x, y) in enumerate(P):
        (ax, ay), (bx, by) = P[max(k - 1, 0)], P[min(k + 1, len(P) - 1)]
        L = math.hypot(bx - ax, by - ay)
        out.append((x, y, (by - ay) / L, -(bx - ax) / L, k * ds))
    return out


# the crag's brink, left to right (the crag on the left of travel); the far crag's, back to front; the Huecar, downstream
A_PTS = [(-34, 74), (-38, 52), (-43, 32), (-46.5, 16), (-46.5, 4), (-41.5, -5), (-35, -11), (-27, -15.3), (-17, -16.5), (-5, -16.6), (6, -16.4), (12.3, -14.3),
         (15.6, -9.5), (16.9, -2.0), (17.3, 8.0), (18.2, 20.0), (20.0, 34.0), (22.0, 48.0), (24.0, 64.0), (26.0, 80.0)]
B_PTS = [(44.5, 18.9), (41.2, 18.0), (38.6, 14.8), (38.0, 12.0), (38.2, 1.0), (37.6, -8.0), (38.6, -14.5), (42.0, -18.5), (48.0, -19.6),
         (51.2, -17.4), (52.6, -12.0), (52.8, -4.0), (52.0, 6.0), (51.8, 12.0), (49.5, 17.2), (44.5, 18.9)]   # all round: it ends nowhere
R_PTS = [(-80, -24), (-62, -25), (-48, -27.5), (-34, -31), (-18, -33.2), (-2, -31.6), (11, -26.5), (20.0, -18.5), (25.0, -7.5), (26.8, 4),
         (27.4, 18), (28.0, 34), (29.0, 50), (30.0, 66), (31, 82)]

GX0, GSTEP, GN = -62.0, 0.8, 156
_g = np.arange(GN) * GSTEP + GX0
GXX, GYY = np.meshgrid(_g, _g)


def field(pts, ds=1.6):
    """Signed distance to a line on a grid (positive on its left) and the distance along it of the nearest point."""
    P = resample(spline(pts), ds)
    best = np.full(GXX.shape, 1e9)
    sgn = np.ones(GXX.shape)
    uu = np.zeros(GXX.shape)
    u0 = 0.0
    for (ax, ay), (bx, by) in zip(P, P[1:]):
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy
        if L2 < 1e-9:
            continue
        t = np.clip(((GXX - ax) * dx + (GYY - ay) * dy) / L2, 0.0, 1.0)
        d = np.hypot(GXX - ax - t * dx, GYY - ay - t * dy)
        m = d < best
        best = np.where(m, d, best)
        sgn = np.where(m, np.where(dx * (GYY - ay) - dy * (GXX - ax) >= 0.0, 1.0, -1.0), sgn)
        uu = np.where(m, u0 + t * math.sqrt(L2), uu)
        u0 += math.sqrt(L2)
    return (best * sgn).tolist(), uu.tolist()


def look(Gd, x, y):
    fx, fy = (x - GX0) / GSTEP, (y - GX0) / GSTEP
    i, j = min(max(int(fx), 0), GN - 2), min(max(int(fy), 0), GN - 2)
    tx, ty = min(max(fx - i, 0.0), 1.0), min(max(fy - j, 0.0), 1.0)
    r0, r1 = Gd[j], Gd[j + 1]
    return (r0[i] + (r0[i + 1] - r0[i]) * tx) * (1 - ty) + (r1[i] + (r1[i + 1] - r1[i]) * tx) * ty


SDA, UA = field(A_PTS)
SDB, UB = field(B_PTS)
SDR, _UR = field(R_PTS)
FA, FB, FR = frames(A_PTS, 0.25), frames(B_PTS, 0.25), frames(R_PTS, 1.0)


def u_at(F, x, y):
    return min(F, key=lambda f: (f[0] - x) ** 2 + (f[1] - y) ** 2)[4]


# gullies (u, half width, depth) cut down each face, their scree fans below
GULLY_A = [(u_at(FA, -40.5, -6.0), 2.2, 2.2), (u_at(FA, -31.0, -13.0), 1.6, 1.7), (u_at(FA, 14.4, -12.0), 1.5, 1.6)]
GULLY_B = [(u_at(FB, 44.5, -19.6), 1.8, 2.0), (u_at(FB, 37.7, 17.0), 2.0, 2.0)]
HX0, HX1 = -25.2, 9.0                                 # the hanging houses along the brink
UH0, UH1 = u_at(FA, HX0, -16.5), u_at(FA, HX1, -16.4)
YB = 1.0                                              # the bridge's axis (along x)


def town_rise(x, y):
    """The old town climbing the crag in terraces behind the brink, flat by the bridge's landing."""
    k = (y + 7.0) / 10.0
    if k < 0.0:
        return 0.0
    n = math.floor(k)
    rise = 2.4 * min(4.0, n + sst(0.0, 0.08, k - n))
    return rise * (1.0 - sst(5.0, 8.0, x) * (1.0 - sst(3.5, 4.5, y)))


def ledges(h, x, y, w, L=2.1, seed=4.4):
    """Ground falling in ledges of rock, weight w."""
    if w <= 0.0:
        return h
    q = h + 1.0 * nz(x, y, 0.08, seed)
    k = q / L
    led = L * (math.floor(k) + sst(0.55, 1.0, k - math.floor(k))) - (q - h)
    return h + (led - h) * w


def crag_top(x, y, sa):
    r = math.hypot(x, y)
    rise = town_rise(x, y)
    z = ZT + rise * sst(7.0, 11.0, sa)
    f = 1.0 - sst(REACH - 13.0, REACH - 2.5, r)
    step = sst(0.3, 1.5, rise) * sst(5.5, 7.0, sa) * (1.0 - sst(11.0, 12.5, sa))   # the town's terraces meet the brink in rock ledges
    return ledges(z * f, x, y, max(min(1.0, (1.0 - f) * 6.0) * sst(5.0, 12.0, sa), step))


def knoll_top(x, y, sb):
    r = math.hypot(x, y)
    z = ZK
    f = 1.0 - sst(REACH - 7.5, REACH - 3.5, r)        # its far side falls in ledges, well inside the rim
    w = min(1.0, (1.0 - f) * 6.0) * sst(4.0, 9.0, sb)
    return ledges(z * f, x, y, w, seed=7.7)


def scree(s, u, gullies, x, y):
    if s < -10.0:
        return 0.0
    e = sst(-10.0, 0.6, s)
    cone = sum(gd * 1.3 * math.exp(-((u - gu) / (gw * 1.8)) ** 2) for gu, gw, gd in gullies)
    return (2.4 + cone) * e ** 1.6 + 0.5 * e * nz(x, y, 0.3, 6.6)


def floor_m(x, y, sa, sb, sr, r):
    ar = abs(sr)
    if ar < HW:
        return 0.0
    h = 0.08 + 0.36 * sst(HW, HW + 1.5, ar) + 0.22 * sst(HW + 1.5, HW + 6.0, ar) * (1.0 + nz(x, y, 0.045, 2.1))
    sc = max(scree(sa, look(UA, x, y), GULLY_A, x, y), scree(sb, look(UB, x, y), GULLY_B, x, y))
    return h + sc * (1.0 - sst(REACH - 9.0, REACH - 3.0, r))


def height_m(x, y):
    sa, sb, sr = look(SDA, x, y), look(SDB, x, y), look(SDR, x, y)
    r = math.hypot(x, y)
    h = floor_m(x, y, sa, sb, sr, r)
    if sa > STEP_IN - 0.45:
        return h + (max(crag_top(x, y, sa), h) - h) * sst(STEP_IN - 0.45, STEP_IN, sa)
    if sb > STEP_IN - 0.45:
        return h + (max(knoll_top(x, y, sb), h) - h) * sst(STEP_IN - 0.45, STEP_IN, sb)
    return h


def H(x, y):
    return height_m(x / S, y / S) * S


FORECOURT = (38.4, 47.0, -15.6, -10.4)


def in_rect(x, y, r, m=0.0):
    return r[0] - m <= x <= r[1] + m and r[2] - m <= y <= r[3] + m


def garden(mx, my, sr, r):
    """The huerta's plots on the river's far side: rows of beds, each its own crop."""
    if sr > -(HW + 2.5) or r > REACH - 5.0 or not -47.0 < mx < 44.0 or look(SDB, mx, my) > -6.0:
        return None
    ca, sa_ = math.cos(0.14), math.sin(0.14)
    u, v = mx * ca + my * sa_, -mx * sa_ + my * ca
    gx, gy = (u + 60.0) / 8.0, (v + 70.0) / 5.0
    i, j = math.floor(gx), math.floor(gy)
    fx, fy = gx - i, gy - j
    if fx < 0.07 or fx > 0.93 or fy < 0.1 or fy > 0.9:
        return None
    return (SOIL, CROP, CROP2, SOIL, CROP, MEADOW2, CROP2)[(i * 73 + j * 37) % 7]


def pick(z, nzl, x, y):
    mx, my = x / S, y / S
    sa, sb, sr = look(SDA, mx, my), look(SDB, mx, my), look(SDR, mx, my)
    r = math.hypot(mx, my)
    zm = z / S
    if (sa > STEP_IN - 0.5 and r > REACH - 15.0) or (sb > STEP_IN - 0.5 and r > REACH - 7.8):   # where the crags' tops fall away: darker rock, scrub
        if nzl < 0.8:
            return ROCKD if nz(mx, my, 0.12, 1.9) > -0.35 else ROCK
        return SCRUBD if nz(mx, my, 0.2, 3.3) > -0.3 else ROCKD
    if sa > STEP_IN - 0.5 and nzl < 0.8:
        return ROCKD if nz(mx, my, 0.12, 1.9) > -0.1 else ROCK
    if STEP_IN - 0.5 < sa < 12.5 and town_rise(mx, my) > 0.3:
        return SCRUBD if nz(mx, my, 0.2, 3.3) > -0.2 else ROCKD
    if sa > STEP_IN - 0.5 or sb > STEP_IN - 0.5:
        if nzl < 0.8:
            return ROCK if nz(mx, my, 0.15, 1.9) > (-0.2 if r < REACH - 15.0 else -0.65) else ROCKL
        if sa > 0.0 and r < REACH - 15.0 and zm > ZT - 0.6:
            return STREET
        if sb > 0.0 and in_rect(mx, my, FORECOURT):
            return STREET
        return SCRUB if nz(mx, my, 0.2, 3.3) > -0.25 else ROCKL
    ar = abs(sr)
    if ar < HW:
        return WATER
    if ar < HW + 1.4:
        return BANK
    if HW + 3.8 < sr < HW + 5.4:
        return PATH
    if (sa > -7.5 or sb > -7.5) and zm > 0.95:
        return SCREE if (nzl < 0.95 or nz(mx, my, 0.25, 5.2) > 0.05) else SCRUB
    gd = garden(mx, my, sr, r)
    if gd is not None:
        return gd
    return MEADOW if nz(mx, my, 0.07, 8.8) > -0.2 else MEADOW2


stage('fields')
_ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
CROP_BOX = _ARGS[4] if len(_ARGS) > 4 else ''              # a part of the picture only, for close checks
FAST = (int(_ARGS[1]) if len(_ARGS) > 1 else 1024) < 600 or bool(CROP_BOX)                       # checks: a coarser ground
land = ground_tile(H, GM, pick, rings=140 if FAST else 300, segs=420 if FAST else 900)
stage('ground')


# ------------------------------------------------------------------ the cliff faces: beds of limestone, undercut, jointed and gullied
BEDS, BKIND = [], []
_z = -2.5
while _z < 44.0:
    BEDS.append(_z)
    BKIND.append(rng.choices((0, 1, 2), (0.55, 0.28, 0.17))[0])
    _z += rng.uniform(1.2, 2.8)
BEDS.append(_z)
BREC = [rng.uniform(0.6, 1.5) if k == 0 else (rng.uniform(0.15, 0.4) if k == 1 else rng.uniform(0.6, 1.2)) for k in BKIND]
BCOL = []
for _i in range(len(BEDS)):
    c = rng.randrange(len(ROCKC))
    while BCOL and c == BCOL[-1]:
        c = rng.randrange(len(ROCKC))
    BCOL.append(c)


BLOCKS = []                                            # each bed broken by its joints into blocks, each standing out its own way
for _i in range(len(BEDS) - 1):
    _br = random.Random(1000 + _i)
    _u, _bs, _os = -_br.uniform(0.0, 5.0), [], []
    while _u < 440.0:
        _bs.append(_u)
        _os.append(_br.uniform(-0.8, 0.8))
        _u += _br.uniform(2.2, 6.5)
    _bs.append(_u)
    BLOCKS.append((_bs, _os))


def bed_of(z):
    return min(max(bisect.bisect_right(BEDS, z) - 1, 0), len(BEDS) - 2)


def block_of(i, u):
    bs = BLOCKS[i][0]
    j = min(max(bisect.bisect_right(bs, u) - 1, 0), len(bs) - 2)
    return j, min(u - bs[j], bs[j + 1] - u)


def face_d(u, z, ztop, sd, cut):
    """How far a face stands out from its line at u, z (metres; in is negative)."""
    seed, joints, gullies = sd
    i = bed_of(z)
    t = (z - BEDS[i]) / (BEDS[i + 1] - BEDS[i])
    a = BREC[i] * min(1.5, max(0.0, 0.8 + 1.2 * nz(u, i * 2.3, 0.08, seed)))
    k = BKIND[i]
    if k == 0:                                        # undercut: its foot in, its top jutting over
        d = -a * (1.0 - sst(0.08, 0.78, t))
    elif k == 1:                                      # a bench: upright, its foot a little in
        d = -a * (1.0 - sst(0.0, 0.25, t))
    else:                                             # weathered back, leaning up to its top
        d = -a * sst(0.2, 1.0, t)
    d -= 0.28 * sst(0.8, 1.0, t) ** 2
    j, e = block_of(i, u)                             # the bed's blocks, each stepped in or out, a rounded joint between
    d += BLOCKS[i][1][j] - 0.45 * (1.0 - sst(0.04, 0.2, e)) * (0.6 + 0.4 * sst(0.0, 0.2, min(t, 1.0 - t)))
    d += 0.35 * nz(u, i * 1.37, 0.1, seed + 3.0) + 1.3 * nz(u, z * 0.6, 0.055, seed + 7.0) + 0.25 * nz(u, z, 0.35, seed + 8.0)
    for uj, wj, dj, zlo, zhi in joints:
        if abs(u - uj) < 5.0 * wj and zlo - 1.0 < z < zhi + 1.0:
            uc = uj + 0.3 * nz(i * 0.9, uj * 0.13, 1.0, seed + 5.0)
            d -= dj * math.exp(-((u - uc) / wj) ** 2) * sst(zlo - 1.0, zlo, z) * (1.0 - sst(zhi, zhi + 1.0, z))
    for ug, wg, dg in gullies:
        if abs(u - ug) < 3.0 * wg:
            d -= dg * math.exp(-((u - ug) / wg) ** 2) * (0.5 + 0.5 * sst(ztop, 0.0, z))
    d -= 0.7 * sst(ztop - 1.3, ztop, z) ** 2
    if cut is not None:
        d = cut(u, z, d)
    return min(max(d, -DMAX), 1.9)


def house_cut(u, z, d):
    """Under the hanging houses: a shelf of rock their walls stand on, and the face kept back behind them above it."""
    w = sst(UH0 + 0.1, UH0 + 0.7, u) * (1.0 - sst(UH1 - 0.7, UH1 - 0.1, u))
    if w <= 0.0:
        return d
    shelf = max(d, 0.85 + 0.25 * nz(u, 0.0, 0.5, 9.0))
    if z < ZB - 0.3:
        dn = d + (shelf - d) * sst(ZB - 1.7, ZB - 1.2, z)
    else:
        dn = shelf + (-2.7 - shelf) * sst(ZB - 0.3, ZB - 0.1, z)
    return d + (dn - d) * w


def features(F, seed, gullies):
    run = [f for f in F if math.hypot(f[0], f[1]) < REACH - 2.4]
    jr = random.Random(seed)
    joints = []
    u = run[0][4] + jr.uniform(1.0, 3.0)
    while u < run[-1][4] - 1.0:
        joints.append((u, jr.uniform(0.18, 0.3), jr.uniform(0.5, 1.1), jr.uniform(-1.0, 12.0), jr.uniform(14.0, ZT + 2.0)))
        u += jr.uniform(2.6, 6.5)
    return (seed, joints, gullies)


def curtain(name, F, top, sd, cut=None, skip=None):
    """A cliff face along a line, from under the ground to the crag's top, which it wraps back onto; its beds
    coloured each their own, streaked grey; scrub on its widest ledges."""
    cols = [f for f in F if math.hypot(f[0], f[1]) < REACH - 2.4 and math.hypot(f[0] - f[2] * (STEP_IN + 1.7), f[1] - f[3] * (STEP_IN + 1.7)) < REACH - 1.2]
    NR = 112
    grid, tops = [], []
    for x, y, nx, ny, u in cols:
        zt = max(top(x - nx * 1.2, y - ny * 1.2), 0.2)
        ring = []
        for k in range(NR + 1):
            z = -1.2 + (zt + 1.2) * k / NR
            d = face_d(u, z, zt, sd, cut)
            ring.append((x + nx * d, y + ny * d, z))
        dt = face_d(u, zt, zt, sd, cut)
        for s_, dz in ((0.35, 0.05), (1.0, 0.06)):
            ring.append((x + nx * (dt - s_), y + ny * (dt - s_), zt + dz))
        xi, yi = x - nx * (STEP_IN + 0.9), y - ny * (STEP_IN + 0.9)
        ring.append((xi, yi, max(top(xi, yi), 0.2) + 0.05))
        xi, yi = x - nx * (STEP_IN + 1.7), y - ny * (STEP_IN + 1.7)
        ring.append((xi, yi, max(top(xi, yi), 0.2) - 0.8))
        grid.append(ring)
        tops.append(zt)
    if len(cols) > 2 and math.dist(cols[0][:2], cols[-1][:2]) < 0.05:   # a face all round: its last column is its first
        cols, grid, tops = cols[:-1], grid[:-1], tops[:-1]
    closed = len(cols) > 2 and math.dist(cols[0][:2], cols[-1][:2]) < 0.6
    bm = bmesh.new()
    vs = [[bm.verts.new(PL.p(*p)) for p in ring] for ring in grid]
    for c in range(len(vs) - 1 + closed):
        c1 = (c + 1) % len(vs)
        u = cols[c][4]
        st = nz(u * 0.22, 0.0, 1.0, sd[0] + 11.0)
        slen = 3.0 + 9.0 * max(0.0, nz(u * 0.1, 1.0, 1.0, sd[0] + 12.0) + 0.3)
        for k in range(len(vs[c]) - 1):
            f = bm.faces.new((vs[c][k], vs[c1][k], vs[c1][k + 1], vs[c][k + 1]))
            zc = (grid[c][k][2] + grid[c][k + 1][2]) / 2
            if k >= NR:
                f.material_index = BCOL[bed_of(tops[c] - 0.5)]
            elif st > 0.3 and tops[c] - 1.0 - slen < zc < tops[c] - 0.8:
                f.material_index = STAIN
            else:
                i = bed_of(zc)
                j = block_of(i, u)[0]
                f.material_index = BCOL[i] if (j * 7 + i) % 4 else BCOL[i + 1]
    multi(name, bm, ROCKM)
    # scrub on the wider ledges
    sr_ = random.Random(sd[0] + 21)
    for c in range(0, len(cols), 4):
        x, y, nx, ny, u = cols[c]
        zt = tops[c]
        for i in range(1, len(BEDS) - 1):
            zl = BEDS[i]
            if zl < 2.0 or zl > zt - 1.4:
                continue
            d_lo, d_hi = face_d(u, zl - 0.05, zt, sd, cut), face_d(u, zl + 0.3, zt, sd, cut)
            if d_lo - d_hi < 0.45 or sr_.random() > 0.42 or (skip and skip(x, y, zl)):
                continue
            dd = (d_lo + d_hi) / 2 + 0.1
            px, py = x + nx * dd, y + ny * dd
            for _ in range(sr_.randint(1, 3)):
                rr = sr_.uniform(0.35, 0.7)
                CROWNS[sr_.choice((SHRUB, SHRUBD, SHRUB))].append((PL.p(px + sr_.uniform(-0.6, 0.6), py + sr_.uniform(-0.3, 0.3), zl + rr * 0.45), rr * S, 0.75))


CROWNS = [[] for _ in GREENS]
ZB = ZT - 6.0                                          # where the hanging houses' walls stand on the rock


def skip_a(x, y, z):
    return (HX0 - 1.0 < x < HX1 + 1.0 and y < -10.0 and z > ZB - 2.5) or (abs(y - YB) < 4.5 and x > 12.0)


def skip_b(x, y, z):
    return abs(y - YB) < 4.5


curtain('cragFace', FA, lambda x, y: crag_top(x, y, look(SDA, x, y)), features(FA, 31, GULLY_A), cut=house_cut, skip=skip_a)
curtain('farCragFace', FB, lambda x, y: knoll_top(x, y, look(SDB, x, y)), features(FB, 57, GULLY_B), skip=skip_b)
stage('cliffs')


# ------------------------------------------------------------------ walls with real openings
def rect(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def at(x, y, nx, ny, u, d=0.0):
    return x - ny * u + nx * d, y + nx * u + ny * d


def tidy(pts):
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) > 1e-5 or abs(p[1] - out[-1][1]) > 1e-5:
            out.append(p)
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) < 1e-5 and abs(out[0][1] - out[-1][1]) < 1e-5:
        out.pop()
    return out


def area(pts):
    return 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))


def head_pts(uc, w, h1, shape, n=10):
    hw = w / 2
    if shape == 'rect':
        return [(uc - hw, h1), (uc + hw, h1)]
    if shape == 'seg':
        rise = 0.2 * w
        rr = (hw * hw + rise * rise) / (2 * rise)
        a0 = math.asin(hw / rr)
        return [(uc + rr * math.sin(-a0 + 2 * a0 * k / n), h1 + rise - rr + rr * math.cos(-a0 + 2 * a0 * k / n)) for k in range(n + 1)]
    return [(uc - hw * math.cos(math.pi * k / n), h1 + hw * math.sin(math.pi * k / n)) for k in range(n + 1)]


def lines(o):
    uc, w, h0, h1, shape = o[:5]
    return [(uc - w / 2, h0), (uc + w / 2, h0)], head_pts(uc, w, h1, shape)


def top_of(o):
    return max(z for _, z in lines(o)[1])


def outline(o, grow=0.0):
    uc, w, h0, h1, shape = o[:5]
    lo, up = lines((uc, w + 2 * grow, h0 - grow, h1 + (grow if shape == 'rect' else 0.0), shape))
    return tidy(lo + up[::-1])


def band_shape(uc, wo, wi, z0, h1, shape, up_o=0.0, up_i=0.0):
    """The U of a frame between two openings of one shape, open at its foot."""
    outer = head_pts(uc, wo, h1 + up_o, shape)
    inner = head_pts(uc, wi, h1 + up_i, shape)
    return tidy([(uc - wo / 2, z0)] + outer + [(uc + wo / 2, z0), (uc + wi / 2, z0)] + inner[::-1] + [(uc - wi / 2, z0)])


def frame(x, y, nx, ny, o, b, proud, role, sill=True, zbot=None):
    """An opening's surround standing proud of the wall, a hair outside the reveal, and its sill."""
    uc, w, h0, h1, shape = o[:5]
    z0 = h0 if zbot is None else zbot
    K.relief(role, x, y, nx, ny, -0.05, proud, band_shape(uc, w + 2 * b, w + 0.02, z0, h1, shape, b if shape == 'rect' else 0.0, 0.01 if shape == 'rect' else 0.0))
    if sill:
        K.relief(role, x, y, nx, ny, -0.05, proud + 0.13, rect(uc - w / 2 - b - 0.1, h0 - 0.18, uc + w / 2 + b + 0.1, h0 + 0.03))


BELLS = []


def fill(x, y, nx, ny, t, o):
    """What stands in an opening, set back in it, and its surround on the wall."""
    uc, w, h0, h1, shape, kind = o[:6]
    opt = o[6] if len(o) > 6 else {}
    R = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    a, b = uc - w / 2, uc + w / 2
    bk = -t
    fr = opt.get('frame', 'trim')
    top = top_of(o)
    if kind in ('win', 'shut', 'reja', 'balc'):
        bw = opt.get('b', 0.15)
        if opt.get('surround', True):
            frame(x, y, nx, ny, o, bw, opt.get('proud', 0.07), fr, sill=kind != 'balc')
        R('glass', bk - 0.03, bk + 0.03, outline(o, 0.02))
        if kind == 'shut':
            sh = opt.get('shutter', 'shutter')
            R(sh, bk - 0.02, bk + 0.11, rect(a - 0.02, h0 - 0.02, uc - 0.03, h1 + 0.02))
            R(sh, bk - 0.02, bk + 0.11, rect(uc + 0.03, h0 - 0.02, b + 0.02, h1 + 0.02))
        else:
            R('sash', bk - 0.01, bk + 0.1, rect(uc - 0.06, h0 - 0.02, uc + 0.06, h1 + 0.02))
            zm = h0 + 0.64 * (h1 - h0)
            R('sash', bk - 0.01, bk + 0.1, rect(a - 0.02, zm - 0.06, b + 0.02, zm + 0.06))
            R('sash', bk - 0.02, bk + 0.08, band_shape(uc, w + 0.04, w - 0.12, h0 - 0.02, h1, shape, 0.02, -0.06 if shape == 'rect' else 0.0))
        if kind == 'reja':
            for k in range(1, 4):
                u = a + w * k / 4
                R('iron', 0.03, 0.14, rect(u - 0.045, h0 - 0.1, u + 0.045, h1 + 0.1))
            for zz in (h0 + 0.25, h1 - 0.25):
                R('iron', 0.05, 0.16, rect(a - 0.1, zz - 0.045, b + 0.1, zz + 0.045))
        if kind == 'balc':
            R(fr, -0.05, 0.8, rect(a - 0.45, h0 - 0.2, b + 0.45, h0 - 0.02))
            R('iron', 0.68, 0.77, rect(a - 0.42, h0 + 0.88, b + 0.42, h0 + 0.97))
            R('iron', 0.68, 0.77, rect(a - 0.42, h0 - 0.04, b + 0.42, h0 + 0.05))
            n = max(3, int((w + 0.84) / 0.26))
            for k in range(n + 1):
                u = a - 0.4 + (w + 0.8) * k / n
                R('iron', 0.69, 0.76, rect(u - 0.025, h0 - 0.03, u + 0.025, h0 + 0.92))
            for u in (a - 0.39, b + 0.39):
                px, py = at(x, y, nx, ny, u)
                K.side_prism('iron', px, py, nx, ny, 0.05, [(0.0, h0 + 0.88), (0.74, h0 + 0.88), (0.74, h0 + 0.97), (0.0, h0 + 0.97)])
                K.side_prism('iron', px, py, nx, ny, 0.05, [(0.3, h0 - 0.03), (0.36, h0 - 0.03), (0.36, h0 + 0.9), (0.3, h0 + 0.9)])
            for u in (a - 0.2, b + 0.2):
                px, py = at(x, y, nx, ny, u)
                K.side_prism(fr, px, py, nx, ny, 0.16, [(-0.05, h0 - 0.6), (0.08, h0 - 0.6), (0.62, h0 - 0.19), (-0.05, h0 - 0.19)])
        hood = opt.get('hood')
        hw = w / 2 + bw + 0.25
        tz = top + (bw if shape == 'rect' else 0.0)
        if hood == 'cornice':
            R(fr, -0.05, opt.get('proud', 0.07) + 0.24, rect(uc - hw, tz + 0.05, uc + hw, tz + 0.3))
        elif hood == 'pediment':
            R(fr, -0.05, opt.get('proud', 0.07) + 0.2, [(uc - hw, tz + 0.05), (uc + hw, tz + 0.05), (uc + hw, tz + 0.2), (uc, tz + 0.2 + hw * 0.4),
                                                         (uc - hw, tz + 0.2)])
    elif kind == 'gal':                               # a gallery's glazed doors in their wooden casing
        frame(x, y, nx, ny, o, 0.12, 0.05, 'beam', sill=False)
        R('glass', bk - 0.03, bk + 0.03, outline(o, 0.02))
        R('door', bk - 0.02, bk + 0.1, rect(a - 0.02, h0 - 0.02, b + 0.02, h0 + 0.85))
        R('door', bk - 0.01, bk + 0.1, rect(uc - 0.05, h0, uc + 0.05, h1 + 0.02))
        R('door', bk - 0.01, bk + 0.1, rect(a - 0.02, h1 - 0.6, b + 0.02, h1 - 0.5))
        R('door', bk - 0.01, bk + 0.09, band_shape(uc, w + 0.04, w - 0.14, h0 - 0.02, h1, shape, 0.02, -0.07))
    elif kind == 'door':
        frame(x, y, nx, ny, o, opt.get('b', 0.26), opt.get('proud', 0.09), fr, sill=False, zbot=h0 - 0.12)
        dm = opt.get('door', 'door')
        R(dm, bk - 0.03, bk + 0.06, outline(o, 0.02))
        hh = h1 - h0
        for s in (-1, 1):
            u0, u1 = sorted((uc + s * 0.08, uc + s * (w / 2 - 0.12)))
            R(dm, bk - 0.02, bk + 0.12, rect(u0, h0 + 0.2, u1, h0 + 0.45 * hh))
            R(dm, bk - 0.02, bk + 0.12, rect(u0, h0 + 0.55 * hh, u1, h1 - 0.15))
        R(fr, bk - 0.05, 0.28, rect(a - 0.22, h0 - 0.18, b + 0.22, h0 + 0.03))
    elif kind == 'bell':
        frame(x, y, nx, ny, o, opt.get('b', 0.22), opt.get('proud', 0.1), fr, sill=True)
        px, py = at(x, y, nx, ny, uc, bk + min(0.7, t * 0.5))
        rb = min(0.5, w * 0.34)
        zb = h1 - 0.25 - 1.05 * rb
        prof = [(0.0, 1.05), (0.4, 1.0), (0.55, 0.75), (0.62, 0.3), (0.95, 0.0), (0.9, -0.05), (0.0, -0.05)]
        lathe(f'bell{len(BELLS)}', ROLES['bronze'], [(p * rb * S, q * rb * S) for p, q in prof], PL.p(px, py, zb), segs=16, smooth=True)
        BELLS.append((px, py))
        K.relief('iron', x, y, nx, ny, bk + 0.1, bk + min(1.3, t - 0.1), rect(uc - 0.06, h1 - 0.3, uc + 0.06, h1 - 0.15))


def wall(role, x, y, nx, ny, lo, hi, zb, zt, t, cols):
    """A wall's face from u = lo to hi and zb to zt: a skin t thick in front of the core, pierced right through by its
    openings in columns [(A, B, openings)], the core showing at the back of each, the reveals between."""
    d0 = -t - 0.05

    def piece(poly):
        poly = tidy(poly)
        if len(poly) >= 3 and abs(area(poly)) > 1e-4:
            K.relief(role, x, y, nx, ny, d0, 0.0, poly)
    cur = lo
    for A, B, ops in sorted(cols, key=lambda c: c[0]):
        A, B = max(A, lo), min(B, hi)
        if A > cur + 1e-4:
            piece(rect(cur, zb, A, zt))
        prev = [(A, zb), (B, zb)]
        for o in sorted(ops, key=lambda o: o[2]):
            lower, upper = lines(o)
            piece([(A, prev[0][1])] + prev + [(B, prev[-1][1]), (B, lower[-1][1])] + lower[::-1] + [(A, lower[0][1])])
            if lower[0][0] > A + 1e-4:
                piece(rect(A, lower[0][1], lower[0][0], upper[0][1]))
            if lower[-1][0] < B - 1e-4:
                piece(rect(lower[-1][0], lower[-1][1], B, upper[-1][1]))
            prev = upper
        piece([(A, prev[0][1])] + prev + [(B, prev[-1][1]), (B, zt), (A, zt)])
        cur = B
    if hi > cur + 1e-4:
        piece(rect(cur, zb, hi, zt))
    for A, B, ops in cols:
        for o in ops:
            fill(x, y, nx, ny, t, o)


def face_of(x0, y0, x1, y1, side):
    return {'S': ((x0 + x1) / 2, y0, 0.0, -1.0, x1 - x0), 'N': ((x0 + x1) / 2, y1, 0.0, 1.0, x1 - x0),
            'W': (x0, (y0 + y1) / 2, -1.0, 0.0, y1 - y0), 'E': (x1, (y0 + y1) / 2, 1.0, 0.0, y1 - y0)}[side]


def block(role, x0, y0, x1, y1, zb, zt, t, sides, core_top=None):
    """A block of masonry whose skinned sides ({side: columns}) are real walls t thick, pierced by their openings."""
    ins = {s: (t if s in sides else 0.003) for s in 'SWNE'}
    K.box(role, x0 + ins['W'], y0 + ins['S'], x1 - ins['E'], y1 - ins['N'], zb, zt - 0.03 if core_top is None else core_top)
    for s, cols in sides.items():
        fx, fy, nx, ny, L = face_of(x0, y0, x1, y1, s)
        lo, hi = -L / 2, L / 2
        if s == 'W' and 'S' in sides:
            hi -= t + 0.05
        wall(role, fx, fy, nx, ny, lo, hi, zb, zt, t, cols)


# ------------------------------------------------------------------ roofs in courses
def strut(role, a, b, w, h):
    """A bar of w x h from a to b (plan metres with z), its h kept upright."""
    A, B = PL.p(*a), PL.p(*b)
    v = B - A
    side = v.cross(Vector((0, 0, 1)))
    if side.length < 1e-9:
        side = Vector((1, 0, 0))
    side.normalize()
    up = side.cross(v).normalized()
    sw, sh = side * (w * S / 2), up * (h * S / 2)
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(A + p) for p in (-sw - sh, sw - sh, sw + sh, -sw + sh)], [bm.verts.new(B + p) for p in (-sw - sh, sw - sh, sw + sh, -sw + sh)])


def loft(role, rings):
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(x, y, z)) for x, y, z in r] for r in rings]
    n = len(rings[0])
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))


def roof_gable(role, x0, y0, x1, y1, zt, along, pitch=22.0, ov=0.45, ovg=0.3, th=0.22, course=0.85, lip=0.09, wall=None, ridge='ridge'):
    """A pitched roof of tiles in courses, each course's foot standing proud, over walls stopping at zt; the gable
    ends' walls under it and ridge tiles along its top. Returns the ridge's height."""
    tp = math.tan(math.radians(pitch))
    p0, p1, a0, a1 = (y0, y1, x0, x1) if along == 'x' else (x0, x1, y0, y1)
    m, half = (p0 + p1) / 2, (p1 - p0) / 2
    zu = zt - 0.05
    z_eu, z_ru = zu - ov * tp, zu + half * tp
    n = max(2, round((half + ov) / course))
    shell = coursed_profile(p0 - ov, p1 + ov, z_eu + th, m, z_ru + th, n, lip) + [(p1 + ov, z_eu), (m, z_ru), (p0 - ov, z_eu)]
    prism = K.prism_x if along == 'x' else K.prism_y
    prism(role, a0 - ovg, a1 + ovg, shell)
    if wall:
        prism(wall, a0 + 0.02, a1 - 0.02, [(p0, zt - 0.15), (p1, zt - 0.15), (p1, zu + 0.08), (m, z_ru + 0.08), (p0, zu + 0.08)])
    zt_ = z_ru + th
    prism(ridge, a0 - ovg - 0.05, a1 + ovg + 0.05, [(m - 0.2, zt_ - 0.1), (m + 0.2, zt_ - 0.1), (m + 0.12, zt_ + 0.15), (m - 0.12, zt_ + 0.15)])
    return zt_


def roof_hip(role, x0, y0, x1, y1, zt, pitch=24.0, ov=0.45, course=0.85, lip=0.09, ridge='ridge'):
    """A hipped roof in courses, each a ring standing proud of the one above, ridge tiles up its hips and along its top."""
    tp = math.tan(math.radians(pitch))
    X0, Y0, X1, Y1 = x0 - ov, y0 - ov, x1 + ov, y1 + ov
    hm = min(X1 - X0, Y1 - Y0) / 2
    z_e = zt - 0.05 - ov * tp
    n = max(2, round(hm / course))

    def rr(i, z):
        return [(X0 + i, Y0 + i, z), (X1 - i, Y0 + i, z), (X1 - i, Y1 - i, z), (X0 + i, Y1 - i, z)]
    for k in range(n):
        i0, i1 = hm * k / n, min(hm * (k + 1) / n, hm - 0.03)
        loft(role, [rr(i0, z_e + i0 * tp - 0.05), rr(i0, z_e + i0 * tp + lip), rr(i1, z_e + i1 * tp)])
    zr = z_e + (hm - 0.03) * tp
    cx0, cy0, cx1, cy1 = X0 + hm, Y0 + hm, X1 - hm, Y1 - hm
    for (ex, ey), (qx, qy) in (((X0, Y0), (cx0, cy0)), ((X1, Y0), (cx1, cy0)), ((X1, Y1), (cx1, cy1)), ((X0, Y1), (cx0, cy1))):
        strut(ridge, (ex, ey, z_e + lip + 0.06), (qx, qy, zr + 0.08), 0.3, 0.2)
    if abs(cx1 - cx0) + abs(cy1 - cy0) > 0.1:
        strut(ridge, (cx0, cy0, zr + 0.08), (cx1, cy1, zr + 0.08), 0.34, 0.22)
    return zr


def roof_pyramid(role, cx, cy, z0, half, h, n=8, lip=0.12):
    """A square pyramid in courses of tiles, its eaves a little flared."""
    for k in range(n):
        r0, r1 = half * (1 - k / n), max(0.06, half * (1 - (k + 1) / n))
        z_a, z_b = z0 + h * (k / n) ** 1.25, z0 + h * ((k + 1) / n) ** 1.25
        loft(role, [[(cx + s * rad, cy + q * rad, z) for s, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    for rad, z in ((r0, z_a - 0.04), (r0, z_a + lip), (r1, z_b))])
    return z0 + h


def chimney(x, y, z0, h, role, roofrole):
    K.box(role, x - 0.38, y - 0.38, x + 0.38, y + 0.38, z0, z0 + h)
    K.box('trim', x - 0.5, y - 0.5, x + 0.5, y + 0.5, z0 + h - 0.12, z0 + h + 0.1)
    for s in (-1, 1):
        K.box(role, x + s * 0.34 - 0.07, y - 0.08, x + s * 0.34 + 0.07, y + 0.08, z0 + h + 0.05, z0 + h + 0.4)
    K.prism_x(roofrole, x - 0.58, x + 0.58, [(y - 0.6, z0 + h + 0.32), (y + 0.6, z0 + h + 0.32), (y + 0.6, z0 + h + 0.4), (y, z0 + h + 0.66),
                                            (y - 0.6, z0 + h + 0.4)])


# ------------------------------------------------------------------ the hanging houses
HF, HB = -16.2, -6.0                                   # their fronts over the drop, their backs
PITCH = 21.0
TP = math.tan(math.radians(PITCH))
OVF = 1.75                                             # the front eaves' reach, over the galleries
GD = 1.35                                              # a gallery's depth
CH = [(-25.2, -15.3, ZT + 12.3, 'wW', 3, 0, 0.0, ZT - 2.2), (-15.3, -5.6, ZT + 13.5, 'wW', 3, 1, 0.0, ZB + 1.6),
      (-5.6, 2.9, ZT + 11.0, 'wO', 2, 2, 0.0, None), (2.9, 9.0, ZT + 9.4, 'wC', 0, 3, 0.35, ZT - 0.6)]


def gallery(x0, x1, yf, zf, zpost, top=False):
    """A wooden gallery over the drop: its floor on beam ends and struts, posts, rails and balusters, returning to the wall."""
    yo = yf - GD
    K.box('wood', x0 + 0.04, yo, x1 - 0.04, yf + 0.1, zf - 0.16, zf)
    n = max(2, int((x1 - x0) / 0.62))
    for i in range(n + 1):
        xx = x0 + 0.18 + (x1 - x0 - 0.36) * i / n
        K.box('beam', xx - 0.09, yo - 0.12, xx + 0.09, yf + 0.1, zf - 0.38, zf - 0.155)
    m = max(3, round((x1 - x0) / 2.1) + 1)
    yr = yo + 0.16
    for i in range(m):
        xp = x0 + 0.16 + (x1 - x0 - 0.32) * i / (m - 1)
        strut('beam', (xp, yf + 0.05, zf - 1.55), (xp, yo + 0.3, zf - 0.34), 0.15, 0.15)
        K.box('wood', xp - 0.09, yr - 0.09, xp + 0.09, yr + 0.09, zf - 0.02, zpost)
    K.box('wood', x0 + 0.04, yr - 0.06, x1 - 0.04, yr + 0.06, zf - 0.02, zf + 0.12)
    K.box('wood', x0 + 0.04, yr - 0.09, x1 - 0.04, yr + 0.09, zf + 0.9, zf + 1.03)
    nb = int((x1 - x0 - 0.3) / 0.2)
    for i in range(nb + 1):
        xb = x0 + 0.15 + (x1 - x0 - 0.3) * i / nb
        K.box('wood', xb - 0.045, yr - 0.03, xb + 0.045, yr + 0.03, zf + 0.1, zf + 0.92)
    for xe in (x0 + 0.1, x1 - 0.1):                   # the rails return to the wall at its ends
        K.box('wood', xe - 0.06, yr, xe + 0.06, yf + 0.05, zf + 0.9, zf + 1.03)
        K.box('wood', xe - 0.05, yr, xe + 0.05, yf + 0.05, zf - 0.02, zf + 0.12)
        for k in range(1, int((yf - yr) / 0.2)):
            yy = yr + (yf - yr) * k / int((yf - yr) / 0.2)
            K.box('wood', xe - 0.03, yy - 0.045, xe + 0.03, yy + 0.045, zf + 0.1, zf + 0.92)
    if top:                                           # the eaves' beam on the posts
        K.box('beam', x0 - 0.1, yr - 0.12, x1 + 0.1, yr + 0.12, zpost - 0.3, zpost + 0.02)


def hanging_house(x0, x1, ze, role, ng, rt, setback, first, rtop):
    hf = HF + setback
    t = 0.46
    ya, yb = hf - OVF, HB + 0.45
    m = (ya + yb) / 2
    zu = lambda y: ze + (y - ya) * TP if y <= m else ze + (yb - y) * TP
    zwf, zwb = zu(hf) + 0.06, zu(HB) + 0.06
    zr = ze + (m - ya) * TP
    W = x1 - x0
    xc = (x0 + x1) / 2
    floors = [ze - 2.75 - 3.0 * k for k in range(ng)]  # the galleries' floors, top down
    low = (floors[-1] if ng else ze - 0.6) - 3.0
    storeys = []
    while low > ZT - 0.6:
        storeys.append(low)
        low -= 3.0
    ncol = 3 if W > 8.0 else 2
    ucs = [-W / 2 + W * (i + 0.5) / ncol for i in range(ncol)]
    hr = random.Random(int(x0 * 10) + 991)
    sh = 'shutter' if hr.random() < 0.6 else 'shutterG'
    rt_ = ZB - 0.4 if rtop is None else rtop          # the stone footing's top: the plaster runs down to the rock where there is none
    up_cols, low_cols = [], []
    for i, uc in enumerate(ucs):
        ops = []
        for f in floors:
            ops.append((uc, 1.05, f + 0.05, f + 2.3, 'rect', 'gal'))
        for s_ in storeys:
            if hr.random() < 0.85:
                kind = 'shut' if hr.random() < 0.45 else 'win'
                ops.append((uc + hr.uniform(-0.25, 0.25), 0.9, s_ + 0.95, s_ + 2.2, 'rect', kind, {'shutter': sh, 'b': 0.13}))
        if i % 2 == 0 or hr.random() < 0.4:
            low = (uc, 0.7, ZB + 2.3, ZB + 3.2, 'rect', 'win', {'frame': 'trim', 'b': 0.16})
            if rt_ > ZB + 3.7:
                low_cols.append((uc - 0.7, uc + 0.7, [low]))
            elif rt_ < ZB + 1.9:
                ops.append(low)
        up_cols.append((uc - 0.85, uc + 0.85, [o for o in ops if o[2] > rt_ + 0.3]))
    # the core, its attic under the roof, and the front: rubble on the rock, plaster above it
    tw = t if first else 0.003
    K.box(role, x0 + tw, hf + t, x1 - 0.003, HB - 0.003, ZB - 0.4, zwb - 0.03)
    K.prism_x(role, x0 + tw, x1 - 0.003, [(hf + t, zwb - 0.05), (HB - 0.003, zwb - 0.05), (HB - 0.003, zu(HB) + 0.04), (m, zr + 0.04), (hf + t, zu(hf + t) + 0.04)])
    lo, hi = -W / 2, W / 2
    if rtop is not None:
        wall('rubble', xc, hf, 0.0, -1.0, lo, hi, ZB - 0.4, rt_, t, low_cols)
        K.relief('trim', xc, hf, 0.0, -1.0, -0.05, 0.16, rect(lo - 0.02, rt_ - 0.15, hi + 0.02, rt_ + 0.15))
    wall(role, xc, hf, 0.0, -1.0, lo, hi, rt_, zwf, t, up_cols)
    if first:                                         # the west side over the crag: plastered, its windows, the gable
        L = HB - hf
        cols = []
        for k, uc in enumerate((-L / 2 + 2.6, -L / 2 + 5.6, -L / 2 + 8.4)):
            ops = [(uc, 0.85, s_ + 0.95, s_ + 2.15, 'rect', 'shut' if (k + int(s_)) % 2 else 'win', {'shutter': sh, 'b': 0.13})
                   for s_ in [ZT + 0.3 + 3.0 * j for j in range(5)] if s_ + 2.6 < zwb]
            cols.append((uc - 0.75, uc + 0.75, ops))
        wall(role, x0, (hf + HB) / 2, -1.0, 0.0, -L / 2, L / 2 - t - 0.05, ZB - 0.4, zwb, t, cols)
        K.prism_x(role, x0 + 0.02, x0 + t + 0.1, [(hf, zwb - 0.12), (HB, zwb - 0.12), (HB, zu(HB) + 0.08), (m, zr + 0.08), (hf, zu(hf) + 0.08)])
    # the galleries, stacked, the top one's posts carrying the eaves
    for k, f in enumerate(floors):
        zpost = zu(hf - GD + 0.16) - 0.02 if k == 0 else floors[k - 1] - 0.14
        gallery(x0 + 0.12, x1 - 0.12, hf, f, zpost, top=k == 0)
    # the roof: tiles in courses, deep eaves at the front with the rafters' ends under them, ridge tiles
    n = max(2, round((m - ya) / 0.85))
    shell = coursed_profile(ya, yb, ze + 0.22, m, zr + 0.22, n, 0.09) + [(yb, ze), (m, zr), (ya, ze)]
    K.prism_x(f'rx{rt}', x0 - 0.3, x1 + 0.3, shell)
    K.prism_x('ridge', x0 - 0.35, x1 + 0.35, [(m - 0.2, zr + 0.12), (m + 0.2, zr + 0.12), (m + 0.12, zr + 0.37), (m - 0.12, zr + 0.37)])
    K.box('beam', x0 - 0.3, ya - 0.04, x1 + 0.3, ya + 0.1, ze - 0.16, ze + 0.1)
    nr = int((W + 0.4) / 0.55)
    for i in range(nr + 1):
        xx = x0 - 0.15 + (W + 0.3) * i / nr
        strut('beam', (xx, hf + 0.05, zu(hf) - 0.06), (xx, ya + 0.12, ze + 0.02), 0.12, 0.16)
    if hr.random() < 0.8:
        cx = x0 + W * hr.uniform(0.25, 0.75)
        cy = m + 1.6
        chimney(cx, cy, zu(cy) - 0.6, 2.0, role, f'rx{(rt + 2) % 5}')
    return zwf


ZTOP_H = []
for k, (x0, x1, ze, role, ng, rt, sb, rtop) in enumerate(CH):
    ZTOP_H.append(hanging_house(x0, x1, ze, role, ng, rt, sb, k == 0, rtop))


# ------------------------------------------------------------------ the old town on the crag, stepping up behind
SH_ = 3.0
TONES = ['wW', 'wC', 'wO', 'wY', 'wB', 'wT', 'wS', 'wW', 'wC']


def house_cols(L, nst, z0, side, hr, sh, door_ok):
    n = max(1, int((L - 0.8) / 2.5))
    ucs = [-L / 2 + L * (i + 0.5) / n for i in range(n)]
    door_i = hr.randrange(n) if door_ok else -1
    cols = []
    for i, uc in enumerate(ucs):
        ops = []
        if i == door_i:
            shape = 'round' if hr.random() < 0.4 else 'rect'
            ops.append((uc, 1.35, z0 + 0.03, z0 + (2.0 if shape == 'round' else 2.5), shape, 'door', {'frame': 'trim'}))
        else:
            ops.append((uc, 0.95, z0 + 0.95, z0 + 2.25, 'rect', 'reja' if hr.random() < 0.5 else 'win'))
        for k in range(1, nst):
            z = z0 + SH_ * k
            q = hr.random()
            if side == 'S' and q < 0.25:
                ops.append((uc, 1.05, z + 0.12, z + 2.4, 'rect', 'balc', {'b': 0.13}))
            elif q < 0.6:
                ops.append((uc, 1.0, z + 0.85, z + 2.3, 'rect', 'win', {'b': 0.13, 'hood': 'cornice' if hr.random() < 0.25 else None}))
            else:
                ops.append((uc, 1.0, z + 0.85, z + 2.3, 'rect', 'shut', {'shutter': sh, 'b': 0.13}))
        cols.append((uc - 0.9, uc + 0.9, ops))
    return cols


def town_house(x0, y0, x1, y1, nst, west_open, seed):
    hr = random.Random(seed)
    gs = [height_m(x, y) for x in (x0, (x0 + x1) / 2, x1) for y in (y0, (y0 + y1) / 2, y1)]
    glo, ghi = min(gs), max(gs)
    zb, z0 = glo - 0.6, ghi + 0.05
    zt = z0 + nst * SH_ + 0.4
    t = 0.42
    role = TONES[hr.randrange(len(TONES))]
    sh = 'shutterG' if hr.random() < 0.35 else 'shutter'
    sides = {'S': house_cols(x1 - x0 - 0.5, nst, z0, 'S', hr, sh, True)}
    if west_open:
        sides['W'] = house_cols(y1 - y0 - t - 0.6, nst, z0, 'W', hr, sh, False)
        sides['W'] = [(A - (t + 0.05) / 2, B - (t + 0.05) / 2, [(o[0] - (t + 0.05) / 2,) + tuple(o[1:]) for o in ops]) for A, B, ops in sides['W']]
    block(role, x0, y0, x1, y1, zb, zt, t, sides)
    ol = [(x0 + 0.05, y0 + 0.05), (x1 - 0.05, y0 + 0.05), (x1 - 0.05, y1 - 0.05), (x0 + 0.05, y1 - 0.05)]
    K.band('trim', ol, zt - 0.48, zt - 0.27, 0.16)
    K.band('trim', ol, zt - 0.28, zt + 0.03, 0.3)
    rt = hr.randrange(5)
    w, d = x1 - x0, y1 - y0
    if hr.random() < 0.3:
        zr = roof_hip(f'rx{rt}', x0, y0, x1, y1, zt, pitch=24.0)
    else:
        along = 'x' if w >= d * 0.8 else 'y'
        zr = roof_gable(f'r{along}{rt}', x0, y0, x1, y1, zt, along, wall=role)
    if hr.random() < 0.55:
        cx, cy = x0 + w * hr.uniform(0.25, 0.75), (y0 + y1) / 2 + d * 0.18
        chimney(cx, cy, zr - 1.5, 2.2, role, f'rx{(rt + 1) % 5}')
    return zt


def fits(x0, y0, x1, y1, margin=STEP_IN + 0.4, rmax=REACH - 13.5):   # on the crag's top itself, behind the cliff's cap
    return all(look(SDA, x, y) > margin and math.hypot(x, y) < rmax for x in (x0, x1) for y in (y0, y1))


TAKEN = [(HX0 - 0.4, HX1 + 0.4, -17.0, -5.6), (5.0, 18.0, -6.0, 8.0)]


def free(x0, y0, x1, y1):
    return not any(x0 < b and a < x1 and y0 < d and c < y1 for a, b, c, d in TAKEN)


hr0 = random.Random(77)
# along the brink to the left of the hanging houses
for k, (x0, x1) in enumerate(((-32.6, -26.4), (-40.0, -33.4))):
    y0 = -17.0
    while not fits(x0, y0, x1, y0 + 7.4) and y0 < 4.0:
        y0 += 0.25
    if y0 < 4.0 and free(x0, y0, x1, y0 + 7.4):
        town_house(x0, y0, x1, y0 + 7.4, 3 + (k == 0), True, 400 + k)
        TAKEN.append((x0 - 0.2, x1 + 0.2, y0 - 0.2, y0 + 7.6))
# the rows stepping up behind
for row in range(1, 5):
    x = -46.0 + hr0.uniform(0.0, 1.5)
    prev_top, prev_x1 = None, None
    while x < 18.0:
        w = hr0.uniform(6.2, 8.6)
        y0 = -5.0 + 10.0 * (row - 1) + hr0.uniform(0.0, 0.5)
        y1 = y0 + hr0.uniform(6.8, 7.6)
        x0, x1 = x, x + w
        ok = fits(x0, y0, x1, y1) and free(x0, y0, x1, y1)
        if not ok:                                    # a narrow house to finish the row at the brink
            x1 = x + 4.6
            ok = fits(x0, y0, x1, y1) and free(x0, y0, x1, y1)
        if ok:
            gs = [height_m(xx, yy) for xx in (x0, x1) for yy in (y0, y1)]
            ok = max(gs) - min(gs) < 2.6
        if ok:
            nst = 3 if hr0.random() < 0.7 else 4
            west = prev_x1 is None or abs(prev_x1 - x0) > 0.05 or prev_top is None
            top = town_house(x0, y0, x1, y1, nst, west, 500 + 17 * row + int(x))
            TAKEN.append((x0, x1, y0, y1))
            prev_top, prev_x1 = top, x1
            x = x1
        else:
            prev_top, prev_x1 = None, None
            x += 1.5


stage('houses')
# ------------------------------------------------------------------ the San Pablo bridge
DZ = ZT + 0.35                                         # its deck
XG0, XG1 = 13.0, 41.0                                  # its girders' ends, on the abutments
HG, YG = 2.3, 1.7                                      # the girders' height, half their spacing
NP = 13
PAN = (XG1 - XG0) / NP


def coursed(x0, y0, x1, y1, z0, z1, taper=0.0, hc=0.56, seed=0):
    """Masonry of real blocks in courses round a core: each course's blocks in running bond, the joints pressed in."""
    br = random.Random(seed)
    n = max(1, int((z1 - z0) / hc))
    hc = (z1 - z0) / n
    cxm, cym = (x0 + x1) / 2, (y0 + y1) / 2
    for k in range(n):
        za, zb = z0 + k * hc, z0 + (k + 1) * hc
        g = taper * (za - z0) / max(z1 - z0, 1e-6)
        X0, X1, Y0, Y1 = x0 + g, x1 - g, y0 + g, y1 - g
        K.box('pierCore', X0 + 0.06, Y0 + 0.06, X1 - 0.06, Y1 - 0.06, za - 0.01, zb + 0.01)
        full_x = k % 2 == 0
        for side in ('S', 'N', 'W', 'E'):
            if side in ('S', 'N'):
                a0, a1 = (X0, X1) if full_x else (X0 + 0.36, X1 - 0.36)
            else:
                a0, a1 = (Y0 + 0.36, Y1 - 0.36) if full_x else (Y0, Y1)
            L = a1 - a0
            nb = max(1, round(L / br.uniform(0.85, 1.25)))
            cuts = [a0] + sorted(a0 + L * (i + br.uniform(-0.18, 0.18)) / nb for i in range(1, nb)) + [a1]
            for b0, b1 in zip(cuts, cuts[1:]):
                pr = br.uniform(0.0, 0.035)
                q0, q1 = b0 + 0.025, b1 - 0.025
                if side == 'S':
                    K.box('pier', q0, Y0 - pr, q1, Y0 + 0.36, za + 0.025, zb - 0.025)
                elif side == 'N':
                    K.box('pier', q0, Y1 - 0.36, q1, Y1 + pr, za + 0.025, zb - 0.025)
                elif side == 'W':
                    K.box('pier', X0 - pr, q0, X0 + 0.36, q1, za + 0.025, zb - 0.025)
                else:
                    K.box('pier', X1 - 0.36, q0, X1 + pr, q1, za + 0.025, zb - 0.025)


def pier(cx, half_x, half_y, top, seed):
    gs = [height_m(cx + sx * half_x, YB + sy * half_y) for sx in (-1, 1) for sy in (-1, 1)]
    zg = min(gs) - 0.5
    K.box('pier', cx - half_x - 0.55, YB - half_y - 0.55, cx + half_x + 0.55, YB + half_y + 0.55, zg - 0.3, max(gs) + 0.35)
    K.box('pier', cx - half_x - 0.28, YB - half_y - 0.28, cx + half_x + 0.28, YB + half_y + 0.28, max(gs) + 0.3, max(gs) + 0.8)
    coursed(cx - half_x, YB - half_y, cx + half_x, YB + half_y, max(gs) + 0.78, top - 0.55, taper=0.32, seed=seed)
    g = 0.32
    K.box('pier', cx - half_x + g - 0.3, YB - half_y + g - 0.3, cx + half_x - g + 0.3, YB + half_y - g + 0.3, top - 0.58, top - 0.18)
    K.box('pier', cx - half_x + g - 0.12, YB - half_y + g - 0.12, cx + half_x - g + 0.12, YB + half_y - g + 0.12, top - 0.2, top)
    for s in (-1, 1):                                 # the bearings under the girders
        K.box('girder', cx - 0.35, YB + s * YG - 0.25, cx + 0.35, YB + s * YG + 0.25, top - 0.02, DZ - 0.4)


PIERS = (22.0, 32.0)
for k, px in enumerate(PIERS):
    pier(px, 1.5, 2.3, DZ - 0.62, 300 + k)
# the abutments: on the crag's brink, and on the far crag by the convent, with steps down to its forecourt
coursed(12.4, YB - 2.5, 16.6, YB + 2.5, ZT - 1.6, DZ - 0.42, seed=310)
K.box('pave', 9.0, YB - 2.3, 12.6, YB + 2.3, ZT - 0.3, ZT + 0.18)
coursed(37.8, YB - 2.5, 41.5, YB + 2.5, ZK - 1.6, DZ - 0.42, seed=311)
K.box('pave', 37.7, YB - 2.6, 41.55, YB + 2.6, DZ - 0.44, DZ - 0.1)
for k in range(4):                                     # steps down to the forecourt, along the abutment's south face
    zz = DZ - 0.1 - 0.34 * (k + 1)
    K.box('pave', 38.2, YB - 2.6 - 0.42 * (k + 1), 41.2, YB - 2.6 - 0.42 * k + 0.02, zz - 0.4, zz + 0.34 + 0.001 * k)
for s in (-1, 1):
    yg = YB + s * YG
    K.box('girder', XG0, yg - 0.17, XG1, yg + 0.17, DZ - 0.42, DZ - 0.06)                 # the bottom chord
    K.box('girder', XG0, yg - 0.15, XG1, yg + 0.15, DZ + HG - 0.3, DZ + HG - 0.06)        # the top chord
    K.box('girder', XG0 - 0.05, yg - 0.22, XG1 + 0.05, yg + 0.22, DZ + HG - 0.1, DZ + HG)  # its cap plate
    for i in range(NP + 1):
        xi = XG0 + PAN * i
        K.box('girder', xi - 0.1, yg - 0.11, xi + 0.1, yg + 0.11, DZ - 0.1, DZ + HG - 0.26)
        for za, zb in ((DZ - 0.48, DZ + 0.26), (DZ + HG - 0.62, DZ + HG - 0.04)):          # gusset plates
            K.box('girder', xi - 0.34, yg + s * 0.18 - 0.02, xi + 0.34, yg + s * 0.18 + 0.02, za, zb)
    for i in range(2 * NP):                            # the lattice: two families of flat bars crossing, one each side of the web
        xa = XG0 + PAN * i / 2
        if xa + PAN <= XG1 + 1e-6:
            strut('girder', (xa, yg - 0.05, DZ - 0.12), (xa + PAN, yg - 0.05, DZ + HG - 0.24), 0.05, 0.13)
            strut('girder', (xa, yg + 0.05, DZ + HG - 0.24), (xa + PAN, yg + 0.05, DZ - 0.12), 0.05, 0.13)
    strut('girder', (XG0, yg, DZ + 1.15), (XG1, yg, DZ + 1.15), 0.08, 0.1)               # a middle rail
for i in range(NP + 1):                                # cross girders, stringers, bracing and the plank deck
    xi = XG0 + PAN * i
    K.box('girder', xi - 0.12, YB - YG - 0.05, xi + 0.12, YB + YG + 0.05, DZ - 0.64, DZ - 0.3)
    if i < NP:
        strut('girder', (xi, YB - YG + 0.1, DZ - 0.5), (xi + PAN, YB + YG - 0.1, DZ - 0.5), 0.08, 0.08)
        strut('girder', (xi, YB + YG - 0.1, DZ - 0.58), (xi + PAN, YB - YG + 0.1, DZ - 0.58), 0.08, 0.08)
for yy in (-0.85, 0.0, 0.85):
    K.box('girder', XG0, YB + yy - 0.08, XG1, YB + yy + 0.08, DZ - 0.32, DZ - 0.12)
K.box('deck', XG0 - 0.3, YB - YG + 0.1, XG1 + 0.3, YB + YG - 0.1, DZ - 0.13, DZ + 0.005)


# ------------------------------------------------------------------ the Convent of San Pablo (the Parador) on the far crag
PX0, PX1 = 41.6, 48.0
CY0, CY1 = -10.2, -4.4                                 # the church
VY1 = 10.0                                             # the convent's range runs back to here
ZP = ZK + 0.02
K.box('pave', 38.4, -15.6, 47.0, -10.15, ZK - 0.5, ZK + 0.02)
K.box('pave', 41.2, -10.3, 48.4, VY1 + 0.4, ZK - 0.5, ZK + 0.02)
# the convent's range: three storeys of windows to the gorge, a cornice, a hipped roof
ccols = []
L = VY1 - CY1
for i in range(5):
    uc = -L / 2 + L * (i + 0.5) / 5
    ops = [(uc, 1.1, ZP + 1.0, ZP + 2.6, 'round', 'win', {'frame': 'parTrim', 'b': 0.2})]
    ops += [(uc, 1.0, ZP + 3.4 * k + 0.9, ZP + 3.4 * k + 2.4, 'rect', 'shut' if (i + k) % 3 == 0 else 'win',
             {'frame': 'parTrim', 'b': 0.18, 'hood': 'cornice'}) for k in (1, 2)]
    ccols.append((uc - 0.9, uc + 0.9, ops))
block('par', PX0, CY1, PX1, VY1, ZK - 0.6, ZP + 10.4, 0.45, {'W': ccols})
olc = [(PX0 + 0.05, CY1 + 0.05), (PX1 - 0.05, CY1 + 0.05), (PX1 - 0.05, VY1 - 0.05), (PX0 + 0.05, VY1 - 0.05)]
K.band('parTrim', olc, ZK - 0.6, ZP + 0.6, 0.18)
K.cornice('parTrim', olc, ZP + 10.45, out=0.5, h=0.6)
roof_hip('rx3', PX0, CY1, PX1, VY1, ZP + 10.45, pitch=24.0)
# the church: its front of stone with pilasters, entablature, portal, window, the pediment, ball finials
CW = PX1 - PX0
ccx = (PX0 + PX1) / 2
front = [(0.0, 2.2, ZP + 0.05, ZP + 3.0, 'round', 'door', {'frame': 'parTrim', 'b': 0.36, 'proud': 0.14})]
front_cols = [(-1.3, 1.3, front + [(0.0, 1.2, ZP + 5.6, ZP + 7.4, 'round', 'win', {'frame': 'parTrim', 'b': 0.24, 'proud': 0.12})])]
block('parStone', PX0, CY0, PX1, CY1, ZK - 0.6, ZP + 12.0, 0.5, {'S': front_cols, 'W': [(-1.2, 1.2, [(0.0, 1.1, ZP + 7.0, ZP + 9.2, 'round', 'win', {'frame': 'parTrim', 'b': 0.2})])]})
for u in (-2.85, -1.75, 1.75, 2.85):                   # the pilasters, their bases and capitals
    K.relief('parTrim', ccx, CY0, 0.0, -1.0, -0.05, 0.26, rect(u - 0.3, ZP + 0.7, u + 0.3, ZP + 8.6))
    K.relief('parTrim', ccx, CY0, 0.0, -1.0, -0.05, 0.36, rect(u - 0.42, ZK - 0.1, u + 0.42, ZP + 0.72))
    K.relief('parTrim', ccx, CY0, 0.0, -1.0, -0.05, 0.38, rect(u - 0.42, ZP + 8.45, u + 0.42, ZP + 8.85))
K.relief('parTrim', ccx, CY0, 0.0, -1.0, -0.05, 0.4, rect(-CW / 2 - 0.05, ZP + 8.85, CW / 2 + 0.05, ZP + 9.35))
K.relief('parTrim', ccx, CY0, 0.0, -1.0, -0.05, 0.6, rect(-CW / 2 - 0.15, ZP + 9.3, CW / 2 + 0.15, ZP + 9.65))
for u in (-1.75, 1.75):
    K.relief('parTrim', ccx, CY0, 0.0, -1.0, -0.05, 0.22, rect(u - 0.26, ZP + 9.65, u + 0.26, ZP + 11.9))
K.relief('parTrim', ccx, CY0, 0.0, -1.0, -0.05, 0.5, rect(-CW / 2 - 0.1, ZP + 11.85, CW / 2 + 0.1, ZP + 12.25))
zrc = roof_gable('ry1', PX0, CY0, PX1, CY1 + 0.4, ZP + 12.0, 'y', pitch=24.0, ov=0.35, ovg=0.25, wall='parStone')
hw_ = CW / 2 + 0.35
zg0 = ZP + 12.0 - 0.05 - 0.35 * math.tan(math.radians(24.0))
K.relief('parTrim', ccx, CY0, 0.0, -1.0, -0.3, 0.5, [(-hw_, zg0 + 0.1), (hw_, zg0 + 0.1), (0.0, zrc + 0.25), ])
K.relief('parStone', ccx, CY0, 0.0, -1.0, -0.3, 0.25, [(-hw_ + 0.55, zg0 + 0.35), (hw_ - 0.55, zg0 + 0.35), (0.0, zrc - 0.05)])
FIN = []
for u, z in ((-CW / 2 + 0.1, ZP + 12.25), (CW / 2 - 0.1, ZP + 12.25), (0.0, zrc + 0.25)):
    K.box('parTrim', ccx + u - 0.25, CY0 - 0.3, ccx + u + 0.25, CY0 + 0.2, z - 0.05, z + 0.45)
    FIN.append((PL.p(ccx + u, CY0 - 0.05, z + 0.75), 0.36 * S, 1.0))
# the belfry tower at the church's corner: stone, string courses, its bells, a tiled pyramid with a ball and cross
TX0, TX1, TY0, TY1 = 38.9, 41.7, -11.3, -8.5
bel = lambda u: [(u, 1.3, ZP + 13.4, ZP + 15.6, 'round', 'bell', {'frame': 'parTrim'})]
tw_cols = {'S': [(-0.95, 0.95, [(0.0, 0.7, ZP + 6.5, ZP + 7.9, 'round', 'win', {'frame': 'parTrim', 'b': 0.16})] + bel(0.0))],
           'W': [(-0.95, 0.95, [(0.0, 0.7, ZP + 6.5, ZP + 7.9, 'round', 'win', {'frame': 'parTrim', 'b': 0.16})] + bel(0.0))]}
block('parStone', TX0, TY0, TX1, TY1, ZK - 0.6, ZP + 17.4, 0.5, tw_cols)
olt = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
for zz in (ZP + 5.0, ZP + 12.6):
    K.string_course('parTrim', olt, zz, out=0.2, h=0.35)
K.cornice('parTrim', olt, ZP + 17.8, out=0.45, h=0.55)
ztp = roof_pyramid('rx1', (TX0 + TX1) / 2, (TY0 + TY1) / 2, ZP + 17.75, (TX1 - TX0) / 2 + 0.45, 3.2)
FIN.append((PL.p((TX0 + TX1) / 2, (TY0 + TY1) / 2, ztp + 0.25), 0.3 * S, 1.0))
strut('iron', ((TX0 + TX1) / 2, (TY0 + TY1) / 2, ztp + 0.4), ((TX0 + TX1) / 2, (TY0 + TY1) / 2, ztp + 2.0), 0.1, 0.1)
strut('iron', ((TX0 + TX1) / 2 - 0.45, (TY0 + TY1) / 2, ztp + 1.45), ((TX0 + TX1) / 2 + 0.45, (TY0 + TY1) / 2, ztp + 1.45), 0.1, 0.1)
blob_cloud('paradorFinials', ROLES['parTrim'], FIN, subdivisions=2)


# ------------------------------------------------------------------ trees: poplars in groups along the water, willows, fruit trees, shrubs
def clear(x, y, r):
    """Room for a tree: on the gorge's floor, off the water, the path, the piers and the rim."""
    if math.hypot(x, y) + r > REACH - 2.5:
        return False
    sr = look(SDR, x, y)
    if abs(sr) < HW + 0.9 + 0.3 * r or HW + 3.4 < sr < HW + 5.8:
        return False
    if look(SDA, x, y) > -1.5 - 0.4 * r or look(SDB, x, y) > -1.5 - 0.4 * r:
        return False
    if any(abs(x - px) < 2.6 + r and abs(y - YB) < 3.4 + r for px in PIERS):
        return False
    return all(math.hypot(x - a, y - b) > 0.75 * (r + c) for a, b, c in PLANTED)


PLANTED = []
TRUNKS = []


def poplar(x, y, h, tone):
    """A poplar: one long narrow crown up a short trunk, a little leaning, its leaf masses swelling out of it."""
    z = height_m(x, y)
    r = h * 0.12
    base, top = z + h * 0.18, z + h
    TRUNKS.append((x, y, z - 0.3, base + 0.8, 0.22))
    pr = random.Random(int(x * 31 + y * 17))
    lx, ly = pr.uniform(-0.03, 0.03), pr.uniform(-0.03, 0.03)
    hc = top - base
    rc = r * 0.82
    zc = base + hc * 0.46
    CROWNS[tone].append((PL.p(x + lx * (zc - z), y + ly * (zc - z), zc), rc * S, 0.5 * hc / rc))
    n = pr.randint(9, 12)
    for k in range(n):
        f = (k + pr.uniform(0.2, 0.8)) / n
        zz = base + hc * (0.12 + 0.74 * f)
        q = (zz - zc) / (0.5 * hc)
        wc = rc * math.sqrt(max(0.0, 1.0 - q * q))     # the core's half width at this height
        w = r * (0.5 - 0.22 * f)
        a, o = pr.uniform(0.0, 2 * math.pi), max(0.0, wc - w * 0.55)
        CROWNS[tone].append((PL.p(x + o * math.cos(a) + lx * (zz - z), y + o * math.sin(a) + ly * (zz - z), zz), w * S, pr.uniform(1.2, 1.5)))
    PLANTED.append((x, y, r * 1.2))


def broadleaf(x, y, h, r, tone):
    z = height_m(x, y)
    cz = z + h - r * 0.8
    TRUNKS.append((x, y, z - 0.3, cz - 0.3 * r, 0.16 + 0.04 * r))
    pr = random.Random(int(x * 13 + y * 29))
    CROWNS[tone].append((PL.p(x, y, cz), r * S, 0.78))
    for _ in range(pr.randint(3, 5)):
        a, o = pr.uniform(0, 2 * math.pi), pr.uniform(0.45, 0.7) * r
        CROWNS[tone].append((PL.p(x + o * math.cos(a), y + o * math.sin(a), cz - pr.uniform(0.05, 0.35) * r), r * pr.uniform(0.45, 0.68) * S, 0.78))
    PLANTED.append((x, y, r))


tr = random.Random(2024)
for cx, cy, n, sp in ((-46.0, -21.0, 7, 7.0), (-38.0, -40.0, 3, 5.0), (-53.0, -4.0, 4, 4.0), (-50.0, 14.0, 3, 3.5), (25.5, 24.0, 8, 6.5), (-4.0, -45.0, 3, 4.0), (34.0, -33.0, 5, 6.0), (16.0, -44.0, 2, 3.0)):
    placed, tries = 0, 0
    while placed < n and tries < 400:
        tries += 1
        x, y = cx + tr.uniform(-sp, sp), cy + tr.uniform(-sp, sp)
        h = tr.uniform(12.0, 16.0)
        if clear(x, y, h * 0.15):
            poplar(x, y, h, tr.choice((POPLAR, POPLAR2, POPLAR3)))
            placed += 1
for k in range(60):                                    # willows and ash along the banks
    f = FR[tr.randrange(len(FR))]
    side = tr.choice((-1, 1))
    off = HW + tr.uniform(1.8, 3.2) if side < 0 else HW + tr.uniform(6.2, 8.0)
    x, y = f[0] + side * f[2] * off, f[1] + side * f[3] * off
    if -28.0 < x < 18.0 and y > -40.0:
        continue                                       # keep the view of the hanging houses open
    r = tr.uniform(2.0, 2.8)
    if clear(x, y, r):
        broadleaf(x, y, tr.uniform(6.0, 8.0), r, tr.choice((WILLOW, POPLAR2)))
for k in range(500):                                   # fruit trees in the huerta
    x, y = tr.uniform(-50.0, 20.0), tr.uniform(-56.0, -36.0)
    sr = look(SDR, x, y)
    if garden(x, y, sr, math.hypot(x, y)) is None or tr.random() < 0.45:
        continue
    r = tr.uniform(1.3, 1.8)
    if clear(x, y, r):
        broadleaf(x, y, tr.uniform(3.4, 4.4), r, tr.choice((WILLOW, POPLAR3, SHRUBD)))
    if sum(1 for p in PLANTED if p[2] < 2.0) > 34:
        break
for k in range(260):                                   # shrubs on the scree, the floor and the crags' tops
    x, y = tr.uniform(-55.0, 55.0), tr.uniform(-55.0, 55.0)
    r = tr.uniform(0.7, 1.3)
    if math.hypot(x, y) > REACH - 3.5:
        continue
    sa, sb = look(SDA, x, y), look(SDB, x, y)
    if -8.0 < sa < -0.6 or -8.0 < sb < -0.6:
        z = height_m(x, y)
        if any(abs(x - px) < 2.6 + r and abs(y - YB) < 3.4 + r for px in PIERS) or abs(look(SDR, x, y)) < HW + 1.0:
            continue
    elif sb > 6.0 and not in_rect(x, y, (37.5, 49.5, -16.5, 11.0)) and math.hypot(x, y) < REACH - 6.0:
        z = height_m(x, y)
    elif sa > 6.0 and math.hypot(x, y) > REACH - 15.0 and math.hypot(x, y) < REACH - 4.0:
        z = height_m(x, y)
    else:
        continue
    if any(math.hypot(x - a, y - b) < 0.7 * (r + c) for a, b, c in PLANTED):
        continue
    tone = tr.choice((SHRUB, SHRUBD, SHRUB, WILLOW))
    for _ in range(tr.randint(2, 3)):
        rr = r * tr.uniform(0.55, 0.85)
        CROWNS[tone].append((PL.p(x + tr.uniform(-0.5, 0.5) * r, y + tr.uniform(-0.5, 0.5) * r, z + rr * 0.5), rr * S, 0.72))
    PLANTED.append((x, y, r))
for k in range(900):                                   # scrub on the rock ledges where the town's terraces meet the brink
    x, y = tr.uniform(-48.0, 22.0), tr.uniform(-8.0, 40.0)
    sa = look(SDA, x, y)
    if not 4.6 < sa < 12.0 or town_rise(x, y) < 0.3 or math.hypot(x, y) > REACH - 4.0:
        continue
    if any(x0 - 0.6 < x < x1 + 0.6 and y0 - 0.6 < y < y1 + 0.6 for x0, x1, y0, y1 in TAKEN):
        continue
    r = tr.uniform(0.6, 1.2)
    if any(math.hypot(x - a_, y - b_) < 0.8 * (r + c_) for a_, b_, c_ in PLANTED):
        continue
    z = height_m(x, y)
    tone = tr.choice((SHRUB, SHRUBD, SHRUBD))
    for _ in range(tr.randint(2, 3)):
        rr = r * tr.uniform(0.55, 0.85)
        CROWNS[tone].append((PL.p(x + tr.uniform(-0.5, 0.5) * r, y + tr.uniform(-0.5, 0.5) * r, z + rr * 0.5), rr * S, 0.72))
    PLANTED.append((x, y, r))
for k in range(650):                                   # scrub and small holm oaks where the crag's top falls away behind the town
    a, rr_ = tr.uniform(0.0, 2.0 * math.pi), tr.uniform(REACH - 14.0, REACH - 4.0)
    x, y = rr_ * math.cos(a), rr_ * math.sin(a)
    if max(look(SDA, x, y), look(SDB, x, y)) < 5.0 or in_rect(x, y, (37.5, 48.5, -16.5, 11.0), 0.8) or \
            any(x0 - 1.0 < x < x1 + 1.0 and y0 - 1.0 < y < y1 + 1.0 for x0, x1, y0, y1 in TAKEN):
        continue
    r = tr.uniform(0.8, 1.6)
    if any(math.hypot(x - a_, y - b_) < 0.8 * (r + c_) for a_, b_, c_ in PLANTED):
        continue
    z = height_m(x, y)
    tone = tr.choice((SHRUB, SHRUBD, SHRUBD, WILLOW))
    for _ in range(tr.randint(2, 4)):
        rr = r * tr.uniform(0.5, 0.85)
        CROWNS[tone].append((PL.p(x + tr.uniform(-0.55, 0.55) * r, y + tr.uniform(-0.55, 0.55) * r, z + rr * 0.55), rr * S, 0.74))
    PLANTED.append((x, y, r))
for k, blobs in enumerate(CROWNS):
    if blobs:
        blob_cloud(f'crowns{k}', GREENS[k], blobs, subdivisions=2)
for x, y, z0, z1, rr in TRUNKS:
    K.solid('trunk', [(x + rr * math.cos(2 * math.pi * i / 7), y + rr * math.sin(2 * math.pi * i / 7)) for i in range(7)], z0, z1)


# ------------------------------------------------------------------ people
SPOTS = [(16.0, YB - 0.5, DZ), (22.5, YB + 0.6, DZ), (27.0, YB - 0.4, DZ), (33.5, YB + 0.5, DZ), (10.2, YB + 1.0, ZT + 0.18),
         (43.5, -13.0, ZK), (46.0, -14.2, ZK)]
for u in (40.0, 52.0, 70.0, 92.0, 100.0, 120.0):
    f = min(FR, key=lambda q: abs(q[4] - u))
    x, y = f[0] - f[2] * (HW + 4.6), f[1] - f[3] * (HW + 4.6)
    SPOTS.append((x, y, height_m(x, y)))
for x, y in ((-20.0, -44.0), (-30.0, -47.5)):
    SPOTS.append((x, y, height_m(x, y)))
K.people(SPOTS, PL.people_scale(1.5), seed=7071)

stage('trees')
K.build(ROLES, 'cu')
stage('build')

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    if ob.type == 'MESH':
        ob.matrix_world = R @ ob.matrix_world
if CROP_BOX:
    _sc = bpy.context.scene
    _sc.render.use_border = True
    _sc.render.use_crop_to_border = True
    _sc.render.border_min_x, _sc.render.border_min_y, _sc.render.border_max_x, _sc.render.border_max_y = map(float, CROP_BOX.split(','))
render('cuenca-hanging-houses')
