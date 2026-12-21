# Cahokia in the high-quality look (hq.py), the Mississippian city at its height, about 1100, as the
# site's museum and its painters show it: Monks Mound, the great earthwork, its clay terraces rising
# from the Grand Plaza (the broad first terrace across its south front, the lower west terrace, the
# main body, the summit platform), a log stair climbing the south face to the great building on the
# summit, its walls of plastered poles under a tall hipped roof of thatch, fenced round; houses of
# poles and thatch on the first terrace and on a smaller platform mound; a conical burial mound; on the
# grassed plaza the chunkey yard with its tall cedar pole and the players; trees beyond the precinct.
# Heights drawn half as tall again as they are.
# Run: blender -b --factory-startup -P cahokia.py -- cahokia-1024.png 1024 cahokia.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from mathutils.noise import noise

setup(base=False)
rng = random.Random(1050)
PL = Plan(1.0)                 # laid out in tile units: PL.p(x, y, z) is z above the base's top


def smoothstep(a, b, t):
    t = min(1.0, max(0.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def nz2(x, y, s, z=0.47):
    return noise(Vector((x * s, y * s, z)))


def plateau(x, y, cx, cy, hx, hy, top, w, rr=0.12, rough=0.006, courses=0):
    """A flat-topped earthwork: a rounded rectangle half hx by hy, its sides sloping over w with a
    clean break at its top and its foot, so each terrace reads as a step; with `courses`, the slope
    built up in that many courses of clay, each a riser and a narrow ledge, so the sides show their
    lines from far off (in shade on the risers, catching the light on the ledges)."""
    qx = abs(x - cx) - hx + rr
    qy = abs(y - cy) - hy + rr
    d = math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - rr + rough * nz2(x, y, 6)
    f = min(1.0, max(0.0, -d / w))
    if courses and f < 1.0:
        k = math.floor(f * courses)
        u = f * courses - k
        f = (k + smoothstep(0.28, 0.92, u)) / courses
    return top * f


MOUND = (0.05, 0.3)
SUMMIT = (MOUND[0] + 0.07, MOUND[1] + 0.5)


def mound(x, y):
    cx, cy = MOUND
    h = plateau(x, y, cx + 0.05, cy - 0.4, 0.76, 0.34, 0.15, 0.17, courses=3)          # the first terrace, across the south front
    h = max(h, plateau(x, y, cx - 0.81, cy + 0.15, 0.3, 0.38, 0.24, 0.2, courses=3))  # the west terrace
    h = max(h, plateau(x, y, cx + 0.07, cy + 0.24, 0.64, 0.52, 0.39, 0.27, courses=4))  # the main body
    h = max(h, plateau(x, y, SUMMIT[0], SUMMIT[1], 0.26, 0.2, 0.45, 0.06, 0.06, 0.003))   # the summit platform
    return h


CONE = (-0.8, -0.86, 0.2, 0.1)                                # a conical burial mound
PLATFORM = (0.74, -0.92, 0.18, 0.08)                          # a small platform mound with its house
YARD = (-0.05, -0.92, 0.33, 0.17)                             # the chunkey yard


def small_mounds(x, y):
    cx, cy, r, top = CONE
    d = math.hypot(x - cx, y - cy) / r
    h = top * max(0.0, 1.0 - d * d) ** 0.9
    cx, cy, r, top = PLATFORM
    return max(h, plateau(x, y, cx, cy, r * 0.8, r * 0.65, top, 0.07, 0.05, 0.006))


def H(x, y):
    return max(mound(x, y), small_mounds(x, y)) + 0.002 * nz2(x, y, 10)


def on_mound(x, y):
    return mound(x, y) > 0.004 or small_mounds(x, y) > 0.004


def in_yard(x, y):
    cx, cy, rx, ry = YARD
    return math.hypot((x - cx) / rx, (y - cy) / ry) < 1.0


STAIR_X = 0.13


def on_path(x, y):
    """The trodden path across the plaza from the chunkey yard to the foot of the stair."""
    return abs(x - STAIR_X - 0.15 * (y + 0.5)) < 0.03 and -0.78 < y < MOUND[1] - 0.72


# the mound's clay caps in their courses, packed earth on the terraces, grass creeping up its foot
M['clay'] = layered('moundClay', ['#a0764c', '#86603c', '#a77e53', '#7f5b3a', '#9a7148'], scale=13.0, distortion=0.25, detail=0.0, rough=0.9, bump=0.4, bump_scale=200)
M['packed'] = material('packedEarth', '#d8bf94', 0.92, vary='#ccb185', vary_scale=14, bump=0.3, bump_scale=260)
M['toe'] = material('slopeToe', '#6f5034', 0.92, vary='#634730', vary_scale=14, bump=0.3, bump_scale=200)
M['ledge'] = material('courseLedge', '#c7a271', 0.92, vary='#bb9667', vary_scale=14, bump=0.3, bump_scale=260)
M['tuft'] = material('moundGrass', '#7f9846', 0.88, vary='#8aa24e', vary_scale=9, bump=0.4, bump_scale=300)
M['plaza'] = material('plazaGrass', '#6ec246', 0.85, vary='#64b83e', vary_scale=6, bump=0.15, bump_scale=420)
M['yard'] = material('chunkeyYard', '#c9ab7f', 0.92, vary='#bd9e72', vary_scale=20, bump=0.25, bump_scale=300)
NAMES = ['plaza', 'clay', 'packed', 'tuft', 'yard', 'toe', 'ledge']
TOPS = (0.15, 0.24, 0.39, 0.45)                      # the terraces' own levels


def pick(z, nz, x, y):
    if in_yard(x, y) or (on_path(x, y) and z < 0.01):
        return NAMES.index('yard')
    if on_mound(x, y) and z > 0.004:
        if nz > 0.97:
            if any(abs(z - t) < 0.006 for t in TOPS):
                return NAMES.index('packed')              # the terraces' level tops, trodden hard
            return NAMES.index('ledge')                   # a course's ledge: a lighter line round the slope
        if nz > 0.9:
            return NAMES.index('toe')                     # the crease at a slope's foot, dark, so each step shows
        if z < 0.03 and nz2(x, y, 7) > 0.25:
            return NAMES.index('tuft')
        return NAMES.index('clay')
    return NAMES.index('plaza')


land = ground_tile(H, [M[n] for n in NAMES], pick, rings=460, segs=1380)

# ------------------------------------------------------------------ the buildings: walls of poles plastered with clay, hipped roofs of thatch
M['daub'] = banded(material('daubWall', '#d2b98f', 0.9, vary='#c5aa7f', vary_scale=30, bump=0.3, bump_scale=200), 'X', 140.0, strength=0.25)
M['thatch'] = banded(material('thatch', '#c69a4e', 0.95, vary='#b58a43', vary_scale=40, bump=0.6, bump_scale=500), 'Z', 120.0, strength=0.45)
M['thatchDark'] = material('thatchRidge', '#8f6a36', 0.95, bump=0.5, bump_scale=400)
M['door'] = material('doorway', '#3a2a1e', 0.9)
M['pole'] = material('cedarPole', '#8a4a2e', 0.7, vary='#7a3f27', vary_scale=40, bump=0.3, bump_scale=200)
M['log'] = material('poleLog', '#8a6a48', 0.8, vary='#7a5c3d', vary_scale=60, bump=0.4, bump_scale=300)


def building(name, cx, cy, w, d, wall, rise, z0, a=0.0, door=True):
    """A Mississippian building: walls of poles plastered with clay, a steep hipped roof of thatch
    hanging over them, a bundle along its ridge, a dark doorway on the long side facing south."""
    m = Matrix.Translation(PL.p(cx, cy, z0)) @ Matrix.Rotation(a, 4, 'Z')
    walls = bmesh.new()
    bmesh.ops.create_cube(walls, size=1.0, matrix=m @ Matrix.Translation((0, 0, wall / 2 - 0.004)) @ Matrix.Diagonal((w, d, wall + 0.008, 1)))
    finish(name + 'Walls', walls, M['daub'], smooth_sides=False)
    roof = bmesh.new()
    over = 0.18 * min(w, d)
    xa, xb, ya, yb = -w / 2 - over, w / 2 + over, -d / 2 - over, d / 2 + over
    r = abs((xb - xa) - (yb - ya)) / 2
    eave = [roof.verts.new(m @ Vector((px, py, wall - over * 0.35))) for px, py in ((xa, ya), (xb, ya), (xb, yb), (xa, yb))]
    ridge = [roof.verts.new(m @ Vector((px, py, wall + rise))) for px, py in ((-r, -0.002), (r, -0.002), (r, 0.002), (-r, 0.002))]
    add_prism(roof, eave, ridge)
    finish(name + 'Roof', roof, M['thatch'], smooth_sides=False)
    tube(name + 'RidgeBundle', M['thatchDark'], [tuple(m @ Vector((-r - 0.004, 0, wall + rise + 0.002))), tuple(m @ Vector((r + 0.004, 0, wall + rise + 0.002)))], min(w, d) * 0.06, 2)
    if door:
        dm = bmesh.new()
        bmesh.ops.create_cube(dm, size=1.0, matrix=m @ Matrix.Translation((0, -d / 2 - 0.001, wall * 0.36)) @ Matrix.Diagonal((w * 0.14, 0.004, wall * 0.72, 1)))
        finish(name + 'Door', dm, M['door'], smooth_sides=False)


# the great building on the summit, fenced round
sx, sy = SUMMIT
sz = mound(sx, sy)
building('summitTemple', sx, sy, 0.27, 0.13, 0.06, 0.15, sz)
posts = bmesh.new()
FX, FY = 0.19, 0.125
for (xa, ya), (xb, yb) in zip([(-FX, -FY), (FX, -FY), (FX, FY), (-FX, FY)], [(FX, -FY), (FX, FY), (-FX, FY), (-FX, -FY)]):
    L = math.hypot(xb - xa, yb - ya)
    k = int(L / 0.011)
    for i in range(k):
        t = i / k
        px, py = sx + xa + (xb - xa) * t, sy + ya + (yb - ya) * t
        if ya == -FY and yb == -FY and abs(px - sx) < 0.03:         # the gate, facing the stair
            continue
        h = 0.04 * rng.uniform(0.92, 1.05)
        bmesh.ops.create_cone(posts, cap_ends=True, cap_tris=False, segments=6, radius1=0.0045, radius2=0.0045, depth=h,
                              matrix=Matrix.Translation(PL.p(px, py, mound(px, py) + h / 2 - 0.004)))
        bmesh.ops.create_cone(posts, cap_ends=True, cap_tris=False, segments=6, radius1=0.0045, radius2=0.0, depth=0.008,
                              matrix=Matrix.Translation(PL.p(px, py, mound(px, py) + h)))
finish('summitFence', posts, M['log'], smooth_sides=True)

# houses on the first terrace, the west terrace and the platform mound
for k, (x, y, w, d, a) in enumerate([(-0.42, -0.2, 0.11, 0.075, 0.08), (0.5, -0.18, 0.1, 0.07, -0.05), (-0.78, 0.5, 0.1, 0.07, 0.1),
                                     (-0.74, 0.2, 0.08, 0.06, -0.12)]):
    building(f'terraceHouse{k}', x, y, w, d, 0.032, 0.05, mound(x, y), a)
building('platformHouse', PLATFORM[0], PLATFORM[1], 0.12, 0.08, 0.036, 0.06, small_mounds(PLATFORM[0], PLATFORM[1]), 0.0)
# a cluster of houses at the plaza's west edge, and their cooking smoke
for k, (x, y, a) in enumerate([(-1.18, -0.42, 0.4), (-1.02, -0.62, 0.2), (-1.3, -0.18, 0.6), (-1.12, -0.05, 0.9)]):
    building(f'plazaHouse{k}', x, y, 0.085, 0.06, 0.03, 0.045, 0.0, a)
M['smoke'] = material('hearthSmoke', '#dcdedf', 0.95, sss=0.1)
SMOKE = []
for x, y in ((-1.08, -0.5), (0.62, -0.05)):
    for k in range(3):                                   # a thin wisp, drifting and spreading as it rises
        t = k / 2.0
        SMOKE.append(((x + 0.07 * t, y + 0.02 * t, G + 0.075 + 0.05 * t), 0.014 + 0.016 * t, 0.5))
blob_cloud('hearthSmoke', M['smoke'], SMOKE, subdivisions=2)

# ------------------------------------------------------------------ the log stair up the south face
logs = bmesh.new()
W = 0.05
ys = []
y = MOUND[1] - 0.78
while y < MOUND[1] + 0.12:
    ys.append((y, H(STAIR_X, y)))
    y += 0.014
for (ya, za), (yb, zb) in zip(ys, ys[1:]):
    if max(za, zb) < 0.006 or abs(zb - za) < 0.002:
        continue
    zt = max(za, zb) + 0.004
    bmesh.ops.create_cone(logs, cap_ends=True, cap_tris=False, segments=8, radius1=0.0045, radius2=0.0045, depth=W,
                          matrix=Matrix.Translation(PL.p(STAIR_X, yb - 0.003, zt - 0.003)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
finish('stairLogs', logs, M['log'], smooth_sides=True)
for j, (yy, zz) in enumerate(ys[5::8]):
    if zz > 0.01:
        person(f'climber{j}', STAIR_X + rng.uniform(-0.015, 0.015), yy, math.pi / 2 if j % 2 else -math.pi / 2, ['red', 'blue', 'yellow', 'white', 'green'][j % 5], scale=0.55, z=G + zz + 0.004)

# ------------------------------------------------------------------ the chunkey yard: the tall cedar pole and the players
cx, cy = YARD[0], YARD[1]
cylinder('chunkeyPole', M['pole'], 0.008, 0.3, (cx, cy, G - 0.004), segs=12, r2=0.006)
for k in range(3):
    cylinder(f'poleBand{k}', M['white'], 0.0085, 0.008, (cx, cy, G + 0.08 + k * 0.07), segs=12)
for k in range(10):
    a = rng.uniform(0, 6.3)
    d = rng.uniform(0.35, 0.85)
    x, y = cx + d * YARD[2] * math.cos(a), cy + d * YARD[3] * math.sin(a)
    person(f'player{k}', x, y, rng.uniform(0, 6.3), ['red', 'yellow', 'white', 'blue', 'green'][k % 5], scale=0.55, z=G)
for k in range(10):
    x, y = rng.uniform(-0.7, 0.7), rng.uniform(-1.25, -0.55)
    if math.hypot(x, y) < 1.35 and not in_yard(x, y) and not on_mound(x, y):
        person(f'plaza{k}', x, y, rng.uniform(0, 6.3), ['red', 'blue', 'yellow', 'white', 'green'][k % 5], scale=0.55, z=G)

# ------------------------------------------------------------------ trees beyond the precinct, at the back and round to the east
TREES, trunks = [], bmesh.new()
for k in range(170):
    a = rng.uniform(-0.75, 2.6)
    r = rng.uniform(1.2, 1.4)
    x, y = r * math.cos(a), r * math.sin(a)
    if on_mound(x, y) or math.hypot(x - PLATFORM[0], y - PLATFORM[1]) < 0.3:
        continue
    h = rng.uniform(0.1, 0.15)
    bmesh.ops.create_cone(trunks, cap_ends=True, cap_tris=False, segments=6, radius1=0.006, radius2=0.004, depth=h * 0.6, matrix=Matrix.Translation((x, y, G + h * 0.3)))
    for j in range(4):
        b = rng.uniform(0, 6.3)
        TREES.append(((x + 0.018 * math.cos(b), y + 0.018 * math.sin(b), G + h * rng.uniform(0.7, 0.9)), rng.uniform(0.03, 0.042), 0.8))
finish('treeTrunks', trunks, M['trunk'], smooth_sides=False)
blob_cloud('treeCrowns', M['leafDark'], TREES[::2], subdivisions=2)
blob_cloud('treeCrownsLight', M['leaf'], TREES[1::2], subdivisions=2)
render('cahokia')
