# Quiriguá in Guatemala, in the high-quality look (hq.py, parts.py), laid out in metres: the Maya city in
# the Motagua valley, its Great Plaza lawn with the tall sandstone stelae, the tallest the Maya ever
# raised, drawn as plain tall slabs with low relief panels of glyph blocks and medallions framed in a
# raised border (no figures), each on its stone footing under its thatched shelter on four posts; the
# zoomorph boulders, rounded carved stones with their bands and bosses; behind them the acropolis, its
# stepped platforms of cut stone with their stairs and grassed tops and the low walls of its rooms; the
# visitors' gravel paths, and the tropical trees and cohune palms kept back at the sides. The ground is
# one piece with the base.
# Run: blender -b --factory-startup -P quirigua.py -- quirigua-1024.png 1024 quirigua.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(775)
PL = Plan(0.072, origin=(0.0, 2.0))
S = PL.S
M['qgStela'] = cavity(material('qgStela', '#958470', 0.9, vary='#8a7965', vary_scale=30, bump=0.4, bump_scale=220), 0.025, 0.45)
M['qgCarve'] = cavity(material('qgCarve', '#a8977f', 0.88, vary='#9d8c74', vary_scale=30, bump=0.3, bump_scale=260), 0.025, 0.45)
M['qgFooting'] = cavity(material('qgFooting', '#9d9789', 0.9, vary='#938d80', vary_scale=20, bump=0.3, bump_scale=200), 0.02, 0.5)
M['qgStone'] = cavity(masonry('qgStone', '#8f8678', '#7a7266', scale=1.0 / (0.5 * S), rough=0.9, vary='#857c6e'), 0.02, 0.5)
M['qgZoo'] = cavity(material('qgZoo', '#8e7f6b', 0.9, vary='#827360', vary_scale=24, bump=0.6, bump_scale=140), 0.03, 0.45)
M['qgThatch'] = banded(thatch('qgThatch', '#c4a86c', '#8f7547', scale=1.0 / (0.06 * S), streak=10.0), 'Z', 0.314 / (0.32 * S), strength=0.8, profile='SAW')
M['qgKnot'] = thatch('qgKnot', '#a88d58', '#7d6640', scale=1.0 / (0.05 * S), streak=6.0)
M['qgWood'] = material('qgWood', '#5e4a37', 0.85, vary='#55422f', vary_scale=20)
M['palm'] = material('qgPalm', '#4d8a3a', 0.8, vary='#437b32', vary_scale=8)
M['trunk'] = material('qgPalmTrunk', '#857058', 0.9, vary='#786450', vary_scale=10, bump=0.4, bump_scale=150)
M['qgTree'] = material('qgTree', '#3b7434', 0.85, vary='#47823e', vary_scale=8, bump=0.3, bump_scale=90)
M['qgTreeLight'] = material('qgTreeLight', '#4a8a3c', 0.85, vary='#559545', vary_scale=8, bump=0.3, bump_scale=90)
M['qgTrunk'] = material('qgTrunk', '#8a8174', 0.9, vary='#7d7468', vary_scale=10)
M['qgShrub'] = material('qgShrub', '#557f38', 0.85, vary='#4a7231', vary_scale=10, bump=0.4, bump_scale=120)

M['qgGrass'] = material('qgGrass', '#77a64a', 0.92, vary='#6c9b43', vary_scale=2.5, bump=0.2, bump_scale=420)
M['qgGravel'] = material('qgGravel', '#cfc4aa', 0.92, vary='#c4b99f', vary_scale=24, bump=0.4, bump_scale=400)
M['qgTopGrass'] = material('qgTopGrass', '#6f9d44', 0.9, vary='#64913d', vary_scale=8, bump=0.3, bump_scale=200)

STELAE = [(0.0, -2.0, 1.9, 1.5, 9.0), (-7.5, 0.5, 1.6, 1.2, 6.8), (6.8, 1.5, 1.6, 1.2, 7.4), (-2.5, -9.0, 1.6, 1.2, 7.0), (7.5, -8.5, 1.5, 1.1, 6.2), (-9.5, -10.0, 1.5, 1.1, 6.4)]
PATHS = [[(3.5, -23.0), (3.5, 3.5), (0.0, 5.6)], [(3.5, -5.4), (-12.0, -5.4)]]


def path_distance(x, y):
    best = 1e9
    for path in PATHS:
        for (ax, ay), (bx, by) in zip(path, path[1:]):
            dx, dy = bx - ax, by - ay
            t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
            best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


NAMES = ['qgGrass', 'qgGravel']


def pick(z, nz, x, y):
    return 1 if path_distance(x / S + PL.ox, y / S + PL.oy) < 1.0 else 0


land = ground_tile(lambda x, y: 0.0, [M[n] for n in NAMES], pick, rings=300, segs=900)
K = Kit(PL)


def frustum(role, lower, z0, upper, z1):
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(x, y, z0)) for x, y in lower], [bm.verts.new(PL.p(x, y, z1)) for x, y in upper])


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def disc(cx, cz, r, n=16):
    return [(cx + r * math.cos(2 * math.pi * k / n), cz + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def glyphs(x, y, nx, ny, u0, u1, z0, z1, cols):
    """A panel of glyph blocks in low relief: the panel's raised ground and its grid of squared blocks."""
    K.relief('carve', x, y, nx, ny, -0.02, 0.03, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])
    bw = (u1 - u0 - 0.1) / cols
    rows = max(1, int((z1 - z0 - 0.1) / 0.42))
    bh = (z1 - z0 - 0.1) / rows
    for i in range(cols):
        for j in range(rows):
            a, b = u0 + 0.05 + i * bw + 0.05, u0 + 0.05 + (i + 1) * bw - 0.05
            c, d = z0 + 0.05 + j * bh + 0.05, z0 + 0.05 + (j + 1) * bh - 0.05
            K.relief('carve', x, y, nx, ny, 0.0, 0.08, [(a, c + 0.04), (a + 0.04, c), (b - 0.04, c), (b, c + 0.04), (b, d - 0.04), (b - 0.04, d), (a + 0.04, d), (a, d - 0.04)])


def stela(x, y, w, d, h):
    """A stela: a tall sandstone slab on its footing, its top dressed down, a raised border round each
    face it shows, and in it low relief panels of glyph blocks and a medallion."""
    K.box('footing', x - w / 2 - 0.5, y - d / 2 - 0.5, x + w / 2 + 0.5, y + d / 2 + 0.5, -0.2, 0.25)
    K.box('stela', x - w / 2, y - d / 2, x + w / 2, y + d / 2, 0.0, h)
    frustum('stela', rect(x - w / 2, y - d / 2, x + w / 2, y + d / 2), h, rect(x - w / 2 + 0.18, y - d / 2 + 0.15, x + w / 2 - 0.18, y + d / 2 - 0.15), h + 0.35)
    yf, xf = y - d / 2, x - w / 2
    for (fx, fy, nx, ny, half) in ((x, yf, 0.0, -1.0, w / 2), (xf, y, -1.0, 0.0, d / 2)):
        for strip in ([(-half + 0.06, 0.6), (-half + 0.2, 0.6), (-half + 0.2, h - 0.38), (-half + 0.06, h - 0.38)],
                      [(half - 0.2, 0.6), (half - 0.06, 0.6), (half - 0.06, h - 0.38), (half - 0.2, h - 0.38)],
                      [(-half + 0.06, h - 0.38), (half - 0.06, h - 0.38), (half - 0.06, h - 0.22), (-half + 0.06, h - 0.22)],
                      [(-half + 0.06, 0.45), (half - 0.06, 0.45), (half - 0.06, 0.6), (-half + 0.06, 0.6)]):
            K.relief('carve', fx, fy, nx, ny, -0.02, 0.06, strip)
        u0, u1 = -half + 0.32, half - 0.32
        z0, z1 = 0.78, h - 0.55
        if nx:                                                         # the side: a column of glyph blocks
            glyphs(fx, fy, nx, ny, u0, u1, z0, z1, 1 if half < 0.7 else 2)
            continue
        third = (z1 - z0 - 0.4) / 3
        glyphs(fx, fy, nx, ny, u0, u1, z0, z0 + third, 2)
        mz = z0 + third * 1.5 + 0.2                                    # the middle panel: a medallion in a plain frame
        K.relief('carve', fx, fy, nx, ny, -0.02, 0.03, [(u0, mz - third / 2), (u1, mz - third / 2), (u1, mz + third / 2), (u0, mz + third / 2)])
        K.relief('carve', fx, fy, nx, ny, 0.0, 0.1, disc(0.0, mz, min(u1, third / 2) - 0.12, 20))
        K.relief('stela', fx, fy, nx, ny, 0.0, 0.12, disc(0.0, mz, min(u1, third / 2) - 0.38, 16))
        glyphs(fx, fy, nx, ny, u0, u1, z1 - third, z1, 2)


def square_ring(bm, x, y, half, z, n, ragged=0.0, wobble=0.0):
    """A square ring of 4n points round (x, y), `half` metres from the middle to each side, at height z;
    `ragged` drops each point by up to that much, `wobble` pushes it in or out by up to that much."""
    ring = []
    for side in range(4):
        for i in range(n):
            t = -1.0 + 2.0 * i / n
            u, v = ((t, -1.0), (1.0, t), (-t, 1.0), (-1.0, -t))[side]
            h = half + rng.uniform(-wobble, wobble)
            ring.append(bm.verts.new(PL.p(x + u * h, y + v * h, z - rng.uniform(0.0, ragged))))
    return ring


def palapa(x, y, eave, half, rise):
    """A thick palm-thatch roof over a square: its underside, the half-metre eave with a ragged straw
    edge, and its gently bulging slopes up to the tied knot on top."""
    bm, n = K.bm('thatch'), 14
    profile = [(0.3, eave + 1.0, 0.0, 0.0), (half - 0.25, eave + 0.18, 0.0, 0.0), (half, eave, 0.12, 0.05), (half + 0.06, eave + 0.3, 0.0, 0.05),
               (half - 0.04, eave + 0.55, 0.0, 0.0)]
    for t, lift in ((0.8, 0.28), (0.6, 0.52), (0.4, 0.72), (0.2, 0.88), (0.06, 0.97)):
        profile.append((half * t, eave + 0.55 + rise * lift, 0.0, 0.0))
    rings = [square_ring(bm, x, y, h, z, n, ragged, wobble) for h, z, ragged, wobble in profile]
    for a, b in zip(rings, rings[1:]):
        for k in range(4 * n):
            bm.faces.new((a[k], a[(k + 1) % (4 * n)], b[(k + 1) % (4 * n)], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    top = eave + 0.55 + rise * 0.97
    lathe(f'knot{x:+.0f}{y:+.0f}', M['qgKnot'], [(r * S, z * S) for r, z in ((0.32, -0.1), (0.42, 0.12), (0.36, 0.32), (0.2, 0.42), (0.26, 0.5), (0.14, 0.72), (0.0, 0.78))],
          PL.p(x, y, top), segs=16, smooth=True)


def shelter(x, y, top):
    """The thatched shelter over a stela: four posts, their tie beams and a thick palm-thatch roof."""
    eave = top + 0.75
    for sx in (-1.6, 1.6):
        for sy in (-1.6, 1.6):
            K.box('wood', x + sx - 0.11, y + sy - 0.11, x + sx + 0.11, y + sy + 0.11, -0.1, eave + 0.3)
    for sy in (-1.6, 1.6):
        K.box('wood', x - 1.7, y + sy - 0.1, x + 1.7, y + sy + 0.1, eave - 0.2, eave + 0.05)
    for sx in (-1.6, 1.6):
        K.box('wood', x + sx - 0.1, y - 1.7, x + sx + 0.1, y + 1.7, eave - 0.4, eave - 0.2)
    palapa(x, y, eave, 2.15, 1.7)


for x, y, w, d, h in STELAE:
    stela(x, y, w, d, h)
    shelter(x, y, h + 0.35)

# ------------------------------------------------------------------ the zoomorphs: rounded boulders, carved in bands and bosses


ROUND = {}


def round_blob(role, x, y, z, r, squat=1.0):
    """A smooth round blob (a crown, a bush, a carved boss), drawn at the end as one smooth cloud."""
    ROUND.setdefault(role, []).append((PL.p(x, y, z), r * S, squat))


def zoomorph(x, y, s, a):
    prof = [(0.0, -0.2), (1.5, -0.2), (1.75, 0.3), (1.85, 0.8), (1.75, 1.35), (1.45, 1.85), (1.0, 2.2), (0.5, 2.4), (0.0, 2.45)]
    rot = Matrix.Translation(PL.p(x, y, 0.0)) @ Matrix.Rotation(a, 4, 'Z')
    lathe(f'zoo{x:+.0f}', M['qgZoo'], [(r * s * S, z * s * S) for r, z in prof], (0, 0, 0), segs=36, matrix=rot, smooth=True, sx=1.35)
    for z0, z1, r in ((0.65, 0.9, 1.87), (1.3, 1.5, 1.78)):
        lathe(f'zooBand{x:+.0f}{z0}', M['qgCarve'], [(r * s * S - 0.12 * S, z0 * s * S), (r * s * S, z0 * s * S), (r * s * S, z1 * s * S), (r * s * S - 0.12 * S, z1 * s * S)],
              (0, 0, 0), segs=36, matrix=rot, sx=1.35)
    ca, sa = math.cos(a + math.pi), math.sin(a + math.pi)
    for k in range(5):                                                 # the bosses carved on its face
        t = -0.55 + 0.275 * k
        u, v = 1.35 * 1.8 * s * math.cos(t), 1.8 * s * math.sin(t)
        round_blob('carve', x + ca * u - sa * v, y + sa * u + ca * v, 1.1 * s, 0.3 * s, 0.8)
    round_blob('zoo', x + ca * 1.35 * 1.5 * s, y + sa * 1.35 * 1.5 * s, 1.7 * s, 0.75 * s, 0.85)          # its head, a rounded boss at the front


zoomorph(-14.0, -4.5, 1.0, math.radians(20.0))
zoomorph(10.0, -12.5, 1.15, math.radians(-15.0))

# ------------------------------------------------------------------ the acropolis: stepped platforms, stairs, the rooms' low walls


def stepped(x0, y0, x1, y1, z0, steps, rise, inset, back):
    """A platform rising in steps, each set back `inset` from the one below on its front and sides,
    its top grassed."""
    for k in range(steps):
        a, b, c = x0 + inset * k, y0 + inset * k, x1 - inset * k
        K.box('stone', a, b, c, back, z0 + rise * k - 0.05, z0 + rise * (k + 1))
    a, b, c = x0 + inset * (steps - 1), y0 + inset * (steps - 1), x1 - inset * (steps - 1)
    K.box('topGrass', a + 0.4, b + 0.4, c - 0.4, back - 0.4, z0 + rise * steps, z0 + rise * steps + 0.06)
    return z0 + rise * steps


def stair(x0, x1, y0, y1, z0, z1, n):
    """A stair of n steps from (y0, z0) up to (y1, z1), its two side walls."""
    for k in range(n):
        ya = y0 + (y1 - y0) * k / n
        K.box('stone', x0, ya, x1, y1, z0 - 0.05, z0 + (z1 - z0) * (k + 1) / n)
    for xa in (x0 - 0.5, x1):
        K.prism_x('stone', xa, xa + 0.5, [(y0, z0 - 0.05), (y1, z0 - 0.05), (y1, z1 + 0.3), (y0, z0 + 0.3)])


Z1 = stepped(-12.0, 8.5, 12.0, 17.5, 0.0, 3, 0.8, 0.7, 17.5)
stair(-3.0, 3.0, 5.9, 9.9, 0.0, Z1, 8)
Z2 = stepped(-7.5, 12.2, 7.5, 17.0, Z1, 2, 1.1, 0.6, 17.0)
stair(-2.0, 2.0, 10.2, 12.8, Z1, Z2, 6)
for x0, y0, x1, y1 in ((-6.0, 16.0, 6.0, 16.6), (-6.0, 14.0, -5.4, 16.0), (5.4, 14.0, 6.0, 16.0), (-0.3, 14.0, 0.3, 16.0),
                       (-6.0, 13.4, -2.2, 14.0), (2.2, 13.4, 6.0, 14.0)):
    K.box('stone', x0, y0, x1, y1, Z2, Z2 + 1.3)
for sx in (-1, 1):                                                     # the low platforms either side on the first terrace
    K.box('stone', sx * 9.0 - 1.2, 11.0, sx * 9.0 + 1.2, 15.0, Z1 - 0.05, Z1 + 0.9)
    K.box('topGrass', sx * 9.0 - 0.8, 11.4, sx * 9.0 + 0.8, 14.6, Z1 + 0.9, Z1 + 0.96)

# ------------------------------------------------------------------ the trees and palms kept back, shrubs, people
for x, y, r in ((-16.5, 5.5, 2.4), (16.5, 2.0, 2.4), (14.5, -7.0, 2.0)):
    cylinder(f'trunk{x:+.0f}', M['qgTrunk'], 0.35 * S, 5.5 * S, PL.p(x, y, -0.1), segs=10)
    round_blob('tree', x, y, 5.6 + r * 0.45, r, 0.85)
    for k in range(6):
        a = 2 * math.pi * k / 6 + rng.uniform(0.0, 0.5)
        round_blob('tree', x + r * 0.72 * math.cos(a), y + r * 0.72 * math.sin(a), 5.2 + rng.uniform(0.0, 0.5), r * rng.uniform(0.62, 0.74), 0.85)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.8
        round_blob('treeLight', x + r * 0.4 * math.cos(a), y + r * 0.4 * math.sin(a), 6.3 + r * 0.3, r * 0.55, 0.85)
for k, (x, y, h) in enumerate(((15.0, 8.0, 8.0), (-14.5, 11.0, 7.0), (-16.5, -1.5, 7.5))):
    K.palm(x, y, h, z=0.0, name=f'palm{k}')
shrubs = 0
for _ in range(400):
    if shrubs >= 10:
        break
    x, y = PL.ox + rng.uniform(-PL.reach, PL.reach), PL.oy + rng.uniform(-PL.reach, PL.reach)
    if PL.r(x, y) > PL.reach - 2.5 or path_distance(x, y) < 2.0 or y > 6.0:
        continue
    if any(math.hypot(x - sx, y - sy) < 4.0 for sx, sy, _, _, _ in STELAE) or min(math.hypot(x + 14.0, y + 4.5), math.hypot(x - 10.0, y + 12.5)) < 4.0:
        continue
    shrubs += 1
    round_blob('shrub', x, y, 0.25, rng.uniform(0.45, 0.8), 0.7)

K.people([(3.5, -16.5), (3.2, -9.5), (-2.5, -5.4), (-9.0, -5.6), (1.4, 5.0), (7.6, -11.2), (-13.2, -8.6)], PL.people_scale(1.0), seed=775)
K.build({'stela': M['qgStela'], 'carve': M['qgCarve'], 'footing': M['qgFooting'], 'stone': M['qgStone'], 'thatch': M['qgThatch'], 'wood': M['qgWood'],
         'palm': M['palm'], 'topGrass': M['qgTopGrass']})
ROUND_MATS = {'tree': M['qgTree'], 'treeLight': M['qgTreeLight'], 'shrub': M['qgShrub'], 'carve': M['qgCarve'], 'zoo': M['qgZoo']}
for role, blobs in ROUND.items():
    blob_cloud(f'qg{role}Round', ROUND_MATS[role], blobs, subdivisions=3)
render('quirigua')
