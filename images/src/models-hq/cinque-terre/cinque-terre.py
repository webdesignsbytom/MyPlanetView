# Cinque Terre in the high-quality look (hq.py), laid out in metres: Manarola, the village most
# pictured of the five: its tall, narrow tower houses in ochre, red, pink and yellow, with green shutters
# and grey slate roofs, packed onto the dark rock spur that runs down into the Ligurian Sea, the little
# cove on its left with the boat ramp and the fishermen's gozzi pulled up on it, San Lorenzo and its
# bell tower at the top of the village, and behind, the hills cut into dry-stone terraces of vines.
# Run: blender -b --factory-startup -P cinque-terre.py -- cinque-terre-1024.png 1024 cinque-terre.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='water')
rng = random.Random(1338)
M['ctSea'] = material('ligurianSea', '#2a7fa6', 0.05, vary='#3590b4', vary_scale=3, coat=0.7, bump=0.06, bump_scale=40)
bpy.data.objects['turf'].data.materials[0] = M['ctSea']
M['ctRock'] = material('ctRock', '#5f564e', 0.9, vary='#4f4740', vary_scale=10, bump=0.6, bump_scale=60)
M['ctVine'] = material('ctVine', '#7a9a45', 0.85, vary='#6b8a3b', vary_scale=18, bump=0.3, bump_scale=300)
M['ctWall'] = material('ctWall', '#8f8a74', 0.9, vary='#7f7b66', vary_scale=30, bump=0.5, bump_scale=400)
M['ctScrub'] = material('ctScrub', '#4d6e3a', 0.9, vary='#425f32', vary_scale=14, bump=0.4, bump_scale=200)
M['ctPave'] = material('ctPave', '#a39787', 0.8, vary='#958977', vary_scale=40, bump=0.2, bump_scale=300)
M['ctSlate'] = material('ctSlate', '#6d7078', 0.6, vary='#5f626a', vary_scale=20, bump=0.15, bump_scale=200)
M['ctShutter'] = material('ctShutter', '#3e6b4c', 0.6)
M['ctDark'] = material('ctDark', '#2e2a28', 0.7)
M['ctChurch'] = material('ctChurch', '#c9c2b6', 0.7, vary='#bab2a5', vary_scale=20, bump=0.2, bump_scale=200)
M['ctVines'] = material('ctVines', '#557d2f', 0.85, vary='#4a6e28', vary_scale=20, bump=0.4, bump_scale=90)
COLOURS = [material(f'ctHouse{k}', c, 0.8, vary=c, vary_scale=30) for k, c in
           enumerate(('#e7ad3f', '#d6694a', '#e98d78', '#f0d27f', '#c4523f', '#ecd2a6', '#e5a35a', '#b9c98c', '#f2c35e', '#dd8a5e'))]

S = 0.020               # metres to the tile's units
CX0, CY0 = -4.0, -6.0
SEA = G + 0.002


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def to_m(xs, ys):
    return xs / S + CX0, ys / S + CY0


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def coast(x):
    """The coastline's y at x: a cliffy shore, the spur running out to sea, the cove beside it."""
    y = -18.0 + 2.5 * math.sin(0.09 * x + 1.0) + 1.5 * math.sin(0.23 * x)
    if abs(x - 6.0) < 16.0:                                   # the spur
        y = min(y, -58.0 + 40.0 * ((x - 6.0) / 16.0) ** 2)
    if -37.0 < x < -13.0:                                     # the cove, cut in beside it
        y = max(y, -3.0 - 15.0 * ((x + 25.0) / 12.0) ** 2)
    return y


def cove(x, y):
    return math.exp(-((x + 25.0) / 9.0) ** 2) * smooth((y + 20.0) / 12.0) * smooth((60.0 - y) / 30.0)


def Hm(x, y):
    """The ground in metres above the sea."""
    d = y - coast(x)
    if d <= 0.0:
        return 0.0
    spur = smooth(1.0 - abs(x - 6.0) / 22.0)
    top = 16.0 + 4.0 * math.sin(0.07 * x) - 13.0 * math.exp(-((x + 25.0) / 11.0) ** 2) * smooth((15.0 - y) / 25.0)
    cliff = top * smooth(d / (4.0 + 3.0 * (1 - spur)))
    rise = 0.3 * max(0.0, y + 40.0) * spur + (0.38 * max(0.0, y + 10.0)) * (1 - spur)
    rise += 0.0012 * max(0.0, y - 20.0) ** 2
    rise -= 9.0 * cove(x, y)                                  # the valley the main street runs up
    return max(0.6, cliff + rise * smooth(d / 8.0))


def village(x, y):
    """How far (0 to 1) a point is in the village rather than the vineyards."""
    on_spur = smooth((24.0 - abs(x - 6.0)) / 6.0) * smooth((36.0 - y) / 8.0)
    in_valley = smooth((14.0 - abs(x + 23.0)) / 5.0) * smooth((26.0 - y) / 8.0)
    return max(on_spur, in_valley)


STEP = 3.2


def terraced(h):
    t = h / STEP
    f = t - math.floor(t)
    return STEP * (math.floor(t) + smooth((f - 0.84) / 0.16))


def Hfinal(x, y):
    h = Hm(x, y)
    v = village(x, y)
    if h > 6.0 and v < 1.0:
        h = h * v + terraced(h) * (1 - v)
    return h


def Hs(xs, ys):
    r = math.hypot(xs, ys)
    rim = smooth((PLINTH_R * 0.995 - r) / 0.1)
    x, y = to_m(xs, ys)
    return Hfinal(x, y) * S * rim


def pick(z, nz, xs, ys):
    x, y = to_m(xs, ys)
    zm = z / S
    if zm < 0.3:
        return 0
    d = y - coast(x)
    if d < 9.0 and (nz < 0.75 or zm < 12.0) and village(x, y) < 0.98 or (d < 6.0 and nz < 0.8):
        return 1
    if village(x, y) > 0.6:
        return 5 if nz < 0.6 else 4
    if abs(x) > 48.0 and nz < 0.7:
        return 5
    return 2 if nz > 0.82 else 3


ground = terrain('coast', Hs, [M['ctSea'], M['ctRock'], M['ctVine'], M['ctWall'], M['ctPave'], M['ctScrub']], pick, rings=260, segs=640)
slab('sea', M['ctSea'], [(-2, -2), (2, -2), (2, 2), (-2, 2)], G - 0.004, SEA + 0.004, margin=0.02)


def GZ(x, y):
    """The ground's height in metres at a point given in metres."""
    xs, ys = (x - CX0) * S, (y - CY0) * S
    return Hs(xs, ys) / S


BEFORE = set(bpy.data.objects)
# the vines on the terraces' treads
vines = [((p.x, p.y, p.z + 1.1 * S), rng.uniform(1.0, 1.35) * S, 1.25)
         for p in scatter_on(ground, 40000, (-1.5, 1.5, -1.5, 1.5), lambda p, m: m == 2 and math.hypot(p.x, p.y) < 1.43, seed=9)]
blob_cloud('vines', M['ctVines'], vines, subdivisions=1)

# ------------------------------------------------------------------ the tower houses
WALLS = {k: bmesh.new() for k in range(len(COLOURS))}
SHUT, DARK = [], []
CHURCH = (10.0, 36.0)
TOWER = (-2.0, 31.0)
placed = []


def house(x, y, w, d, h, colour):
    corners = [(x - w / 2, y - d / 2), (x + w / 2, y - d / 2), (x + w / 2, y + d / 2), (x - w / 2, y + d / 2), (x, y)]
    zs = [GZ(cx, cy) for cx, cy in corners]
    z0, top = min(zs) - 1.0, max(zs) + h
    prism_ = WALLS[colour]
    lo = [P(cx, cy, z0) for cx, cy in corners[:4]]
    hi = [P(cx, cy, top) for cx, cy in corners[:4]]
    add_prism(prism_, [prism_.verts.new(v) for v in lo], [prism_.verts.new(v) for v in hi])
    hip_roof(f'roof{len(placed)}', M['ctSlate'], P(x, y, 0).x, P(x, y, 0).y, G + top * S, w * S, d * S, min(w, d) * 0.28 * S, over=0.35 * S)
    front = GZ(x, y - d / 2)
    rows = int((top - front - 2.0) / 3.0)
    for r_ in range(rows):
        z = front + 1.6 + r_ * 3.0
        cols = (-w * 0.24, w * 0.24) if w > 6.5 else (0.0,)
        for u in cols:
            spec = (*P(x + u, y - d / 2, z).to_tuple()[:2], G + z * S, 1.05 * S, 1.55 * S, (0, -1), 'rect')
            (SHUT if rng.random() < 0.72 else DARK).append(spec)
    for side in (-1, 1):                                      # a column of windows down each side too
        for r_ in range(rows):
            z = front + 1.6 + r_ * 3.0
            if GZ(x + side * w / 2, y) + 1.0 > z:
                continue
            spec = (*P(x + side * w / 2, y - d * 0.15, z).to_tuple()[:2], G + z * S, 1.0 * S, 1.5 * S, (side, 0), 'rect')
            (SHUT if rng.random() < 0.6 else DARK).append(spec)
    placed.append((x, y, w, d))


def free(x, y, w, d):
    for px, py, pw, pd in placed:
        if abs(px - x) < (pw + w) / 2 - 0.4 and abs(py - y) < (pd + d) / 2 - 0.4:
            return False
    for cx, cy, r in ((CHURCH[0], CHURCH[1], 14.0), (TOWER[0], TOWER[1], 5.0)):
        if abs(x - cx) < r + w / 2 and abs(y - cy) < r + d / 2:
            return False
    return True


# the spur: rows of houses stepping up from the cliff's edge
for gy in range(28):
    y = -52.0 + gy * 3.3
    for gx in range(-8, 9):
        x = 6.0 + gx * 3.6 + rng.uniform(-1.0, 1.0)
        w, d = rng.uniform(6.0, 8.4), rng.uniform(7.0, 9.5)
        yy = y + rng.uniform(-1.2, 1.2)
        if coast(x - w / 2) > yy - d / 2 - 2.5 or coast(x + w / 2) > yy - d / 2 - 2.5:
            continue
        if village(x, yy) < 0.85 or not free(x, yy, w, d):
            continue
        house(x, yy, w, d, rng.uniform(11.0, 18.0), rng.randrange(len(COLOURS)))
# the valley's houses along the main street above the cove
for gy in range(9):
    y = -6.0 + gy * 4.0
    for side in (-1, 1):
        x = -24.5 + side * rng.uniform(6.2, 7.6)
        w, d = rng.uniform(6.0, 7.4), rng.uniform(6.6, 8.0)
        if village(x, y) < 0.85 or not free(x, y, w, d):
            continue
        house(x, y, w, d, rng.uniform(12.0, 17.0), rng.randrange(len(COLOURS)))

for k, bm in WALLS.items():
    finish(f'houses{k}', bm, COLOURS[k], smooth_sides=False)
windows('shutters', M['ctShutter'], SHUT, depth=0.35 * S)
windows('openwindows', M['ctDark'], DARK, depth=0.35 * S)

# ------------------------------------------------------------------ San Lorenzo and its bell tower
cx, cy = CHURCH
z0 = min(GZ(cx + u, cy + v) for u in (-5, 5) for v in (-11, 11)) - 1.0
bm = bmesh.new()
add_prism(bm, [bm.verts.new(P(cx + u, cy + v, z0)) for u, v in ((-5, -11), (5, -11), (5, 11), (-5, 11))],
          [bm.verts.new(P(cx + u, cy + v, z0 + 15.0)) for u, v in ((-5, -11), (5, -11), (5, 11), (-5, 11))])
finish('church', bm, M['ctChurch'], smooth_sides=False)
gable_roof('churchroof', M['ctSlate'], P(cx - 5.6, 0, 0).x, P(cx + 5.6, 0, 0).x, P(0, cy - 11.4, 0).y, P(0, cy + 11.4, 0).y, G + (z0 + 15.0) * S, 4.2 * S, over=0.1 * S, along='y')
bm = bmesh.new()                                                # the façade's gable
add_prism(bm, [bm.verts.new(P(cx + u, cy - 11.25, z0 + 15.0 + v)) for u, v in ((-5, 0), (5, 0), (0, 4.4))],
          [bm.verts.new(P(cx + u, cy - 10.6, z0 + 15.0 + v)) for u, v in ((-5, 0), (5, 0), (0, 4.4))])
finish('churchgable', bm, M['ctChurch'], smooth_sides=False)
cylinder('rose', M['ctDark'], 1.5 * S, 0.3 * S, (0, 0, 0), segs=24, matrix=Matrix.Translation(P(cx, cy - 11.1, z0 + 11.0)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
cylinder('roseframe', M['whiteStone'], 1.9 * S, 0.25 * S, (0, 0, 0), segs=24, matrix=Matrix.Translation(P(cx, cy - 11.05, z0 + 11.0)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
windows('churchdoor', M['door'], [(*P(cx, cy - 11.0, 0).to_tuple()[:2], G + z0 * S + 1.0 * S, 2.4 * S, 4.6 * S, (0, -1), 'round')], depth=0.4 * S)
tx, ty = TOWER
tz = GZ(tx, ty) - 1.0
bm = bmesh.new()
add_prism(bm, [bm.verts.new(P(tx + u, ty + v, tz)) for u, v in ((-2.3, -2.3), (2.3, -2.3), (2.3, 2.3), (-2.3, 2.3))],
          [bm.verts.new(P(tx + u, ty + v, tz + 20.0)) for u, v in ((-2.3, -2.3), (2.3, -2.3), (2.3, 2.3), (-2.3, 2.3))])
finish('belltower', bm, M['whiteStone'], smooth_sides=False)
pyramid('belltop', M['ctSlate'], P(tx, ty, 0).x, P(tx, ty, 0).y, G + (tz + 20.0) * S, 5.2 * S, 4.4 * S)
windows('belfry', M['ctDark'], [(*P(tx + ox, ty + oy, 0).to_tuple()[:2], G + (tz + 15.0) * S, 1.4 * S, 2.8 * S, n, 'round')
                                for ox, oy, n in ((0, -2.3, (0, -1)), (-2.3, 0, (-1, 0)), (2.3, 0, (1, 0)), (0, 2.3, (0, 1)))], depth=0.3 * S)

# ------------------------------------------------------------------ the cove: the boat ramp and the gozzi
ramp = [P(x, y, 0).to_2d() for x, y in ((-30.0, -16.0), (-20.0, -16.0), (-19.0, -4.0), (-31.0, -4.0))]
bm = bmesh.new()
lo = [bm.verts.new((v.x, v.y, G + GZ(*to_m(v.x, v.y)) * S - 0.6 * S)) for v in ramp]
hi = [bm.verts.new((v.x, v.y, G + max(0.5, GZ(*to_m(v.x, v.y))) * S + 0.12 * S)) for v in ramp]
add_prism(bm, lo, hi)
finish('ramp', bm, M['ctPave'], smooth_sides=False)
HULLS = ('red', 'blue', 'white', 'yellow', 'green', 'blue', 'red', 'white')


def gozzo(k, x, y, ang, z=None):
    z = GZ(x, y) + 0.1 if z is None else z
    m = Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(ang, 4, 'Z')
    lathe(f'gozzo{k}', M[HULLS[k % len(HULLS)]], [(0.0, 0.0), (0.55 * S, 0.12 * S), (0.92 * S, 0.5 * S), (1.0 * S, 0.9 * S)], (0, 0, 0), segs=24, matrix=m, sx=2.6, sy=0.95, smooth=True)
    lathe(f'gozzoin{k}', M['wood'], [(0.85 * S, 0.0), (0.0, 0.0)], (0, 0, 0.86 * S), segs=24, matrix=m, sx=2.6, sy=0.95)


for k, (x, y, a) in enumerate(((-28.5, -8.0, 75), (-25.5, -7.0, 88), (-22.0, -8.5, 100), (-27.0, -12.5, 80), (-23.5, -13.0, 95))):
    gozzo(k, x, y, math.radians(a))
for k, (x, y, a) in enumerate(((-30.0, -26.0, 30), (-21.0, -30.0, -20), (-6.0, -66.0, 60), (24.0, -58.0, -30)), start=5):
    gozzo(k, x, y, math.radians(a), z=-0.35)

# ------------------------------------------------------------------ people on the ramp and the rocks
SC = 1.75 * S / 0.075 * 1.5
for k, (x, y) in enumerate(((-26.0, -10.0), (-24.0, -14.5), (-21.0, -11.0), (-29.0, -6.0), (-23.0, -5.0), (-18.0, 4.0), (-27.0, 6.0), (14.0, -40.0), (17.0, -37.0), (12.0, -44.0))):
    q = P(x, y, GZ(x, y) + 0.1)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE | {ground}:
    ob.matrix_world = R @ ob.matrix_world
for ob in bpy.data.objects:
    if ob.name.startswith('sea'):
        ob.matrix_world = R @ ob.matrix_world
render('cinque-terre')
